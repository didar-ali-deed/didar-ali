# Didar Ali Portfolio

Server-rendered portfolio built with FastAPI, Jinja2, and HTMX. Portfolio content lives in `portfolio/content.json` and is validated when the app starts. Existing CSS, images, certification scans, and CVs are served from `portfolio/static/assets`.

## Run locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --reload
```

Open `http://localhost:8000`. The project browser supports `/projects?tag=ml`, `/projects?tag=data`, and `/projects?tag=python`; HTMX updates the results in place. The same filter is available in the JSON endpoint at `/api/projects?tag=ml`.

## Features

- Jinja2 server rendering for the portfolio, project index, and project details.
- Content validated from `portfolio/content.json` using Pydantic models.
- Theme stored in an HttpOnly cookie and rendered server-side.
- HTMX project filtering and contact/demo form responses.
- Contact validation and email delivery through Resend (`RESEND_API_KEY`, `CONTACT_TO`, `CONTACT_FROM`) or SMTP fallback settings.
- `/api/projects`, `/sitemap.xml`, `/feed.xml`, and `/robots.txt`.
- `/api/demo/sentiment` uses a real Transformers sentiment model, loaded lazily. Install dependencies with `pip install -r requirements.txt`; the model runtime is included so the Vercel deployment can serve the demo. Set `SENTIMENT_MODEL` to use a local model or a different model. On Vercel, the default model downloads into `/tmp` on first inference, so the initial request can take longer while it warms the cache.

The ML endpoint returns a clear unavailable response if the model cannot be loaded. It does not substitute a keyword heuristic for model inference. PyTorch is installed from its CPU wheel index to avoid bundling CUDA libraries into the serverless function.

## Configuration

Copy `.env.example` to `.env` and set the public URL, contact email, and Resend API key or SMTP credentials. Set `SECURE_COOKIES=true` behind HTTPS. Keep secrets out of source control.

## Docker and deployment

```bash
docker compose up --build
```

`render.yaml` provides a Render Docker deployment. Set the environment variables in the provider dashboard. The Vercel Python function can be larger than a typical API bundle because it contains PyTorch; if Vercel reports a function size limit, enable Large Functions for the project or host inference separately.

## Tests

```bash
pip install -e '.[test]'
pytest
```
