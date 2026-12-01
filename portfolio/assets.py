"""Static asset fingerprinting, responsive variant resolution, and CSS minification."""

from __future__ import annotations

from functools import lru_cache
import hashlib
from pathlib import Path
import re

STATIC_DIR = Path(__file__).resolve().parent / "static"


def minify_css(css_text: str) -> str:
    """Minify CSS safely while preserving strings, calc() expressions, and media queries."""
    strings: list[str] = []

    def _stash_string(match: re.Match[str]) -> str:
        strings.append(match.group(0))
        return f"__CSS_STR_{len(strings) - 1}__"

    # Protect quoted strings before stripping comments and whitespace.
    text = re.sub(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'', _stash_string, css_text)
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"\s*([{};,>~])\s*", r"\1", text)
    text = re.sub(r":\s+", ":", text)
    text = re.sub(r"\)\(", ") (", text)
    text = text.replace(";}", "}")
    text = text.strip()

    for idx, original in enumerate(strings):
        text = text.replace(f"__CSS_STR_{idx}__", original)
    return text


@lru_cache(maxsize=256)
def static_version(rel_path: str) -> str:
    """Return a short content hash for a file under portfolio/static."""
    clean = rel_path.lstrip("/")
    target = STATIC_DIR / clean
    if not target.is_file():
        return "1"
    return hashlib.md5(target.read_bytes()).hexdigest()[:10]


def static_url(rel_path: str) -> str:
    """Build a versioned /static URL for long-lived immutable browser caching."""
    clean = rel_path.lstrip("/")
    return f"/static/{clean}?v={static_version(clean)}"


def asset_url(path: str) -> str:
    """Jinja filter converting a content.json asset path into a versioned /static/assets URL."""
    if not path:
        return ""
    return static_url(f"assets/{path.lstrip('/')}")


def asset_variant_url(path: str, width: int) -> str:
    """Resolve a width-suffixed WebP variant (e.g., foo-480.webp) if present, else original."""
    if not path:
        return ""
    clean = path.lstrip("/")
    p = Path(clean)
    candidate_rel = f"assets/{p.with_name(f'{p.stem}-{width}{p.suffix}').as_posix()}"
    if (STATIC_DIR / candidate_rel).is_file():
        return static_url(candidate_rel)
    return asset_url(path)
