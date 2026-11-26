from datetime import datetime, timezone
from xml.etree.ElementTree import Element, SubElement, tostring

from portfolio.data import projects
from portfolio.settings import settings


def sitemap_xml() -> bytes:
    root = Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for path in ("/", "/projects", *(f"/projects/{project.number}" for project in projects)):
        url = SubElement(root, "url")
        SubElement(url, "loc").text = settings.site_url.rstrip("/") + path
    return tostring(root, encoding="utf-8", xml_declaration=True)


def rss_xml() -> bytes:
    root = Element("rss", version="2.0")
    channel = SubElement(root, "channel")
    SubElement(channel, "title").text = "Didar Ali — Projects"
    SubElement(channel, "link").text = settings.site_url.rstrip("/") + "/projects"
    SubElement(channel, "description").text = "Selected portfolio projects"
    SubElement(channel, "lastBuildDate").text = datetime.now(timezone.utc).strftime("%a, %d %b %Y %H:%M:%S +0000")
    for project in projects:
        item = SubElement(channel, "item")
        SubElement(item, "title").text = project.title
        SubElement(item, "link").text = settings.site_url.rstrip("/") + "/projects"
        SubElement(item, "description").text = project.description
        SubElement(item, "guid", isPermaLink="false").text = f"project-{project.number}"
    return tostring(root, encoding="utf-8", xml_declaration=True)
