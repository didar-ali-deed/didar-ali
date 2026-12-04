def test_sitemap_is_xml(client):
    sitemap = client.get("/sitemap.xml")
    assert sitemap.status_code == 200
    assert "application/xml" in sitemap.headers["content-type"]
    assert "<urlset" in sitemap.text
