def test_sitemap_and_rss_are_xml(client):
    sitemap = client.get("/sitemap.xml")
    feed = client.get("/feed.xml")
    assert sitemap.status_code == 200
    assert "application/xml" in sitemap.headers["content-type"]
    assert "<urlset" in sitemap.text
    assert feed.status_code == 200
    assert "application/rss+xml" in feed.headers["content-type"]
    assert "<rss" in feed.text
    assert "NYC Taxi Pulse" in feed.text
