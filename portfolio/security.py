from collections import defaultdict, deque
from hmac import compare_digest
from ipaddress import ip_address
from math import ceil
import secrets
from threading import Lock
import time
from urllib.parse import urlsplit

from fastapi import Form, HTTPException, Request

from portfolio.settings import settings


_rate_windows: dict[tuple[str, str], deque[float]] = defaultdict(deque)
_rate_lock = Lock()


def new_csrf_token() -> str:
    return secrets.token_urlsafe(32)


async def require_csrf(request: Request, csrf_token: str = Form(...)) -> None:
    # Pair the form token with origin checks to reject cross-site submissions.
    cookie_token = request.cookies.get("csrf_token", "")
    if not cookie_token or not csrf_token or not compare_digest(cookie_token, csrf_token):
        raise HTTPException(status_code=403, detail="Invalid CSRF token.")

    host = request.headers.get("host", "").lower()
    origin = request.headers.get("origin")
    referer = request.headers.get("referer")
    source = origin or referer
    if source:
        try:
            parsed = urlsplit(source)
        except ValueError as exc:
            raise HTTPException(status_code=403, detail="Invalid form origin.") from exc
        scheme_is_valid = parsed.scheme == "https" if settings.secure_cookies else parsed.scheme in {"http", "https"}
        if not parsed.hostname or parsed.netloc.lower() != host or not scheme_is_valid:
            raise HTTPException(status_code=403, detail="Cross-origin form submission rejected.")

    if request.headers.get("sec-fetch-site", "").lower() == "cross-site":
        raise HTTPException(status_code=403, detail="Cross-site form submission rejected.")


def _client_ip(request: Request) -> str:
    # Trust forwarded IP headers only when Vercel identifies the request as proxied.
    forwarded_ip = request.headers.get("x-vercel-forwarded-for") or request.headers.get("x-forwarded-for")
    if forwarded_ip and request.headers.get("x-vercel-id"):
        candidate = forwarded_ip.split(",", 1)[0].strip()
        try:
            return str(ip_address(candidate))
        except ValueError:
            pass
    return request.client.host if request.client else "unknown"


def enforce_rate_limit(request: Request, *, bucket: str, limit: int, window_seconds: int) -> None:
    now = time.monotonic()
    key = (bucket, _client_ip(request))
    cutoff = now - window_seconds
    with _rate_lock:
        # A deque keeps each client's timestamps ordered, so expired requests leave from the front.
        requests = _rate_windows[key]
        while requests and requests[0] <= cutoff:
            requests.popleft()
        if len(requests) >= limit:
            retry_after = max(1, ceil(window_seconds - (now - requests[0])))
            raise HTTPException(
                status_code=429,
                detail="Too many requests. Please try again later.",
                headers={"Retry-After": str(retry_after)},
            )
        requests.append(now)
        if len(_rate_windows) > 10_000:
            # Drop inactive client buckets to keep this process-local limiter bounded over time.
            expired_before = now - max(window_seconds, 3600)
            for old_key in tuple(_rate_windows):
                entries = _rate_windows[old_key]
                while entries and entries[0] <= expired_before:
                    entries.popleft()
                if not entries:
                    _rate_windows.pop(old_key, None)
