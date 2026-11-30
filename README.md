# Didar Ali — Developer Portfolio

A server-rendered personal portfolio built with **FastAPI, Jinja2, and HTMX**. It presents selected work across data engineering, analytics, applied machine learning, and Python development, with project detail pages, downloadable CVs, a contact form, and an optional interactive sentiment-analysis demo.

- **Live portfolio:** https://didar-ali.vercel.app
- **GitHub:** https://github.com/didar-ali-deed
- **LinkedIn:** https://linkedin.com/in/didar-ali-deed

## What it includes

- **Server-rendered pages:** FastAPI routes and Jinja2 templates for the homepage, project index, and individual project pages.
- **Structured portfolio content:** Projects, experience, education, skills, certifications, and profile details are maintained in `portfolio/content.json` and validated with Pydantic at application startup.
- **Progressive project filtering:** HTMX updates project results without a full-page reload; normal links remain available as a fallback.
- **Theme preference:** A server-managed theme preference stored in an HttpOnly, SameSite cookie.
- **Contact form:** Input validation and email delivery through Resend or SMTP, with a honeypot field.
- **Browser-based sentiment demo:** DistilBERT runs client-side through Transformers.js and a quantized ONNX model. The model is downloaded by the visitor on first use (approximately 70 MB); submitted text is processed in the browser by this demo.
- **Optional server-side inference endpoint:** `POST /api/demo/sentiment`, enabled when the optional ML dependencies are installed.
- **Search and discovery:** XML sitemap, RSS feed, robots.txt, canonical URLs, Open Graph metadata, and JSON-LD structured data.
- **Container deployment:** Dockerfile and Docker Compose configuration, plus a Render blueprint.

## Tech stack

| Area | Technologies |
|---|---|
| Backend | Python 3.11+, FastAPI, Uvicorn |
| Templates and interactions | Jinja2, HTMX |
| Data validation | Pydantic |
| Frontend | HTML, CSS, JavaScript |
| Machine learning demo | Transformers.js, ONNX Runtime Web, DistilBERT |
| Optional server-side ML | Transformers, PyTorch |
| Email | Resend API or SMTP |
| Deployment | Docker, Docker Compose, Render, Vercel |

## Project structure

```text
.
├── app.py
├── portfolio/
│   ├── content.json
│   ├── data.py
│   ├── settings.py
│   ├── services/
│   │   ├── contact.py
│   │   ├── feeds.py
│   │   └── ml_demo.py
│   ├── templates/
│   └── static/
│       ├── assets/
│       ├── css/
│       └── js/
├── tests/
├── .env.example
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
├── render.yaml
└── requirements.txt
```

## Run locally

**Requirements:** Python 3.11 or newer.

1. Clone the repository:

   ```bash
   git clone https://github.com/didar-ali-deed/didar-ali.git
   cd didar-ali
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv

   # Windows PowerShell
   .venv\Scripts\Activate.ps1

   # macOS / Linux
   source .venv/bin/activate
   ```

3. Install dependencies and start the development server:

   ```bash
   python -m pip install -r requirements.txt
   uvicorn app:app --reload
   ```

4. Open http://127.0.0.1:8000.

The project browser supports filters such as `/projects?tag=ml`, `/projects?tag=data`, `/projects?tag=data-eng`, and `/projects?tag=python`.

## Configuration

Copy the example environment file:

```bash
# macOS / Linux
cp .env.example .env

# Windows PowerShell
Copy-Item .env.example .env
```

Configure the values required by your deployment:

| Variable | Purpose |
|---|---|
| `SITE_URL` | Canonical public origin, for example `https://your-domain.com`. Set this in production so sitemap and canonical URLs use the correct host. |
| `CONTACT_TO` | Destination email address for contact submissions. |
| `RESEND_API_KEY` | Optional Resend API key. When configured, Resend takes precedence over SMTP. |
| `CONTACT_FROM` | Sender identity accepted by Resend. |
| `SMTP_HOST`, `SMTP_PORT` | SMTP server and port when using SMTP delivery. |
| `SMTP_USERNAME`, `SMTP_PASSWORD` | SMTP credentials. Use an app password where the provider requires one. |
| `SMTP_FROM` | Sender address for SMTP (and fallback sender identity). |
| `SECURE_COOKIES` | Set to `true` when serving the application over HTTPS. |
| `SENTIMENT_MODEL` | Optional Hugging Face model identifier for server-side sentiment inference. |

Do not commit `.env`, API keys, SMTP credentials, or other secrets. The browser-based homepage demo does not require server-side PyTorch or Transformers packages.

## Docker

Build and run the application with Docker Compose:

```bash
docker compose up --build
```

Then visit http://localhost:8000. The container exposes port `8000`.

## API and routes

| Route | Method | Description |
|---|---|---|
| `/` | GET | Portfolio homepage |
| `/projects` | GET | Project index with optional tag filter |
| `/projects/{number}` | GET | Project detail page |
| `/api/projects` | GET | Filtered project data as JSON |
| `/theme` | POST | Update the theme preference cookie |
| `/contact` | POST | Validate and deliver a contact message |
| `/api/demo/sentiment` | POST | Optional server-side sentiment inference |
| `/sitemap.xml` | GET | XML sitemap |
| `/robots.txt` | GET | Crawler directives and sitemap location |
| `/feed.xml` | GET | RSS feed |

Example:

```bash
curl "http://127.0.0.1:8000/api/projects?tag=ml"
```

## Tests

Install the test dependencies and run pytest:

```bash
python -m pip install -e ".[test]"
pytest
```

## Deployment

- **Render:** `render.yaml` defines a Docker-based web service. Configure the required environment variables in the Render dashboard, especially `SITE_URL`, `CONTACT_TO`, and the selected email-provider credentials.
- **Vercel:** `vercel.json` configures the project for Vercel's FastAPI runtime. Set `SITE_URL` and the contact/email environment variables in the project settings.
- **Docker-compatible hosts:** Build from the included Dockerfile and provide the environment variables at runtime.

GitHub Pages is not a direct deployment target for this application because it serves static files and does not run the FastAPI backend.

## Notes on the sentiment demo

The interactive homepage demo uses a quantized DistilBERT model in the visitor's browser. Its model download is relatively large (approximately 70 MB), so first-use latency and bandwidth depend on the visitor's connection and device. The optional server-side endpoint is separate and requires the `ml` extra:

```bash
python -m pip install -e ".[ml]"
```

The sentiment result is a model prediction, not a professional assessment of a person's emotional state.

## License

No license file is currently included. Unless a license is added, the repository should be treated as having all rights reserved; do not assume the source is open for reuse.
