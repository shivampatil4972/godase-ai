import csv
from datetime import datetime, timezone
import io
import uuid

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Request, UploadFile, status
from fastapi.responses import StreamingResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.ai.providers import get_provider_diagnostics
from app.api.deps import get_current_admin, log_audit_event, require_permission
from app.core.config import get_settings
from app.core.database import get_db
from app.core.rate_limiter import rate_limiter
from app.core.security import (
    create_access_token,
    extract_client_ip,
    hash_password,
    mask_ip,
    revoke_token,
    revoke_user_tokens,
    sanitize_csv_cell,
    verify_password,
)
from app.models.entities import (
    AdminUser,
    AuditLog,
    ChatMessage,
    ChatSession,
    FAQ,
    HandoffRequest,
    KnowledgeDocument,
    Lead,
    SystemSetting,
)
from app.rag.pipeline import ingest_uploaded_file, ingest_website_source, reindex_document
from app.schemas.admin import (
    AdminLoginRequest,
    AdminLoginResponse,
    AdminUserCreateRequest,
    AdminUserResponse,
    AdminUserUpdateRequest,
    SettingsUpdateRequest,
)
from app.schemas.faq import FAQCreateRequest, FAQResponse, FAQUpdateRequest
from app.schemas.handoff import HandoffResponse, HandoffUpdateRequest
from app.schemas.knowledge import DocumentResponse, DocumentToggleRequest, DocumentWebsiteCreateRequest
from app.schemas.lead import LeadResponse, LeadUpdateRequest
from app.services.analytics import get_analytics_breakdown, get_dashboard_overview
from app.services.retention import run_retention_purge
from app.services.seed import DEFAULT_WIDGET_CONFIG

router = APIRouter(prefix="/admin", tags=["admin"])
bearer_scheme = HTTPBearer(auto_error=False)


# --- Auth ---
@router.post("/auth/login", response_model=AdminLoginResponse)
def admin_login(payload: AdminLoginRequest, request: Request, db: Session = Depends(get_db)):
    client_ip = mask_ip(extract_client_ip(request))
    allowed, _ = rate_limiter.is_allowed(f"admin_login:{client_ip}", limit=15, window_seconds=60)
    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many login attempts. Please wait a minute and try again.",
        )

    user = db.scalar(select(AdminUser).where(AdminUser.email == str(payload.email).lower()))
    if not user or not user.is_active or not verify_password(payload.password, user.password_hash):
        log_audit_event(
            db,
            request=request,
            actor=None,
            action="admin_login_failed",
            resource_type="admin_user",
            resource_id=str(payload.email).lower(),
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )
    user.last_login_at = datetime.now(timezone.utc)
    db.commit()
    token, expires_in = create_access_token(str(user.id), user.email, user.role)
    log_audit_event(
        db,
        request=request,
        actor=user,
        action="admin_login_success",
        resource_type="admin_user",
        resource_id=str(user.id),
    )
    return AdminLoginResponse(
        access_token=token,
        expires_in=expires_in,
        user=AdminUserResponse.model_validate(user),
    )


@router.post("/auth/logout")
def admin_logout(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    current_user: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    if credentials and credentials.credentials:
        revoke_token(credentials.credentials)
    log_audit_event(
        db,
        request=request,
        actor=current_user,
        action="admin_logout",
        resource_type="admin_user",
        resource_id=str(current_user.id),
    )
    return {"status": "logged_out"}


@router.get("/auth/me", response_model=AdminUserResponse)
def admin_me(current_user: AdminUser = Depends(get_current_admin)):
    return AdminUserResponse.model_validate(current_user)


# --- Overview & Analytics ---
@router.get("/dashboard")
def admin_dashboard(
    include_demo: bool = Query(default=False),
    _user: AdminUser = Depends(require_permission("dashboard:read")),
    db: Session = Depends(get_db),
):
    return get_dashboard_overview(db, include_demo=include_demo)


@router.get("/analytics")
def admin_analytics(
    days: int = Query(default=30, ge=1, le=365),
    include_demo: bool = Query(default=False),
    _user: AdminUser = Depends(require_permission("analytics:read")),
    db: Session = Depends(get_db),
):
    return get_analytics_breakdown(db, days=days, include_demo=include_demo)


# --- Leads Management ---
@router.get("/leads")
def list_leads(
    search: str | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    priority: str | None = Query(default=None),
    include_demo: bool = Query(default=False),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    _user: AdminUser = Depends(require_permission("leads:read")),
    db: Session = Depends(get_db),
):
    stmt = select(Lead)
    if not include_demo:
        stmt = stmt.where(Lead.is_demo.is_(False))
    if status_filter:
        stmt = stmt.where(Lead.status == status_filter)
    if priority:
        stmt = stmt.where(Lead.priority == priority)
    if search:
        like = f"%{search.strip()}%"
        stmt = stmt.where(
            or_(
                Lead.full_name.ilike(like),
                Lead.email.ilike(like),
                Lead.business_category.ilike(like),
                Lead.interested_service.ilike(like),
                Lead.project_description.ilike(like),
            )
        )

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    items = db.scalars(
        stmt.order_by(Lead.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    ).all()
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "items": [LeadResponse.model_validate(lead) for lead in items],
    }


@router.get("/leads/export")
def export_leads_csv(
    include_demo: bool = Query(default=False),
    request: Request = None,
    current_user: AdminUser = Depends(require_permission("leads:export")),
    db: Session = Depends(get_db),
):
    stmt = select(Lead)
    if not include_demo:
        stmt = stmt.where(Lead.is_demo.is_(False))
    leads = db.scalars(stmt.order_by(Lead.created_at.desc())).all()
    rows_data = [
        [
            str(lead.id),
            sanitize_csv_cell(lead.full_name),
            sanitize_csv_cell(lead.email),
            sanitize_csv_cell(lead.phone),
            sanitize_csv_cell(lead.business_category),
            sanitize_csv_cell(lead.interested_service),
            sanitize_csv_cell(lead.priority),
            sanitize_csv_cell(lead.status),
            lead.consent_given,
            lead.is_demo,
            lead.created_at.isoformat(),
            sanitize_csv_cell(lead.project_description),
        ]
        for lead in leads
    ]

    if request is not None:
        log_audit_event(
            db,
            request=request,
            actor=current_user,
            action="leads_exported_csv",
            resource_type="lead",
            details={"count": len(rows_data), "include_demo": include_demo},
        )

    def _csv_rows():
        out = io.StringIO()
        writer = csv.writer(out)
        writer.writerow(
            [
                "ID",
                "Full Name",
                "Email",
                "Phone",
                "Business Category",
                "Interested Service",
                "Priority",
                "Status",
                "Consent Given",
                "Is Demo",
                "Created At",
                "Project Description",
            ]
        )
        yield out.getvalue()
        for row in rows_data:
            out.seek(0)
            out.truncate(0)
            writer.writerow(row)
            yield out.getvalue()

    return StreamingResponse(
        _csv_rows(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=godase_ai_leads.csv"},
    )


@router.get("/leads/{lead_id}")
def get_lead_detail(
    lead_id: uuid.UUID,
    _user: AdminUser = Depends(require_permission("leads:read")),
    db: Session = Depends(get_db),
):
    lead = db.get(Lead, lead_id)
    if not lead:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found.")
    messages = []
    if lead.session_id:
        msgs = db.scalars(
            select(ChatMessage)
            .where(ChatMessage.session_id == lead.session_id)
            .order_by(ChatMessage.created_at.asc())
        ).all()
        messages = [
            {
                "id": str(m.id),
                "role": m.role,
                "content": m.content,
                "intent": m.intent,
                "detected_language": m.detected_language,
                "created_at": m.created_at.isoformat(),
            }
            for m in msgs
        ]
    return {"lead": LeadResponse.model_validate(lead), "conversation_history": messages}


@router.patch("/leads/{lead_id}", response_model=LeadResponse)
def update_lead(
    lead_id: uuid.UUID,
    payload: LeadUpdateRequest,
    request: Request,
    current_user: AdminUser = Depends(require_permission("leads:write")),
    db: Session = Depends(get_db),
):
    lead = db.get(Lead, lead_id)
    if not lead:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found.")
    updates = payload.model_dump(exclude_unset=True)
    for required_field in ("status", "priority"):
        if required_field in updates and updates[required_field] is None:
            updates.pop(required_field)
    if updates.get("assigned_to_id") is not None:
        assignee = db.get(AdminUser, updates["assigned_to_id"])
        if not assignee:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Assigned admin user not found.",
            )
    for k, v in updates.items():
        setattr(lead, k, v)
    db.commit()
    db.refresh(lead)
    log_audit_event(
        db,
        request=request,
        actor=current_user,
        action="lead_updated",
        resource_type="lead",
        resource_id=str(lead.id),
        details=updates,
    )
    return LeadResponse.model_validate(lead)


# --- Conversations ---
@router.get("/conversations")
def list_conversations(
    language: str | None = Query(default=None),
    include_demo: bool = Query(default=False),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    _user: AdminUser = Depends(require_permission("conversations:read")),
    db: Session = Depends(get_db),
):
    stmt = select(ChatSession).where(ChatSession.deleted_at.is_(None))
    if not include_demo:
        stmt = stmt.where(ChatSession.is_demo.is_(False))
    if language:
        stmt = stmt.where(ChatSession.language == language)

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    sessions = db.scalars(
        stmt.order_by(ChatSession.updated_at.desc()).offset((page - 1) * page_size).limit(page_size)
    ).all()

    session_ids = [s.id for s in sessions]
    msg_count_map: dict[uuid.UUID, int] = {}
    handoff_status_map: dict[uuid.UUID, str] = {}
    if session_ids:
        for sid, cnt in db.execute(
            select(ChatMessage.session_id, func.count(ChatMessage.id))
            .where(ChatMessage.session_id.in_(session_ids))
            .group_by(ChatMessage.session_id)
        ).all():
            msg_count_map[sid] = int(cnt)
        for h_row in db.scalars(
            select(HandoffRequest)
            .where(HandoffRequest.session_id.in_(session_ids))
            .order_by(HandoffRequest.created_at.desc())
        ).all():
            handoff_status_map.setdefault(h_row.session_id, h_row.status)

    items = [
        {
            "id": str(s.id),
            "visitor_id": s.visitor_id,
            "language": s.language,
            "summary": s.conversation_summary or "No summary yet",
            "message_count": msg_count_map.get(s.id, 0),
            "handoff_status": handoff_status_map.get(s.id),
            "is_demo": s.is_demo,
            "created_at": s.created_at.isoformat(),
            "updated_at": s.updated_at.isoformat(),
        }
        for s in sessions
    ]
    return {"total": total, "page": page, "page_size": page_size, "items": items}


@router.get("/conversations/{session_id}")
def get_conversation_detail(
    session_id: uuid.UUID,
    _user: AdminUser = Depends(require_permission("conversations:read")),
    db: Session = Depends(get_db),
):
    session = db.get(ChatSession, session_id)
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found.")
    messages = db.scalars(
        select(ChatMessage)
        .where(ChatMessage.session_id == session.id)
        .order_by(ChatMessage.created_at.asc())
    ).all()
    handoffs = db.scalars(
        select(HandoffRequest).where(HandoffRequest.session_id == session.id)
    ).all()
    return {
        "session": {
            "id": str(session.id),
            "visitor_id": session.visitor_id,
            "language": session.language,
            "preferred_language": session.preferred_language,
            "summary": session.conversation_summary,
            "consultation_state": session.consultation_state,
            "is_demo": session.is_demo,
            "created_at": session.created_at.isoformat(),
        },
        "messages": [
            {
                "id": str(m.id),
                "role": m.role,
                "content": m.content,
                "detected_language": m.detected_language,
                "intent": m.intent,
                "confidence_score": m.confidence_score,
                "sources": m.sources,
                "provider_used": m.provider_used,
                "latency_ms": m.latency_ms,
                "created_at": m.created_at.isoformat(),
            }
            for m in messages
        ],
        "handoffs": [HandoffResponse.model_validate(h) for h in handoffs],
    }


# --- Handoff Management ---
@router.get("/handoffs", response_model=list[HandoffResponse])
def list_handoffs(
    status_filter: str | None = Query(default=None, alias="status"),
    include_demo: bool = Query(default=False),
    _user: AdminUser = Depends(require_permission("handoffs:read")),
    db: Session = Depends(get_db),
):
    stmt = select(HandoffRequest)
    if not include_demo:
        stmt = stmt.where(HandoffRequest.is_demo.is_(False))
    if status_filter:
        stmt = stmt.where(HandoffRequest.status == status_filter)
    rows = db.scalars(stmt.order_by(HandoffRequest.created_at.desc())).all()
    return [HandoffResponse.model_validate(r) for r in rows]


@router.patch("/handoffs/{handoff_id}", response_model=HandoffResponse)
def update_handoff(
    handoff_id: uuid.UUID,
    payload: HandoffUpdateRequest,
    request: Request,
    current_user: AdminUser = Depends(require_permission("handoffs:write")),
    db: Session = Depends(get_db),
):
    handoff = db.get(HandoffRequest, handoff_id)
    if not handoff:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Handoff request not found.")
    updates = payload.model_dump(exclude_unset=True)
    if "status" in updates and updates["status"] is None:
        updates.pop("status")
    if updates.get("assigned_to_id") is not None:
        assignee = db.get(AdminUser, updates["assigned_to_id"])
        if not assignee:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Assigned admin user not found.",
            )
    for k, v in updates.items():
        setattr(handoff, k, v)
    db.commit()
    db.refresh(handoff)
    log_audit_event(
        db,
        request=request,
        actor=current_user,
        action="handoff_updated",
        resource_type="handoff",
        resource_id=str(handoff.id),
        details=updates,
    )
    return HandoffResponse.model_validate(handoff)


# --- Knowledge Documents ---
@router.get("/documents", response_model=list[DocumentResponse])
def list_documents(
    _user: AdminUser = Depends(require_permission("documents:read")),
    db: Session = Depends(get_db),
):
    docs = db.scalars(select(KnowledgeDocument).order_by(KnowledgeDocument.updated_at.desc())).all()
    return [DocumentResponse.model_validate(d) for d in docs]


@router.post("/documents", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    request: Request,
    file: UploadFile = File(...),
    title: str | None = Form(default=None),
    category: str = Form(default="company"),
    verification_status: str = Form(default="verified"),
    source_url: str = Form(default=""),
    current_user: AdminUser = Depends(require_permission("documents:write")),
    db: Session = Depends(get_db),
):
    max_mb = get_settings().max_upload_size_mb
    max_bytes = max_mb * 1024 * 1024
    chunks: list[bytes] = []
    total = 0
    while True:
        chunk = await file.read(1024 * 1024)
        if not chunk:
            break
        total += len(chunk)
        if total > max_bytes:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"Uploaded file exceeds maximum allowed size of {max_mb} MB.",
            )
        chunks.append(chunk)
    data = b"".join(chunks)

    try:
        doc, deduped = ingest_uploaded_file(
            db,
            filename=file.filename or "document.txt",
            data=data,
            title=title,
            category=category,
            verification_status=verification_status,
            source_url=source_url,
            uploaded_by_id=current_user.id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to parse or index uploaded document.",
        ) from exc

    log_audit_event(
        db,
        request=request,
        actor=current_user,
        action="document_uploaded",
        resource_type="knowledge_document",
        resource_id=str(doc.id),
        details={"filename": doc.filename, "deduplicated": deduped, "chunks": doc.chunk_count},
    )
    return DocumentResponse.model_validate(doc)


@router.post("/documents/website", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
def add_website_document(
    payload: DocumentWebsiteCreateRequest,
    request: Request,
    current_user: AdminUser = Depends(require_permission("documents:write")),
    db: Session = Depends(get_db),
):
    try:
        doc, _ = ingest_website_source(
            db,
            title=payload.title,
            url=payload.url,
            category=payload.category,
            verification_status=payload.verification_status,
            uploaded_by_id=current_user.id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Could not fetch or index the provided website URL.",
        ) from exc

    log_audit_event(
        db,
        request=request,
        actor=current_user,
        action="website_source_indexed",
        resource_type="knowledge_document",
        resource_id=str(doc.id),
        details={"url": payload.url},
    )
    return DocumentResponse.model_validate(doc)


@router.post("/documents/{doc_id}/reindex", response_model=DocumentResponse)
def reindex_knowledge_document(
    doc_id: uuid.UUID,
    request: Request,
    current_user: AdminUser = Depends(require_permission("documents:write")),
    db: Session = Depends(get_db),
):
    doc = reindex_document(db, doc_id)
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")
    log_audit_event(
        db,
        request=request,
        actor=current_user,
        action="document_reindexed",
        resource_type="knowledge_document",
        resource_id=str(doc.id),
        details={"version": doc.version, "chunks": doc.chunk_count},
    )
    return DocumentResponse.model_validate(doc)


@router.patch("/documents/{doc_id}", response_model=DocumentResponse)
def toggle_knowledge_document(
    doc_id: uuid.UUID,
    payload: DocumentToggleRequest,
    request: Request,
    current_user: AdminUser = Depends(require_permission("documents:write")),
    db: Session = Depends(get_db),
):
    doc = db.get(KnowledgeDocument, doc_id)
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")
    if payload.is_active and doc.chunk_count <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot activate a document with zero indexed chunks; please reindex first.",
        )
    doc.is_active = payload.is_active
    doc.status = "indexed" if payload.is_active else "inactive"
    db.commit()
    db.refresh(doc)
    log_audit_event(
        db,
        request=request,
        actor=current_user,
        action="document_toggled",
        resource_type="knowledge_document",
        resource_id=str(doc.id),
        details={"is_active": payload.is_active},
    )
    return DocumentResponse.model_validate(doc)


@router.delete("/documents/{doc_id}")
def delete_knowledge_document(
    doc_id: uuid.UUID,
    request: Request,
    current_user: AdminUser = Depends(require_permission("documents:write")),
    db: Session = Depends(get_db),
):
    doc = db.get(KnowledgeDocument, doc_id)
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")
    title = doc.title
    db.delete(doc)
    db.commit()
    log_audit_event(
        db,
        request=request,
        actor=current_user,
        action="document_deleted",
        resource_type="knowledge_document",
        resource_id=str(doc_id),
        details={"title": title},
    )
    return {"status": "deleted", "id": str(doc_id)}


# --- FAQs CRUD ---
@router.get("/faqs", response_model=list[FAQResponse])
def list_faqs(
    language: str | None = Query(default=None),
    _user: AdminUser = Depends(require_permission("faqs:read")),
    db: Session = Depends(get_db),
):
    stmt = select(FAQ)
    if language:
        stmt = stmt.where(FAQ.language == language)
    rows = db.scalars(stmt.order_by(FAQ.display_order.asc(), FAQ.created_at.desc())).all()
    return [FAQResponse.model_validate(f) for f in rows]


@router.post("/faqs", response_model=FAQResponse, status_code=status.HTTP_201_CREATED)
def create_faq(
    payload: FAQCreateRequest,
    request: Request,
    current_user: AdminUser = Depends(require_permission("faqs:write")),
    db: Session = Depends(get_db),
):
    faq = FAQ(**payload.model_dump(), created_by_id=current_user.id)
    db.add(faq)
    db.commit()
    db.refresh(faq)
    log_audit_event(
        db,
        request=request,
        actor=current_user,
        action="faq_created",
        resource_type="faq",
        resource_id=str(faq.id),
    )
    return FAQResponse.model_validate(faq)


@router.patch("/faqs/{faq_id}", response_model=FAQResponse)
def update_faq(
    faq_id: uuid.UUID,
    payload: FAQUpdateRequest,
    request: Request,
    current_user: AdminUser = Depends(require_permission("faqs:write")),
    db: Session = Depends(get_db),
):
    faq = db.get(FAQ, faq_id)
    if not faq:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="FAQ not found.")
    updates = payload.model_dump(exclude_unset=True, exclude_none=True)
    for k, v in updates.items():
        setattr(faq, k, v)
    db.commit()
    db.refresh(faq)
    log_audit_event(
        db,
        request=request,
        actor=current_user,
        action="faq_updated",
        resource_type="faq",
        resource_id=str(faq.id),
        details=updates,
    )
    return FAQResponse.model_validate(faq)


@router.delete("/faqs/{faq_id}")
def delete_faq(
    faq_id: uuid.UUID,
    request: Request,
    current_user: AdminUser = Depends(require_permission("faqs:write")),
    db: Session = Depends(get_db),
):
    faq = db.get(FAQ, faq_id)
    if not faq:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="FAQ not found.")
    db.delete(faq)
    db.commit()
    log_audit_event(
        db,
        request=request,
        actor=current_user,
        action="faq_deleted",
        resource_type="faq",
        resource_id=str(faq_id),
    )
    return {"status": "deleted", "id": str(faq_id)}


# --- Settings & AI Provider ---
@router.get("/settings")
def get_admin_settings(
    _user: AdminUser = Depends(require_permission("settings:read")),
    db: Session = Depends(get_db),
):
    widget = db.get(SystemSetting, "widget_config")
    ai_prov = db.get(SystemSetting, "ai_provider")
    retention = db.get(SystemSetting, "retention_policy")
    widget_sec = db.get(SystemSetting, "widget_security")
    return {
        "widget_config": widget.value if widget else DEFAULT_WIDGET_CONFIG,
        "ai_provider": (ai_prov.value if ai_prov else {"provider": "auto"})
        | {"diagnostics": get_provider_diagnostics(db)},
        "retention_policy": retention.value if retention else {"retention_days_analytics": 90, "retention_days_leads_chats": 540},
        "widget_security": widget_sec.value if widget_sec else {"allowed_origins": "*"},
    }


@router.patch("/settings")
def update_admin_settings(
    payload: SettingsUpdateRequest,
    request: Request,
    current_user: AdminUser = Depends(require_permission("settings:write")),
    db: Session = Depends(get_db),
):
    widget = db.get(SystemSetting, "widget_config")
    w_val = dict(widget.value) if widget else dict(DEFAULT_WIDGET_CONFIG)
    for field in ["chatbot_name", "tagline", "brand_colors", "welcome_messages", "suggested_questions", "supported_languages"]:
        val = getattr(payload, field)
        if val is not None:
            w_val[field] = val
    if widget:
        widget.value = w_val
    else:
        db.add(SystemSetting(key="widget_config", value=w_val))

    if payload.ai_provider is not None:
        ai_s = db.get(SystemSetting, "ai_provider")
        if ai_s:
            ai_s.value = {"provider": payload.ai_provider}
        else:
            db.add(SystemSetting(key="ai_provider", value={"provider": payload.ai_provider}))

    if payload.widget_allowed_origins is not None:
        ws = db.get(SystemSetting, "widget_security")
        if ws:
            ws.value = {"allowed_origins": payload.widget_allowed_origins}
        else:
            db.add(SystemSetting(key="widget_security", value={"allowed_origins": payload.widget_allowed_origins}))

    if payload.retention_days_analytics is not None or payload.retention_days_leads_chats is not None:
        ret = db.get(SystemSetting, "retention_policy")
        r_val = dict(ret.value) if ret else {"retention_days_analytics": 90, "retention_days_leads_chats": 540}
        if payload.retention_days_analytics is not None:
            r_val["retention_days_analytics"] = payload.retention_days_analytics
        if payload.retention_days_leads_chats is not None:
            r_val["retention_days_leads_chats"] = payload.retention_days_leads_chats
        if ret:
            ret.value = r_val
        else:
            db.add(SystemSetting(key="retention_policy", value=r_val))

    db.commit()
    log_audit_event(
        db,
        request=request,
        actor=current_user,
        action="settings_updated",
        resource_type="system_setting",
        details=payload.model_dump(exclude_unset=True),
    )
    return get_admin_settings(current_user, db)


# --- Admin Users & Retention ---
@router.get("/users", response_model=list[AdminUserResponse])
def list_admin_users(
    _user: AdminUser = Depends(require_permission("users:read")),
    db: Session = Depends(get_db),
):
    users = db.scalars(select(AdminUser).order_by(AdminUser.created_at.asc())).all()
    return [AdminUserResponse.model_validate(u) for u in users]


@router.post("/users", response_model=AdminUserResponse, status_code=status.HTTP_201_CREATED)
def create_admin_user(
    payload: AdminUserCreateRequest,
    request: Request,
    current_user: AdminUser = Depends(require_permission("users:write")),
    db: Session = Depends(get_db),
):
    email = str(payload.email).lower()
    if db.scalar(select(AdminUser).where(AdminUser.email == email)):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Admin email already exists.")
    user = AdminUser(
        email=email,
        full_name=payload.full_name.strip(),
        password_hash=hash_password(payload.password),
        role=payload.role,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    log_audit_event(
        db,
        request=request,
        actor=current_user,
        action="admin_user_created",
        resource_type="admin_user",
        resource_id=str(user.id),
        details={"email": user.email, "role": user.role},
    )
    return AdminUserResponse.model_validate(user)


@router.patch("/users/{user_id}", response_model=AdminUserResponse)
def update_admin_user(
    user_id: uuid.UUID,
    payload: AdminUserUpdateRequest,
    request: Request,
    current_user: AdminUser = Depends(require_permission("users:write")),
    db: Session = Depends(get_db),
):
    user = db.get(AdminUser, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Admin user not found.")
    updates = payload.model_dump(exclude_unset=True, exclude_none=True)
    if user.id == current_user.id:
        if updates.get("is_active") is False:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot deactivate your own active admin account.",
            )
        if "role" in updates and updates["role"] != user.role:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot change your own admin role.",
            )
    invalidate_sessions = False
    if "password" in updates and updates["password"]:
        user.password_hash = hash_password(updates.pop("password"))
        invalidate_sessions = True
    if updates.get("is_active") is False or ("role" in updates and updates["role"] != user.role):
        invalidate_sessions = True
    for k, v in updates.items():
        setattr(user, k, v)
    db.commit()
    db.refresh(user)
    if invalidate_sessions:
        revoke_user_tokens(str(user.id))
    log_audit_event(
        db,
        request=request,
        actor=current_user,
        action="admin_user_updated",
        resource_type="admin_user",
        resource_id=str(user.id),
        details={k: v for k, v in updates.items() if k != "password"},
    )
    return AdminUserResponse.model_validate(user)


@router.post("/retention/purge")
def trigger_retention_purge(
    current_user: AdminUser = Depends(require_permission("retention:execute")),
    db: Session = Depends(get_db),
):
    return run_retention_purge(
        db,
        actor_id=current_user.id,
        actor_email=current_user.email,
        actor_role=current_user.role,
    )


@router.get("/audit-logs")
def list_audit_logs(
    limit: int = Query(default=50, ge=1, le=200),
    _user: AdminUser = Depends(require_permission("audit:read")),
    db: Session = Depends(get_db),
):
    rows = db.scalars(select(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit)).all()
    return [
        {
            "id": str(r.id),
            "actor_email": r.actor_email,
            "actor_role": r.actor_role,
            "action": r.action,
            "resource_type": r.resource_type,
            "resource_id": r.resource_id,
            "details": r.details,
            "ip_masked": r.ip_masked,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]
