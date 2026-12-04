import json
import re

from portfolio.data import profile, projects, skill_groups


def test_home_renders_portfolio_and_assets(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Didar Ali" in response.text
    assert "<title>Didar Ali | Machine Learning Engineer &amp; Python Developer</title>" in response.text
    assert "Selected Work" in response.text
    assert "/static/assets/profile/portrait.webp" in response.text


def test_profile_uses_broad_role_and_full_terms_in_headings(client):
    response = client.get("/")
    assert "Artificial Intelligence and Machine Learning Engineer, Data Engineer, Python Developer, Data Analyst" in response.text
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
    assert 'inter-latin.woff2' not in response.text
    assert "unsafe-inline" not in csp
    assert 'content=\'{"includeIndicatorStyles":false}\'' in response.text
    assert response.text.index('name="htmx-config"') < response.text.index("htmx-2.0.4.min.js")
    assert response.headers["permissions-policy"] == "camera=(), microphone=(), geolocation=(), payment=(), usb=()"


def test_home_section_headings_have_no_numbers_and_contact_uses_shared_heading(client):
    from pathlib import Path

    response = client.get("/")
    labels = re.findall(r'<p class="eyebrow section-name">([^<]+)</p>', response.text)

    assert labels == [
        "About Me",
        "Areas of Expertise",
        "Experience",
        "Projects",
        "Education &amp; Certifications",
        "Education",
        "Certifications",
        "Skills & Tools",
        "Published Research · 2025",
        "Interactive Demo",
        "Contact",
    ]
    assert response.text.index('<h1 class="hero-title"') < response.text.index(
        '<p class="hero-identification">'
    )
    assert 'class="section-heading">\n          <p class="eyebrow section-name">Contact</p>\n          <h2>Let\'s Work Together</h2>' in response.text
    assert "<span>03</span> Projects" not in client.get("/projects").text
    assert 'class="container hero-container"' in response.text
    assert 'class="credentials-columns"' in response.text
    assert 'class="site-header"' in response.text
    assert 'aria-label="My impact in numbers"' not in response.text
    assert "My Impact in Numbers" not in response.text
    assert 'href="#impact"' not in response.text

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
    for project in projects:
        resp = client.get(f"/projects/{project.number}")
        assert resp.status_code == 200
        assert project.title in resp.text
        if project.caseStudy:
            for section_title in (
                "Problem Being Addressed",
                "Technical Approach",
                "System Architecture",
            ):
                assert section_title in resp.text
        for section_title in (
            "Implementation Details",
            "Technology Stack",
            "Results and Measurable Outcomes",
            "Source Code and Live Demonstration",
        ):
            assert section_title in resp.text
        if project.fullImage:
            asset_path = f"/static/assets/{project.fullImage.lstrip('/')}"
            assert asset_path in resp.text
            assert client.get(asset_path).status_code == 200
    assert client.get("/projects/missing").status_code == 404


def test_project_slug_redirects_to_canonical_number(client):
    response = client.get("/projects/ai-health-super-app", follow_redirects=False)
    assert response.status_code == 301
    assert response.headers["location"] == "/projects/06"


def test_indexable_pages_have_unique_metadata_and_valid_json_ld(client):
    from portfolio.settings import settings

    paths = ["/", "/projects", *(f"/projects/{project.number}" for project in projects)]
    titles = []
    descriptions = []
    for path in paths:
        response = client.get(path)
        assert response.status_code == 200
        html = response.text
        title = re.search(r"<title>(.*?)</title>", html, re.S).group(1).strip()
        description = re.search(r'<meta name="description" content="(.*?)">', html, re.S).group(1).strip()
        canonical = re.search(r'<link rel="canonical" href="(.*?)">', html).group(1)
        robots = re.search(r'<meta name="robots" content="(.*?)">', html).group(1)
        canonical_url = settings.site_url.rstrip("/") + path

        assert canonical == canonical_url
        assert f'<meta property="og:url" content="{canonical_url}">' in html
        assert 'name="twitter:image:alt"' in html
        assert "noindex" not in robots
        assert len(re.findall(r"<h1\b", html)) == 1
        assert len(description) <= 160
        titles.append(title)
        descriptions.append(description)

        blocks = re.findall(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', html, re.S)
        assert blocks
        for block in blocks:
            json.loads(block)

    assert len(titles) == len(set(titles))
    assert len(descriptions) == len(set(descriptions))


def test_published_research_metadata_includes_verified_authors_and_doi(client):
    page = client.get("/")
    blocks = re.findall(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', page.text, re.S)
    documents = [json.loads(block) for block in blocks]
    profile_page = next(document for document in documents if document.get("@type") == "ProfilePage")
    article = profile_page["hasPart"]

    assert article["datePublished"] == "2025-09-27"
    assert article["sameAs"] == "https://doi.org/10.21015/vtse.v13i3.2174"
    assert "Muhammad Shahab" in page.text
    assert "Yasir Saleem Afridi" in page.text
    assert "Rehmat Ullah" in page.text
    assert len(article["author"]) == 4


def test_projects_page_navigation_excludes_impact_and_keeps_footer_links(client):
    resp = client.get("/projects")
    assert resp.status_code == 200
    assert 'class="site-header"' in resp.text
    assert 'href="/#projects" aria-current="page"' in resp.text
    assert 'href="/#impact"' not in resp.text
    assert 'class="site-footer"' in resp.text
    assert 'href="/projects"' in resp.text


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
    assert profile["featuredProjects"] == ["01", "03", "04"]
    assert all(project.outcome for project in projects if project.number in profile["featuredProjects"])
    featured_titles = [project.title for project in projects if project.number in profile["featuredProjects"]]
    assert featured_titles == [
        "NYC Taxi Pulse",
        "UCI Retail Observatory",
        "Identity Verification System",
    ]
    for title in featured_titles:
        assert title in response.text

    expected_groups = [
        "Artificial Intelligence and Machine Learning",
        "Data Engineering",
        "Data Analytics and Business Intelligence",
        "Python and Backend Development",
        "Deployment and Engineering Tools",
    ]
    assert [group["label"] for group in skill_groups] == expected_groups
    by_label = {group["label"]: group["items"] for group in skill_groups}
    for analytics_tool in ("Power BI", "DAX", "Power Query"):
        assert analytics_tool in by_label["Data Analytics and Business Intelligence"]
        assert analytics_tool not in by_label["Data Engineering"]
    all_items = [item for group in skill_groups for item in group["items"]]
    assert len(all_items) == len(set(all_items))


def test_color_scheme_follows_system_preference_and_ignores_old_theme_cookie(client):
    from pathlib import Path

    client.cookies.set("theme", "light")
    page = client.get("/")
    assert '<html lang="en">' in page.text
    assert "/theme" not in page.text
    assert client.post("/theme", data={"theme": "light"}).status_code == 404

    for filename in ("tokens.css", "global.css", "components.css"):
        css = Path("portfolio/static/css", filename).read_text(encoding="utf-8")
        assert "prefers-color-scheme" not in css
        assert ":root.light" not in css
        assert "data-theme=\"light\"" not in css
    redesign = Path("portfolio/static/css/redesign.css").read_text(encoding="utf-8")
    assert "@media (prefers-color-scheme: light)" in redesign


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
    assert '<nav class="resume-menu-panel" aria-label="Resume variants">' in response.text
    assert 'role="menu"' not in response.text
    assert 'role="menuitem"' not in response.text
    assert len(profile["resumes"]) == 3
    for resume in profile["resumes"]:
        assert resume["label"] in response.text
        href_path = resume["href"].lstrip("/")
        assert href_path in response.text
        pdf_resp = client.get(f"/static/assets/{href_path}")
        assert pdf_resp.status_code == 200
        assert pdf_resp.headers["content-type"] == "application/pdf"


def test_project_grid_css_uses_maximum_three_columns_without_legacy_overrides():
    from pathlib import Path

    global_css = Path("portfolio/static/css/global.css").read_text(encoding="utf-8")
    components_css = Path("portfolio/static/css/components.css").read_text(encoding="utf-8")
    redesign_css = Path("portfolio/static/css/redesign.css").read_text(encoding="utf-8")
    combined = global_css + "\n" + components_css + "\n" + redesign_css

    assert "#projects .project-grid" not in combined
    assert "repeat(5," not in combined
    assert "repeat(4," not in combined
    assert "nth-child(4n" not in combined
    assert "nth-child(3n" not in combined
    assert "repeat(3, minmax(0, 1fr))" in redesign_css
    assert "repeat(2, minmax(0, 1fr))" in redesign_css
    assert "summary" in global_css and ":focus-visible" in global_css
