"""Public read-only API. Only approved (published) content is returned."""

import mimetypes
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.core.config import Settings, get_settings
from app.db.session import get_engine
from app.models.cms import PRIMARY_SERVICE_SLUGS, PageContent, Project, ProjectImage, Service

router = APIRouter(tags=["Public content"])


def session_dep():
    with Session(get_engine()) as session:
        yield session


def lines(raw: str) -> list[str]:
    return [line.strip() for line in (raw or "").splitlines() if line.strip()]


def service_out(request: Request, service: Service) -> dict:
    image_key = public_file_key(service.cover_image)
    return {
        "slug": service.slug,
        "title": service.title,
        "shortDescription": service.short_description,
        "description": service.description,
        "includes": lines(service.includes_text),
        "capabilities": lines(service.capabilities_text),
        "expectations": lines(service.expectations_text),
        "image": str(request.url_for("public_project_image", key=image_key)) if image_key else None,
        "imageAlt": service.cover_image_alt,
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
        "category": project.category.title,
        "categorySlug": project.category.slug,
        "serviceSlug": project.service.slug,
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
        "relatedServiceSlugs": [service.slug for service in project.related_services],
        "relatedProjectSlugs": [related.slug for related in project.related_projects],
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
    return [service_out(request, item) for item in services]


@router.get("/projects")
def public_projects(request: Request, db: Session = Depends(session_dep)) -> list[dict]:
    projects = db.scalars(
        select(Project)
        .join(Project.service)
        .where(Project.status == "published", Service.published.is_(True))
        .options(
            joinedload(Project.service),
            joinedload(Project.category),
            selectinload(Project.images),
            selectinload(Project.related_services),
            selectinload(Project.related_projects),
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
        )
        .options(
            joinedload(Project.service),
            joinedload(Project.category),
            selectinload(Project.images),
            selectinload(Project.related_services),
            selectinload(Project.related_projects),
        )
    )
    if project is None:
        raise HTTPException(status_code=404, detail="Project not published")
    return project_out(request, project)


@router.get("/pages/{key}")
def public_page(key: str, db: Session = Depends(session_dep)) -> dict:
    page = db.scalar(
        select(PageContent).where(PageContent.page_key == key, PageContent.published.is_(True))
    )
    if page is None:
        raise HTTPException(status_code=404, detail="Page content not published")
    structured = dict(page.structured_data or {})
    for collection in ("reviews", "awards", "credibility"):
        values = structured.get(collection)
        if isinstance(values, list):
            structured[collection] = [
                item for item in values if isinstance(item, dict) and item.get("approved") is True
            ]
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
    if not key.startswith(("projects/", "services/")):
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
            .where(Project.status == "published", Service.published.is_(True))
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
    if not authorized:
        raise HTTPException(status_code=404)
    content_type, _ = mimetypes.guess_type(target.name)
    if content_type not in {"image/jpeg", "image/png", "image/webp", "image/gif"}:
        raise HTTPException(status_code=404)
    return FileResponse(target, media_type=content_type)
