import httpx

from app.core.config import get_settings
from app.models.entities import ChatSession
from app.schemas.handoff import HandoffCreateRequest
from app.services import handoff as handoff_service


def _make_session(db_session):
    sess = ChatSession(
        visitor_id="vis-handoff-unit",
        language="en",
        preferred_language="en",
        consultation_state={},
        is_demo=False,
    )
    db_session.add(sess)
    db_session.commit()
    db_session.refresh(sess)
    return sess


def test_handoff_without_webhook_reports_not_dispatched(db_session, monkeypatch):
    monkeypatch.setenv("HANDOFF_WEBHOOK_URL", "")
    get_settings.cache_clear()
    try:
        sess = _make_session(db_session)
        req = HandoffCreateRequest(
            session_id=sess.id,
            trigger_type="customer_request",
            reason="Need direct sales call",
        )
        row = handoff_service.create_handoff_request(db_session, req)
        assert row.notification_dispatched is False
        assert row.status == "pending"
    finally:
        get_settings.cache_clear()


def test_handoff_webhook_blocks_ssrf_and_dispatches_valid_external_url(db_session, monkeypatch):
    from app.core import security as security_mod

    sess = _make_session(db_session)

    # 1. Internal loopback webhook must NOT dispatch
    monkeypatch.setenv("HANDOFF_WEBHOOK_URL", "http://127.0.0.1:9999/hook")
    get_settings.cache_clear()
    try:
        req = HandoffCreateRequest(
            session_id=sess.id,
            trigger_type="pricing_quote",
            reason="SSRF guard test",
        )
        row_blocked = handoff_service.create_handoff_request(db_session, req)
        assert row_blocked.notification_dispatched is False
    finally:
        get_settings.cache_clear()

    # 2. Valid public webhook with 200 response reports notification_dispatched=True
    class FakeResp:
        status_code = 200

    class FakeClient:
        def __init__(self, *args, **kwargs):
            assert kwargs.get("follow_redirects") is False

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def post(self, url, json=None):
            assert url == "https://hooks.example.com/godase"
            assert json["trigger_type"] == "pricing_quote"
            return FakeResp()

    monkeypatch.setattr(handoff_service.httpx, "Client", FakeClient)
    monkeypatch.setattr(
        security_mod.socket,
        "getaddrinfo",
        lambda *a, **kw: [(2, 1, 6, "", ("93.184.216.34", 0))],
    )
    monkeypatch.setenv("HANDOFF_WEBHOOK_URL", "https://hooks.example.com/godase")
    get_settings.cache_clear()
    try:
        req_ok = HandoffCreateRequest(
            session_id=sess.id,
            trigger_type="pricing_quote",
            reason="Valid webhook dispatch test",
        )
        row_ok = handoff_service.create_handoff_request(db_session, req_ok)
        assert row_ok.notification_dispatched is True
    finally:
        get_settings.cache_clear()


def test_handoff_webhook_failure_degrades_safely(db_session, monkeypatch):
    from app.core import security as security_mod

    sess = _make_session(db_session)

    class FailingClient:
        def __init__(self, *args, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def post(self, url, json=None):
            raise httpx.ConnectError("Webhook unreachable")

    monkeypatch.setattr(handoff_service.httpx, "Client", FailingClient)
    monkeypatch.setattr(
        security_mod.socket,
        "getaddrinfo",
        lambda *a, **kw: [(2, 1, 6, "", ("93.184.216.34", 0))],
    )
    monkeypatch.setenv("HANDOFF_WEBHOOK_URL", "https://hooks.example.com/down")
    get_settings.cache_clear()
    try:
        req = HandoffCreateRequest(
            session_id=sess.id,
            trigger_type="complex_project",
            reason="Network failure test",
        )
        row = handoff_service.create_handoff_request(db_session, req)
        assert row.notification_dispatched is False
    finally:
        get_settings.cache_clear()
