"""About field mapping and idempotent initialization within the existing CMS."""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.cms import PageContent
from app.schemas.about import AboutFields
from app.services.homepage import object_value

# Known fields are merged into existing groups; unrelated keys are never replaced.
ABOUT_BINDINGS = {
    "hero_label": ("about", "heroLabel"),
    "story_label": ("about", "storyLabel"),
    "story_title": ("nameRoots", "title"),
    "story_text": ("nameRoots", "text"),
    "positioning_title": ("positioning", "title"),
    "positioning_text": ("positioning", "text"),
    "mission_title": ("mission", "title"),
    "mission_text": ("mission", "text"),
    "values_label": ("workingApproach", "label"),
    "values_title": ("workingApproach", "title"),
    "credibility_title": ("about", "credibilityTitle"),
    "credibility_text": ("about", "credibilityText"),
    "reviews_title": ("about", "reviewsTitle"),
    "warranty_title": ("warranty", "title"),
    "warranty_text": ("warranty", "text"),
    "projects_title": ("about", "projectsTitle"),
    "projects_empty_title": ("about", "projectsEmptyTitle"),
    "projects_empty_text": ("about", "projectsEmptyText"),
    "projects_link_text": ("about", "projectsLinkText"),
    "cta_title": ("about", "ctaTitle"),
    "cta_text": ("about", "ctaText"),
    "cta_label": ("about", "ctaLabel"),
}
ABOUT_SECTIONS = [
    ("Page Introduction", ["hero_label", "headline", "intro", "body"]),
    ("Company Background and Story", ["story_label", "story_title", "story_text"]),
    (
        "Mission and Positioning",
        ["positioning_title", "positioning_text", "mission_title", "mission_text"],
    ),
    (
        "Values and Working Approach",
        [
            "values_label",
            "values_title",
            "value_1_title",
            "value_1_text",
            "value_2_title",
            "value_2_text",
            "value_3_title",
            "value_3_text",
        ],
    ),
    ("Professional Background", ["credibility_title", "credibility_text"]),
    ("Shared Reviews", ["reviews_title"]),
    ("Shared Warranty and Support (Home, About, Process)", ["warranty_title", "warranty_text"]),
    (
        "Featured Projects",
        ["projects_title", "projects_empty_title", "projects_empty_text", "projects_link_text"],
    ),
    ("Contact Invitation", ["cta_title", "cta_text", "cta_label"]),
    ("Search Metadata (optional)", ["seo_title", "seo_description"]),
]


def about_editor_values(page: PageContent | None) -> dict:
    values = AboutFields().model_dump()
    if page is None:
        return values
    structured = object_value(page.structured_data)
    for field in ("headline", "intro", "body", "seo_title", "seo_description"):
        values[field] = getattr(page, field)
    for field, (group, key) in ABOUT_BINDINGS.items():
        content = object_value(structured.get(group))
        if key in content:
            values[field] = content[key]
    items = object_value(structured.get("workingApproach")).get("items", [])
    for index, item in enumerate(items[:3] if isinstance(items, list) else [], 1):
        for key in ("title", "text"):
            values[f"value_{index}_{key}"] = object_value(item).get(key, "")
    return values


def apply_about_fields(page: PageContent, fields: AboutFields) -> None:
    structured = dict(object_value(page.structured_data))
    for field, (group, key) in ABOUT_BINDINGS.items():
        content = dict(object_value(structured.get(group)))
        content[key] = getattr(fields, field)
        structured[group] = content
    working = dict(object_value(structured.get("workingApproach")))
    previous = working.get("items", [])
    previous = previous if isinstance(previous, list) else []
    items = []
    for index in range(3):
        item = dict(object_value(previous[index])) if index < len(previous) else {}
        item.update(
            title=getattr(fields, f"value_{index + 1}_title"),
            text=getattr(fields, f"value_{index + 1}_text"),
        )
        items.append(item)
    working["items"] = items + previous[3:]
    structured["workingApproach"] = working
    for field in ("headline", "intro", "body", "seo_title", "seo_description"):
        setattr(page, field, getattr(fields, field))
    page.structured_data = structured


def ensure_about_page(db: Session) -> tuple[PageContent, bool]:
    """Insert neutral published copy only when absent; never republish or alter an existing page."""
    page = db.scalar(select(PageContent).where(PageContent.page_key == "about"))
    if page is not None:
        return page, False
    try:
        with db.begin_nested():
            page = PageContent(page_key="about", published=True)
            apply_about_fields(page, AboutFields())
            db.add(page)
            db.flush()
        return page, True
    except IntegrityError:
        page = db.scalar(select(PageContent).where(PageContent.page_key == "about"))
        if page is None:
            raise
        return page, False
