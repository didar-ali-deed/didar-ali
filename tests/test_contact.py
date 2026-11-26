def test_contact_rejects_invalid_email(client):
    response = client.post("/contact", data={"name": "Visitor", "email": "bad", "message": "Hi"}, headers={"HX-Request": "true"})
    assert response.status_code == 200
    assert "valid email" in response.text


def test_contact_honeypot_does_not_send_mail(client):
    response = client.post("/contact", data={"website": "spam", "name": "bot", "email": "bot@example.com", "message": "spam"}, headers={"HX-Request": "true"})
    assert response.status_code == 200
    assert "received" in response.text
