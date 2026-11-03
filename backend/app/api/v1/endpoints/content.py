"""Public read-only API. Only approved (published) content is returned."""

import mimetypes
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.core.config import Settings, get_settings
from app.db.session import get_engine
from app.models.cms import PageContent, Project, ProjectImage, Service

router = APIRouter(tags=["Public content"])


def session_dep():
    with Session(get_engine()) as session:
        yield session


def lines(raw: str) -> list[str]:
    return [line.strip() for line in (raw or "").splitlines() if line.strip()]


def service_out(service: Service) -> dict:
    return {
        "slug": service.slug,
        "title": service.title,
        "shortDescription": service.short_description,
        "description": service.description,
        "includes": lines(service.includes_text),
        "capabilities": lines(service.capabilities_text),
        "seoTitle": service.seo_title,
        "seoDescription": service.seo_description,
    }


def public_media_url(request: Request, photo: ProjectImage) -> str | None:
    if not photo.file or not isinstance(photo.file, dict):
        return None
    key = photo.file.get("key")
    if not isinstance(key, str) or not key.startswith("projects/"):
        return None
    return str(request.url_for("public_project_image", key=key))


def project_out(request: Request, project: Project) -> dict:
    galleries: dict[str, list[dict]] = {"before": [], "during": [], "after": []}
    for photo in project.images:
        url = public_media_url(request, photo)
        if photo.stage in galleries and url:
            galleries[photo.stage].append({"label": photo.alt_text or project.title, "url": url})
    return {
        "slug": project.slug,
        "title": project.title,
        "category": project.category.title,
        "categorySlug": project.category.slug,
        "serviceSlug": project.service.slug,
        "location": project.location,
        "summary": project.summary,
        "description": project.description,
        "scope": lines(project.scope_text),
        "featured": project.featured,
        "seoTitle": project.seo_title,
        "seoDescription": project.seo_description,
        "beforeImages": galleries["before"],
        "duringImages": galleries["during"],
        "afterImages": galleries["after"],
    }


@router.get("/services")
def public_services(db: Session = Depends(session_dep)) -> list[dict]:
    services = db.scalars(
        select(Service).where(Service.published.is_(True)).order_by(Service.id)
    ).all()
    return [service_out(item) for item in services]


@router.get("/projects")
def public_projects(request: Request, db: Session = Depends(session_dep)) -> list[dict]:
    projects = db.scalars(
        select(Project)
        .join(Project.service)
        .where(Project.status == "published", Service.published.is_(True))
        .options(
            joinedload(Project.service), joinedload(Project.category), selectinload(Project.images)
        )
        .order_by(Project.created_at.desc(), Project.id.desc())
    ).all()
    return [project_out(request, item) for item in projects]


@router.get("/pages/{key}")
def public_page(key: str, db: Session = Depends(session_dep)) -> dict:
    page = db.scalar(
        select(PageContent).where(PageContent.page_key == key, PageContent.published.is_(True))
    )
    if page is None:
        raise HTTPException(status_code=404, detail="Page content not published")
    return {
        "key": page.page_key,
        "headline": page.headline,
        "intro": page.intro,
        "body": page.body,
        "seoTitle": page.seo_title,
        "seoDescription": page.seo_description,
    }


@router.get("/media/{key:path}", name="public_project_image")
def public_project_image(
    key: str,
    db: Session = Depends(session_dep),
    settings: Settings = Depends(get_settings),
):
    # Restrict to actual images attached to public projects; knowing a draft URL is not enough.
    if not key.startswith("projects/"):
        raise HTTPException(status_code=404)
    root = Path(settings.media_dir).resolve()
    target = (root / key).resolve()
    if not target.is_relative_to(root) or not target.is_file():
        raise HTTPException(status_code=404)
    # Ensure this exact storage key belongs to at least one published project.
    photos = db.scalars(
        select(ProjectImage)
        .join(ProjectImage.project)
        .join(Project.service)
        .where(Project.status == "published", Service.published.is_(True))
    ).all()
    if not any(isinstance(photo.file, dict) and photo.file.get("key") == key for photo in photos):
        raise HTTPException(status_code=404)
    content_type, _ = mimetypes.guess_type(target.name)
    if content_type not in {"image/jpeg", "image/png", "image/webp", "image/gif"}:
        raise HTTPException(status_code=404)
    return FileResponse(target, media_type=content_type)
