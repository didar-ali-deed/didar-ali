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
- Contact validation and SMTP delivery. Configure `CONTACT_TO`, `SMTP_HOST`, and `SMTP_FROM`; SMTP authentication is optional.
- `/api/projects`, `/sitemap.xml`, `/feed.xml`, and `/robots.txt`.
- `/api/demo/sentiment` uses a real Transformers sentiment model, loaded lazily. Install the optional ML dependencies with `pip install -r requirements-ml.txt`; set `SENTIMENT_MODEL` if you want to use a local model or a different model. The default model downloads on first inference, so production deployments should pre-cache it or configure a local path.

The ML endpoint returns a clear unavailable response when the optional inference dependencies or model are not installed. It does not substitute a keyword heuristic for model inference.

## Configuration

Copy `.env.example` to `.env` and set the public URL, contact email, and SMTP credentials. Set `SECURE_COOKIES=true` behind HTTPS. Keep secrets out of source control.

## Docker and deployment

```bash
docker compose up --build
```

`render.yaml` provides a Render Docker deployment. Set the environment variables in the provider dashboard. The optional ML extras are intentionally separate because PyTorch significantly increases image size; to enable the live model in a container, add `pip install -r requirements-ml.txt` to the image build and configure model caching.

## Tests

```bash
pip install -e '.[test]'
pytest
```
