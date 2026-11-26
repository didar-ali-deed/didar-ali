import html
import json
import logging
import smtplib
from email.message import EmailMessage
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from portfolio.settings import settings

logger = logging.getLogger(__name__)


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

    safe_name = html.escape(clean_name)
    safe_email = html.escape(email)
    safe_message = html.escape(message).replace("\n", "<br>")
    html_body = f"""\
<!doctype html>
<html lang="en">
  <body style="margin:0;padding:32px 16px;background:#f3f4f6;color:#172033;font-family:Arial,Helvetica,sans-serif;">
    <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="max-width:620px;margin:0 auto;background:#ffffff;border:1px solid #e5e7eb;border-radius:14px;overflow:hidden;">
      <tr>
        <td style="padding:28px 32px;background:#111827;color:#ffffff;">
          <p style="margin:0 0 8px;color:#a5b4fc;font-size:12px;font-weight:700;letter-spacing:1.5px;text-transform:uppercase;">Portfolio contact</p>
          <h1 style="margin:0;font-size:24px;line-height:1.3;">New message received</h1>
        </td>
      </tr>
      <tr>
        <td style="padding:28px 32px 12px;">
          <p style="margin:0 0 18px;color:#4b5563;font-size:15px;line-height:1.6;">Someone sent you a message through your portfolio contact form.</p>
          <table role="presentation" cellspacing="0" cellpadding="0" style="font-size:14px;line-height:1.6;">
            <tr><td style="padding:4px 18px 4px 0;color:#6b7280;">Name</td><td style="padding:4px 0;font-weight:600;">{safe_name}</td></tr>
            <tr><td style="padding:4px 18px 4px 0;color:#6b7280;">Email</td><td style="padding:4px 0;"><a href="mailto:{safe_email}" style="color:#4f46e5;text-decoration:none;">{safe_email}</a></td></tr>
          </table>
        </td>
      </tr>
      <tr>
        <td style="padding:12px 32px 28px;">
          <h2 style="margin:0 0 10px;font-size:15px;color:#374151;">Message</h2>
          <div style="padding:18px 20px;background:#f9fafb;border:1px solid #e5e7eb;border-radius:10px;font-size:15px;line-height:1.7;white-space:normal;overflow-wrap:anywhere;">{safe_message}</div>
          <p style="margin:20px 0 0;color:#6b7280;font-size:13px;line-height:1.6;">You can reply directly to this email to reach {safe_name}.</p>
        </td>
      </tr>
    </table>
  </body>
</html>
"""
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
