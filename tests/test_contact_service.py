import json
from io import BytesIO
from types import SimpleNamespace

from portfolio.services import contact


def test_resend_delivery_uses_configured_sender_and_reply_to(monkeypatch):
    captured = {}

    class FakeResponse(BytesIO):
        status = 200

    def fake_urlopen(request, timeout):
        captured["url"] = request.full_url
        captured["payload"] = json.loads(request.data)
        captured["authorization"] = request.get_header("Authorization")
        captured["timeout"] = timeout
        return FakeResponse(b'{"id":"email-id"}')

    monkeypatch.setattr(
        contact,
        "settings",
        SimpleNamespace(
            contact_to="owner@example.com",
            resend_api_key="re_test_key",
            contact_from="Portfolio <contact@example.com>",
            smtp_from="portfolio@localhost",
            smtp_host="",
        ),
    )
    monkeypatch.setattr(contact, "urlopen", fake_urlopen)

    contact.send_contact_message("Visitor", "visitor@example.com", "Hello")

    assert captured["url"] == "https://api.resend.com/emails"
    assert captured["authorization"] == "Bearer re_test_key"
    assert captured["timeout"] == 15
    assert captured["payload"]["to"] == ["owner@example.com"]
    assert captured["payload"]["from"] == "Portfolio <contact@example.com>"
    assert captured["payload"]["reply_to"] == "visitor@example.com"
