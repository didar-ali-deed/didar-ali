from functools import lru_cache
from importlib.util import find_spec
import os
from pathlib import Path

from portfolio.settings import settings


def is_demo_available() -> bool:
    """Report whether the optional runtime packages are installed."""
    return find_spec("transformers") is not None and find_spec("torch") is not None


@lru_cache(maxsize=1)
def _classifier():
    """Load a real, configurable Transformers sentiment model on first use."""
    if os.getenv("VERCEL") and not os.getenv("HF_HOME"):
        os.environ["HF_HOME"] = str(Path("/tmp") / "huggingface")
    try:
        from transformers import pipeline
    except ImportError as exc:
        raise RuntimeError("The model runtime is not installed. Install the ML requirements and restart the app.") from exc
    return pipeline("sentiment-analysis", model=settings.sentiment_model)


def predict_sentiment(text: str) -> dict[str, str | float]:
    result = _classifier()(text[:2000], truncation=True)[0]
    return {"label": str(result["label"]), "score": float(result["score"])}
