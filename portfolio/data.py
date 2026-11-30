import json
import re
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict


def _slugify(text: str) -> str:
    slug = re.sub(r"[^\w\s-]", "", text.lower())
    return re.sub(r"[-\s]+", "-", slug).strip("-")


class ContentModel(BaseModel):
    model_config = ConfigDict(extra="allow")


class Project(ContentModel):
    number: str = ""
    slug: str = ""
    title: str
    type: str
    description: str
    image: str | None = None
    fullImage: str | None = None
    fullImageWidth: int | None = None
    fullImageHeight: int | None = None
    impact: str
    tags: list[str]
    bullets: list[str]
    disciplines: list[str]


class Content(ContentModel):
    profile: dict[str, Any]
    experience: list[dict[str, Any]]
    projects: list[Project]
    skillGroups: list[dict[str, Any]]
    education: list[dict[str, Any]]
    certifications: list[dict[str, Any]]
    publication: dict[str, Any]
    navItems: list[dict[str, str]]


CONTENT_PATH = Path(__file__).with_name("content.json")
content = Content.model_validate_json(CONTENT_PATH.read_text(encoding="utf-8"))

# Dynamic auto-indexing: assign zero-padded numbers ('01', '02', ...) sequentially
# based on their list order, compute slug, and support lookup by id, number or slug.
for idx, proj in enumerate(content.projects, 1):
    proj.number = f"{idx:02d}"
    if not proj.slug:
        proj.slug = _slugify(proj.title)

profile = content.profile
experience = content.experience
projects = content.projects
skill_groups = content.skillGroups
education = content.education
certifications = content.certifications
publication = content.publication
nav_items = content.navItems
PROJECT_FILTERS = ["All work", "Data Analysis", "Data Engineering", "AI/ML Engineering", "Python Development"]


def get_project_by_identifier(identifier: str) -> Project | None:
    """Find a project by auto-indexed number, title slug, original id, or title match."""
    key = identifier.strip().lower()
    for p in projects:
        if p.number.lower() == key:
            return p
        if p.slug.lower() == key:
            return p
        orig_num = str(getattr(p, "id", "") or p.model_extra.get("number", "") if p.model_extra else "").strip().lower()
        if orig_num and orig_num == key:
            return p
        if _slugify(p.title) == key:
            return p
    return None


def filtered_projects(tag: str | None = None) -> list[Project]:
    if not tag or tag == "all":
        return projects
    return [project for project in projects if tag in project.disciplines or tag in project.tags]
