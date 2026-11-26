from portfolio.settings import _default_site_url


def test_site_url_prefers_explicit_configuration(monkeypatch):
    monkeypatch.setenv("SITE_URL", "https://portfolio.example/")
    monkeypatch.setenv("VERCEL_PROJECT_PRODUCTION_URL", "didar-ali.vercel.app")
    assert _default_site_url() == "https://portfolio.example"


def test_site_url_uses_vercel_domain_when_site_url_is_missing(monkeypatch):
    monkeypatch.delenv("SITE_URL", raising=False)
    monkeypatch.setenv("VERCEL_PROJECT_PRODUCTION_URL", "didar-ali.vercel.app")
    assert _default_site_url() == "https://didar-ali.vercel.app"


def test_site_url_uses_localhost_outside_vercel(monkeypatch):
    monkeypatch.delenv("SITE_URL", raising=False)
    monkeypatch.delenv("VERCEL_PROJECT_PRODUCTION_URL", raising=False)
    assert _default_site_url() == "http://localhost:8000"
