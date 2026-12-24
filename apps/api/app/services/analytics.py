from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.entities import ChatMessage, ChatSession, HandoffRequest, Lead


def get_dashboard_overview(db: Session, *, include_demo: bool = False) -> dict:
    demo_filter = [False, True] if include_demo else [False]

    sessions = db.scalars(
        select(ChatSession).where(
            ChatSession.is_demo.in_(demo_filter),
            ChatSession.deleted_at.is_(None),
        )
    ).all()
    leads = db.scalars(
        select(Lead).where(Lead.is_demo.in_(demo_filter)).order_by(Lead.created_at.desc())
    ).all()
    handoffs = db.scalars(
        select(HandoffRequest).where(HandoffRequest.is_demo.in_(demo_filter))
    ).all()

    total_conversations = len(sessions)
    unique_visitors = len({s.visitor_id for s in sessions})
    total_leads = len(leads)
    qualified_leads = sum(
        1
        for lead in leads
        if lead.status in {"qualified", "in_discussion", "converted"} or lead.priority == "high"
    )
    converted_leads = sum(1 for lead in leads if lead.status == "converted")
    conversion_rate = round((total_leads / total_conversations) * 100, 1) if total_conversations else 0.0

    service_counts = Counter(lead.interested_service for lead in leads if lead.interested_service)
    most_requested_services = [
        {"service": name, "count": count} for name, count in service_counts.most_common(6)
    ]

    recent_conversations = [
        {
            "id": str(s.id),
            "visitor_id": s.visitor_id,
            "language": s.language,
            "summary": s.conversation_summary or "New conversation",
            "is_demo": s.is_demo,
            "created_at": s.created_at.isoformat(),
        }
        for s in sorted(sessions, key=lambda x: x.created_at, reverse=True)[:5]
    ]

    recent_leads = [
        {
            "id": str(lead.id),
            "full_name": lead.full_name,
            "business_category": lead.business_category,
            "interested_service": lead.interested_service,
            "priority": lead.priority,
            "status": lead.status,
            "is_demo": lead.is_demo,
            "created_at": lead.created_at.isoformat(),
        }
        for lead in leads[:5]
    ]

    return {
        "total_conversations": total_conversations,
        "unique_visitors": unique_visitors,
        "total_leads": total_leads,
        "qualified_leads": qualified_leads,
        "converted_leads": converted_leads,
        "conversion_rate_pct": conversion_rate,
        "pending_handoffs": sum(1 for h in handoffs if h.status in {"pending", "assigned", "in_progress"}),
        "most_requested_services": most_requested_services,
        "recent_conversations": recent_conversations,
        "recent_leads": recent_leads,
        "includes_demo_records": include_demo,
    }


def get_analytics_breakdown(db: Session, *, days: int = 30, include_demo: bool = False) -> dict:
    demo_filter = [False, True] if include_demo else [False]
    since = datetime.now(timezone.utc) - timedelta(days=days)

    sessions = db.scalars(
        select(ChatSession).where(
            ChatSession.is_demo.in_(demo_filter),
            ChatSession.deleted_at.is_(None),
            ChatSession.created_at >= since,
        )
    ).all()
    session_ids = [s.id for s in sessions]

    messages = (
        db.scalars(
            select(ChatMessage)
            .where(ChatMessage.session_id.in_(session_ids))
            .order_by(ChatMessage.created_at.asc())
        ).all()
        if session_ids
        else []
    )
    leads = db.scalars(
        select(Lead).where(Lead.is_demo.in_(demo_filter), Lead.created_at >= since)
    ).all()
    handoffs = db.scalars(
        select(HandoffRequest).where(
            HandoffRequest.is_demo.in_(demo_filter), HandoffRequest.created_at >= since
        )
    ).all()

    conv_daily: dict[str, int] = defaultdict(int)
    for s in sessions:
        conv_daily[s.created_at.strftime("%Y-%m-%d")] += 1

    lead_daily: dict[str, int] = defaultdict(int)
    for lead in leads:
        lead_daily[lead.created_at.strftime("%Y-%m-%d")] += 1

    lang_counts = Counter(s.language for s in sessions)
    service_counts = Counter(lead.interested_service for lead in leads)
    intent_counts = Counter(m.intent for m in messages if m.role == "user" and m.intent)

    assistant_latencies = [m.latency_ms for m in messages if m.role == "assistant" and m.latency_ms > 0]
    avg_latency_ms = round(sum(assistant_latencies) / len(assistant_latencies), 1) if assistant_latencies else 0.0

    # Single-pass O(N) attribution of low-confidence responses to immediately preceding user message
    unanswered_questions: list[dict] = []
    last_user_by_session: dict = {}
    for msg in messages:
        if msg.role == "user":
            last_user_by_session[msg.session_id] = msg
        elif msg.role == "assistant" and (msg.confidence_score or 0.0) < 0.25 and msg.intent != "out_of_scope":
            prev_user = last_user_by_session.get(msg.session_id)
            if prev_user:
                unanswered_questions.append(
                    {
                        "question": prev_user.content[:200],
                        "language": prev_user.detected_language or "en",
                        "intent": msg.intent or "general_query",
                        "confidence": msg.confidence_score or 0.0,
                        "created_at": prev_user.created_at.isoformat(),
                    }
                )

    handoff_frequency_pct = round((len(handoffs) / len(sessions)) * 100, 1) if sessions else 0.0

    return {
        "window_days": days,
        "includes_demo_records": include_demo,
        "conversation_trends": [{"date": k, "count": v} for k, v in sorted(conv_daily.items())],
        "lead_trends": [{"date": k, "count": v} for k, v in sorted(lead_daily.items())],
        "service_interest": [{"service": k, "count": v} for k, v in service_counts.most_common(10)],
        "language_distribution": [{"language": k, "count": v} for k, v in lang_counts.items()],
        "intent_distribution": [{"intent": k, "count": v} for k, v in intent_counts.most_common(10)],
        "unanswered_questions": unanswered_questions[:20],
        "handoff_count": len(handoffs),
        "handoff_frequency_pct": handoff_frequency_pct,
        "avg_response_latency_ms": avg_latency_ms,
    }
