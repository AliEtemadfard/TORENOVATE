"""Public read-only API. Only approved (published) content is returned."""

from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import FileResponse
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.core.config import Settings, get_settings
from app.db.session import get_engine
from app.models.cms import PRIMARY_SERVICE_SLUGS, PageContent, Project, ProjectImage, Service
from app.schemas.page import ProcessStage
from app.services.homepage import object_value, public_homepage
from app.services.media import IMAGE_MEDIA_TYPES

router = APIRouter(tags=["Public content"])


def session_dep():
    with Session(get_engine()) as session:
        yield session


def lines(raw: str) -> list[str]:
    return [line.strip() for line in (raw or "").splitlines() if line.strip()]


def scope_groups(raw: object) -> list[dict]:
    if not isinstance(raw, list):
        return []
    groups = []
    for value in raw:
        if not isinstance(value, dict):
            continue
        title = value.get("title")
        items = value.get("items")
        if not isinstance(title, str) or not title.strip() or not isinstance(items, list):
            continue
        clean_items = [item.strip() for item in items if isinstance(item, str) and item.strip()]
        if clean_items:
            groups.append({"title": title.strip(), "items": clean_items})
    return groups


def service_out(request: Request, service: Service) -> dict:
    image_key = public_file_key(service.cover_image)
    return {
        "slug": service.slug,
        "title": service.title,
        "shortDescription": service.short_description,
        "overviewHeading": (service.overview_heading or "").strip(),
        "description": service.description,
        "includes": lines(service.includes_text),
        "capabilities": lines(service.capabilities_text),
        "expectations": lines(service.expectations_text),
        "scopeGroups": scope_groups(service.scope_groups),
        "image": str(request.url_for("public_project_image", key=image_key)) if image_key else None,
        "imageAlt": service.cover_image_alt,
        "imageCaption": (service.cover_image_caption or "").strip() if image_key else "",
        "primary": service.slug == "general-contracting",
        "seoTitle": service.seo_title,
        "seoDescription": service.seo_description,
    }


def public_file_key(file: dict | None) -> str | None:
    if not file or not isinstance(file, dict):
        return None
    key = file.get("key")
    if not isinstance(key, str) or not key.startswith(("projects/", "services/")):
        return None
    return key


def public_media_url(request: Request, photo: ProjectImage) -> str | None:
    key = public_file_key(photo.file)
    if key is None:
        return None
    return str(request.url_for("public_project_image", key=key))


def image_out(request: Request, project: Project, photo: ProjectImage) -> dict | None:
    url = public_media_url(request, photo)
    if url is None:
        return None
    return {
        "id": str(photo.id),
        "label": photo.alt_text or project.title,
        "alt": photo.alt_text or project.title,
        "url": url,
        "stage": photo.stage,
        "order": photo.sort_order,
        "caption": photo.caption,
        "illustrative": photo.illustrative,
        "width": photo.file.get("width") if isinstance(photo.file, dict) else None,
        "height": photo.file.get("height") if isinstance(photo.file, dict) else None,
    }


def project_out(request: Request, project: Project) -> dict:
    galleries: dict[str, list[dict]] = {"before": [], "during": [], "after": []}
    images: list[dict] = []
    for photo in sorted(project.images, key=lambda item: (item.sort_order, item.id)):
        item = image_out(request, project, photo)
        if item is None:
            continue
        images.append(item)
        url = public_media_url(request, photo)
        legacy_stage = "after" if photo.stage == "final" else photo.stage
        if legacy_stage in galleries and url:
            galleries[legacy_stage].append({"label": photo.alt_text or project.title, "url": url})
    cover_id = None
    if project.cover_image_id is not None and any(
        image["id"] == str(project.cover_image_id) for image in images
    ):
        cover_id = str(project.cover_image_id)
    return {
        "id": project.id,
        "slug": project.slug,
        "title": project.title,
        # Compatibility aliases: a project's service is its only taxonomy.
        "category": project.service.title,
        "categorySlug": project.service.slug,
        "serviceSlug": project.service.slug,
        "serviceTitle": project.service.title,
        "location": project.location,
        "summary": project.summary,
        "description": project.description,
        "objectives": lines(project.objectives_text),
        "scope": lines(project.scope_text),
        "details": lines(project.details_text),
        "status": project.status,
        "galleryLayout": project.gallery_layout,
        "coverImageId": cover_id,
        "images": images,
        "relatedServiceSlugs": [
            service.slug
            for service in project.related_services
            if service.published and service.slug in PRIMARY_SERVICE_SLUGS
        ],
        "relatedProjectSlugs": [
            related.slug
            for related in project.related_projects
            if related.status == "published"
            and related.service.published
            and related.service.slug in PRIMARY_SERVICE_SLUGS
        ],
        "featured": project.featured,
        "seoTitle": project.seo_title,
        "seoDescription": project.seo_description,
        "beforeImages": galleries["before"],
        "duringImages": galleries["during"],
        "afterImages": galleries["after"],
    }


@router.get("/services")
def public_services(request: Request, db: Session = Depends(session_dep)) -> list[dict]:
    services = db.scalars(
        select(Service)
        .where(Service.published.is_(True), Service.slug.in_(PRIMARY_SERVICE_SLUGS))
        .order_by(Service.id)
    ).all()
    order = {
        slug: index
        for index, slug in enumerate(
            (
                "general-contracting",
                "basement-renovation",
                "kitchen-renovation",
                "bathroom-renovation",
                "exterior-decks",
            )
        )
    }
    ordered_services = sorted(services, key=lambda item: order[item.slug])
    return [service_out(request, item) for item in ordered_services]


@router.get("/projects")
def public_projects(request: Request, db: Session = Depends(session_dep)) -> list[dict]:
    projects = db.scalars(
        select(Project)
        .join(Project.service)
        .where(
            Project.status == "published",
            Service.published.is_(True),
            Service.slug.in_(PRIMARY_SERVICE_SLUGS),
        )
        .options(
            joinedload(Project.service),
            selectinload(Project.images),
            selectinload(Project.related_services),
            selectinload(Project.related_projects).joinedload(Project.service),
        )
        .order_by(Project.created_at.desc(), Project.id.desc())
    ).all()
    return [project_out(request, item) for item in projects]


@router.get("/projects/{slug}")
def public_project(slug: str, request: Request, db: Session = Depends(session_dep)) -> dict:
    project = db.scalar(
        select(Project)
        .join(Project.service)
        .where(
            Project.slug == slug,
            Project.status == "published",
            Service.published.is_(True),
            Service.slug.in_(PRIMARY_SERVICE_SLUGS),
        )
        .options(
            joinedload(Project.service),
            selectinload(Project.images),
            selectinload(Project.related_services),
            selectinload(Project.related_projects).joinedload(Project.service),
        )
    )
    if project is None:
        raise HTTPException(status_code=404, detail="Project not published")
    return project_out(request, project)


@router.get("/pages/{key}")
def public_page(key: str, request: Request, db: Session = Depends(session_dep)) -> dict:
    page = db.scalar(
        select(PageContent).where(PageContent.page_key == key, PageContent.published.is_(True))
    )
    if page is None:
        raise HTTPException(status_code=404, detail="Page content not published")
    structured = dict(object_value(page.structured_data))
    for group in (
        "about",
        "mission",
        "nameRoots",
        "positioning",
        "workingApproach",
        "warranty",
        "contact",
        "introduction",
        "profiles",
    ):
        if group in structured:
            structured[group] = dict(object_value(structured[group]))
            for name in (
                "title",
                "text",
                "label",
                "heading",
                "description",
                "link_text",
                "link_url",
                "heroLabel",
                "storyLabel",
                "credibilityTitle",
                "credibilityText",
                "reviewsTitle",
                "projectsTitle",
                "projectsEmptyTitle",
                "projectsEmptyText",
                "projectsLinkText",
                "ctaTitle",
                "ctaText",
                "ctaLabel",
                "email",
                "phone",
                "address",
                "hours",
                "googleReviews",
                "homeStars",
            ):
                if name in structured[group] and not isinstance(structured[group][name], str):
                    structured[group][name] = ""
    working = object_value(structured.get("workingApproach"))
    if "items" in working:
        values = working["items"] if isinstance(working["items"], list) else []
        working["items"] = [
            {"title": item.get("title", ""), "text": item.get("text", "")}
            for item in values
            if isinstance(item, dict)
            and isinstance(item.get("title", ""), str)
            and isinstance(item.get("text", ""), str)
        ]
    if "process" in structured:
        steps = structured["process"] if isinstance(structured["process"], list) else []
        structured["process"] = []
        for step in steps:
            try:
                structured["process"].append(ProcessStage.model_validate(step).model_dump())
            except ValidationError:
                continue
    if key == "home":
        structured = public_homepage(structured)
        hero = object_value(structured.get("hero"))
        image_key = object_value(hero.get("image")).get("key")
        structured["hero"] = {
            "alt": hero.get("alt", ""),
            "illustrative": hero.get("illustrative") is not False,
            "imageUrl": str(request.url_for("public_project_image", key=image_key))
            if isinstance(image_key, str) and image_key.startswith("pages/")
            else None,
        }
    for collection in ("reviews", "awards", "credibility"):
        values = structured.get(collection)
        if collection in structured:
            structured[collection] = (
                [
                    item
                    for item in values
                    if isinstance(item, dict)
                    and item.get("approved") is True
                    and isinstance(item.get("title", ""), str)
                    and isinstance(item.get("text", ""), str)
                ]
                if isinstance(values, list)
                else []
            )
    return {
        "key": page.page_key,
        "headline": page.headline,
        "intro": page.intro,
        "body": page.body,
        "seoTitle": page.seo_title,
        "seoDescription": page.seo_description,
        "structuredData": structured,
    }


@router.get("/media/{key:path}", name="public_project_image")
def public_project_image(
    key: str,
    db: Session = Depends(session_dep),
    settings: Settings = Depends(get_settings),
):
    # Restrict to actual images attached to public projects; knowing a draft URL is not enough.
    if not key.startswith(("projects/", "services/", "pages/")):
        raise HTTPException(status_code=404)
    root = Path(settings.media_dir).resolve()
    target = (root / key).resolve()
    if not target.is_relative_to(root) or not target.is_file():
        raise HTTPException(status_code=404)
    authorized = False
    if key.startswith("projects/"):
        photos = db.scalars(
            select(ProjectImage)
            .join(ProjectImage.project)
            .join(Project.service)
            .where(
                Project.status == "published",
                Service.published.is_(True),
                Service.slug.in_(PRIMARY_SERVICE_SLUGS),
            )
        ).all()
        authorized = any(
            isinstance(photo.file, dict) and photo.file.get("key") == key for photo in photos
        )
    elif key.startswith("services/"):
        services = db.scalars(
            select(Service).where(
                Service.published.is_(True), Service.slug.in_(PRIMARY_SERVICE_SLUGS)
            )
        ).all()
        authorized = any(
            isinstance(service.cover_image, dict) and service.cover_image.get("key") == key
            for service in services
        )
    elif key.startswith("pages/"):
        page = db.scalar(
            select(PageContent).where(
                PageContent.page_key == "home", PageContent.published.is_(True)
            )
        )
        hero = object_value(object_value(page.structured_data if page else None).get("hero"))
        authorized = object_value(hero.get("image")).get("key") == key
    if not authorized:
        raise HTTPException(status_code=404)
    content_type = IMAGE_MEDIA_TYPES.get(target.suffix.lower())
    if content_type is None:
        raise HTTPException(status_code=404)
    return FileResponse(target, media_type=content_type)
