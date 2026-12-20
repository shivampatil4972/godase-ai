from io import BytesIO
from pathlib import Path
import re
from typing import Tuple

from bs4 import BeautifulSoup
from docx import Document as DocxDocument
import httpx
from pypdf import PdfReader

from app.core.security import validate_safe_external_url

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".md", ".txt"}


def normalize_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)
    # Remove HTML comments which can hide injection payloads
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
        reader = PdfReader(BytesIO(data))
        pages_text = []
        for idx, page in enumerate(reader.pages):
            txt = page.extract_text() or ""
            if txt.strip():
                pages_text.append(f"## Page {idx + 1}\n{txt}")
        extracted = normalize_text("\n\n".join(pages_text))
        if not extracted:
            raise ValueError("Could not extract readable text from the PDF file.")
        return "pdf", extracted

    if ext == ".docx":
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
        extracted = normalize_text("\n".join(blocks))
        if not extracted:
            raise ValueError("Could not extract readable text from the DOCX file.")
        return "docx", extracted

    # .md or .txt
    decoded = data.decode("utf-8", errors="replace")
    _, body = parse_markdown_frontmatter(decoded)
    if not body:
        raise ValueError("Document contains no readable text.")
    return "markdown", body


def extract_text_from_website(url: str, timeout_s: float = 15.0) -> tuple[str, str]:
    safe_url = validate_safe_external_url(url)
    with httpx.Client(timeout=timeout_s, follow_redirects=True) as client:
        resp = client.get(safe_url, headers={"User-Agent": "GODASE-AI-KnowledgeIndexer/1.0"})
        resp.raise_for_status()
        content_type = resp.headers.get("content-type", "")
        if "text/html" not in content_type and "text/plain" not in content_type:
            raise ValueError(f"Unsupported web content type: {content_type}")
        html = resp.text

    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript", "svg", "nav", "footer"]):
        tag.decompose()
    title = soup.title.string.strip() if soup.title and soup.title.string else safe_url
    text = normalize_text(soup.get_text(separator="\n"))
    if len(text) < 40:
        raise ValueError("Fetched webpage contains too little readable text (possibly client-rendered SPA).")
    return title[:250], text
