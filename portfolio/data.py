import json
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict


class ContentModel(BaseModel):
    model_config = ConfigDict(extra="allow")


class Project(ContentModel):
    number: str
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
profile = content.profile
experience = content.experience
projects = content.projects
skill_groups = content.skillGroups
education = content.education
certifications = content.certifications
publication = content.publication
nav_items = content.navItems
PROJECT_FILTERS = ["All work", "Data Analysis", "Data Engineering", "AI/ML Engineering", "Python Development"]


def filtered_projects(tag: str | None = None) -> list[Project]:
    if not tag or tag == "all":
        return projects
    return [project for project in projects if tag in project.disciplines or tag in project.tags]
