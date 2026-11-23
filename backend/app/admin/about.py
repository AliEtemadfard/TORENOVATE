"""Owner-friendly About editor using the existing PageContent and admin shell."""

from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from starlette.requests import Request
from starlette.responses import RedirectResponse
from starlette_admin import CustomView
from starlette_admin.routing import route

from app.admin.security import owner_session_is_valid
from app.admin.tools import _csrf_token, _verify_csrf
from app.core.config import Settings
from app.db.session import get_engine
from app.models.cms import PageContent
from app.schemas.about import AboutFields
from app.services.about import ABOUT_SECTIONS, about_editor_values, apply_about_fields
from app.services.homepage import page_version


class AboutPageView(CustomView):
    def __init__(self, settings: Settings):
        super().__init__(
            menu_label="About Page Management", icon="fa-solid fa-circle-info", path="/about-page"
        )
        self.settings = settings

    def is_accessible(self, request: Request) -> bool:
        return owner_session_is_valid(request, self.settings)

    @route("", methods=["GET", "POST"])
    async def index(self, request: Request):
        errors = []
        status = 200
        with Session(get_engine()) as db:
            query = select(PageContent).where(PageContent.page_key == "about")
            page = db.scalar(query.with_for_update() if request.method == "POST" else query)
            values = about_editor_values(page)
            version = page_version(page)
            if request.method == "POST":
                form = await request.form()
                _verify_csrf(request, form.get("csrf"))
                values = {name: str(form.get(name, "")) for name in AboutFields.model_fields}
                submitted_version = str(form.get("version", ""))
                if submitted_version != version:
                    errors.append(
                        "This page changed in another window. Reload before saving again."
                    )
                    status = 409
                action = form.get("action")
                if action not in {"save", "publish", "unpublish"}:
                    errors.append("Choose a save or publication action.")
                try:
                    fields = AboutFields.model_validate(values)
                except ValidationError as exc:
                    errors.extend(
                        f"{AboutFields.model_fields[error['loc'][0]].title}: {error['msg']}"
                        for error in exc.errors()
                    )
                if not errors:
                    if page is None:
                        page = PageContent(page_key="about")
                        db.add(page)
                    apply_about_fields(page, fields)
                    if action != "save":
                        page.published = action == "publish"
                    try:
                        db.commit()
                    except IntegrityError:
                        db.rollback()
                        errors.append("The page changed while saving. Reload and try again.")
                        status = 409
                    else:
                        return RedirectResponse(str(request.url.replace(query="saved=1")), 303)
                if errors and status == 200:
                    status = 422
                version = submitted_version
            schema = AboutFields.model_json_schema()["properties"]
            sections = [
                (title, [{"name": name, **schema[name]} for name in names])
                for title, names in ABOUT_SECTIONS
            ]
            assert self.templates is not None
            return self.templates.TemplateResponse(
                request=request,
                name="about.html",
                status_code=status,
                context={
                    "title": "About Page Management",
                    "values": values,
                    "sections": sections,
                    "errors": errors,
                    "published": bool(page and page.published),
                    "version": version,
                    "csrf": _csrf_token(request),
                    "saved": request.method == "GET" and request.query_params.get("saved") == "1",
                },
                headers={"Cache-Control": "no-store", "X-Robots-Tag": "noindex, nofollow"},
            )
