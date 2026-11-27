# Didar Ali Portfolio

Server-rendered portfolio built with FastAPI, Jinja2, and HTMX. Portfolio content lives in portfolio/content.json and is validated when the app starts. Existing CSS, images, certification scans, and CVs are served from portfolio/static/assets.

## Run locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --reload
```

Open http://localhost:8000. The project browser supports /projects?tag=ml, /projects?tag=data, and /projects?tag=python; HTMX updates the results in place. The same filter is available in the JSON endpoint at /api/projects?tag=ml.

## Features

- Jinja2 server rendering for the portfolio, project index, and project details.
- Content validated from portfolio/content.json using Pydantic models.
- Theme stored in an HttpOnly cookie and rendered server-side.
- HTMX project filtering and contact/demo form responses.
- Contact validation and email delivery through Resend (RESEND_API_KEY, CONTACT_TO, CONTACT_FROM) or SMTP fallback settings.
- /api/projects, /sitemap.xml, /feed.xml, and /robots.txt.
- /api/demo/sentiment uses DistilBERT for binary sentiment classification. In production, the Vercel app can call a separate authenticated inference service using SENTIMENT_API_URL and SENTIMENT_API_KEY. If these are unset, local development can use the optional Transformers/PyTorch runtime.

## Hosted sentiment inference

The independent service lives in sentiment_service/ and is designed for a Hugging Face Docker Space. It keeps PyTorch and Transformers out of the Vercel function bundle.

1. Create a new Hugging Face Space, choose Docker as the SDK, and use a Space repository such as didar-ali-sentiment.
2. Copy the contents of sentiment_service/ into the root of that Space repository (the Space expects its Dockerfile and README at repository root).
3. Add a Space secret named SENTIMENT_API_KEY with a long random value. Generate a different value from any existing credentials.
4. Wait for the Space to build. Its API base URL will look like https://<space-owner>-<space-name>.hf.space.
5. In Vercel → Project → Settings → Environment Variables, add:
   - SENTIMENT_API_URL: the Space base URL, without a trailing slash or /predict.
   - SENTIMENT_API_KEY: the exact same secret value configured in the Space.
6. Redeploy the Vercel project.

The browser continues to call only the portfolio's same-origin endpoint. The shared API key is sent from Vercel to the inference service and is not exposed to client-side code. The Space endpoint requires bearer-token authentication. The first prediction can take longer while the model is downloaded and loaded; subsequent predictions reuse the in-memory pipeline.

For local-only inference, install python -m pip install -r requirements-ml.txt. Do not set SENTIMENT_API_URL unless the hosted service is ready.

## Configuration

Copy .env.example to .env and set the public URL, contact email, and Resend API key or SMTP credentials. For hosted inference, set SENTIMENT_API_URL and SENTIMENT_API_KEY. Keep secrets out of source control. Set SECURE_COOKIES=true behind HTTPS.

## Docker and deployment

```bash
docker compose up --build
```

render.yaml provides a Render Docker deployment for the portfolio. Set the environment variables in the provider dashboard. The Vercel Python function remains small because ML inference runs separately.

## Tests

```bash
pip install -e '.[test]'
pytest
```
