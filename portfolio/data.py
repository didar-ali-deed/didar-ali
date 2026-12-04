"""
Data Layer and Dynamic Domain Models for Didar Ali's Portfolio Application.

This module is responsible for:
1. Parsing, validating, and normalizing JSON content from `content.json`.
2. Providing strongly-typed Pydantic schemas for projects, experience, skills, and credentials.
3. Dynamically computing two-digit zero-padded index numbers ('01', '02', ...) for all portfolio items.
4. Auto-generating SEO-friendly alphanumeric URL slugs for projects.
5. Supplying fast multi-identifier lookup helpers (supporting numeric index, slug, or title match).
6. Handling discipline and specialty taxonomy filtering for portfolio project collections.
"""

from __future__ import annotations

import json
import logging
import re
from pathlib import Path
from typing import Any, Final, List, Optional

from pydantic import BaseModel, ConfigDict, Field

logger = logging.getLogger(__name__)


def _slugify(text: str) -> str:
    """
    Generate a clean, deterministic, URL-safe slug from a given display title.
    
    Transforms text by:
    - Lowercasing the string.
    - Stripping special punctuation and symbols.
    - Replacing contiguous whitespace and hyphens with a single hyphen delimiter.
    
    Args:
        text (str): The project name or headline string to convert.
        
    Returns:
        str: A sanitized alphanumeric slug safe for REST API routes and URLs.
    """
    cleaned: str = re.sub(r"[^\w\s-]", "", text.lower())
    return re.sub(r"[-\s]+", "-", cleaned).strip("-")


class ContentModel(BaseModel):
    """
    Base model configuration allowing extra fields for forward compatibility
    when extending schema definitions in `content.json`.
    """
    model_config = ConfigDict(extra="allow", populate_by_name=True)


class ArchitectureStage(ContentModel):
    """Single stage inside a project's system architecture flow."""
    stage: str = Field(..., description="Two-digit stage index")
    title: str = Field(..., description="Short stage title")
    detail: str = Field(..., description="Concise summary of what happens in this stage")


class CaseStudy(ContentModel):
    """Structured engineering case-study sections for project detail pages."""
    problem: str = Field(..., description="Problem being addressed")
    approach: Optional[str] = Field(default=None, description="Technical approach and design decisions")
    contribution: Optional[str] = Field(default=None, description="Legacy summary alias for contribution")
    architecture: List[ArchitectureStage] = Field(default_factory=list, description="Ordered system architecture stages")
    result: str = Field(..., description="Results and measurable outcomes")
    caveat: Optional[str] = Field(default=None, description="Dataset scope, publication note, or non-clinical disclaimer")


class Project(ContentModel):
    """
    Structured domain model representing a portfolio project showcase item.
    
    Attributes:
        number (str): Two-digit zero-padded index (e.g., '01', '08') assigned sequentially.
        slug (str): Unique URL-friendly slug identifier for clean routing.
        title (str): Display title of the project.
        type (str): High-level category or architectural classification (e.g. 'Data Engineering · Machine Learning').
        description (str): Executive summary of the problem and engineering solution.
        image (Optional[str]): Asset path to the optimized card thumbnail image.
        fullImage (Optional[str]): Asset path to the expanded modal or detail view image.
        fullImageWidth (Optional[int]): Intrinsic width in pixels for layout stability and CLS reduction.
        fullImageHeight (Optional[int]): Intrinsic height in pixels.
        impact (str): Quantified engineering outcomes, metrics, or revenue scale.
        tags (List[str]): Technology stack, frameworks, and programming languages.
        bullets (List[str]): In-depth implementation breakdown, architectural accomplishments, and methodology.
        disciplines (List[str]): Filter tags aligned with professional competencies (e.g. 'Data Engineering').
    """
    number: str = Field(default="", description="Auto-assigned sequential two-digit string")
    slug: str = Field(default="", description="Sanitized URL slug for routing")
    title: str = Field(..., description="Project headline title")
    type: str = Field(..., description="Engineering domain category")
    description: str = Field(..., description="Project summary description")
    metaDescription: Optional[str] = Field(default=None, description="Concise search and social description")
    image: Optional[str] = Field(default=None, description="Relative static path to project card image")
    fullImage: Optional[str] = Field(default=None, description="Relative static path to detail preview image")
    fullImageWidth: Optional[int] = Field(default=None, description="Width of the full image in pixels")
    fullImageHeight: Optional[int] = Field(default=None, description="Height of the full image in pixels")
    impact: str = Field(..., description="High-level impact statement")
    outcome: Optional[str] = Field(default=None, description="One-line project outcome for featured cards")
    tags: List[str] = Field(default_factory=list, description="Associated technology keywords")
    bullets: List[str] = Field(default_factory=list, description="Bullet points detailing engineering accomplishments")
    disciplines: List[str] = Field(default_factory=list, description="Discipline taxonomy used for filtering")
    caseStudy: Optional[CaseStudy] = Field(default=None, description="Structured case study sections")
    metrics: List[str] = Field(default_factory=list, description="Highlight metrics")
    repository: Optional[str] = Field(default=None, description="Source repository URL")
    demo: Optional[str] = Field(default=None, description="Live demo URL")
    demoNote: Optional[str] = Field(default=None, description="Operational note for live demo")
    imageLabel: Optional[str] = Field(default=None, description="Caption or badge label for project preview")


class Content(ContentModel):
    """
    Complete root schema representing all deserialized content from `content.json`.
    """
    profile: dict[str, Any]
    experience: list[dict[str, Any]]
    projects: list[Project]
    skillGroups: list[dict[str, Any]]
    education: list[dict[str, Any]]
    certifications: list[dict[str, Any]]
    publication: dict[str, Any]
    navItems: list[dict[str, str]]


CONTENT_PATH: Final[Path] = Path(__file__).with_name("content.json")

# Deserialize and validate JSON data structure into typed Pydantic models
content: Content = Content.model_validate_json(CONTENT_PATH.read_text(encoding="utf-8"))

# Dynamic auto-indexing: assign zero-padded numbers ('01', '02', ...) sequentially
# based on list order in content.json, compute slug, and prepare lookup cache.
for idx, proj in enumerate(content.projects, 1):
    proj.number = f"{idx:02d}"
    if not proj.slug:
        proj.slug = _slugify(proj.title)

profile: dict[str, Any] = content.profile
experience: list[dict[str, Any]] = content.experience
projects: list[Project] = content.projects
skill_groups: list[dict[str, Any]] = content.skillGroups
education: list[dict[str, Any]] = content.education
certifications: list[dict[str, Any]] = content.certifications
publication: dict[str, Any] = content.publication
nav_items: list[dict[str, str]] = content.navItems

PROJECT_FILTERS: Final[list[str]] = [
    "All work",
    "Data Analysis",
    "Data Engineering",
    "Artificial Intelligence and Machine Learning",
    "Python Development",
]


def get_project_by_identifier(identifier: str) -> Optional[Project]:
    """
    Find and retrieve a project model instance using any valid identifier format.
    
    Supported resolution mechanisms (evaluated in order):
    1. Dynamic two-digit sequence index (e.g., '01', '08').
    2. URL-safe slug representation (e.g., 'cfpb-complaint-intelligence').
    3. Legacy manual numbers or extra identifiers.
    4. Exact slugified title string match.
    
    Args:
        identifier (str): The search key received from URL route parameters or templates.
        
    Returns:
        Optional[Project]: The matching Project instance if resolved; otherwise None.
    """
    key: str = identifier.strip().lower()
    for p in projects:
        if p.number.lower() == key:
            return p
        if p.slug.lower() == key:
            return p
        orig_num: str = str(
            getattr(p, "id", "") or (p.model_extra.get("number", "") if p.model_extra else "")
        ).strip().lower()
        if orig_num and orig_num == key:
            return p
        if _slugify(p.title) == key:
            return p
    return None


def filtered_projects(tag: Optional[str] = None) -> list[Project]:
    """
    Filter the global collection of projects according to a selected specialty discipline or technology tag.
    
    Args:
        tag (Optional[str]): Target discipline filter label (e.g., 'Artificial Intelligence and Machine Learning', 'Data Analysis').
                             If None or 'all', the complete list of projects is returned.
                             
    Returns:
        list[Project]: Filtered sub-collection of project instances matching criteria.
    """
    if not tag or tag.lower() == "all":
        return projects
    return [
        project for project in projects
        if tag in project.disciplines or tag in project.tags
    ]
