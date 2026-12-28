"""One owner-facing form over the existing home PageContent record."""

import json
from pathlib import Path

from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from starlette.datastructures import UploadFile
from starlette.requests import Request
from starlette.responses import RedirectResponse
from starlette_admin import CustomView
from starlette_admin.routing import route

from app.admin.security import owner_session_is_valid
from app.admin.tools import _csrf_token, _verify_csrf
from app.core.config import Settings
from app.db.session import get_engine
from app.models.cms import PageContent
from app.schemas.homepage import HomepageAward, HomepageFields, HomepageReview
from app.services.homepage import editor_values, object_value, page_version, review_rows
from app.services.media import ImageValidationError, OptimizedImageStorage

TEMPLATES_DIR = str(Path(__file__).with_name("templates"))
REVIEW_FIELDS = ("reviewer", "text", "source", "rating", "date", "href")


class HomepageView(CustomView):
    def __init__(self, settings: Settings, storage: OptimizedImageStorage):
        super().__init__(menu_label="Homepage", icon="fa-solid fa-house", path="/homepage")
        self.settings = settings
        self.storage = storage

    def is_accessible(self, request: Request) -> bool:
        return owner_session_is_valid(request, self.settings)

    @route("", methods=["GET", "POST"])
    async def index(self, request: Request):
        errors: list[str] = []
        status = 200
        with Session(get_engine()) as db:
            query = select(PageContent).where(PageContent.page_key == "home")
            page = db.scalar(query.with_for_update() if request.method == "POST" else query)
            values = editor_values(page)
            version = page_version(page)
            structured = dict(object_value(page.structured_data if page else None))
            hero = dict(object_value(structured.get("hero")))
            if request.method == "POST":
                form = await request.form()
                _verify_csrf(request, form.get("csrf"))
                values = {key: str(form.get(key, "")) for key in HomepageFields.model_fields}
                values["hero_illustrative"] = form.get("hero_illustrative") == "on"
                values["awards_json"] = str(form.get("awards_json", "[]"))
                awards = []
                try:
                    if len(values["awards_json"]) > 100000:
                        raise ValueError("Awards data is too long.")
                    raw_awards = json.loads(values["awards_json"])
                    if not isinstance(raw_awards, list) or len(raw_awards) > 100:
                        raise ValueError("Use a JSON list of up to 100 awards.")
                    awards = [
                        HomepageAward.model_validate(item).model_dump() for item in raw_awards
                    ]
                except (ValueError, ValidationError):
                    errors.append(
                        "Awards: use a JSON list with title, text, href, "
                        "and a boolean approved value. "
                        "URLs must use HTTP(S)."
                    )
                ids = form.getlist("review_id")
                values["reviews"] = [
                    {
                        "id": str(key),
                        **{
                            field: str(form.get(f"review_{key}_{field}", ""))
                            for field in REVIEW_FIELDS
                        },
                        "approved": form.get(f"review_{key}_approved") == "on",
                    }
                    for key in ids
                ]
                submitted_version = str(form.get("version", ""))
                if submitted_version != version:
                    errors.append(
                        "This page changed in another window. Reload before saving again."
                    )
                    status = 409
                action = str(form.get("action", ""))
                if action not in {"save", "publish", "unpublish"}:
                    errors.append("Choose Save changes, Save and publish, or Save and unpublish.")
                try:
                    fields = HomepageFields.model_validate(values)
                except ValidationError as exc:
                    errors.extend(
                        f"{error['loc'][0].replace('_', ' ').title()}: {error['msg']}"
                        for error in exc.errors()
                    )
                previous = {row["id"]: row for row in review_rows(structured)}
                reviews = []
                if len(ids) > 100 or len(set(ids)) != len(ids):
                    errors.append("Use at most 100 reviews with no duplicate entries.")
                for index, row in enumerate(values["reviews"]):
                    key = row["id"]
                    if key not in previous and not (key.startswith("new-") and len(key) <= 80):
                        errors.append(f"Review {index + 1}: reload the editor and try again.")
                    try:
                        review = HomepageReview.model_validate(
                            {**row, "rating": row["rating"] or None}
                        )
                        # Preserve additional existing review metadata, including any original ID.
                        old = (
                            dict(structured["reviews"][int(key.split("-")[1])])
                            if key in previous
                            else {}
                        )
                        reviews.append({**old, **review.model_dump()})
                    except ValidationError as exc:
                        errors.extend(
                            f"Review {index + 1}, {error['loc'][0]}: {error['msg']}"
                            for error in exc.errors()
                        )
                image = form.get("hero_image")
                upload = image if isinstance(image, UploadFile) and image.filename else None
                removing = form.get("remove_image") == "on"
                if removing and upload:
                    errors.append("Choose either a replacement image or Restore default image.")
                if (upload or (hero.get("image") and not removing)) and not values[
                    "hero_alt"
                ].strip():
                    errors.append("Hero image alt text: describe the selected image.")
                new_image = None
                if not errors and upload:
                    try:
                        info = await self.storage.save(upload, "pages/home")
                        new_image = info.to_dict()
                    except ImageValidationError as exc:
                        errors.append(str(exc))
                if not errors:
                    if removing:
                        hero.pop("image", None)
                    elif new_image:
                        hero["image"] = new_image
                    hero.update(alt=fields.hero_alt, illustrative=values["hero_illustrative"])
                    introduction = dict(object_value(structured.get("introduction")))
                    introduction.update(
                        {
                            key: getattr(fields, key)
                            for key in ("label", "heading", "description", "link_text", "link_url")
                        }
                    )
                    profiles = dict(object_value(structured.get("profiles")))
                    profiles.update(googleReviews=fields.googleReviews, homeStars=fields.homeStars)
                    structured.update(
                        hero=hero,
                        introduction=introduction,
                        reviews=reviews,
                        profiles=profiles,
                        awards=awards,
                    )
                    if page is None:
                        page = PageContent(page_key="home")
                        db.add(page)
                    page.headline, page.intro = fields.headline, fields.intro
                    page.body = fields.body
                    page.seo_title = fields.seo_title
                    page.seo_description = fields.seo_description
                    page.structured_data = structured
                    if action != "save":
                        page.published = action == "publish"
                    try:
                        db.commit()
                    except IntegrityError:
                        db.rollback()
                        if new_image:
                            await self.storage.delete(new_image["key"])
                        errors.append("The homepage changed while saving. Reload and try again.")
                        status = 409
                    else:
                        return RedirectResponse(str(request.url.replace(query="saved=1")), 303)
                if errors and status == 200:
                    status = 422
                if upload and errors:
                    errors.append(
                        "The image was not saved. Select it again after correcting the form."
                    )
                # A stale form must stay stale until reloaded, rather than silently overwriting.
                version = submitted_version
            image = object_value(hero.get("image"))
            image_url = ""
            if isinstance(image.get("key"), str):
                image_url = str(
                    request.url_for("admin:file", storage=self.storage.name, path=image["key"])
                )
            assert self.templates is not None
            return self.templates.TemplateResponse(
                request=request,
                name="homepage.html",
                status_code=status,
                context={
                    "title": "Homepage",
                    "values": values,
                    "errors": errors,
                    "version": version,
                    "published": bool(page and page.published),
                    "image_url": image_url,
                    "csrf": _csrf_token(request),
                    "saved": request.method == "GET" and request.query_params.get("saved") == "1",
                },
                headers={"Cache-Control": "no-store", "X-Robots-Tag": "noindex, nofollow"},
            )
