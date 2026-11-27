import json
from functools import lru_cache
from importlib.util import find_spec
import os
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from portfolio.settings import settings


def is_demo_available() -> bool:
    """Check whether hosted inference or the optional local runtime is configured."""
    if settings.sentiment_api_url:
        return bool(settings.sentiment_api_key)
    try:
        return all(find_spec(pkg) is not None for pkg in ("torch", "transformers"))
    except (ImportError, ValueError):
        return False


def _predict_remote(text: str) -> dict[str, str | float]:
    if not settings.sentiment_api_key:
        raise RuntimeError("The hosted sentiment service is missing its API key.")

    request = Request(
        f"{settings.sentiment_api_url.rstrip('/')}/predict",
        data=json.dumps({"text": text[:2000]}).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {settings.sentiment_api_key}",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=120) as response:
            result = json.loads(response.read())
        label = str(result.get("label", "")).upper()
        score = float(result.get("score", -1))
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError, TypeError, ValueError) as exc:
        raise RuntimeError("The hosted sentiment service is temporarily unavailable. Please try again.") from exc

    if label not in {"POSITIVE", "NEGATIVE"} or not 0 <= score <= 1:
        raise RuntimeError("The hosted sentiment service returned an invalid prediction.")
    return {"label": label, "score": score}


@lru_cache(maxsize=1)
def _classifier():
    """Load the local sentiment model on first prediction."""
    if os.getenv("VERCEL") and not os.getenv("HF_HOME"):
        os.environ["HF_HOME"] = str(Path("/tmp") / "huggingface")

    try:
        from transformers import pipeline
    except ImportError as exc:
        raise RuntimeError("Install the optional ML dependencies for local inference.") from exc

    return pipeline(
        "sentiment-analysis",
        model=settings.sentiment_model,
    )


def predict_sentiment(text: str) -> dict[str, str | float]:
    """Use the hosted API when configured, otherwise use the local model."""
    if settings.sentiment_api_url:
        return _predict_remote(text)

    result = _classifier()(text[:2000], truncation=True)[0]
    return {
        "label": str(result["label"]),
        "score": float(result["score"]),
    }
