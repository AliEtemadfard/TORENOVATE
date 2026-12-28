"""Homepage defaults and safe public projections; no duplicate content model."""

import hashlib
import json

from pydantic import ValidationError

from app.models.cms import PageContent
from app.schemas.homepage import HomepageReview, safe_link

DEFAULT_HEADLINE = "Premium Build & Renovate"
DEFAULT_INTRO = (
    "Professional Residential General Contracting, Construction & Renovations "
    "Across Toronto and the GTA."
)
DEFAULT_ALT = "Contemporary residential kitchen interior"
DEFAULT_INTRODUCTION = {
    "label": "A connected approach",
    "heading": "General contracting for the renovation as a whole.",
    "description": (
        "TORENOVATE is positioned for homeowners planning complete, coordinated residential "
        "renovation work rather than isolated handyman tasks."
    ),
    "link_text": "About TORENOVATE",
    "link_url": "/about",
}


def object_value(value: object) -> dict:
    return value if isinstance(value, dict) else {}


def page_version(page: PageContent | None) -> str:
    if page is None:
        return "new"
    values = [
        page.headline,
        page.intro,
        page.body,
        page.structured_data,
        page.published,
        page.seo_title,
        page.seo_description,
    ]
    return hashlib.sha256(json.dumps(values, sort_keys=True).encode()).hexdigest()


def review_rows(structured: dict) -> list[dict]:
    values = structured.get("reviews")
    if not isinstance(values, list):
        return []
    return [
        dict(item, id=f"existing-{index}")
        for index, item in enumerate(values)
        if isinstance(item, dict)
    ]


def editor_values(page: PageContent | None) -> dict:
    structured = object_value(page.structured_data if page else None)
    hero = object_value(structured.get("hero"))
    introduction = object_value(structured.get("introduction"))
    profiles = object_value(structured.get("profiles"))
    return {
        "headline": page.headline if page and page.headline else DEFAULT_HEADLINE,
        "intro": page.intro if page else DEFAULT_INTRO,
        "body": page.body if page else "",
        "seo_title": page.seo_title if page else "",
        "seo_description": page.seo_description if page else "",
        "awards_json": json.dumps(structured.get("awards", []), ensure_ascii=False, indent=2),
        "hero_alt": hero.get("alt", DEFAULT_ALT),
        "hero_illustrative": hero.get("illustrative", True) is not False,
        **{key: introduction.get(key, default) for key, default in DEFAULT_INTRODUCTION.items()},
        "googleReviews": profiles.get("googleReviews", ""),
        "homeStars": profiles.get("homeStars", ""),
        "reviews": review_rows(structured),
    }


def public_homepage(structured: dict) -> dict:
    """Never infer review approval or restore removed review/profile data."""
    reviews = []
    for item in (
        structured.get("reviews", []) if isinstance(structured.get("reviews"), list) else []
    ):
        if not isinstance(item, dict) or item.get("approved") is not True:
            continue
        try:
            # Invalid legacy links are omitted without discarding the approved quotation.
            item = dict(item)
            try:
                item["href"] = safe_link(str(item.get("href") or ""))
            except ValueError:
                item["href"] = ""
            review = HomepageReview.model_validate(item)
        except ValidationError:
            continue
        reviews.append(review.model_dump())
    profiles = object_value(structured.get("profiles"))
    clean_profiles = {}
    for name in ("googleReviews", "homeStars"):
        try:
            clean_profiles[name] = safe_link(str(profiles.get(name) or ""))
        except ValueError:
            clean_profiles[name] = ""
    return {**structured, "reviews": reviews, "profiles": clean_profiles}
