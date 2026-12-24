from io import BytesIO
from datetime import datetime, timedelta, timezone
import uuid

from docx import Document as DocxDoc

from app.core.config import get_settings
from app.models.entities import ChatSession, Lead


def _login_super_admin(client) -> str:
    settings = get_settings()
    r = client.post(
        "/api/v1/admin/auth/login",
        json={
            "email": settings.bootstrap_admin_email,
            "password": settings.bootstrap_admin_password,
        },
    )
    assert r.status_code == 200
    return r.json()["access_token"]


def test_multilingual_chat_and_sse_streaming(client):
    # Create session in Marathi
    s_res = client.post(
        "/api/v1/chat/sessions",
        json={"preferred_language": "mr", "is_demo": False},
    )
    assert s_res.status_code == 201
    sid = s_res.json()["id"]

    # Send Marathi query about Sangola pomegranate business
    m1 = client.post(
        "/api/v1/chat/messages",
        json={"session_id": sid, "content": "सांगोला डाळिंब व्यवसायासाठी वेबसाइट बनवता का?"},
    )
    assert m1.status_code == 200
    d1 = m1.json()
    assert d1["message"]["detected_language"] == "mr"
    assert len(d1["message"]["sources"]) >= 1

    # Test SSE streaming response in Hindi
    stream_res = client.post(
        "/api/v1/chat/messages",
        json={
            "session_id": sid,
            "content": "क्या क्लाइंट को 100% सोर्स कोड मिलता है?",
            "language": "hi",
            "stream": True,
        },
    )
    assert stream_res.status_code == 200
    assert "text/event-stream" in stream_res.headers["content-type"]
    body = stream_res.text
    assert "event: token" in body
    assert "event: done" in body


def test_project_consultant_brief_and_consent_lead_flow(client):
    s_res = client.post("/api/v1/chat/sessions", json={"preferred_language": "en", "is_demo": False})
    sid = s_res.json()["id"]

    # Turn 1: initial problem
    r1 = client.post(
        "/api/v1/chat/messages",
        json={
            "session_id": sid,
            "content": "I want to develop software for my agricultural business in Sangola.",
        },
    )
    assert r1.status_code == 200
    assert r1.json()["message"]["intent"] == "project_consultation"
    assert r1.json()["consultation"]["active"] is True

    # Turn 2: answer processes & problems
    r2 = client.post(
        "/api/v1/chat/messages",
        json={
            "session_id": sid,
            "content": "Currently we use paper registers and Excel, causing billing mistakes and slow tracking. We need grading, packing, GST billing, and WhatsApp alerts for 15 staff users.",
        },
    )
    assert r2.status_code == 200
    # Turn 3: request brief generation
    r3 = client.post(
        "/api/v1/chat/messages",
        json={
            "session_id": sid,
            "content": "We use Tally right now, need UPI and WhatsApp integration within 2 months. Please generate brief.",
        },
    )
    assert r3.status_code == 200
    d3 = r3.json()
    assert d3["consultation"]["ready_for_brief"] is True
    brief = d3["consultation"]["brief"]
    assert brief["project_title"]
    assert len(brief["functional_requirements"]) >= 2
    assert len(brief["confirmation_required_items"]) >= 1

    # Consent = False must be rejected
    bad_lead = client.post(
        "/api/v1/leads",
        json={
            "session_id": sid,
            "full_name": "Kiran Pawar",
            "phone": "+919822001122",
            "email": "kiran.pawar@example.com",
            "business_category": "Agriculture",
            "interested_service": "Custom Business Software",
            "project_description": "Grading and packing software for 15 users",
            "consent_given": False,
        },
    )
    assert bad_lead.status_code == 422

    # Consent = True persists lead and classifies HIGH priority
    good_lead = client.post(
        "/api/v1/leads",
        json={
            "session_id": sid,
            "full_name": "Kiran Pawar",
            "phone": "+919822001122",
            "email": "kiran.pawar@example.com",
            "business_category": "Agriculture",
            "interested_service": "Custom Business Software",
            "project_description": "Grading and packing software for 15 users with consultation brief",
            "project_brief": brief,
            "timeline": "2 months",
            "consent_given": True,
        },
    )
    assert good_lead.status_code == 201
    lead_data = good_lead.json()
    assert lead_data["priority"] == "high"
    assert lead_data["consent_given"] is True

    # Duplicate lead within 24h returns same ID
    dup_lead = client.post(
        "/api/v1/leads",
        json={
            "session_id": sid,
            "full_name": "Kiran Pawar",
            "phone": "+919822001122",
            "email": "kiran.pawar@example.com",
            "business_category": "Agriculture",
            "interested_service": "Custom Business Software",
            "project_description": "Grading and packing software for 15 users with consultation brief",
            "consent_given": True,
        },
    )
    assert dup_lead.status_code == 201
    assert dup_lead.json()["id"] == lead_data["id"]

    # Admin inspects lead and updates status
    token = _login_super_admin(client)
    headers = {"Authorization": f"Bearer {token}"}
    list_res = client.get("/api/v1/admin/leads?include_demo=false", headers=headers)
    assert list_res.status_code == 200
    assert any(item["id"] == lead_data["id"] for item in list_res.json()["items"])

    patch_res = client.patch(
        f"/api/v1/admin/leads/{lead_data['id']}",
        headers=headers,
        json={"status": "qualified", "internal_notes": "Reviewed brief for Sangola client"},
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["status"] == "qualified"


def test_pricing_abstention_and_handoff_workflow(client):
    s_res = client.post("/api/v1/chat/sessions", json={"preferred_language": "en"})
    sid = s_res.json()["id"]

    msg_res = client.post(
        "/api/v1/chat/messages",
        json={"session_id": sid, "content": "Give me the exact fixed price in INR for a custom ERP."},
    )
    assert msg_res.status_code == 200
    data = msg_res.json()
    assert data["message"]["intent"] == "pricing_inquiry"
    assert data["handoff_recommended"] is True
    assert "does not publish fixed" in data["message"]["content"].lower()

    h_res = client.post(
        "/api/v1/handoff",
        json={
            "session_id": sid,
            "trigger_type": "pricing_quote",
            "reason": "Customer asked for custom ERP quotation",
        },
    )
    assert h_res.status_code == 201
    h_data = h_res.json()
    assert h_data["status"] == "pending"
    assert h_data["notification_dispatched"] is False

    token = _login_super_admin(client)
    headers = {"Authorization": f"Bearer {token}"}
    upd = client.patch(
        f"/api/v1/admin/handoffs/{h_data['id']}",
        headers=headers,
        json={"status": "resolved", "resolution_notes": "Scheduled discovery call"},
    )
    assert upd.status_code == 200
    assert upd.json()["status"] == "resolved"


def test_document_docx_upload_reindex_toggle_and_faq_crud(client):
    token = _login_super_admin(client)
    headers = {"Authorization": f"Bearer {token}"}

    # Generate valid in-memory DOCX
    doc = DocxDoc()
    doc.add_heading("GCS Special Robotics Integration Pilot", level=1)
    doc.add_paragraph(
        "Godase Consultancy Services provides internal pilot architecture reviews for telemetry systems under verified enterprise contracts."
    )
    buf = BytesIO()
    doc.save(buf)
    buf.seek(0)

    up_res = client.post(
        "/api/v1/admin/documents",
        headers=headers,
        files={
            "file": (
                "pilot_note.docx",
                buf.getvalue(),
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
        data={"title": "GCS Telemetry Pilot Note", "category": "services", "verification_status": "verified"},
    )
    assert up_res.status_code == 201
    doc_id = up_res.json()["id"]
    assert up_res.json()["status"] == "indexed"
    assert up_res.json()["chunk_count"] >= 1

    re_res = client.post(f"/api/v1/admin/documents/{doc_id}/reindex", headers=headers)
    assert re_res.status_code == 200
    assert re_res.json()["version"] == 2

    tog_res = client.patch(
        f"/api/v1/admin/documents/{doc_id}",
        headers=headers,
        json={"is_active": False},
    )
    assert tog_res.status_code == 200
    assert tog_res.json()["status"] == "inactive"

    del_res = client.delete(f"/api/v1/admin/documents/{doc_id}", headers=headers)
    assert del_res.status_code == 200

    # FAQ CRUD
    f_res = client.post(
        "/api/v1/admin/faqs",
        headers=headers,
        json={
            "question": "Does GCS support Flutter mobile apps?",
            "answer": "Yes, GCS builds cross-platform iOS and Android apps using Flutter.",
            "language": "en",
            "category": "services",
            "is_published": True,
        },
    )
    assert f_res.status_code == 201
    fid = f_res.json()["id"]
    assert client.patch(f"/api/v1/admin/faqs/{fid}", headers=headers, json={"is_published": False}).status_code == 200
    assert client.delete(f"/api/v1/admin/faqs/{fid}", headers=headers).status_code == 200


def test_demo_isolation_and_retention_purge(client, db_session):
    token = _login_super_admin(client)
    headers = {"Authorization": f"Bearer {token}"}

    # Verify demo records do not pollute production dashboard unless include_demo=true
    prod_dash = client.get("/api/v1/admin/dashboard?include_demo=false", headers=headers).json()
    demo_dash = client.get("/api/v1/admin/dashboard?include_demo=true", headers=headers).json()
    assert demo_dash["total_conversations"] >= prod_dash["total_conversations"]
    assert demo_dash["total_leads"] >= prod_dash["total_leads"]
    assert all(not l["is_demo"] for l in prod_dash["recent_leads"])

    # Insert expired session + lead and run retention purge
    past = datetime.now(timezone.utc) - timedelta(days=5)
    expired_sess = ChatSession(
        visitor_id="expired-visitor",
        language="en",
        preferred_language="en",
        consultation_state={},
        is_demo=False,
        retention_expires_at=past,
    )
    db_session.add(expired_sess)
    db_session.flush()
    db_session.add(
        Lead(
            session_id=expired_sess.id,
            full_name="Expired Contact",
            phone="+919000099999",
            email="expired@example.com",
            business_category="Retail",
            interested_service="Websites & Mobile Apps",
            project_description="Old website inquiry",
            consent_given=True,
            priority="low",
            dedup_hash=uuid.uuid4().hex,
            is_demo=False,
            retention_expires_at=past,
        )
    )
    db_session.commit()

    purge_res = client.post("/api/v1/admin/retention/purge", headers=headers)
    assert purge_res.status_code == 200
    assert purge_res.json()["leads_deleted"] >= 1
    assert purge_res.json()["sessions_deleted"] >= 1


def test_lead_assignee_uuid_patch_and_zero_chunk_document_guard(client, db_session):
    from app.models.entities import AdminUser, KnowledgeDocument
    from sqlalchemy import select

    token = _login_super_admin(client)
    headers = {"Authorization": f"Bearer {token}"}

    # Verify assigning lead to an AdminUser UUID persists cleanly & writes JSON-safe audit log
    admin_user = db_session.scalar(
        select(AdminUser).where(AdminUser.email == get_settings().bootstrap_admin_email)
    )
    sess = client.post("/api/v1/chat/sessions", json={"preferred_language": "en"}).json()
    lead_res = client.post(
        "/api/v1/leads",
        json={
            "session_id": sess["id"],
            "full_name": "Meera Joshi",
            "phone": "+919822009988",
            "email": "meera.joshi@example.com",
            "business_category": "Healthcare",
            "interested_service": "Custom Business Software",
            "project_description": "Patient appointment & pharmacy module",
            "consent_given": True,
        },
    )
    assert lead_res.status_code == 201
    lead_id = lead_res.json()["id"]

    patch_res = client.patch(
        f"/api/v1/admin/leads/{lead_id}",
        headers=headers,
        json={"assigned_to_id": str(admin_user.id), "status": "in_discussion"},
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["assigned_to_id"] == str(admin_user.id)

    logs_res = client.get("/api/v1/admin/audit-logs?limit=10", headers=headers)
    assert logs_res.status_code == 200
    assert any(
        row["action"] == "lead_updated"
        and row["resource_id"] == lead_id
        and (row["details"] or {}).get("assigned_to_id") == str(admin_user.id)
        for row in logs_res.json()
    )

    # Zero-chunk failed document must NOT be activatable
    bad_doc = KnowledgeDocument(
        title="Corrupt Upload",
        filename="corrupt.pdf",
        source_type="pdf",
        category="company",
        verification_status="company_submitted",
        version=1,
        content_hash="0" * 64,
        status="failed",
        chunk_count=0,
        is_active=False,
    )
    db_session.add(bad_doc)
    db_session.commit()
    db_session.refresh(bad_doc)

    toggle_res = client.patch(
        f"/api/v1/admin/documents/{bad_doc.id}",
        headers=headers,
        json={"is_active": True},
    )
    assert toggle_res.status_code == 400
    assert "zero indexed chunks" in toggle_res.json()["detail"].lower()
