from dataclasses import dataclass
import re

from app.core.security import sha256_text


@dataclass
class TextChunk:
    index: int
    heading: str
    content: str
    content_hash: str
    token_count: int


def estimate_tokens(text: str) -> int:
    words = re.findall(r"[\w\u0900-\u097f]+", text)
    return max(1, int(len(words) * 1.3))


def chunk_text(
    text: str,
    max_chars: int = 750,
    overlap_chars: int = 120,
    default_heading: str = "General",
) -> list[TextChunk]:
    """
    Heading-aware semantic chunker with paragraph grouping, overlap, and deduplication.
    """
    sections: list[tuple[str, str]] = []
    current_heading = default_heading
    buffer: list[str] = []

    for line in text.splitlines():
        heading_match = re.match(r"^(#{1,3})\s+(.+)$", line.strip())
        if heading_match:
            if buffer:
                sections.append((current_heading, "\n".join(buffer).strip()))
                buffer = []
            current_heading = heading_match.group(2).strip()[:200]
        else:
            buffer.append(line)

    if buffer:
        sections.append((current_heading, "\n".join(buffer).strip()))

    chunks: list[TextChunk] = []
    seen_hashes: set[str] = set()
    idx = 0

    for heading, section_body in sections:
        if not section_body:
            continue
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", section_body) if p.strip()]
        current_piece = ""
        for para in paragraphs:
            if len(para) > max_chars:
                if current_piece:
                    _append_dedup_chunk(chunks, seen_hashes, idx, heading, current_piece)
                    idx = len(chunks)
                    current_piece = ""
                start = 0
                while start < len(para):
                    slice_text = para[start : start + max_chars].strip()
                    _append_dedup_chunk(chunks, seen_hashes, len(chunks), heading, slice_text)
                    start += max(1, max_chars - overlap_chars)
                continue

            candidate = f"{current_piece}\n\n{para}".strip() if current_piece else para
            if len(candidate) <= max_chars:
                current_piece = candidate
            else:
                _append_dedup_chunk(chunks, seen_hashes, len(chunks), heading, current_piece)
                overlap_tail = current_piece[-overlap_chars:].strip() if overlap_chars > 0 else ""
                current_piece = f"{overlap_tail}\n{para}".strip() if overlap_tail else para

        if current_piece:
            _append_dedup_chunk(chunks, seen_hashes, len(chunks), heading, current_piece)

    # Re-index sequentially after deduplication
    for pos, ch in enumerate(chunks):
        ch.index = pos
    return chunks


def _append_dedup_chunk(
    chunks: list[TextChunk],
    seen_hashes: set[str],
    index: int,
    heading: str,
    body: str,
) -> None:
    full_text = f"{heading}\n{body}".strip() if heading and heading != "General" else body.strip()
    if len(full_text) < 20:
        return
    normalized_for_hash = re.sub(r"\s+", " ", full_text.lower()).strip()
    c_hash = sha256_text(normalized_for_hash)
    if c_hash in seen_hashes:
        return
    seen_hashes.add(c_hash)
    chunks.append(
        TextChunk(
            index=index,
            heading=heading,
            content=full_text,
            content_hash=c_hash,
            token_count=estimate_tokens(full_text),
        )
    )
