import json
from io import BytesIO
from types import SimpleNamespace
from urllib.error import HTTPError

import pytest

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


def test_resend_rejection_is_logged_without_logging_secrets(monkeypatch, caplog):
    monkeypatch.setattr(
        contact,
        "settings",
        SimpleNamespace(
            contact_to="owner@example.com",
            resend_api_key="secret-key",
            contact_from="Portfolio <contact@example.com>",
            smtp_from="portfolio@localhost",
            smtp_host="",
        ),
    )

    def reject_request(request, timeout):
        raise HTTPError(request.full_url, 403, "Forbidden", {}, BytesIO(b"secret response"))

    monkeypatch.setattr(contact, "urlopen", reject_request)
    with pytest.raises(OSError):
        contact.send_contact_message("Visitor", "visitor@example.com", "Hello")
    assert "HTTP 403" in caplog.text
    assert "secret-key" not in caplog.text


def test_contact_email_template_escapes_html_and_preserves_lines():
    text_body, html_body = contact._contact_email_content(
        "Ada <script>alert(1)</script>",
        "ada@example.com",
        "Line 1\nLine 2 <b>bold</b>",
    )

    assert "Ada <script>alert(1)</script>" in text_body
    assert "<script>" not in html_body
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html_body
    assert "Line 1<br>Line 2 &lt;b&gt;bold&lt;/b&gt;" in html_body
    assert "mailto:ada@example.com" in html_body
