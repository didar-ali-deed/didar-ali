import os
from pathlib import Path
import re
import secrets
import smtplib
from datetime import datetime

from fastapi import Depends, FastAPI, Form, HTTPException, Request
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from portfolio.assets import asset_url, asset_variant_url, static_url, static_version
from portfolio.data import (
    PROJECT_FILTERS, certifications, education, experience, filtered_projects,
    get_project_by_identifier, nav_items, profile, publication, projects, skill_groups,
)
from portfolio.services.contact import send_contact_message
from portfolio.services.feeds import rss_xml, sitemap_xml
from portfolio.services.ml_demo import predict_sentiment
from portfolio.security import enforce_rate_limit, new_csrf_token, require_csrf
from portfolio.settings import settings

ROOT = Path(__file__).parent
app = FastAPI(title="Didar Ali Portfolio", version="1.0.0")
if not os.getenv("VERCEL"):
    # Vercel's edge proxy handles Brotli/Gzip compression; compress locally when running uvicorn directly.
    app.add_middleware(GZipMiddleware, minimum_size=500)
app.mount("/static", StaticFiles(directory=ROOT / "portfolio/static"), name="static")
templates = Jinja2Templates(directory=ROOT / "portfolio/templates")
templates.env.filters["asset"] = asset_url
templates.env.filters["asset_variant"] = asset_variant_url
templates.env.globals["url_for"] = app.url_path_for
templates.env.globals["static_url"] = static_url
templates.env.globals["css_version"] = static_version("css/global.min.css")


@app.middleware("http")
async def security_headers(request: Request, call_next):
    issue_csrf_cookie = False
    csp_nonce = secrets.token_urlsafe(16)
    request.state.csp_nonce = csp_nonce
    # These pages include POST forms; create their shared token before rendering.
    page_path = request.url.path
    if request.method == "GET" and not (
        page_path.startswith("/static/")
        or page_path in {
            "/api/projects", "/robots.txt", "/sitemap.xml", "/feed.xml",
            "/googlef2d797e53aa5a1b2.html",
        }
    ):
        csrf_token = request.cookies.get("csrf_token", "")
        if not csrf_token or len(csrf_token) < 32:
            csrf_token = new_csrf_token()
            issue_csrf_cookie = True
        request.state.csrf_token = csrf_token

    response = await call_next(request)
    if issue_csrf_cookie:
        response.set_cookie(
            "csrf_token", csrf_token, max_age=60 * 60 * 2, path="/",
            secure=settings.secure_cookies, httponly=True, samesite="strict",
        )

    csp_directives = [
        "default-src 'self'",
        f"script-src 'nonce-{csp_nonce}' 'strict-dynamic' 'wasm-unsafe-eval'",
        "connect-src 'self' https://huggingface.co https://*.huggingface.co https://*.hf.co",
        "worker-src 'self' blob:",
        "img-src 'self' data: blob:",
        "font-src 'self' data:",
        "style-src 'self'",
        "object-src 'none'",
        "base-uri 'self'",
        "form-action 'self'",
        "frame-ancestors 'none'",
    ]
    if settings.secure_cookies:
        csp_directives.append("upgrade-insecure-requests")

    response.headers.setdefault("Content-Security-Policy", "; ".join(csp_directives))
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=(), usb=()")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Cross-Origin-Opener-Policy", "same-origin")
    response.headers.setdefault("Cross-Origin-Resource-Policy", "same-origin")
    if settings.secure_cookies:
        response.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains; preload")
    if request.url.path.startswith("/static/"):
        if request.query_params.get("v"):
            response.headers.setdefault("Cache-Control", "public, max-age=31536000, immutable")
        else:
            response.headers.setdefault("Cache-Control", "public, max-age=86400, stale-while-revalidate=604800")
    return response


def theme_context(request: Request) -> str:
    saved_theme = request.cookies.get("theme")
    return saved_theme if saved_theme in {"light", "dark"} else "system"


def page_context(request: Request, **extra):
    return {
        "request": request, "theme": theme_context(request), "profile": profile,
        "nav_items": nav_items, "experience": experience, "projects": projects,
        "skill_groups": skill_groups, "education": education,
        "certifications": certifications, "publication": publication,
        "project_filters": PROJECT_FILTERS, "site_url": settings.site_url.rstrip("/"),
        "csrf_token": getattr(request.state, "csrf_token", ""),
        "csp_nonce": getattr(request.state, "csp_nonce", ""),
        "project_counts": {label: len(filtered_projects(None if label == "All work" else label)) for label in PROJECT_FILTERS},
        "featured_mode": False,
        "filtered_projects": projects,
        "selected_tag": "All work",
        "now_year": datetime.now().year,
        **extra,
    }


@app.get("/", response_class=HTMLResponse, name="home")
def home(request: Request, sent: bool | None = None):
    contact_notice = None
    if sent is True:
        contact_notice = "Message sent. I will reply to your email soon."
    elif sent is False:
        contact_notice = "Message could not be sent. Please use the email link or contact form again."
    featured_ids = profile.get("featuredProjects", [])
    featured_projects = [project for project in projects if project.number in featured_ids]
    featured_projects.sort(key=lambda project: featured_ids.index(project.number))
    return templates.TemplateResponse(
        request, "index.html",
        page_context(request, contact_notice=contact_notice, filtered_projects=featured_projects, featured_mode=True),
    )


@app.get("/projects", response_class=HTMLResponse, name="projects_page")
def projects_page(request: Request, tag: str | None = None):
    aliases = {"all": None, "ml": "Artificial Intelligence and Machine Learning", "ai": "Artificial Intelligence and Machine Learning", "ai/ml engineering": "Artificial Intelligence and Machine Learning", "data": "Data Analysis", "data-eng": "Data Engineering", "python": "Python Development"}
    selected = aliases.get((tag or "").lower(), tag)
    matches = filtered_projects(selected)
    context = page_context(request, filtered_projects=matches, selected_tag=selected or "All work")
    if request.headers.get("HX-Request") == "true":
        return templates.TemplateResponse(request, "partials/project_grid.html", context)
    return templates.TemplateResponse(request, "projects.html", context)


@app.exception_handler(404)
async def not_found_handler(request: Request, exc: Exception):
    return templates.TemplateResponse(request, "404.html", page_context(request), status_code=404)


@app.get("/projects/{number}", response_class=HTMLResponse)
def project_detail(request: Request, number: str):
    project = get_project_by_identifier(number)
    if project is None:
        return templates.TemplateResponse(request, "404.html", page_context(request), status_code=404)
    # Find previous and next projects based on dynamic order
    current_idx = projects.index(project)
    prev_project = projects[current_idx - 1] if current_idx > 0 else None
    next_project = projects[current_idx + 1] if current_idx < len(projects) - 1 else None
    return templates.TemplateResponse(
        request,
        "project_detail.html",
        page_context(request, project=project, prev_project=prev_project, next_project=next_project),
    )


@app.get("/api/projects")
def projects_api(tag: str | None = None):
    aliases = {"ml": "Artificial Intelligence and Machine Learning", "ai": "Artificial Intelligence and Machine Learning", "ai/ml engineering": "Artificial Intelligence and Machine Learning", "data": "Data Analysis", "data-eng": "Data Engineering", "python": "Python Development", "all": None}
    selected = aliases.get((tag or "").lower(), tag)
    results = filtered_projects(selected)
    return {"count": len(results), "projects": [item.model_dump() for item in results]}


@app.post("/theme", dependencies=[Depends(require_csrf)])
def set_theme(theme: str = Form(...)):
    value = "light" if theme == "light" else "dark"
    response = RedirectResponse("/", status_code=303)
    response.set_cookie("theme", value, max_age=60 * 60 * 24 * 365, httponly=True, samesite="lax", secure=settings.secure_cookies)
    return response


@app.post("/contact", response_class=HTMLResponse, dependencies=[Depends(require_csrf)])
def contact(
    request: Request,
    name: str = Form(""), email: str = Form(""), message: str = Form(""),
    contact_reference_6b0c: str = Form(""),
):
    try:
        enforce_rate_limit(request, bucket="contact", limit=5, window_seconds=60 * 60)
    except HTTPException as exc:
        if request.headers.get("HX-Request") == "true":
            return templates.TemplateResponse(
                request, "partials/contact_status.html",
                {"status_message": exc.detail, "status_ok": False}, status_code=exc.status_code,
                headers=exc.headers,
            )
        return HTMLResponse(str(exc.detail), status_code=exc.status_code, headers=exc.headers)
    if contact_reference_6b0c.strip():
        message_text, ok = "Your message was not sent. Please retry or use the email link above.", False
    else:
        name, email, message = name.strip()[:100], email.strip()[:254], message.strip()[:5000]
        if not name or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email) or not message:
            message_text, ok = "Enter your name, a valid email, and a message.", False
        else:
            try:
                send_contact_message(name, email, message)
                message_text, ok = "Message sent. I will reply to your email soon.", True
            except RuntimeError:
                message_text, ok = "Contact email is not configured on this deployment. Please use the email link.", False
            except (OSError, smtplib.SMTPException):
                message_text, ok = "Email delivery failed. Please use the email link above.", False
    if request.headers.get("HX-Request") == "true":
        return templates.TemplateResponse(request, "partials/contact_status.html", {"status_message": message_text, "status_ok": ok})
    return RedirectResponse("/?sent=" + ("1" if ok else "0") + "#contact", status_code=303)


@app.post("/api/demo/sentiment", dependencies=[Depends(require_csrf)])
def sentiment_demo(request: Request, text: str = Form(...)):
    enforce_rate_limit(request, bucket="sentiment", limit=10, window_seconds=60)
    clean = text.strip()
    if not clean or len(clean) > 2000:
        result = {"error": "Enter text between 1 and 2,000 characters."}
        if request.headers.get("HX-Request") == "true":
            return HTMLResponse(f'<p class="form-status">{result["error"]}</p>')
        return JSONResponse(result, status_code=422)
    try:
        result = predict_sentiment(clean)
    except RuntimeError as exc:
        result = {"error": str(exc)}
    except Exception:
        result = {"error": "The sentiment model could not be loaded."}
    if request.headers.get("HX-Request") == "true":
        if "error" in result:
            return templates.TemplateResponse(request, "partials/demo_result.html", {"error": result["error"]})
        return templates.TemplateResponse(request, "partials/demo_result.html", {"prediction": result})
    if "error" in result:
        return JSONResponse(result, status_code=503)
    return result


@app.get("/sitemap.xml", include_in_schema=False)
def sitemap():
    return Response(sitemap_xml(), media_type="application/xml", headers={"Cache-Control": "public, max-age=3600"})


@app.get("/feed.xml")
def feed():
    return Response(rss_xml(), media_type="application/rss+xml")


@app.get("/robots.txt", response_class=Response, include_in_schema=False)
def robots():
    return Response("User-agent: *\nAllow: /\nDisallow: /api/\nSitemap: " + settings.site_url.rstrip("/") + "/sitemap.xml\n", media_type="text/plain")


@app.get("/googlef2d797e53aa5a1b2.html")
def google_verification():
    return FileResponse(ROOT / "portfolio/static/assets/googlef2d797e53aa5a1b2.html", media_type="text/html")
