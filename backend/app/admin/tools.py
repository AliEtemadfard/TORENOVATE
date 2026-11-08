# ruff: noqa: E501
"""Small owner-only media and preview workflows that complement Starlette Admin."""

import hmac
import secrets
from html import escape
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload
from starlette.datastructures import UploadFile

from app.admin.security import owner_session_is_valid
from app.core.config import Settings
from app.db.session import get_engine
from app.models.cms import Project, ProjectImage
from app.services.media import ImageValidationError, OptimizedImageStorage, remove_stored_file

STAGES = {"before", "during", "after", "final"}


def _csrf_token(request: Request) -> str:
    token = request.session.get("stage4_csrf")
    if not isinstance(token, str) or len(token) < 32:
        token = secrets.token_urlsafe(32)
        request.session["stage4_csrf"] = token
    return token


def _verify_csrf(request: Request, submitted: object) -> None:
    expected = request.session.get("stage4_csrf")
    if not isinstance(expected, str) or not isinstance(submitted, str):
        raise HTTPException(status_code=403, detail="Invalid form token")
    if not hmac.compare_digest(expected, submitted):
        raise HTTPException(status_code=403, detail="Invalid form token")


def _redirect_to_login() -> RedirectResponse:
    return RedirectResponse("/admin/login", status_code=303)


def _page(title: str, body: str) -> HTMLResponse:
    return HTMLResponse(
        f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><meta name="robots" content="noindex,nofollow">
<title>{escape(title)} - TORENOVATE CMS</title>
<style>
body{{font-family:Arial,sans-serif;margin:0;background:#f5f5f1;color:#172321}}main{{width:min(1100px,calc(100% - 2rem));margin:2rem auto}}a{{color:#274f44}}.bar{{display:flex;justify-content:space-between;gap:1rem;align-items:center}}.panel{{background:white;border:1px solid #d6d7d0;padding:1.25rem;margin:1rem 0}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:1rem}}label{{display:grid;gap:.35rem;margin:.7rem 0;font-weight:700}}input,select,textarea,button{{font:inherit;padding:.65rem}}input,select,textarea{{width:100%;box-sizing:border-box}}button,.button{{display:inline-block;border:0;background:#274f44;color:white;padding:.7rem 1rem;text-decoration:none;cursor:pointer}}.danger{{background:#8a3028}}img{{width:100%;height:220px;object-fit:contain;background:#edf0eb}}.note{{border-left:4px solid #ad6434;padding:.8rem;background:#edf0eb}}.meta{{color:#67716d;font-size:.9rem}}@media(max-width:600px){{.bar{{display:block}}}}
</style></head><body><main>{body}</main></body></html>""",
        headers={"X-Robots-Tag": "noindex, nofollow"},
    )


def _get_project(db: Session, project_id: int) -> Project | None:
    return db.scalar(
        select(Project)
        .where(Project.id == project_id)
        .options(
            selectinload(Project.images),
            selectinload(Project.service),
            selectinload(Project.related_services),
            selectinload(Project.related_projects),
        )
    )


async def _image_url(storage: OptimizedImageStorage, request: Request, image: ProjectImage) -> str:
    if not isinstance(image.file, dict) or not isinstance(image.file.get("key"), str):
        return ""
    # Admin tools are mounted on the root app while LocalStorage expects a
    # request scoped to the mounted admin sub-app. Resolve the authenticated
    # file route explicitly so previews with images work in both contexts.
    return str(request.url_for("admin:file", storage=storage.name, path=image.file["key"]))


def mount_admin_tools(app: FastAPI, settings: Settings, storage: OptimizedImageStorage) -> None:
    @app.get("/admin-tools/projects/{project_id}/media", response_class=HTMLResponse)
    async def project_media(request: Request, project_id: int):
        if not owner_session_is_valid(request, settings):
            return _redirect_to_login()
        token = _csrf_token(request)
        with Session(get_engine()) as db:
            project = _get_project(db, project_id)
            if project is None:
                raise HTTPException(status_code=404)
            cards: list[str] = []
            for image in project.images:
                url = await _image_url(storage, request, image)
                options = "".join(
                    f'<option value="{stage}" {"selected" if image.stage == stage else ""}>{stage.title()}</option>'
                    for stage in ("before", "during", "after", "final")
                )
                preview = (
                    f'<img src="{escape(url)}" alt="{escape(image.alt_text)}">'
                    if url
                    else '<p class="note">No stored image file.</p>'
                )
                cards.append(
                    f"""<article class="panel">{preview}
<form method="post" enctype="multipart/form-data" action="/admin-tools/projects/{project.id}/media/{image.id}">
<input type="hidden" name="csrf" value="{escape(token)}">
<label>Stage<select name="stage">{options}</select></label>
<label>Display order<input type="number" name="sort_order" value="{image.sort_order}" min="-100000" max="100000"></label>
<label>Alt text<input name="alt_text" maxlength="250" value="{escape(image.alt_text)}"></label>
<label>Caption<textarea name="caption" rows="3" maxlength="2000">{escape(image.caption)}</textarea></label>
<label><span><input type="checkbox" name="illustrative" {"checked" if image.illustrative else ""}> Illustrative / not verified project photography</span></label>
<label><span><input type="checkbox" name="cover" {"checked" if project.cover_image_id == image.id else ""}> Use as project cover</span></label>
<label>Replace image (optional)<input type="file" name="replacement" accept="image/jpeg,image/png,image/webp"></label>
<button name="action" value="save">Save image details</button>
<button class="danger" name="action" value="delete" onclick="return confirm('Remove this image?')">Remove image</button>
</form></article>"""
                )
            body = f"""<div class="bar"><div><p class="meta">Owner-only media manager</p><h1>{escape(project.title)}</h1></div><div><a href="/admin-tools/projects/{project.id}/preview">Secure preview</a> · <a href="/admin">CMS home</a></div></div>
<p class="note">Uploads are validated from file contents, resized when needed, stripped of EXIF metadata, and stored as uniquely named WebP files. Use the order field as the keyboard-accessible reordering control.</p>
<section class="panel"><h2>Upload several images</h2><form method="post" enctype="multipart/form-data" action="/admin-tools/projects/{project.id}/media/upload">
<input type="hidden" name="csrf" value="{escape(token)}">
<label>Gallery stage<select name="stage"><option value="before">Before</option><option value="during">During</option><option value="after">After</option><option value="final">Final</option></select></label>
<label><span><input type="checkbox" name="illustrative"> Illustrative / not verified project photography</span></label>
<label>Images<input type="file" name="files" multiple required accept="image/jpeg,image/png,image/webp"></label>
<button>Upload and optimize</button></form></section>
<section><h2>Project images</h2><div class="grid">{"".join(cards) if cards else '<p class="note">No images uploaded.</p>'}</div></section>"""
            return _page(f"Media - {project.title}", body)

    @app.post("/admin-tools/projects/{project_id}/media/upload")
    async def upload_project_media(request: Request, project_id: int):
        if not owner_session_is_valid(request, settings):
            return _redirect_to_login()
        form = await request.form()
        _verify_csrf(request, form.get("csrf"))
        stage = str(form.get("stage", ""))
        if stage not in STAGES:
            raise HTTPException(status_code=400, detail="Invalid image stage")
        uploads = [
            item for item in form.getlist("files") if isinstance(item, UploadFile) and item.filename
        ]
        if not uploads or len(uploads) > 20:
            raise HTTPException(status_code=400, detail="Upload between 1 and 20 images")
        created_files: list[dict] = []
        try:
            with Session(get_engine()) as db:
                project = _get_project(db, project_id)
                if project is None:
                    raise HTTPException(status_code=404)
                start = db.scalar(
                    select(func.coalesce(func.max(ProjectImage.sort_order), 0)).where(
                        ProjectImage.project_id == project.id
                    )
                )
                for index, upload in enumerate(uploads, start=1):
                    info = await storage.save(upload, f"projects/{Path(upload.filename).name}")
                    metadata = info.to_dict()
                    created_files.append(metadata)
                    db.add(
                        ProjectImage(
                            project=project,
                            stage=stage,
                            sort_order=int(start or 0) + index * 10,
                            alt_text="",
                            caption="",
                            illustrative=form.get("illustrative") == "on",
                            file=metadata,
                        )
                    )
                db.commit()
        except ImageValidationError as exc:
            for metadata in created_files:
                await remove_stored_file(storage, metadata)
            raise HTTPException(status_code=400, detail=str(exc)) from None
        return RedirectResponse(f"/admin-tools/projects/{project_id}/media", status_code=303)

    @app.post("/admin-tools/projects/{project_id}/media/{image_id}")
    async def update_project_media(request: Request, project_id: int, image_id: int):
        if not owner_session_is_valid(request, settings):
            return _redirect_to_login()
        form = await request.form()
        _verify_csrf(request, form.get("csrf"))
        action = str(form.get("action", "save"))
        old_file: dict | None = None
        new_file: dict | None = None
        try:
            with Session(get_engine()) as db:
                project = _get_project(db, project_id)
                image = db.scalar(
                    select(ProjectImage).where(
                        ProjectImage.id == image_id, ProjectImage.project_id == project_id
                    )
                )
                if project is None or image is None:
                    raise HTTPException(status_code=404)
                old_file = image.file
                if action == "delete":
                    if project.cover_image_id == image.id:
                        project.cover_image_id = None
                    db.delete(image)
                    db.commit()
                    await remove_stored_file(storage, old_file)
                    return RedirectResponse(
                        f"/admin-tools/projects/{project_id}/media", status_code=303
                    )

                stage = str(form.get("stage", ""))
                if stage not in STAGES:
                    raise HTTPException(status_code=400, detail="Invalid image stage")
                try:
                    sort_order = int(str(form.get("sort_order", "0")))
                except ValueError:
                    raise HTTPException(status_code=400, detail="Invalid display order") from None
                if not -100_000 <= sort_order <= 100_000:
                    raise HTTPException(status_code=400, detail="Invalid display order")
                alt_text = str(form.get("alt_text", "")).strip()[:250]
                caption = str(form.get("caption", "")).strip()[:2000]
                replacement = form.get("replacement")
                if isinstance(replacement, UploadFile) and replacement.filename:
                    info = await storage.save(
                        replacement, f"projects/{Path(replacement.filename).name}"
                    )
                    new_file = info.to_dict()
                    image.file = new_file
                image.stage = stage
                image.sort_order = sort_order
                image.alt_text = alt_text
                image.caption = caption
                image.illustrative = form.get("illustrative") == "on"
                if form.get("cover") == "on":
                    project.cover_image_id = image.id
                elif project.cover_image_id == image.id:
                    project.cover_image_id = None
                db.commit()
            if new_file is not None:
                await remove_stored_file(storage, old_file)
        except ImageValidationError as exc:
            if new_file is not None:
                await remove_stored_file(storage, new_file)
            raise HTTPException(status_code=400, detail=str(exc)) from None
        return RedirectResponse(f"/admin-tools/projects/{project_id}/media", status_code=303)

    @app.get("/admin-tools/projects/{project_id}/preview", response_class=HTMLResponse)
    async def preview_project(request: Request, project_id: int):
        if not owner_session_is_valid(request, settings):
            return _redirect_to_login()
        with Session(get_engine()) as db:
            project = _get_project(db, project_id)
            if project is None:
                raise HTTPException(status_code=404)
            images: list[str] = []
            for image in project.images:
                url = await _image_url(storage, request, image)
                if url:
                    images.append(
                        f'<figure><img src="{escape(url)}" alt="{escape(image.alt_text)}"><figcaption>{escape(image.stage.title())} · {escape(image.caption)}</figcaption></figure>'
                    )
            body = f"""<div class="bar"><div><p class="meta">Secure administrative preview · {escape(project.status.title())}</p><h1>{escape(project.title)}</h1></div><div><a href="/admin-tools/projects/{project.id}/media">Manage photos</a> · <a href="/admin">Return to CMS</a></div></div>
<p class="note">This owner-only preview reflects current draft data. It is intentionally not available through public project endpoints.</p>
<section class="panel"><p><strong>{escape(project.service.title)}</strong></p><p>{escape(project.summary)}</p><p>{escape(project.description)}</p><p class="meta">{escape(project.location)}</p></section>
<section class="panel"><h2>Objectives</h2><p>{escape(project.objectives_text).replace(chr(10), "<br>") or "Not provided"}</p><h2>Scope</h2><p>{escape(project.scope_text).replace(chr(10), "<br>") or "Not provided"}</p></section>
<section><h2>Gallery · {escape(project.gallery_layout)}</h2><div class="grid">{"".join(images) if images else '<p class="note">No images uploaded.</p>'}</div></section>"""
            return _page(f"Preview - {project.title}", body)
