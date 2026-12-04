import logging
import os
from xml.etree.ElementTree import Element, SubElement, tostring

from portfolio.data import projects
from portfolio.settings import settings

logger = logging.getLogger(__name__)


def sitemap_xml() -> bytes:
    site_url = settings.site_url.rstrip("/")
    if os.getenv("VERCEL") and "localhost" in site_url.lower():
        logger.warning("Sitemap site_url contains localhost on Vercel: %s", site_url)

    root = Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    paths = ("/", "/projects", *(f"/projects/{project.number}" for project in sorted(projects, key=lambda item: int(item.number))))
    for path in paths:
        url = SubElement(root, "url")
        SubElement(url, "loc").text = site_url + path
    return tostring(root, encoding="utf-8", xml_declaration=True)
