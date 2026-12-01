import json
import logging
from pathlib import Path
import smtplib
from email.message import EmailMessage
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from jinja2 import Environment, FileSystemLoader, select_autoescape

from portfolio.settings import settings

logger = logging.getLogger(__name__)

_EMAIL_TEMPLATES = Environment(
    loader=FileSystemLoader(Path(__file__).resolve().parents[1] / "templates" / "email"),
    autoescape=select_autoescape(["html", "xml"]),
)


def _contact_email_content(name: str, email: str, message: str) -> tuple[str, str]:
    clean_name = " ".join(name.split())
    text_body = (
        "New message from your portfolio\n"
        "===============================\n\n"
        f"Name: {clean_name}\n"
        f"Email: {email}\n\n"
        "Message\n-------\n"
        f"{message}\n\n"
        "Reply to this email to respond directly to the sender."
    )

    preview = " ".join(message.split())[:110]
    template = _EMAIL_TEMPLATES.get_template("contact_notification.html")
    html_body = template.render(
        name=clean_name,
        email=email,
        message_lines=message.splitlines() or [""],
        preview=preview,
        reply_subject=quote(f"Re: Your portfolio message"),
    )
    return text_body, html_body


def send_contact_message(name: str, email: str, message: str) -> None:
    if not settings.contact_to:
        raise RuntimeError("Contact email is not configured.")
    if settings.resend_api_key:
        _send_with_resend(name, email, message)
        return
    if not settings.smtp_host:
        raise RuntimeError("Contact email is not configured.")
    clean_name = " ".join(name.split())
    text_body, html_body = _contact_email_content(clean_name, email, message)
    mail = EmailMessage()
    mail["Subject"] = f"New portfolio message from {clean_name}"
    mail["From"] = settings.smtp_from
    mail["To"] = settings.contact_to
    mail["Reply-To"] = email
    mail.set_content(text_body)
    mail.add_alternative(html_body, subtype="html")
    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=15) as smtp:
        smtp.starttls()
        if settings.smtp_username:
            smtp.login(settings.smtp_username, settings.smtp_password)
        smtp.send_message(mail)


def _send_with_resend(name: str, email: str, message: str) -> None:
    clean_name = " ".join(name.split())
    text_body, html_body = _contact_email_content(clean_name, email, message)
    payload = {
        "from": settings.contact_from or settings.smtp_from,
        "to": [settings.contact_to],
        "reply_to": email,
        "subject": f"New portfolio message from {clean_name}",
        "text": text_body,
        "html": html_body,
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
    try:
        with urlopen(request, timeout=15) as response:
            if response.status not in (200, 201, 202):
                logger.error("Resend returned unexpected HTTP status %s", response.status)
                raise OSError("Email provider rejected the contact message.")
    except HTTPError as exc:
        logger.error("Resend rejected contact delivery with HTTP %s", exc.code)
        raise OSError("Email provider rejected the contact message.") from exc
    except URLError as exc:
        logger.error("Could not connect to Resend (%s)", type(exc.reason).__name__)
        raise OSError("Could not connect to the email provider.") from exc
    except TimeoutError as exc:
        logger.error("Resend contact delivery timed out")
        raise OSError("Email provider request timed out.") from exc
