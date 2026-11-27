import hmac
import os
from functools import lru_cache
from threading import Lock

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

MODEL_NAME = os.getenv(
    "SENTIMENT_MODEL",
    "distilbert-base-uncased-finetuned-sst-2-english",
)
MODEL_LOCK = Lock()

app = FastAPI(
    title="Sentiment Inference API",
    docs_url=None,
    redoc_url=None,
)


class PredictionRequest(BaseModel):
    text: str = Field(min_length=1, max_length=2000)


@lru_cache(maxsize=1)
def _load_classifier():
    from transformers import pipeline

    return pipeline("sentiment-analysis", model=MODEL_NAME, device=-1)


def _classifier():
    # Avoid loading multiple copies if simultaneous first requests arrive.
    with MODEL_LOCK:
        return _load_classifier()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(
    payload: PredictionRequest,
    authorization: str | None = Header(default=None),
):
    expected_key = os.getenv("SENTIMENT_API_KEY", "")
    if not expected_key:
        raise HTTPException(status_code=503, detail="Inference service is not configured.")

    supplied_key = authorization.removeprefix("Bearer ").strip() if authorization else ""
    if not hmac.compare_digest(supplied_key, expected_key):
        raise HTTPException(status_code=401, detail="Unauthorized.")

    text = payload.text.strip()
    if not text:
        raise HTTPException(status_code=422, detail="Text must not be empty.")

    try:
        result = _classifier()(text, truncation=True)[0]
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Model inference failed; retry shortly.") from exc

    return {
        "label": str(result["label"]).upper(),
        "score": float(result["score"]),
    }
