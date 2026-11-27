---
title: Didar Ali Sentiment API
emoji: 🧠
colorFrom: blue
colorTo: green
sdk: docker
app_port: 7860
pinned: false
---

# Sentiment Inference API

Authenticated FastAPI service for the DistilBERT SST-2 sentiment classifier.

## Required Space secret

Configure SENTIMENT_API_KEY under Space Settings → Variables and secrets. Use a long, randomly generated value. Do not commit the key to this repository.

## Endpoints

- GET /health — basic service health check.
- POST /predict — authenticated prediction endpoint.

The prediction endpoint requires the header Authorization: Bearer <SENTIMENT_API_KEY> and a JSON body containing text (1–2,000 characters).

The first prediction downloads and initializes the model. Later requests reuse the loaded model.
