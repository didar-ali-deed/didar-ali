from datetime import datetime, timezone
from xml.etree import ElementTree

from portfolio.data import CONTENT_PATH, projects
from portfolio.settings import settings


def test_sitemap_is_valid_canonical_and_deterministic(client):
    response = client.get("/sitemap.xml")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/xml")
    assert response.headers["cache-control"] == "public, max-age=3600"
    root = ElementTree.fromstring(response.content)
    namespace = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    entries = root.findall("sm:url", namespace)
    locations = [entry.findtext("sm:loc", namespaces=namespace) for entry in entries]
    prefix = settings.site_url.rstrip("/")

    assert locations[0:2] == [prefix + "/", prefix + "/projects"]
    assert len(locations) == len(set(locations))
    assert all(location.startswith(prefix) for location in locations)
    assert locations[2:] == [prefix + f"/projects/{project.number}" for project in sorted(projects, key=lambda item: int(item.number))]
    assert len(locations[2:]) == 10
    assert not any(path in location for location in locations for path in ("/api/", "/static/", "/contact", "/docs", "/redoc", "/openapi.json"))
    expected_lastmod = datetime.fromtimestamp(CONTENT_PATH.stat().st_mtime, timezone.utc).date().isoformat()
    assert all(entry.findtext("sm:lastmod", namespaces=namespace) == expected_lastmod for entry in entries)


def test_robots_txt_advertises_sitemap_and_disallows_api(client):
    response = client.get("/robots.txt")

    assert response.status_code == 200
    assert "Allow: /" in response.text
    assert "Disallow: /api/" in response.text
    assert f"Sitemap: {settings.site_url.rstrip('/')}/sitemap.xml" in response.text
