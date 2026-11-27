import os
from dataclasses import dataclass
from pathlib import Path


def _load_local_env() -> None:
    env_path = Path(__file__).resolve().parents[1] / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        value = value.strip().strip(chr(34) + chr(39))
        os.environ.setdefault(key.strip(), value)


_load_local_env()


def _default_site_url() -> str:
    configured = os.getenv("SITE_URL")
    if configured:
        return configured.rstrip("/")
    vercel_domain = os.getenv("VERCEL_PROJECT_PRODUCTION_URL")
    if vercel_domain:
        if not vercel_domain.startswith(("http://", "https://")):
            vercel_domain = f"https://{vercel_domain}"
        return vercel_domain.rstrip("/")
    return "http://localhost:8000"


@dataclass(frozen=True)
class Settings:
    site_url: str = _default_site_url()
    contact_to: str = os.getenv("CONTACT_TO", "")
    resend_api_key: str = os.getenv("RESEND_API_KEY", "")
    contact_from: str = os.getenv("CONTACT_FROM", "")
    smtp_host: str = os.getenv("SMTP_HOST", "")
    smtp_port: int = int(os.getenv("SMTP_PORT", "587"))
    smtp_username: str = os.getenv("SMTP_USERNAME", "")
    smtp_password: str = os.getenv("SMTP_PASSWORD", "")
    smtp_from: str = os.getenv("SMTP_FROM", "portfolio@localhost")
    sentiment_model: str = os.getenv("SENTIMENT_MODEL", "distilbert-base-uncased-finetuned-sst-2-english")
    sentiment_api_url: str = os.getenv("SENTIMENT_API_URL", "").rstrip("/")
    sentiment_api_key: str = os.getenv("SENTIMENT_API_KEY", "")
    secure_cookies: bool = os.getenv("SECURE_COOKIES", "false").lower() in {"1", "true", "yes", "on"}


settings = Settings()
