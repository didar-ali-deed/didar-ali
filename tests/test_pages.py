import re

from portfolio.data import profile, projects, skill_groups


def test_home_renders_portfolio_and_assets(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Didar Ali" in response.text
    assert "<title>Didar Ali — Artificial Intelligence and Machine Learning Engineer, Data Engineer, Python Developer, and Data Analyst</title>" in response.text
    assert "Selected Work" in response.text
    assert "/static/assets/profile/portrait.webp" in response.text


def test_profile_uses_broad_role_and_full_terms_in_headings(client):
    response = client.get("/")
    assert "Artificial Intelligence and Machine Learning Engineer · Data Engineer · Python Developer · Data Analyst" in response.text
    assert '"jobTitle": "Artificial Intelligence and Machine Learning Engineer, Data Engineer, Python Developer, and Data Analyst"' in response.text
    headings = re.findall(r"<h[1-6][^>]*>(.*?)</h[1-6]>", response.text, flags=re.S)
    visible = " ".join(re.sub(r"<[^>]+>", " ", heading) for heading in headings)
    assert not re.search(r"\b(?:AI/ML|AI|ML|NLP|BI)\b", visible, flags=re.I)
    assert "Engineering Experience" in visible


def test_home_security_policy_and_htmx_config_support_self_hosted_styles(client):
    response = client.get("/")
    csp = response.headers["content-security-policy"]

    assert "style-src 'self';" in csp
    assert "font-src 'self' data:;" in csp
    assert "https://cdn.jsdelivr.net" not in csp
    assert 'inter-latin.woff2' in response.text
    assert "unsafe-inline" not in csp
    assert 'content=\'{"includeIndicatorStyles":false}\'' in response.text
    assert response.text.index('name="htmx-config"') < response.text.index("htmx-2.0.4.min.js")
    assert response.headers["permissions-policy"] == "camera=(), microphone=(), geolocation=(), payment=(), usb=()"


def test_home_section_headings_have_no_numbers_and_contact_uses_shared_heading(client):
    from pathlib import Path

    response = client.get("/")
    labels = re.findall(r'<p class="eyebrow section-name">([^<]+)</p>', response.text)

    assert labels == [
        "Experience",
        "Projects",
        "Education & Learning",
        "Skills & Tools",
        "Interactive Demo",
        "Contact",
    ]
    assert response.text.index('<h1 class="hero-title"') < response.text.index(
        '<p class="hero-identification">'
    )
    assert 'class="section-heading">\n          <p class="eyebrow section-name">Contact</p>\n          <h2>Let\'s Work Together</h2>' in response.text
    assert "<span>03</span> Projects" not in client.get("/projects").text

    css = Path("portfolio/static/css/global.css").read_text(encoding="utf-8")
    components = Path("portfolio/static/css/components.css").read_text(encoding="utf-8")
    assert not re.search(r"\border\s*:", components)
    assert ".hero-layout {" in components and "grid-template-columns: minmax(0, 1.15fr)" in components
    assert "grid-template-columns: minmax(0, 1fr);" in components
    assert "#contact h2" not in css
    assert ".section-heading > h2" in components


def test_not_found_page_has_no_theme_switcher(client):
    page = client.get("/not-a-real-page")
    assert page.status_code == 404
    assert "/theme" not in page.text
    assert "data-theme-toggle" not in page.text


def test_project_filter_supports_query_and_htmx(client):
    response = client.get("/projects?tag=ml")
    assert response.status_code == 200
    assert "Sentiment Analysis Lab" in response.text
    assert "NovaCart E-Commerce Analytics" not in response.text
    partial = client.get("/projects?tag=python", headers={"HX-Request": "true"})
    assert "project-grid" in partial.text
    assert "project-browser" in partial.text
    assert 'aria-current="page" href="/projects?tag=python"' in partial.text


def test_project_detail_and_unknown_project(client):
    first = projects[0]
    assert client.get(f"/projects/{first.number}").status_code == 200
    assert client.get("/projects/missing").status_code == 404


def test_pages_have_no_inline_styles_or_scripts(client):
    for path in ("/", "/projects", f"/projects/{projects[0].number}", "/projects/missing"):
        response = client.get(path)
        assert "style=" not in response.text
        assert "<style" not in response.text.lower()
        inline_scripts = [
            tag for tag in re.findall(r"<script\b[^>]*>", response.text, flags=re.IGNORECASE)
            if "src=" not in tag.lower() and 'type="application/ld+json"' not in tag.lower()
        ]
        assert inline_scripts == []


def test_security_headers_caching_and_accessibility_guards(client):
    home = client.get("/")
    assert home.headers["cross-origin-opener-policy"] == "same-origin"
    assert "'strict-dynamic'" in home.headers["content-security-policy"]
    assert "nonce-" in home.headers["content-security-policy"]
    assert 'class="project-grid featured-project-grid"' in home.text
    assert home.text.count('<article class="project-card">') == 3

    css_match = re.search(r'/static/css/global\.min\.css\?v=[a-f0-9]+', home.text)
    assert css_match is not None
    css_resp = client.get(css_match.group(0))
    assert css_resp.status_code == 200
    assert css_resp.headers["cache-control"] == "public, max-age=31536000, immutable"


def test_minified_css_matches_source():
    from pathlib import Path
    from portfolio.assets import minify_css

    src = Path("portfolio/static/css/global.css").read_text(encoding="utf-8")
    minified = Path("portfolio/static/css/global.min.css").read_text(encoding="utf-8")
    assert minified == minify_css(src)


def test_dark_design_tokens_meet_text_contrast_targets():
    from pathlib import Path
    import re

    tokens = Path("portfolio/static/css/tokens.css").read_text(encoding="utf-8")
    values = dict(re.findall(r"--(bg|surface|text|muted|accent|accent-contrast):\s*(#[0-9a-fA-F]{6})", tokens))

    def luminance(color):
        channels = [int(color[index:index + 2], 16) / 255 for index in (1, 3, 5)]
        linear = [value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4 for value in channels]
        return sum(weight * value for weight, value in zip((0.2126, 0.7152, 0.0722), linear))

    def contrast(first, second):
        lighter, darker = sorted((luminance(first), luminance(second)), reverse=True)
        return (lighter + 0.05) / (darker + 0.05)

    assert contrast(values["text"], values["bg"]) >= 4.5
    assert contrast(values["muted"], values["surface"]) >= 4.5
    assert contrast(values["accent"], values["bg"]) >= 4.5
    assert contrast(values["accent-contrast"], values["accent"]) >= 4.5


def test_featured_portfolio_content_is_data_driven(client):
    response = client.get("/")
    assert response.status_code == 200
    assert profile["valueProposition"] in response.text
    assert profile["heroSummary"] in response.text
    assert "Didar_Ali_AI_ML_Engineer_Resume.pdf" in response.text
    assert len(profile["featuredProjects"]) == 3
    assert all(project.outcome for project in projects if project.number in profile["featuredProjects"])
    assert {group["label"] for group in skill_groups} == {
        "Artificial Intelligence and Machine Learning", "Data Engineering", "Python and Backend Development", "Deployment and Engineering Tools"
    }


def test_dark_theme_is_permanent_and_ignores_old_theme_cookie(client):
    from pathlib import Path

    client.cookies.set("theme", "light")
    page = client.get("/")
    assert '<html lang="en" class="dark" data-theme="dark">' in page.text
    assert "/theme" not in page.text
    assert client.post("/theme", data={"theme": "light"}).status_code == 404

    for filename in ("tokens.css", "global.css", "components.css"):
        css = Path("portfolio/static/css", filename).read_text(encoding="utf-8")
        assert "prefers-color-scheme" not in css
        assert ":root.light" not in css
        assert "data-theme=\"light\"" not in css


def test_sentiment_runtime_is_self_hosted(client):
    response = client.get("/")
    assert "cdn.jsdelivr.net" not in response.headers["content-security-policy"]
    script = client.get("/static/js/sentiment-demo.js")
    assert "/static/vendors/transformers/transformers.min.js" in script.text
    runtime = client.get("/static/vendors/transformers/transformers.min.js")
    assert runtime.status_code == 200
    assert runtime.headers["cache-control"].startswith("public")


def test_hero_renders_accessible_resume_selector(client):
    response = client.get("/")
    assert response.status_code == 200
    assert 'class="resume-menu"' in response.text
    assert 'aria-label="Resume variants"' in response.text
    for resume in profile["resumes"]:
        assert resume["label"] in response.text
        assert resume["href"].lstrip("/") in response.text
