import os
from dataclasses import dataclass
from ipaddress import ip_address
from pathlib import Path
from urllib.parse import urlsplit


def _load_local_env() -> None:
    env_path = Path(__file__).resolve().parents[1] / ".env"
    if not env_path.exists():
        return
    # Local .env values provide defaults but never override deployment environment variables.
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        value = value.strip().strip("\"'")
        os.environ.setdefault(key.strip(), value)


_load_local_env()


def _is_production() -> bool:
    # These flags are provided by the supported hosts or can be set for another production runtime.
    return (
        os.getenv("VERCEL_ENV", "").lower() == "production"
        or os.getenv("RENDER", "").lower() in {"1", "true", "yes"}
        or os.getenv("APP_ENV", "").lower() == "production"
        or os.getenv("ENVIRONMENT", "").lower() == "production"
    )


def _validate_site_url(value: str, *, require_https: bool) -> str:
    value = value.strip().rstrip("/")
    parsed = urlsplit(value)
    try:
        parsed.port
    except ValueError:
        parsed_port_is_valid = False
    else:
        parsed_port_is_valid = True
    hostname = (parsed.hostname or "").lower().rstrip(".")
    production_host_is_public = True
    if require_https:
        # Reject loopback, private IPs, and local-only hostnames as public canonical origins.
        try:
            address = ip_address(hostname)
        except ValueError:
            production_host_is_public = "." in hostname and not hostname.endswith((".localhost", ".local"))
        else:
            production_host_is_public = address.is_global
    if (
        not parsed.hostname
        or not parsed_port_is_valid
        or not parsed.netloc
        or parsed.username
        or parsed.password
        or parsed.path
        or parsed.query
        or parsed.fragment
        or (require_https and parsed.scheme != "https")
        or parsed.scheme not in {"http", "https"}
        or (require_https and not production_host_is_public)
    ):
        requirement = "an HTTPS origin" if require_https else "an HTTP(S) origin"
        raise RuntimeError(f"SITE_URL must be {requirement} without a path, query, or fragment.")
    return value


def _default_site_url() -> str:
    production = _is_production()
    configured = os.getenv("SITE_URL")
    if configured:
        return _validate_site_url(configured, require_https=production)
    if production:
        raise RuntimeError("SITE_URL must be configured as the public HTTPS origin in production.")
    vercel_domain = os.getenv("VERCEL_PROJECT_PRODUCTION_URL")
    if vercel_domain:
        if not vercel_domain.startswith(("http://", "https://")):
            vercel_domain = f"https://{vercel_domain}"
        return _validate_site_url(vercel_domain, require_https=False)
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
    secure_cookies: bool = (
        _is_production()
        or os.getenv("VERCEL") == "1"
        or os.getenv("SECURE_COOKIES", "false").lower() in {"1", "true", "yes", "on"}
    )
    upstash_redis_url: str = os.getenv("UPSTASH_REDIS_REST_URL", "")
    upstash_redis_token: str = os.getenv("UPSTASH_REDIS_REST_TOKEN", "")


settings = Settings()
