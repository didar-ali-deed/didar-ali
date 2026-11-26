import smtplib
from email.message import EmailMessage

from portfolio.settings import settings


def send_contact_message(name: str, email: str, message: str) -> None:
    if not (settings.contact_to and settings.smtp_host):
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
