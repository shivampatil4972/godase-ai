from datetime import datetime, timedelta, timezone
import re

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import sha256_text
from app.models.entities import ChatSession, Lead
from app.schemas.lead import LeadCreateRequest
from app.services.retention import get_effective_retention_days


def classify_lead_priority(payload: LeadCreateRequest) -> tuple[str, str]:
    """
    Transparent rule-based lead priority classification:
    - HIGH: Active project requirements, consultation brief, or direct consultation request.
    - MEDIUM: Evaluating specific business solutions with moderate detail.
    - LOW: General information enquiry.
    """
    desc = payload.project_description.lower()
    has_brief = bool(payload.project_brief)
    active_keywords = [
        "consultation", "project brief", "build", "develop", "erp", "crm", "billing",
        "inventory", "website for", "app for", "chatbot", "timeline", "urgent", "start",
    ]
    matched_kws = [k for k in active_keywords if k in desc]

    if has_brief or len(matched_kws) >= 2 or (len(desc) >= 90 and (payload.timeline or payload.budget_range)):
        reason = "HIGH: Customer provided active project requirements"
        if has_brief:
            reason += " with a structured project brief"
        if payload.timeline:
            reason += f" and target timeline ({payload.timeline})"
        return "high", reason + "."

    if len(desc) >= 25 or payload.interested_service.lower() not in {"general", "general inquiry", "other"}:
        return (
            "medium",
            f"MEDIUM: Customer is evaluating GCS solution ({payload.interested_service}).",
        )

    return "low", "LOW: Customer submitted a general information inquiry."


def _normalize_phone_for_dedup(phone: str) -> str:
    digits = re.sub(r"\D", "", phone)
    if len(digits) > 10:
        return digits[-10:]
    if len(digits) == 11 and digits.startswith("0"):
        return digits[1:]
    return digits


def create_lead_with_consent(db: Session, payload: LeadCreateRequest) -> tuple[Lead, bool]:
    """
    Persists a consent-verified lead with duplicate prevention.
    Returns (lead, is_duplicate).
    """
    if not payload.consent_given:
        raise ValueError("Explicit customer consent is required before saving lead data.")

    phone_norm = _normalize_phone_for_dedup(payload.phone)
    dedup_key = f"{payload.email.strip().lower()}|{phone_norm}|{payload.interested_service.strip().lower()}"
    dedup_hash = sha256_text(dedup_key)

    cutoff = datetime.now(timezone.utc) - timedelta(hours=24)
    existing = db.scalar(
        select(Lead).where(
            Lead.dedup_hash == dedup_hash,
            Lead.is_demo == payload.is_demo,
            Lead.created_at >= cutoff,
        )
    )
    if existing:
        if payload.project_brief and not existing.project_brief:
            existing.project_brief = payload.project_brief
            db.commit()
            db.refresh(existing)
        return existing, True

    session_obj = db.get(ChatSession, payload.session_id) if payload.session_id else None
    resolved_brief = payload.project_brief
    if not resolved_brief and session_obj and isinstance(session_obj.consultation_state, dict):
        resolved_brief = session_obj.consultation_state.get("brief")

    priority, priority_reason = classify_lead_priority(payload)
    _, leads_days = get_effective_retention_days(db)
    now = datetime.now(timezone.utc)

    lead = Lead(
        session_id=session_obj.id if session_obj else None,
        full_name=payload.full_name.strip(),
        phone=payload.phone.strip(),
        email=str(payload.email).strip().lower(),
        business_category=payload.business_category.strip(),
        interested_service=payload.interested_service.strip(),
        project_description=payload.project_description.strip(),
        project_brief=resolved_brief,
        budget_range=payload.budget_range.strip() if payload.budget_range else None,
        timeline=payload.timeline.strip() if payload.timeline else None,
        consent_given=True,
        consent_text=payload.consent_text
        or "Customer explicitly consented to GCS storing enquiry details to respond (DPDP Act 2023 aligned).",
        consent_timestamp=now,
        priority=priority,
        priority_reason=priority_reason,
        status="new",
        lead_source=payload.lead_source,
        dedup_hash=dedup_hash,
        is_demo=payload.is_demo,
        retention_expires_at=now + timedelta(days=leads_days),
    )
    db.add(lead)
    db.commit()
    db.refresh(lead)
    return lead, False
