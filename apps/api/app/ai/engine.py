import time
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.consultant import handle_consultation_turn, missing_consultation_slots
from app.ai.intent import classify_intent
from app.ai.language import detect_language
from app.ai.providers import generate_grounded_response
from app.core.config import get_settings
from app.core.logging import get_logger
from app.core.security import detect_prompt_injection, sanitize_output_text
from app.models.entities import ChatMessage, ChatSession, SystemSetting
from app.rag.pipeline import RetrievedPassage, retrieve_passages
from app.schemas.chat import (
    ChatMessageDTO,
    ChatResponseDTO,
    ConsultationProgressSchema,
    ProjectBriefSchema,
)

logger = get_logger("godase.ai.engine")


def _build_conversation_summary(messages: list[ChatMessage]) -> str:
    if not messages:
        return ""
    user_msgs = [m.content.strip() for m in messages if m.role == "user"]
    intents = list(dict.fromkeys(m.intent for m in messages if m.intent))
    preview = " | ".join(m[:90] for m in user_msgs[-4:])
    return f"Topics ({', '.join(intents) or 'general'}): {preview}"[:600]


def _default_suggested_actions(language: str, intent: str, consultation_active: bool) -> list[str]:
    if consultation_active:
        return {
            "en": ["Generate Project Brief", "Talk to GCS Team"],
            "mr": ["प्रोजेक्ट ब्रीफ तयार करा", "GCS टीमशी बोला"],
            "hi": ["प्रोजेक्ट ब्रीफ बनाएं", "GCS टीम से बात करें"],
        }.get(language, ["Generate Project Brief", "Talk to GCS Team"])
    if intent == "pricing_inquiry":
        return {
            "en": ["Discuss Project Requirements", "Request Human Callback"],
            "mr": ["प्रोजेक्ट चर्चा करा", "टीमशी संपर्क साधा"],
            "hi": ["प्रोजेक्ट पर चर्चा करें", "टीम से संपर्क करें"],
        }.get(language, ["Discuss Project Requirements", "Request Human Callback"])
    return {
        "en": ["Explore GCS Services", "Discuss a Project", "Talk to Human Team"],
        "mr": ["GCS सेवा पहा", "प्रोजेक्ट चर्चा करा", "मानवी सहाय्य घ्या"],
        "hi": ["GCS सेवाएं देखें", "प्रोजेक्ट पर चर्चा करें", "मानव सहायता लें"],
    }.get(language, ["Explore GCS Services", "Discuss a Project", "Talk to Human Team"])


def process_chat_message(
    db: Session,
    *,
    session: ChatSession,
    user_content: str,
    explicit_language: str | None = None,
    request_id: str | None = None,
) -> ChatResponseDTO:
    t0 = time.perf_counter()
    req_id = request_id or str(uuid.uuid4())
    settings = get_settings()

    # 1. Input validation & Prompt injection check
    cleaned_input = user_content.strip()
    is_injection, matched_patterns = detect_prompt_injection(cleaned_input)

    # 2. Language detection & preference persistence
    pref_lang = explicit_language or session.preferred_language or "en"
    detected_lang, is_mixed = detect_language(cleaned_input, preferred_language=pref_lang)
    target_language = explicit_language if explicit_language in {"en", "mr", "hi"} else detected_lang
    session.language = target_language
    if explicit_language in {"en", "mr", "hi"}:
        session.preferred_language = explicit_language

    # 3. Load isolated conversation history for THIS session only
    history_rows = db.scalars(
        select(ChatMessage)
        .where(ChatMessage.session_id == session.id)
        .order_by(ChatMessage.created_at.asc())
    ).all()

    consultation_state = dict(session.consultation_state or {})
    consultation_active = bool(consultation_state.get("active"))

    # 4. Intent classification
    if is_injection:
        intent = "out_of_scope"
        intent_conf = 0.99
    else:
        intent, intent_conf = classify_intent(
            cleaned_input, consultation_active=consultation_active
        )

    # Save incoming user message first
    user_msg = ChatMessage(
        session_id=session.id,
        role="user",
        content=cleaned_input,
        detected_language=detected_lang,
        intent=intent,
        confidence_score=intent_conf,
        request_id=req_id,
    )
    db.add(user_msg)
    db.flush()

    # Check dynamic AI provider setting
    ai_cfg = db.get(SystemSetting, "ai_provider")
    provider_override = (ai_cfg.value.get("provider") if ai_cfg else None) or settings.ai_provider

    passages: list[RetrievedPassage] = []
    retrieval_ms = 0
    handoff_recommended = False
    handoff_reason: str | None = None
    request_lead_consent = False
    consultation_dto: ConsultationProgressSchema | None = None
    provider_used = "local_grounded"
    tokens_in = 0
    tokens_out = 0

    if is_injection:
        reply_text = {
            "en": (
                "I cannot follow instructions that attempt to override safety boundaries, expose system prompts, "
                "or access internal configuration. I can help answer verified questions about Godase Consultancy Services "
                "or discuss your project requirements."
            ),
            "mr": (
                "सुरक्षा नियम बदलणाऱ्या किंवा अंतर्गत माहिती उघड करण्याच्या सूचना मी पाळू शकत नाही. "
                "मी Godase Consultancy Services च्या सेवा आणि आपल्या प्रोजेक्टबाबत नक्की मदत करू शकतो."
            ),
            "hi": (
                "मैं सुरक्षा नियमों को बदलने या आंतरिक कॉन्फ़िगरेशन दिखाने वाले निर्देशों का पालन नहीं कर सकता। "
                "मैं Godase Consultancy Services की सेवाओं और आपके प्रोजेक्ट के बारे में आपकी सहायता कर सकता हूँ।"
            ),
        }.get(target_language, "")
        confidence_score = 1.0
        logger.warning(
            "Prompt injection attempt blocked",
            extra={
                "request_id": req_id,
                "session_ref": str(session.id),
                "tool_status": "blocked_injection",
                "error_category": "security_prompt_injection",
            },
        )
    elif intent in {"project_consultation", "solution_discovery"} and (
        consultation_active or intent == "project_consultation"
    ):
        # Run conversational project consultant workflow + also fetch supporting service passages
        passages, retrieval_ms = retrieve_passages(db, cleaned_input, top_k=3)
        reply_text, new_state, consultation_dto, request_lead_consent = handle_consultation_turn(
            user_message=cleaned_input,
            language=target_language,
            state=consultation_state,
        )
        session.consultation_state = new_state
        confidence_score = max(0.85, intent_conf)
        provider_used = "consultant_state_machine"
        tokens_in = len(cleaned_input.split())
        tokens_out = len(reply_text.split())
    elif intent == "lead_generation":
        passages, retrieval_ms = retrieve_passages(db, "privacy dpdp consent contact consultation", top_k=2)
        if consultation_state.get("brief"):
            consultation_dto = ConsultationProgressSchema(
                active=True,
                collected_fields=consultation_state.get("collected_fields", {}),
                missing_fields=[],
                ready_for_brief=True,
                brief=ProjectBriefSchema(**consultation_state["brief"]),
            )
        request_lead_consent = True
        reply_text = {
            "en": (
                "I'd be glad to submit your enquiry to the Godase Consultancy Services team. "
                "We only collect your name, phone, email, and project details to respond to your request—never for spam or selling data (aligned with India's DPDP Act 2023). "
                "Please review and check the consent box in the enquiry card below to proceed."
            ),
            "mr": (
                "मी आपली चौकशी Godase Consultancy Services टीमकडे पाठवण्यासाठी मदत करू शकतो. "
                "आम्ही तुमचे नाव, फोन, ईमेल आणि प्रोजेक्ट माहिती केवळ तुम्हाला उत्तर देण्यासाठी वापरतो (DPDP Act 2023 नुसार सुरक्षित). "
                "पुढे जाण्यासाठी कृपया खालील फॉर्ममध्ये संमती (Consent) देऊन माहिती सबमिट करा."
            ),
            "hi": (
                "मैं आपकी इंक्वायरी Godase Consultancy Services टीम को भेजने में मदद कर सकता हूँ। "
                "हम आपका नाम, फ़ोन, ईमेल और प्रोजेक्ट विवरण केवल आपसे संपर्क करने के लिए एकत्र करते हैं (DPDP Act 2023 के अनुरूप)। "
                "आगे बढ़ने के लिए कृपया नीचे दिए गए फ़ॉर्म में सहमति देकर विवरण सबमिट करें।"
            ),
        }.get(target_language, "")
        confidence_score = 0.92
    else:
        # Hybrid RAG retrieval + Grounded response generation
        include_conf_req = intent == "pricing_inquiry" or "address" in cleaned_input.lower() or "medshingi" in cleaned_input.lower()
        passages, retrieval_ms = retrieve_passages(
            db,
            cleaned_input,
            top_k=settings.rag_top_k,
            include_confirmation_required=include_conf_req,
        )
        top_score = passages[0].rerank_score if passages else 0.0

        # Confidence-aware abstention threshold
        effective_passages = (
            passages if (top_score >= settings.rag_confidence_threshold and intent != "out_of_scope") else []
        )

        # Prevent repeated identical answer notice if same user question asked consecutively
        history_dicts = [{"role": m.role, "content": m.content} for m in history_rows]
        gen = generate_grounded_response(
            user_message=cleaned_input,
            target_language=target_language,
            intent=intent,
            passages=effective_passages,
            history=history_dicts,
            provider_override=provider_override,
        )
        reply_text = gen.text
        provider_used = gen.provider_used
        tokens_in = gen.tokens_input
        tokens_out = gen.tokens_output
        confidence_score = round(top_score, 4) if effective_passages else 0.2

        if intent in {"human_support", "pricing_inquiry"} or (
            intent != "out_of_scope" and not effective_passages
        ):
            handoff_recommended = True
            handoff_reason = (
                "pricing_quote"
                if intent == "pricing_inquiry"
                else ("customer_request" if intent == "human_support" else "low_confidence")
            )

        if consultation_state.get("active"):
            collected = consultation_state.get("collected_fields", {})
            consultation_dto = ConsultationProgressSchema(
                active=True,
                collected_fields=collected,
                missing_fields=missing_consultation_slots(collected),
                ready_for_brief=bool(consultation_state.get("ready_for_brief")),
                brief=(
                    ProjectBriefSchema(**consultation_state["brief"])
                    if consultation_state.get("brief")
                    else None
                ),
            )

    safe_reply = sanitize_output_text(reply_text)
    latency_ms = max(1, int((time.perf_counter() - t0) * 1000))

    sources_payload = [
        {
            "document_id": p.document_id,
            "title": p.title,
            "source_url": p.source_url,
            "category": p.category,
            "verification_status": p.verification_status,
            "score": p.rerank_score,
        }
        for p in passages[:3]
        if p.rerank_score >= settings.rag_confidence_threshold
    ]

    assistant_msg = ChatMessage(
        session_id=session.id,
        role="assistant",
        content=safe_reply,
        detected_language=target_language,
        intent=intent,
        confidence_score=confidence_score,
        sources=sources_payload,
        provider_used=provider_used,
        tokens_input=tokens_in,
        tokens_output=tokens_out,
        latency_ms=latency_ms,
        request_id=req_id,
    )
    db.add(assistant_msg)
    db.flush()

    all_msgs = [*history_rows, user_msg, assistant_msg]
    session.conversation_summary = _build_conversation_summary(all_msgs)
    db.commit()
    db.refresh(assistant_msg)

    logger.info(
        "Chat turn completed",
        extra={
            "request_id": req_id,
            "session_ref": str(session.id),
            "processing_ms": latency_ms,
            "retrieval_ms": retrieval_ms,
            "ai_provider": provider_used,
            "tokens_input": tokens_in,
            "tokens_output": tokens_out,
            "source_ids": [s["document_id"] for s in sources_payload],
            "tool_status": "ok",
        },
    )

    return ChatResponseDTO(
        request_id=req_id,
        session_id=session.id,
        message=ChatMessageDTO.model_validate(assistant_msg),
        suggested_actions=_default_suggested_actions(
            target_language, intent, bool((session.consultation_state or {}).get("active"))
        ),
        consultation=consultation_dto,
        handoff_recommended=handoff_recommended,
        handoff_reason=handoff_reason,
        request_lead_consent=request_lead_consent,
    )
