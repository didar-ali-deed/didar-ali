import logging
import os
from datetime import datetime, timezone
from xml.etree.ElementTree import Element, SubElement, tostring

from portfolio.data import projects
from portfolio.settings import settings

logger = logging.getLogger(__name__)
# Update this date when the public page or project content materially changes.
SITEMAP_LASTMOD = "2026-11-28"


def sitemap_xml() -> bytes:
    site_url = settings.site_url.rstrip("/")
    if os.getenv("VERCEL") and "localhost" in site_url.lower():
        logger.warning("Sitemap site_url contains localhost on Vercel: %s", site_url)

    root = Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    paths = ("/", "/projects", *(f"/projects/{project.number}" for project in sorted(projects, key=lambda item: int(item.number))))
    for path in paths:
        url = SubElement(root, "url")
        SubElement(url, "loc").text = site_url + path
        SubElement(url, "lastmod").text = SITEMAP_LASTMOD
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
