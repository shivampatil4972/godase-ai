from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
import re
import time
import uuid

from rank_bm25 import BM25Okapi
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.ai.language import expand_cross_lingual_query
from app.core.config import get_settings
from app.core.logging import get_logger
from app.core.security import detect_prompt_injection, sha256_text
from app.models.entities import FAQ, KnowledgeChunk, KnowledgeDocument, SystemSetting
from app.rag.chunker import chunk_text
from app.rag.embeddings import cosine_similarity, generate_embeddings
from app.rag.extractor import (
    extract_text_from_upload,
    extract_text_from_website,
    normalize_text,
    parse_markdown_frontmatter,
)

logger = get_logger("godase.rag")
ALLOWED_VERIFICATION_STATUSES = {"verified", "company_submitted", "confirmation_required"}


def _get_effective_ai_provider(db: Session) -> str | None:
    row = db.get(SystemSetting, "ai_provider")
    if row and isinstance(row.value, dict) and row.value.get("provider"):
        return str(row.value["provider"])
    return None


@dataclass
class RetrievedPassage:
    document_id: str
    chunk_id: str
    title: str
    heading: str
    content: str
    source_url: str
    category: str
    verification_status: str
    vector_score: float
    keyword_score: float
    rerank_score: float


STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does", "for",
    "from", "how", "i", "in", "is", "it", "me", "my", "of", "on", "or", "the",
    "this", "to", "we", "what", "when", "where", "which", "who", "will", "with", "you", "your",
}


def _tokenize_for_bm25(text: str) -> list[str]:
    tokens = re.findall(r"[\w\u0900-\u0963\u0966-\u097f]+", text.lower())
    filtered = [t for t in tokens if t not in STOPWORDS and len(t) > 1]
    return filtered or tokens


def index_document_chunks(db: Session, doc: KnowledgeDocument) -> KnowledgeDocument:
    chunks = chunk_text(doc.raw_text, default_heading=doc.title)
    db.execute(delete(KnowledgeChunk).where(KnowledgeChunk.document_id == doc.id))

    if not chunks:
        doc.chunk_count = 0
        doc.status = "failed"
        doc.error_message = "No indexable chunks produced from document."
        db.commit()
        db.refresh(doc)
        return doc

    vectors = generate_embeddings(
        [c.content for c in chunks],
        provider_override=_get_effective_ai_provider(db),
    )
    is_pg = db.bind is not None and db.bind.dialect.name == "postgresql"

    for ch, vec in zip(chunks, vectors):
        row = KnowledgeChunk(
            document_id=doc.id,
            chunk_index=ch.index,
            heading=ch.heading,
            content=ch.content,
            content_hash=ch.content_hash,
            token_count=ch.token_count,
            metadata_json={
                "category": doc.category,
                "source_url": doc.source_url,
                "verification_status": doc.verification_status,
                "version": doc.version,
                "title": doc.title,
            },
            embedding=vec,
            search_tsv=func.to_tsvector("simple", ch.content) if is_pg else None,
        )
        db.add(row)

    doc.chunk_count = len(chunks)
    doc.status = "indexed" if doc.is_active else "inactive"
    doc.error_message = None
    doc.last_indexed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(doc)
    return doc


def ingest_text_document(
    db: Session,
    *,
    title: str,
    filename: str,
    source_type: str,
    raw_text: str,
    source_url: str = "",
    category: str = "company",
    verification_status: str = "verified",
    uploaded_by_id: uuid.UUID | None = None,
) -> tuple[KnowledgeDocument, bool]:
    """Creates or updates a knowledge document and indexes its chunks. Returns (doc, deduplicated)."""
    clean_body = normalize_text(raw_text)
    if verification_status not in ALLOWED_VERIFICATION_STATUSES:
        raise ValueError(
            f"Invalid verification_status '{verification_status}'. Must be one of: {', '.join(sorted(ALLOWED_VERIFICATION_STATUSES))}."
        )
    has_inj, _ = detect_prompt_injection(clean_body)
    if has_inj:
        logger.warning(
            "Uploaded knowledge document contains prompt-injection-like patterns; treated strictly as untrusted context",
            extra={"tool_status": "untrusted_doc_flagged"},
        )
    c_hash = sha256_text(clean_body)

    existing = db.scalar(
        select(KnowledgeDocument).where(
            KnowledgeDocument.filename == filename[:255],
            KnowledgeDocument.source_type == source_type,
        )
    )
    if existing:
        if existing.content_hash == c_hash and existing.status == "indexed":
            return existing, True
        existing.title = title[:255]
        existing.source_url = source_url[:600]
        existing.category = category[:64]
        existing.verification_status = verification_status
        existing.is_active = True
        existing.raw_text = clean_body
        existing.raw_text_length = len(clean_body)
        existing.content_hash = c_hash
        existing.version += 1
        existing.status = "processing"
        db.commit()
        return index_document_chunks(db, existing), False

    duplicate_hash_doc = db.scalar(
        select(KnowledgeDocument).where(
            KnowledgeDocument.content_hash == c_hash,
            KnowledgeDocument.is_active.is_(True),
        )
    )
    if duplicate_hash_doc:
        return duplicate_hash_doc, True

    doc = KnowledgeDocument(
        title=title[:255],
        filename=filename[:255],
        source_type=source_type,
        source_url=source_url[:600],
        category=category[:64],
        verification_status=verification_status,
        status="processing",
        is_active=True,
        version=1,
        content_hash=c_hash,
        raw_text=clean_body,
        raw_text_length=len(clean_body),
        uploaded_by_id=uploaded_by_id,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return index_document_chunks(db, doc), False


def ingest_uploaded_file(
    db: Session,
    *,
    filename: str,
    data: bytes,
    title: str | None = None,
    category: str = "company",
    verification_status: str = "verified",
    source_url: str = "",
    uploaded_by_id: uuid.UUID | None = None,
) -> tuple[KnowledgeDocument, bool]:
    settings = get_settings()
    source_type, extracted = extract_text_from_upload(
        filename, data, max_mb=settings.max_upload_size_mb
    )
    doc_title = (title or Path(filename).stem.replace("_", " ").replace("-", " ").title()).strip()
    return ingest_text_document(
        db,
        title=doc_title,
        filename=filename,
        source_type=source_type,
        raw_text=extracted,
        source_url=source_url,
        category=category,
        verification_status=verification_status,
        uploaded_by_id=uploaded_by_id,
    )


def ingest_website_source(
    db: Session,
    *,
    title: str,
    url: str,
    category: str = "company",
    verification_status: str = "verified",
    uploaded_by_id: uuid.UUID | None = None,
) -> tuple[KnowledgeDocument, bool]:
    page_title, extracted = extract_text_from_website(url)
    final_title = title.strip() or page_title
    return ingest_text_document(
        db,
        title=final_title,
        filename=url[:255],
        source_type="website",
        raw_text=extracted,
        source_url=url,
        category=category,
        verification_status=verification_status,
        uploaded_by_id=uploaded_by_id,
    )


def reindex_document(db: Session, doc_id: uuid.UUID) -> KnowledgeDocument | None:
    doc = db.get(KnowledgeDocument, doc_id)
    if not doc:
        return None
    doc.version += 1
    doc.status = "processing"
    db.commit()
    return index_document_chunks(db, doc)


def sync_markdown_knowledge_base(db: Session, kb_root: Path) -> int:
    if not kb_root.exists():
        return 0
    indexed_count = 0
    for md_path in sorted(kb_root.rglob("*.md")):
        raw = md_path.read_text(encoding="utf-8")
        meta, body = parse_markdown_frontmatter(raw)
        rel_name = str(md_path.relative_to(kb_root)).replace("\\", "/")
        title = meta.get("title") or md_path.stem.replace("_", " ").title()
        category = meta.get("category") or md_path.parent.name
        source_url = meta.get("source_url") or "https://www.godaseconsultancy.com/"
        verification_status = meta.get("verification_status") or "verified"
        _, deduped = ingest_text_document(
            db,
            title=title,
            filename=rel_name,
            source_type="markdown",
            raw_text=body,
            source_url=source_url,
            category=category,
            verification_status=verification_status,
        )
        if not deduped:
            indexed_count += 1
    return indexed_count


def retrieve_passages(
    db: Session,
    query: str,
    *,
    top_k: int | None = None,
    include_confirmation_required: bool = False,
    category_filter: str | None = None,
) -> tuple[list[RetrievedPassage], int]:
    """
    Hybrid retrieval pipeline:
    1. Cross-lingual query expansion (Marathi/Hindi/transliterated -> English anchors).
    2. Vector cosine search (pgvector on Postgres, cosine similarity fallback in isolated unit tests).
    3. Sparse BM25 keyword search (plus PostgreSQL FTS ranking boost when on Postgres).
    4. Reciprocal Rank Fusion (RRF) + metadata/publication filtering + reranking.
    """
    t0 = time.perf_counter()
    settings = get_settings()
    k = top_k or settings.rag_top_k
    provider_override = _get_effective_ai_provider(db)
    expanded_query = expand_cross_lingual_query(query)
    q_vec = generate_embeddings([expanded_query], provider_override=provider_override)[0]
    q_tokens = _tokenize_for_bm25(expanded_query)

    stmt = (
        select(KnowledgeChunk, KnowledgeDocument)
        .join(KnowledgeDocument, KnowledgeChunk.document_id == KnowledgeDocument.id)
        .where(
            KnowledgeDocument.is_active.is_(True),
            KnowledgeDocument.status == "indexed",
        )
    )
    if not include_confirmation_required:
        stmt = stmt.where(KnowledgeDocument.verification_status != "confirmation_required")
    if category_filter:
        stmt = stmt.where(KnowledgeDocument.category == category_filter)

    is_pg = db.bind is not None and db.bind.dialect.name == "postgresql"
    if is_pg:
        vec_rows = db.execute(
            stmt.order_by(KnowledgeChunk.embedding.cosine_distance(q_vec)).limit(max(40, k * 8))
        ).all()
        fts_rows = (
            db.execute(
                stmt.where(
                    KnowledgeChunk.search_tsv.op("@@")(func.plainto_tsquery("simple", expanded_query))
                ).limit(max(25, k * 5))
            ).all()
            if expanded_query.strip()
            else []
        )
        seen_chunk_ids: set[uuid.UUID] = set()
        rows = []
        for ch, doc in [*vec_rows, *fts_rows]:
            if ch.id not in seen_chunk_ids:
                seen_chunk_ids.add(ch.id)
                rows.append((ch, doc))
    else:
        rows = db.execute(stmt).all()

    if not rows:
        elapsed_ms = int((time.perf_counter() - t0) * 1000)
        return [], elapsed_ms

    # Vector similarity ranking
    vec_scores: list[tuple[int, float]] = []
    corpus_tokens: list[list[str]] = []
    for idx, (chunk, _doc) in enumerate(rows):
        v_score = cosine_similarity(q_vec, chunk.embedding)
        vec_scores.append((idx, max(0.0, v_score)))
        corpus_tokens.append(_tokenize_for_bm25(f"{chunk.heading} {chunk.content}"))

    # BM25 sparse keyword ranking
    bm25 = BM25Okapi(corpus_tokens)
    bm25_raw = bm25.get_scores(q_tokens) if q_tokens else [0.0] * len(rows)
    max_bm25 = max(float(x) for x in bm25_raw) if len(bm25_raw) else 0.0
    bm25_norm = [
        (float(x) / max_bm25 if max_bm25 > 1e-6 else 0.0) for x in bm25_raw
    ]

    vec_ranked = sorted(range(len(rows)), key=lambda i: vec_scores[i][1], reverse=True)
    kw_ranked = sorted(range(len(rows)), key=lambda i: bm25_norm[i], reverse=True)

    vec_rank_map = {idx: r + 1 for r, idx in enumerate(vec_ranked)}
    kw_rank_map = {idx: r + 1 for r, idx in enumerate(kw_ranked)}

    candidates: list[RetrievedPassage] = []
    q_token_set = set(q_tokens)

    for idx, (chunk, doc) in enumerate(rows):
        v_sim = vec_scores[idx][1]
        k_sim = bm25_norm[idx]
        rrf = (1.0 / (60.0 + vec_rank_map[idx])) + (1.0 / (60.0 + kw_rank_map[idx]))
        heading_tokens = set(_tokenize_for_bm25(f"{doc.title} {chunk.heading}"))
        overlap_ratio = (
            len(q_token_set & heading_tokens) / max(1, len(q_token_set))
            if q_token_set
            else 0.0
        )
        # Rerank score balances semantic, keyword, heading overlap, and RRF consensus
        rerank_score = (0.45 * v_sim) + (0.35 * k_sim) + (0.20 * min(1.0, overlap_ratio * 2.0))
        if v_sim < 0.05 and k_sim < 0.05:
            rerank_score *= 0.25
        else:
            rerank_score += rrf * 1.5

        candidates.append(
            RetrievedPassage(
                document_id=str(doc.id),
                chunk_id=str(chunk.id),
                title=doc.title,
                heading=chunk.heading,
                content=chunk.content,
                source_url=doc.source_url,
                category=doc.category,
                verification_status=doc.verification_status,
                vector_score=round(v_sim, 4),
                keyword_score=round(k_sim, 4),
                rerank_score=min(1.0, round(rerank_score, 4)),
            )
        )

    # Also check published FAQs matching query keywords so admin-managed FAQs participate immediately
    published_faqs = db.scalars(select(FAQ).where(FAQ.is_published.is_(True))).all()
    if published_faqs and q_tokens:
        faq_corpus = [_tokenize_for_bm25(f"{f.question} {f.answer}") for f in published_faqs]
        faq_bm25 = BM25Okapi(faq_corpus)
        faq_scores = faq_bm25.get_scores(q_tokens)
        max_f = max(float(s) for s in faq_scores) if len(faq_scores) else 0.0
        matched_faqs: list[tuple[FAQ, float]] = []
        for faq_obj, f_raw in zip(published_faqs, faq_scores):
            f_norm = float(f_raw) / max_f if max_f > 1e-6 else 0.0
            if f_norm >= 0.45:
                matched_faqs.append((faq_obj, f_norm))
        if matched_faqs:
            faq_vecs = generate_embeddings(
                [f"{fq.question}\n{fq.answer}" for fq, _ in matched_faqs],
                provider_override=provider_override,
            )
            for (faq_obj, f_norm), faq_vec in zip(matched_faqs, faq_vecs):
                fv_sim = max(0.0, cosine_similarity(q_vec, faq_vec))
                r_score = min(1.0, round((0.45 * fv_sim) + (0.40 * f_norm) + 0.05, 4))
                candidates.append(
                    RetrievedPassage(
                        document_id=f"faq:{faq_obj.id}",
                        chunk_id=f"faq:{faq_obj.id}",
                        title=f"FAQ: {faq_obj.question[:90]}",
                        heading=faq_obj.category,
                        content=f"Q: {faq_obj.question}\nA: {faq_obj.answer}",
                        source_url=faq_obj.source_url or "https://www.godaseconsultancy.com/",
                        category="faqs",
                        verification_status="verified",
                        vector_score=round(fv_sim, 4),
                        keyword_score=round(f_norm, 4),
                        rerank_score=r_score,
                    )
                )

    candidates.sort(key=lambda c: c.rerank_score, reverse=True)
    elapsed_ms = int((time.perf_counter() - t0) * 1000)
    return candidates[:k], elapsed_ms
