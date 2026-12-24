from io import BytesIO
from pathlib import Path
import re
from typing import Tuple
from urllib.parse import urljoin
import zipfile

from bs4 import BeautifulSoup
from docx import Document as DocxDocument
import httpx
from pypdf import PdfReader

from app.core.security import validate_safe_external_url

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".md", ".txt"}
MAX_PDF_PAGES = 300
MAX_DOCX_UNCOMPRESSED_BYTES = 50 * 1024 * 1024
MAX_WEB_BYTES = 2 * 1024 * 1024


def normalize_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"\n{3,}", "\n\n", text)
    lines = [re.sub(r"[ \t]+", " ", line).rstrip() for line in text.split("\n")]
    return "\n".join(lines).strip()


def parse_markdown_frontmatter(raw_text: str) -> tuple[dict[str, str], str]:
    metadata: dict[str, str] = {}
    body = raw_text
    if raw_text.startswith("---"):
        parts = raw_text.split("---", 2)
        if len(parts) == 3:
            header_block, body = parts[1], parts[2]
            for line in header_block.splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    metadata[k.strip().lower()] = v.strip()
    return metadata, normalize_text(body)


def extract_text_from_upload(filename: str, data: bytes, max_mb: int = 10) -> Tuple[str, str]:
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type '{ext}'. Allowed formats: {', '.join(sorted(ALLOWED_EXTENSIONS))}."
        )
    max_bytes = max_mb * 1024 * 1024
    if len(data) == 0:
        raise ValueError("Uploaded file is empty.")
    if len(data) > max_bytes:
        raise ValueError(f"Uploaded file exceeds maximum allowed size of {max_mb} MB.")

    if ext == ".pdf":
        if not data.lstrip().startswith(b"%PDF-"):
            raise ValueError("Invalid PDF signature: uploaded file does not appear to be a valid PDF.")
        try:
            reader = PdfReader(BytesIO(data))
            if len(reader.pages) > MAX_PDF_PAGES:
                raise ValueError(f"PDF exceeds maximum allowed page count ({MAX_PDF_PAGES}).")
            pages_text = []
            for idx, page in enumerate(reader.pages):
                txt = page.extract_text() or ""
                if txt.strip():
                    pages_text.append(f"## Page {idx + 1}\n{txt}")
        except ValueError:
            raise
        except Exception as exc:
            raise ValueError("Malformed or encrypted PDF document could not be parsed.") from exc

        extracted = normalize_text("\n\n".join(pages_text))
        if not extracted:
            raise ValueError("Could not extract readable text from the PDF file.")
        return "pdf", extracted

    if ext == ".docx":
        if not data.startswith((b"PK\x03\x04", b"PK\x05\x06")):
            raise ValueError("Invalid DOCX signature: uploaded file is not a valid ZIP/DOCX archive.")
        try:
            with zipfile.ZipFile(BytesIO(data)) as zf:
                total_uncompressed = sum(info.file_size for info in zf.infolist())
                if total_uncompressed > MAX_DOCX_UNCOMPRESSED_BYTES:
                    raise ValueError("DOCX archive exceeds safe decompressed size limit.")
            doc = DocxDocument(BytesIO(data))
            blocks = []
            for p in doc.paragraphs:
                if p.text.strip():
                    style_name = (p.style.name or "").lower() if p.style else ""
                    if "heading 1" in style_name:
                        blocks.append(f"# {p.text.strip()}")
                    elif "heading 2" in style_name:
                        blocks.append(f"## {p.text.strip()}")
                    else:
                        blocks.append(p.text.strip())
            for table in doc.tables:
                for row in table.rows:
                    cells = [c.text.strip() for c in row.cells if c.text.strip()]
                    if cells:
                        blocks.append(" | ".join(cells))
        except ValueError:
            raise
        except Exception as exc:
            raise ValueError("Malformed DOCX document could not be parsed.") from exc

        extracted = normalize_text("\n".join(blocks))
        if not extracted:
            raise ValueError("Could not extract readable text from the DOCX file.")
        return "docx", extracted

    # .md or .txt
    if b"\x00" in data[:4096]:
        raise ValueError("Binary payload rejected for text/markdown upload.")
    decoded = data.decode("utf-8", errors="replace")
    _, body = parse_markdown_frontmatter(decoded)
    if not body:
        raise ValueError("Document contains no readable text.")
    return "markdown", body


def extract_text_from_website(url: str, timeout_s: float = 15.0) -> tuple[str, str]:
    current_url = validate_safe_external_url(url)
    with httpx.Client(timeout=timeout_s, follow_redirects=False) as client:
        for _ in range(4):
            current_url = validate_safe_external_url(current_url)
            with client.stream(
                "GET",
                current_url,
                headers={"User-Agent": "GODASE-AI-KnowledgeIndexer/1.0"},
            ) as resp:
                if 300 <= resp.status_code < 400 and resp.headers.get("location"):
                    current_url = urljoin(current_url, resp.headers["location"])
                    continue
                resp.raise_for_status()
                content_type = resp.headers.get("content-type", "")
                if "text/html" not in content_type and "text/plain" not in content_type:
                    raise ValueError(f"Unsupported web content type: {content_type}")
                chunks: list[bytes] = []
                total = 0
                for part in resp.iter_bytes():
                    total += len(part)
                    if total > MAX_WEB_BYTES:
                        raise ValueError("Webpage content exceeds 2 MB ingestion limit.")
                    chunks.append(part)
                html = b"".join(chunks).decode(resp.encoding or "utf-8", errors="replace")
                break
        else:
            raise ValueError("Too many HTTP redirects while fetching website source.")

    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript", "svg", "nav", "footer"]):
        tag.decompose()
    title = soup.title.string.strip() if soup.title and soup.title.string else current_url
    text = normalize_text(soup.get_text(separator="\n"))
    if len(text) < 40:
        raise ValueError("Fetched webpage contains too little readable text (possibly client-rendered SPA).")
    return title[:250], text
