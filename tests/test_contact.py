def test_contact_rejects_invalid_email(client):
    response = client.post("/contact", data={"csrf_token": client.cookies["csrf_token"], "name": "Visitor", "email": "bad", "message": "Hi"}, headers={"HX-Request": "true"})
    assert response.status_code == 200
    assert "valid email" in response.text


def test_contact_honeypot_does_not_claim_message_was_sent(client):
    response = client.post("/contact", data={"csrf_token": client.cookies["csrf_token"], "contact_reference_6b0c": "spam", "name": "bot", "email": "bot@example.com", "message": "spam"}, headers={"HX-Request": "true"})
    assert response.status_code == 200
    assert "message was not sent" in response.text


def test_contact_sends_when_honeypot_is_empty(client, monkeypatch):
    import app

    sent = []
    monkeypatch.setattr(app, "send_contact_message", lambda *args: sent.append(args))
    response = client.post(
        "/contact",
        data={"csrf_token": client.cookies["csrf_token"], "name": "Visitor", "email": "visitor@example.com", "message": "Hello", "contact_reference_6b0c": ""},
        headers={"HX-Request": "true"},
    )
    assert response.status_code == 200
    assert len(sent) == 1
    assert "Message sent" in response.text


def test_contact_delivery_failure_provides_fallback(client, monkeypatch):
    import app

    def fail_delivery(*args):
        raise OSError("provider rejected the request")

    monkeypatch.setattr(app, "send_contact_message", fail_delivery)
    response = client.post(
        "/contact",
        data={"csrf_token": client.cookies["csrf_token"], "name": "Visitor", "email": "visitor@example.com", "message": "Hello"},
        headers={"HX-Request": "true"},
    )
    assert response.status_code == 200
    assert "Email delivery failed" in response.text
    assert "email link above" in response.text
