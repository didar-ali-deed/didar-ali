from collections import defaultdict, deque
from hmac import compare_digest
from ipaddress import ip_address
import json
import logging
from math import ceil
import secrets
from threading import Lock
import time
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from fastapi import Form, HTTPException, Request as FastAPIRequest

from portfolio.settings import settings

logger = logging.getLogger(__name__)

_rate_windows: dict[tuple[str, str], deque[float]] = defaultdict(deque)
_rate_lock = Lock()


def new_csrf_token() -> str:
    return secrets.token_urlsafe(32)


async def require_csrf(request: FastAPIRequest, csrf_token: str = Form(...)) -> None:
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


def _client_ip(request: FastAPIRequest) -> str:
    # Trust forwarded IP headers only when Vercel identifies the request as proxied.
    forwarded_ip = request.headers.get("x-vercel-forwarded-for") or request.headers.get("x-forwarded-for")
    if forwarded_ip and request.headers.get("x-vercel-id"):
        candidate = forwarded_ip.split(",", 1)[0].strip()
        try:
            return str(ip_address(candidate))
        except ValueError:
            pass
    return request.client.host if request.client else "unknown"


# ---------------------------------------------------------------------------
# Upstash Redis rate limiting (persistent across serverless cold starts)
# ---------------------------------------------------------------------------

def _upstash_rate_limit(bucket: str, client_ip: str, limit: int, window_seconds: int) -> tuple[bool, int]:
    """
    Fixed-window rate limit via Upstash Redis REST API.
    Returns (allowed, retry_after_seconds).
    Uses a pipeline: INCR key + EXPIRE key window NX (atomic enough for this use case).
    """
    key = f"rl:{bucket}:{client_ip}"
    base_url = settings.upstash_redis_url.rstrip("/")
    token = settings.upstash_redis_token

    # Pipeline: INCR and EXPIRE NX in one round trip
    pipeline_payload = json.dumps([
        ["INCR", key],
        ["EXPIRE", key, str(window_seconds), "NX"],
    ]).encode()

    try:
        req = Request(
            f"{base_url}/pipeline",
            data=pipeline_payload,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with urlopen(req, timeout=3) as resp:
            results = json.loads(resp.read())
        count = results[0]["result"]
    except (URLError, OSError, KeyError, json.JSONDecodeError) as exc:
        logger.warning("Upstash rate limit check failed (%s); falling back to allow.", exc)
        return True, 0  # Fail open — better than blocking legitimate users

    if count > limit:
        # Fetch TTL so we can set Retry-After accurately
        retry_after = window_seconds  # safe default
        try:
            ttl_req = Request(
                f"{base_url}/ttl/{key}",
                headers={"Authorization": f"Bearer {token}"},
            )
            with urlopen(ttl_req, timeout=3) as resp:
                ttl = json.loads(resp.read()).get("result", window_seconds)
            retry_after = max(1, int(ttl))
        except Exception:
            pass
        return False, retry_after

    return True, 0


# ---------------------------------------------------------------------------
# In-memory rate limiting (local dev / single-process deployments)
# ---------------------------------------------------------------------------

def _memory_rate_limit(bucket: str, client_ip: str, limit: int, window_seconds: int) -> tuple[bool, int]:
    now = time.monotonic()
    key = (bucket, client_ip)
    cutoff = now - window_seconds
    with _rate_lock:
        requests = _rate_windows[key]
        while requests and requests[0] <= cutoff:
            requests.popleft()
        if len(requests) >= limit:
            retry_after = max(1, ceil(window_seconds - (now - requests[0])))
            return False, retry_after
        requests.append(now)
        if len(_rate_windows) > 10_000:
            expired_before = now - max(window_seconds, 3600)
            for old_key in tuple(_rate_windows):
                entries = _rate_windows[old_key]
                while entries and entries[0] <= expired_before:
                    entries.popleft()
                if not entries:
                    _rate_windows.pop(old_key, None)
    return True, 0


# ---------------------------------------------------------------------------
# Public interface
# ---------------------------------------------------------------------------

def enforce_rate_limit(request: FastAPIRequest, *, bucket: str, limit: int, window_seconds: int) -> None:
    client_ip = _client_ip(request)

    if settings.upstash_redis_url and settings.upstash_redis_token:
        allowed, retry_after = _upstash_rate_limit(bucket, client_ip, limit, window_seconds)
    else:
        allowed, retry_after = _memory_rate_limit(bucket, client_ip, limit, window_seconds)

    if not allowed:
        raise HTTPException(
            status_code=429,
            detail="Too many requests. Please try again later.",
            headers={"Retry-After": str(retry_after)},
        )
