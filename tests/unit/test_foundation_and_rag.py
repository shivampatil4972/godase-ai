from pathlib import Path
from app.ai.intent import classify_intent
from app.ai.language import detect_language
from app.rag.pipeline import retrieve_passages


def test_health_and_readiness(client):
    r1 = client.get("/api/v1/health")
    assert r1.status_code == 200
    assert r1.json()["status"] == "ok"

    r2 = client.get("/api/v1/ready")
    assert r2.status_code == 200
    body = r2.json()
    assert body["database"]["connected"] is True
    assert body["ai_provider"]["active_provider"] == "local_grounded"


def test_widget_config_defaults(client):
    r = client.get("/api/v1/config/widget")
    assert r.status_code == 200
    cfg = r.json()
    assert cfg["chatbot_name"] == "GODASE AI"
    assert "Godase Consultancy Services" in cfg["welcome_messages"]["en"]
    assert "नमस्कार!" in cfg["welcome_messages"]["mr"]
    assert "नमस्ते!" in cfg["welcome_messages"]["hi"]
    assert len(cfg["suggested_questions"]["en"]) == 6


def test_language_detection_multilingual():
    assert detect_language("What services does GCS offer?")[0] == "en"
    assert detect_language("सांगोला येथील डाळिंब व्यवसायासाठी वेबसाइट बनवायची आहे.")[0] == "mr"
    assert detect_language("क्या आप मुझे अपने व्यवसाय के लिए सॉफ्टवेयर बनाने में मदद कर सकते हैं?")[0] == "hi"
    assert detect_language("mala business website banvaychi ahe sangola madhe")[0] == "mr"
    assert detect_language("mujhe apni dukan ke liye website banwana hai")[0] == "hi"


def test_intent_classification():
    assert classify_intent("Who founded Godase Consultancy Services?")[0] == "company_information"
    assert classify_intent("What is the exact price for an ecommerce website?")[0] == "pricing_inquiry"
    assert classify_intent("I want to build software for my agricultural business")[0] == "project_consultation"
    assert classify_intent("Can I speak to a human representative?")[0] == "human_support"
    assert classify_intent("What is today's weather in Mumbai?")[0] == "out_of_scope"


def test_hybrid_rag_cross_lingual_retrieval(db_session):
    passages_en, _ = retrieve_passages(db_session, "What services does GCS offer in Sangola?")
    assert len(passages_en) >= 1
    assert any("sangola" in p.content.lower() or "pomegranate" in p.content.lower() for p in passages_en)

    passages_mr, _ = retrieve_passages(db_session, "सांगोला डाळिंब व्यवसायासाठी सॉफ्टवेअर")
    assert len(passages_mr) >= 1
    assert any("sangola" in p.content.lower() or "pomegranate" in p.content.lower() for p in passages_mr)

    # Ensure confirmation_required facts are excluded by default
    passages_default, _ = retrieve_passages(db_session, "Medshingi office address", include_confirmation_required=False)
    assert all(p.verification_status != "confirmation_required" for p in passages_default)
