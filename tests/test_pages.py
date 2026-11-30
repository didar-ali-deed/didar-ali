from portfolio.data import projects


def test_home_renders_portfolio_and_assets(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Didar Ali" in response.text
    assert "Selected Work" in response.text
    assert "/static/assets/profile/portrait.webp" in response.text


def test_home_security_policy_and_htmx_config_support_external_styles(client):
    response = client.get("/")
    csp = response.headers["content-security-policy"]

    assert "style-src 'self';" in csp
    assert "unsafe-inline" not in csp
    assert 'content=\'{"includeIndicatorStyles":false}\'' in response.text
    assert response.text.index('name="htmx-config"') < response.text.index("htmx-2.0.4.min.js")
    assert response.headers["permissions-policy"] == "camera=(), microphone=(), geolocation=(), payment=(), usb=()"


def test_theme_is_stored_in_cookie_and_rendered(client):
    response = client.post("/theme", data={"csrf_token": client.cookies["csrf_token"], "theme": "light"}, follow_redirects=False)
    assert response.status_code == 303
    assert "theme=light" in response.headers["set-cookie"]
    client.cookies.set("theme", "light")
    page = client.get("/")
    assert '<html lang="en" class="light"' in page.text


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
