# Didar Ali — Developer Portfolio

A server-rendered personal portfolio built with **FastAPI, Jinja2, and HTMX**. It presents selected work across data engineering, analytics, applied machine learning, and Python development, with project detail pages, downloadable CVs, a contact form, and an optional interactive sentiment-analysis demo.

- **Live portfolio:** https://didar-ali.vercel.app
- **GitHub:** https://github.com/didar-ali-deed
- **LinkedIn:** https://linkedin.com/in/didar-ali-deed

## What it includes

- **Server-rendered pages:** FastAPI routes and Jinja2 templates for the homepage, project index, and individual project pages.
- **Structured portfolio content:** Projects, experience, education, skills, certifications, and profile details are maintained in `portfolio/content.json` and validated with Pydantic at application startup.
- **Progressive project filtering:** Self-hosted HTMX 2.0.4 updates project results without a full-page reload; normal links remain available as a fallback.
- **Appearance:** A permanent dark theme with a desktop 45/55 split layout: a sticky introduction and section navigation on the left, with the portrait, projects, and portfolio sections on the right. The layout stacks cleanly on smaller screens.
- **Interface design:** Near-black and charcoal surfaces, orange accents, editorial headings, fine borders, restrained gradients, responsive project previews, and reduced-motion-aware transitions. The font stack prefers Space Grotesk and Inter when installed locally, then falls back to system fonts.
- **Contact form:** Input validation, CSRF protection, an IP-based submission limit, and email delivery through Resend or SMTP.
- **Browser-based sentiment demo:** A compact TinyBERT SST-2 model runs client-side through Transformers.js. Its ONNX weights are about 18 MB, downloaded only when the visitor first runs the demo; text stays in the browser.
- **Security defaults:** Production requires an HTTPS `SITE_URL`; POST forms validate a CSRF token; responses include CSP and standard security headers.
- **Optional server-side inference endpoint:** `POST /api/demo/sentiment`, enabled when the optional ML dependencies are installed.
- **Search and discovery:** XML sitemap, RSS feed, robots.txt, canonical URLs, Open Graph metadata, and JSON-LD structured data.

## Tech stack

| Area | Technologies |
|---|---|
| Backend | Python 3.11+, FastAPI, Uvicorn |
| Templates and interactions | Jinja2, HTMX |
| Data validation | Pydantic |
| Frontend | HTML, CSS, JavaScript |
| Machine learning demo | Transformers.js, ONNX Runtime Web, TinyBERT SST-2 |
| Optional server-side ML | Transformers, PyTorch, configurable DistilBERT |
| Email | Resend API or SMTP |
| Deployment | Render (native Python runtime), Vercel |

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
│       ├── assets/       # Profile, project, certificate, and resume files used by the portfolio
│       ├── css/          # Design tokens, global styles, components, and split-screen layout
│       ├── js/           # Navigation, HTMX, and the interactive sentiment demo
│       └── vendors/      # Self-hosted sentiment inference runtime
├── tests/
├── .env.example
├── .python-version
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
| `SITE_URL` | Canonical origin. Use `http://localhost:8000` locally and set the public HTTPS origin in production. Production startup fails if it is missing or invalid. |
| `CONTACT_TO` | Destination email address for contact submissions. |
| `RESEND_API_KEY` | Optional Resend API key. When configured, Resend takes precedence over SMTP. |
| `CONTACT_FROM` | Sender identity accepted by Resend. |
| `SMTP_HOST`, `SMTP_PORT` | SMTP server and port when using SMTP delivery on a host that permits outbound SMTP. |
| `SMTP_USERNAME`, `SMTP_PASSWORD` | SMTP credentials. Use an app password where the provider requires one. |
| `SMTP_FROM` | Sender address for SMTP (and fallback sender identity). |
| `SECURE_COOKIES` | Forced on in production; configurable for local HTTPS development. |
| `SENTIMENT_MODEL` | Optional Hugging Face model identifier for server-side sentiment inference. |

Do not commit `.env`, API keys, SMTP credentials, or other secrets. The browser-based homepage demo does not require server-side PyTorch or Transformers packages.

## API and routes

| Route | Method | Description |
|---|---|---|
| `/` | GET | Portfolio homepage |
| `/projects` | GET | Project index with optional tag filter |
| `/projects/{number}` | GET | Project detail page |
| `/api/projects` | GET | Filtered project data as JSON |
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

### Render (native Python)

The included `render.yaml` configures a native Python web service on Render's Free plan.

- **Build command:** `pip install -r requirements.txt`
- **Start command:** `uvicorn app:app --host 0.0.0.0 --port $PORT`
- **Health check:** `/`
- **Python version:** Read from `.python-version`.

Set the required environment variables in the Render dashboard, especially `SITE_URL` (your Render HTTPS URL) and `CONTACT_TO`. Configure `RESEND_API_KEY` and `CONTACT_FROM` if you want the contact form to send email through Resend. Render Free web services spin down after 15 minutes without inbound traffic and can take about a minute to wake up. Free instances are suitable for demos and hobby projects, not always-on production hosting.

Render Free web services block outbound SMTP ports commonly used by SMTP providers (465 and 587). Use the Resend API over HTTPS for contact-form email on Render Free.

### Vercel

`vercel.json` configures the project for Vercel's FastAPI runtime. Set `SITE_URL` and the contact/email environment variables in the project settings.

GitHub Pages is not a direct deployment target for this application because it serves static files and does not run the FastAPI backend.

The contact endpoint is limited to 5 submissions per hour per client IP; the optional sentiment API is limited to 10 requests per minute. The limiter is process-local, so deployments that run multiple instances should also apply a shared store or edge firewall rule.

## Notes on the sentiment demo

The homepage demo downloads the [TinyBERT SST-2 model](https://huggingface.co/JustMon1kAa/bert-tiny-sst2-homework) in the visitor's browser. Its ONNX weights are about 17.6 MB, plus tokenizer and model metadata, reducing the initial model download from roughly 70 MB. The pinned model revision is configured in `portfolio/static/js/sentiment-demo.js`. The optional server-side endpoint is separate, uses `SENTIMENT_MODEL`, and requires the `ml` extra:

```bash
python -m pip install -e ".[ml]"
```

The model card reports 76.4% accuracy on SST-2 validation data and describes TinyBERT as an educational experiment for short English movie reviews. The sentiment result is a model prediction, not a professional assessment of a person's emotional state.

## License

No license file is currently included. Unless a license is added, the repository should be treated as having all rights reserved; do not assume the source is open for reuse.
