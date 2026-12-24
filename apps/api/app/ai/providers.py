from dataclasses import dataclass
import logging
import re

import httpx

from app.ai.prompts import LANGUAGE_NAMES, build_system_prompt, format_rag_context
from app.core.config import get_settings
from app.rag.pipeline import RetrievedPassage

logger = logging.getLogger("godase_ai.providers")


@dataclass
class GenerationResult:
    text: str
    provider_used: str
    tokens_input: int
    tokens_output: int


def get_provider_diagnostics(db=None) -> dict:
    settings = get_settings()
    configured_mode = settings.ai_provider
    if db is not None:
        from app.models.entities import SystemSetting

        row = db.get(SystemSetting, "ai_provider")
        if row and isinstance(row.value, dict) and row.value.get("provider"):
            configured_mode = str(row.value["provider"])
    return {
        "configured_mode": configured_mode,
        "gemini_configured": bool(settings.gemini_api_key.strip()),
        "openai_configured": bool(settings.openai_api_key.strip()),
        "active_provider": resolve_active_provider_name(configured_mode),
    }


def resolve_active_provider_name(override_provider: str | None = None) -> str:
    settings = get_settings()
    mode = (override_provider or settings.ai_provider).lower()
    if mode == "gemini" and settings.gemini_api_key.strip():
        return "gemini"
    if mode == "openai" and settings.openai_api_key.strip():
        return "openai"
    if mode == "auto":
        if settings.gemini_api_key.strip():
            return "gemini"
        if settings.openai_api_key.strip():
            return "openai"
    return "local_grounded"


def _call_openai_chat(
    *,
    system_prompt: str,
    user_prompt: str,
    history: list[dict[str, str]],
) -> GenerationResult:
    settings = get_settings()
    messages = [{"role": "system", "content": system_prompt}]
    for item in history[-6:]:
        messages.append({"role": item["role"], "content": item["content"]})
    messages.append({"role": "user", "content": user_prompt})

    with httpx.Client(timeout=25.0) as client:
        resp = client.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {settings.openai_api_key}"},
            json={
                "model": settings.openai_chat_model,
                "messages": messages,
                "temperature": 0.2,
                "max_tokens": 650,
            },
        )
        resp.raise_for_status()
        data = resp.json()
        usage = data.get("usage", {})
        return GenerationResult(
            text=data["choices"][0]["message"]["content"].strip(),
            provider_used=f"openai:{settings.openai_chat_model}",
            tokens_input=int(usage.get("prompt_tokens", 0)),
            tokens_output=int(usage.get("completion_tokens", 0)),
        )


def _call_gemini_chat(
    *,
    system_prompt: str,
    user_prompt: str,
    history: list[dict[str, str]],
) -> GenerationResult:
    settings = get_settings()
    contents = []
    for item in history[-6:]:
        role = "model" if item["role"] == "assistant" else "user"
        contents.append({"role": role, "parts": [{"text": item["content"]}]})
    contents.append({"role": "user", "parts": [{"text": user_prompt}]})

    with httpx.Client(timeout=25.0) as client:
        resp = client.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{settings.gemini_chat_model}:generateContent",
            headers={"x-goog-api-key": settings.gemini_api_key},
            json={
                "systemInstruction": {"parts": [{"text": system_prompt}]},
                "contents": contents,
                "generationConfig": {"temperature": 0.2, "maxOutputTokens": 900},
            },
        )
        resp.raise_for_status()
        data = resp.json()
        parts = data["candidates"][0]["content"].get("parts", [])
        text = "\n".join(
            p["text"]
            for p in parts
            if isinstance(p, dict) and p.get("text") and not p.get("thought")
        ).strip()
        if not text:
            text = " ".join(p.get("text", "") for p in parts if isinstance(p, dict)).strip()
        usage = data.get("usageMetadata", {})
        return GenerationResult(
            text=text,
            provider_used=f"gemini:{settings.gemini_chat_model}",
            tokens_input=int(usage.get("promptTokenCount", 0)),
            tokens_output=int(usage.get("candidatesTokenCount", 0)),
        )


def _compose_local_grounded_answer(
    *,
    user_message: str,
    target_language: str,
    intent: str,
    passages: list[RetrievedPassage],
) -> GenerationResult:
    """
    Deterministic, zero-fabrication grounded response composer used when no external
    LLM API key is configured. Strictly constructs facts from retrieved knowledge passages.
    """
    if intent == "out_of_scope":
        replies = {
            "en": (
                "I am GODASE AI, focused on Godase Consultancy Services (GCS), our technology solutions, "
                "and helping plan software or AI projects. I do not have verified information for topics outside "
                "GCS services and business consultation. How can I assist you with your business or software needs?"
            ),
            "mr": (
                "मी GODASE AI आहे आणि मी फक्त Godase Consultancy Services (GCS) च्या सेवा, तंत्रज्ञानविषयक उपाय आणि "
                "प्रोजेक्ट नियोजनाबाबत मदत करू शकतो. या विषयाबाहेरील प्रश्नांची सत्यापित माहिती माझ्याकडे नाही. "
                "आपल्या व्यवसायासाठी वेबसाइट, अ‍ॅप किंवा सॉफ्टवेअरबद्दल काही मदत हवी असल्यास सांगा."
            ),
            "hi": (
                "मैं GODASE AI हूँ और केवल Godase Consultancy Services (GCS) की सेवाओं, तकनीकी समाधानों और "
                "प्रोजेक्ट योजना के बारे में सहायता कर सकता हूँ। इस दायरे से बाहर के विषयों की सत्यापित जानकारी मेरे पास नहीं है। "
                "क्या आप अपने व्यवसाय की वेबसाइट, ऐप या सॉफ्टवेयर आवश्यकताओं पर बात करना चाहेंगे?"
            ),
        }
        return GenerationResult(
            text=replies.get(target_language, replies["en"]),
            provider_used="local_grounded",
            tokens_input=len(user_message.split()),
            tokens_output=45,
        )

    if intent == "pricing_inquiry":
        replies = {
            "en": (
                "Godase Consultancy Services does not publish fixed package prices online because software scope varies "
                "by business workflow. Before any work begins, GCS holds a free initial consultation call, agrees on the "
                "simplest useful scope (starting small where helpful), and shares a clear written estimate—with 100% source code ownership.\n\n"
                "Exact pricing requires confirmation from the GCS team. Would you like me to gather a few project details for a brief, "
                "or connect you directly with our team (`info@godaseconsultancy.com` / `+91 96997 99935`)?"
            ),
            "mr": (
                "Godase Consultancy Services (GCS) ऑनलाइन निश्चित दरपत्रक प्रकाशित करत नाही, कारण प्रत्येक व्यवसायाच्या गरजेनुसार "
                "सॉफ्टवेअरचा खर्च वेगळा असतो. काम सुरू करण्यापूर्वी मोफत प्राथमिक सल्लामसलत कॉल घेऊन स्पष्ट लेखी आराखडा व अंदाजित खर्च "
                "ठरवला जातो, आणि प्रोजेक्टनंतर १००% सोर्स कोड मालकी आपल्याकडे राहते.\n\n"
                "अचूक कोटेशनसाठी GCS टीमची पुष्टी आवश्यक आहे. मी आपल्या प्रोजेक्टची माहिती गोळा करून प्रोजेक्ट ब्रीफ तयार करू का, "
                "किंवा टीमशी संपर्क साधून देऊ (`info@godaseconsultancy.com` / `+91 96997 99935`)?"
            ),
            "hi": (
                "Godase Consultancy Services (GCS) ऑनलाइन तय पैकेज कीमतें प्रकाशित नहीं करती है क्योंकि प्रत्येक व्यवसाय की आवश्यकता "
                "के अनुसार कार्य का दायरा अलग होता है। काम शुरू करने से पहले निःशुल्क परामर्श कॉल के बाद स्पष्ट लिखित योजना और अनुमान "
                "साझा किया जाता है, और 100% सोर्स कोड स्वामित्व आपका रहता है।\n\n"
                "सटीक कोटेशन के लिए GCS टीम की पुष्टि आवश्यक है। क्या मैं आपकी आवश्यकताएं समझकर प्रोजेक्ट ब्रीफ तैयार करूँ, "
                "या टीम से संपर्क अनुरोध दर्ज करूँ (`info@godaseconsultancy.com` / `+91 96997 99935`)?"
            ),
        }
        return GenerationResult(
            text=replies.get(target_language, replies["en"]),
            provider_used="local_grounded",
            tokens_input=len(user_message.split()),
            tokens_output=85,
        )

    if intent == "human_support":
        replies = {
            "en": (
                "I can log an escalation request for the Godase Consultancy Services team right here so they have your conversation summary. "
                "You can also reach GCS directly via email (`info@godaseconsultancy.com` / `support@godaseconsultancy.com`) or phone/WhatsApp (`+91 96997 99935`). "
                "Note: submitting a request saves it for the GCS team in our dashboard—no automatic notification is claimed unless confirmed."
            ),
            "mr": (
                "मी आपली विनंती संभाषणाच्या सारांशासह Godase Consultancy Services टीमकडे नोंदवू शकतो. आपण थेट ईमेल "
                "(`info@godaseconsultancy.com` / `support@godaseconsultancy.com`) किंवा फोन/WhatsApp (`+91 96997 99935`) द्वारेही संपर्क साधू शकता. "
                "टीप: येथे विनंती नोंदवल्यावर ती टीमच्या डॅशबोर्डमध्ये जतन होते."
            ),
            "hi": (
                "मैं आपकी बातचीत के सारांश के साथ Godase Consultancy Services टीम के लिए एस्केलेशन अनुरोध दर्ज कर सकता हूँ। "
                "आप सीधे ईमेल (`info@godaseconsultancy.com` / `support@godaseconsultancy.com`) या फोन/WhatsApp (`+91 96997 99935`) से भी संपर्क कर सकते हैं। "
                "नोट: अनुरोध दर्ज करने से यह एडमिन डैशबोर्ड में सुरक्षित हो जाता है।"
            ),
        }
        return GenerationResult(
            text=replies.get(target_language, replies["en"]),
            provider_used="local_grounded",
            tokens_input=len(user_message.split()),
            tokens_output=75,
        )

    if not passages:
        replies = {
            "en": (
                "I could not find verified information in the Godase Consultancy Services knowledge base to answer that reliably. "
                "Rather than guessing, I recommend confirming directly with the GCS team (`info@godaseconsultancy.com` or `+91 96997 99935`), "
                "or I can log a human support handoff for you."
            ),
            "mr": (
                "या प्रश्नाचे विश्वसनीय उत्तर देण्यासाठी Godase Consultancy Services च्या सत्यापित माहितीत पुरेसा तपशील आढळला नाही. "
                "अंदाज लावण्याऐवजी, मी आपल्याला GCS टीमशी (`info@godaseconsultancy.com` किंवा `+91 96997 99935`) संपर्क साधण्याचा किंवा "
                "ह्युमन हँडऑफ नोंदवण्याचा सल्ला देतो."
            ),
            "hi": (
                "इस प्रश्न का विश्वसनीय उत्तर देने के लिए Godase Consultancy Services के सत्यापित ज्ञान आधार में पर्याप्त जानकारी नहीं मिली। "
                "अनुमान लगाने के बजाय, मैं आपको GCS टीम (`info@godaseconsultancy.com` या `+91 96997 99935`) से पुष्टि करने या "
                "ह्यूमन हैंडऑफ अनुरोध दर्ज करने की सलाह देता हूँ।"
            ),
        }
        return GenerationResult(
            text=replies.get(target_language, replies["en"]),
            provider_used="local_grounded",
            tokens_input=len(user_message.split()),
            tokens_output=55,
        )

    # Extract concise, clean facts from top verified passages
    cleaned_snippets: list[str] = []
    for p in passages[:2]:
        lines = [
            re.sub(r"^#+\s*", "", ln).strip()
            for ln in p.content.splitlines()
            if ln.strip() and not ln.strip().startswith("---")
        ]
        snippet = " ".join(lines[:5])
        if len(snippet) > 420:
            snippet = snippet[:417].rsplit(" ", 1)[0] + "..."
        if snippet and snippet not in cleaned_snippets:
            cleaned_snippets.append(snippet)

    body_en = "\n\n".join(cleaned_snippets)
    source_urls = ", ".join(dict.fromkeys(p.source_url for p in passages[:2] if p.source_url))

    if target_language == "mr":
        intro = "Godase Consultancy Services (GCS) च्या सत्यापित माहितीनुसार:"
        outro = f"स्रोत: {source_urls}\nआपल्या प्रोजेक्टच्या गरजेनुसार सविस्तर चर्चा करायची असल्यास मला सांगा!"
        mr_note = _marathi_summary_hint(user_message, body_en)
        text = f"{intro}\n\n{mr_note}\n\n**Verified English Reference:**\n{body_en}\n\n{outro}"
    elif target_language == "hi":
        intro = "Godase Consultancy Services (GCS) की सत्यापित जानकारी के अनुसार:"
        outro = f"स्रोत: {source_urls}\nयदि आप अपने प्रोजेक्ट की आवश्यकताओं पर चर्चा करना चाहते हैं, तो कृपया बताएं!"
        hi_note = _hindi_summary_hint(user_message, body_en)
        text = f"{intro}\n\n{hi_note}\n\n**Verified English Reference:**\n{body_en}\n\n{outro}"
    else:
        text = (
            f"Based on verified Godase Consultancy Services (GCS) documentation:\n\n"
            f"{body_en}\n\n"
            f"Source: {source_urls}\n"
            f"Would you like to discuss your specific project requirements or explore one of these services?"
        )

    return GenerationResult(
        text=text,
        provider_used="local_grounded",
        tokens_input=len(user_message.split()),
        tokens_output=len(text.split()),
    )


def _marathi_summary_hint(query: str, body: str) -> str:
    q = f"{query} {body}".lower()
    hints = []
    if "sangola" in q or "सांगोला" in q or "pomegranate" in q or "डाळिंब" in q:
        hints.append(
            "सांगोला (जि. सोलापूर) येथील डाळिंब उत्पादक, निर्यातदार, कृषी व्यापारी, दुकाने, क्लिनिक आणि शाळांसाठी GCS वेबसाइट्स, "
            "ऑर्डर/ग्रेडिंग/पॅकिंग व्यवस्थापन, बिलिंग, WhatsApp रिमाइंडर्स व UPI पेमेंट सोल्यूशन्स तयार करते."
        )
    if "source code" in q or "ownership" in q or "कोड" in q or "मालकी" in q:
        hints.append("कस्टम प्रोजेक्टमध्ये १००% सोर्स कोड, डिझाइन आणि डेटाची मालकी पूर्णपणे ग्राहकाकडे राहते.")
    if "web" in q or "mobile" in q or "software" in q or "ai" in q or "services" in q:
        hints.append(
            "GCS व्यवसाय वेबसाइट्स, iOS/Android/Flutter मोबाईल अ‍ॅप्स, कस्टम सॉफ्टवेअर (ERP, CRM, बिलिंग), ई-कॉमर्स (UPI सह), "
            "AI चॅटबॉट्स/RAG/एजंट्स, क्लाउड (AWS/Azure/GCP), सायबर सुरक्षा आणि IT स्टाफिंग सेवा पुरवते."
        )
    if not hints:
        hints.append("GCS ही महाराष्ट्रातील सॉफ्टवेअर आणि AI सल्लागार कंपनी असून मराठी, हिंदी व इंग्रजीमध्ये प्रकल्पाचे स्पष्ट नियोजन केले जाते.")
    return " ".join(hints)


def _hindi_summary_hint(query: str, body: str) -> str:
    q = f"{query} {body}".lower()
    hints = []
    if "sangola" in q or "सांगोला" in q or "pomegranate" in q or "अनार" in q:
        hints.append(
            "सांगोला (जिला सोलापुर) के अनार उत्पादकों, निर्यातकों, कृषि व्यापारियों, दुकानों, क्लीनिकों और स्कूलों के लिए GCS वेबसाइट, "
            "ऑर्डर/ग्रेडिंग/पैकिंग प्रबंधन, बिलिंग, WhatsApp रिमाइंडर और UPI भुगतान समाधान बनाती है।"
        )
    if "source code" in q or "ownership" in q or "सोर्स कोड" in q:
        hints.append("कस्टम प्रोजेक्ट्स में 100% सोर्स कोड, डिज़ाइन और डेटा का स्वामित्व ग्राहक को मिलता है।")
    if "web" in q or "mobile" in q or "software" in q or "ai" in q or "services" in q:
        hints.append(
            "GCS बिज़नेस वेबसाइट, iOS/Android/Flutter मोबाइल ऐप, कस्टम सॉफ्टवेयर (ERP, CRM, बिलिंग), ई-कॉमर्स (UPI सहित), "
            "AI चैटबॉट/RAG/एजेंट्स, क्लाउड, साइबर सुरक्षा और IT स्टाफिंग सेवाएं प्रदान करती है।"
        )
    if not hints:
        hints.append("GCS महाराष्ट्र की सॉफ्टवेयर व AI कंसल्टेंसी कंपनी है जहाँ आप हिंदी, मराठी या अंग्रेजी में अपनी आवश्यकताएं साझा कर सकते हैं।")
    return " ".join(hints)


def generate_grounded_response(
    *,
    user_message: str,
    target_language: str,
    intent: str,
    passages: list[RetrievedPassage],
    history: list[dict[str, str]],
    provider_override: str | None = None,
) -> GenerationResult:
    active = resolve_active_provider_name(provider_override)
    system_prompt = build_system_prompt(target_language)
    context_block = format_rag_context(passages)
    lang_label = LANGUAGE_NAMES.get(target_language, "English")
    user_prompt = (
        f"VERIFIED GCS CONTEXT:\n{context_block}\n\n"
        f"DETECTED INTENT: {intent}\n"
        f"REQUIRED RESPONSE LANGUAGE: {lang_label}\n"
        f"CUSTOMER MESSAGE: {user_message}"
    )

    if active == "gemini":
        try:
            return _call_gemini_chat(
                system_prompt=system_prompt, user_prompt=user_prompt, history=history
            )
        except Exception as exc:
            logger.warning("Gemini chat fallback to local_grounded: %s", type(exc).__name__)
    elif active == "openai":
        try:
            return _call_openai_chat(
                system_prompt=system_prompt, user_prompt=user_prompt, history=history
            )
        except Exception as exc:
            logger.warning("OpenAI chat fallback to local_grounded: %s", type(exc).__name__)

    return _compose_local_grounded_answer(
        user_message=user_message,
        target_language=target_language,
        intent=intent,
        passages=passages,
    )
