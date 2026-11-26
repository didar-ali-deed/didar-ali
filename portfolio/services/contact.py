import html
import json
import smtplib
from email.message import EmailMessage
from urllib.request import Request, urlopen

from portfolio.settings import settings


def send_contact_message(name: str, email: str, message: str) -> None:
    if not settings.contact_to:
        raise RuntimeError("Contact email is not configured.")
    if settings.resend_api_key:
        _send_with_resend(name, email, message)
        return
    if not settings.smtp_host:
        raise RuntimeError("Contact email is not configured.")
    mail = EmailMessage()
    mail["Subject"] = f"Portfolio inquiry from {name}"
    mail["From"] = settings.smtp_from
    mail["To"] = settings.contact_to
    mail["Reply-To"] = email
    mail.set_content(f"{message}\n\nFrom: {name} <{email}>")
    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=15) as smtp:
        smtp.starttls()
        if settings.smtp_username:
            smtp.login(settings.smtp_username, settings.smtp_password)
        smtp.send_message(mail)


def _send_with_resend(name: str, email: str, message: str) -> None:
    safe_name = html.escape(name)
    safe_email = html.escape(email)
    safe_message = html.escape(message).replace("\n", "<br>")
    payload = {
        "from": settings.contact_from or settings.smtp_from,
        "to": [settings.contact_to],
        "reply_to": email,
        "subject": f"Portfolio inquiry from {name}",
        "text": f"{message}\n\nFrom: {name} <{email}>",
        "html": (
            "<div style=\"font-family:Arial,sans-serif;line-height:1.6\">"
            "<h2>New Portfolio Inquiry</h2>"
            f"<p><strong>Name:</strong> {safe_name}</p>"
            f"<p><strong>Email:</strong> {safe_email}</p><hr>"
            f"<h3>Message</h3><p>{safe_message}</p></div>"
        ),
    }
    request = Request(
        "https://api.resend.com/emails",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {settings.resend_api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urlopen(request, timeout=15) as response:
        if response.status not in (200, 201, 202):
            raise OSError("Email provider rejected the contact message.")
