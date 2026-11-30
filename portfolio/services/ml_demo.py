
from functools import lru_cache
from importlib.util import find_spec
import os
from pathlib import Path

from portfolio.settings import settings


def is_demo_available() -> bool:
    """Check whether optional ML dependencies are installed."""
    try:
        return all(find_spec(pkg) is not None for pkg in ("torch", "transformers"))
    except (ImportError, ValueError):
        return False


# Keep one loaded pipeline per worker; rebuilding it for every prediction is expensive.
@lru_cache(maxsize=1)
def _classifier():
    """Load the sentiment model on first prediction."""
    if os.getenv("VERCEL") and not os.getenv("HF_HOME"):
        os.environ["HF_HOME"] = str(Path("/tmp") / "huggingface")

    try:
        from transformers import pipeline
    except ImportError as exc:
        raise RuntimeError("Install the optional ML dependencies.") from exc

    return pipeline(
        "sentiment-analysis",
        model=settings.sentiment_model,
    )


def predict_sentiment(text: str) -> dict[str, str | float]:
    result = _classifier()(text[:2000], truncation=True)[0]
    return {
        "label": str(result["label"]),
        "score": float(result["score"]),
    }
