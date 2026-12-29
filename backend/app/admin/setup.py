"""Register ready-made, authenticated CRUD views and photo upload."""

from html import escape
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from pydantic import ValidationError
from sqlalchemy.orm import Session
from starlette.exceptions import HTTPException
from starlette.middleware.sessions import SessionMiddleware
from starlette.requests import Request
from starlette_admin import (
    DateTimeField,
    EnumField,
    ImageField,
    JSONField,
    StringField,
    TextAreaField,
)
from starlette_admin.actions import row_action
from starlette_admin.contrib.sqla import Admin, ModelView
from starlette_admin.exceptions import FormValidationError
from starlette_admin.types import RequestAction

from app.admin.about import AboutPageView
from app.admin.homepage import TEMPLATES_DIR, HomepageView
from app.admin.security import OwnerAuth
from app.admin.tools import mount_admin_tools
from app.core.config import Settings
from app.db.session import get_engine
from app.models.cms import (
    PRIMARY_SERVICE_SLUGS,
    PageContent,
    Project,
    ProjectImage,
    QuoteRequest,
    Service,
)
from app.schemas.page import PAGE_KEYS, validate_page_sections
from app.services.media import MAX_UPLOAD_BYTES, OptimizedImageStorage


def seo_override_fields():
    # Not required: content managers can leave these advanced fields blank.
    return [
        StringField(
            "seo_title",
            label="Advanced: custom SEO title (optional)",
            help_text="Leave blank: generated automatically from the page or project title.",
            exclude_from_list=True,
        ),
        TextAreaField(
            "seo_description",
            label="Advanced: custom SEO description (optional)",
            help_text=(
                "Leave blank: generated automatically from the real project or service description."
            ),
            rows=3,
            exclude_from_list=True,
        ),
    ]


class TitledModelView(ModelView):
    """Use a readable title for relation options and selected values."""

    async def repr(self, obj, request: Request) -> str:
        return obj.title

    async def select2_result(self, obj, request: Request) -> str:
        return f"<span>{escape(obj.title)}</span>"


class PrimaryTaxonomyView(TitledModelView):
    """Keep legacy records manageable but exclude them from new relation choices."""

    def get_list_query(self, request: Request):
        query = super().get_list_query(request)
        if request.state.action == RequestAction.RELATION_LOOKUP:
            query = query.where(self.model.slug.in_(PRIMARY_SERVICE_SLUGS))
        return query

    def get_count_query(self, request: Request):
        query = super().get_count_query(request)
        if request.state.action == RequestAction.RELATION_LOOKUP:
            query = query.where(self.model.slug.in_(PRIMARY_SERVICE_SLUGS))
        return query


class ServiceView(PrimaryTaxonomyView):
    searchable_fields = ["title", "slug"]

    def can_create(self, request: Request) -> bool:
        return False

    def can_delete(self, request: Request) -> bool:
        return False

    exclude_fields_from_create = ["id"]
    exclude_fields_from_edit = ["id", "slug"]
    page_size = 25


class ProjectView(TitledModelView):
    fields = [
        "id",
        "title",
        StringField("slug", label="Project URL slug", required=True),
        "service",
        "location",
        "summary",
        "description",
        TextAreaField(
            "objectives_text",
            label="Project objectives (one per line, optional)",
            rows=5,
        ),
        "scope_text",
        TextAreaField(
            "details_text",
            label="Optional project details (one per line)",
            rows=5,
        ),
        EnumField(
            "gallery_layout",
            choices=[
                ("before-during-after", "Before / During / After"),
                ("before-after", "Before / After"),
                ("final-only", "Final only"),
            ],
        ),
        EnumField(
            "status",
            choices=[
                ("draft", "Draft"),
                ("published", "Published"),
                ("hidden", "Hidden"),
                ("archived", "Archived"),
            ],
        ),
        "featured",
        "related_services",
        "related_projects",
        *seo_override_fields(),
    ]
    searchable_fields = ["title", "slug", "location"]
    exclude_fields_from_create = ["id"]
    exclude_fields_from_edit = ["id", "slug"]
    page_size = 25

    @row_action(
        name="manage_media",
        text="Manage photos",
        icon_class="fa-solid fa-images",
        custom_response=True,
    )
    async def manage_media(self, request: Request, pk: int) -> RedirectResponse:
        return RedirectResponse(f"/admin-tools/projects/{pk}/media", status_code=303)

    @row_action(
        name="secure_preview",
        text="Secure preview",
        icon_class="fa-solid fa-eye",
        custom_response=True,
    )
    async def secure_preview(self, request: Request, pk: int) -> RedirectResponse:
        return RedirectResponse(f"/admin-tools/projects/{pk}/preview", status_code=303)


class ImageView(ModelView):
    searchable_fields = ["alt_text"]
    exclude_fields_from_create = ["id"]
    exclude_fields_from_edit = ["id"]


class PageContentView(ModelView):
    fields = [
        "id",
        "page_key",
        "headline",
        "intro",
        "body",
        JSONField(
            "structured_data",
            label="Structured sections (approved content only)",
            help_text=(
                'For process use {"process":[{"title":"...","summary":"...","detail":"..."}]}. '
                'For contact use {"contact":{"email":"...","phone":"...",'
                '"address":"...","hours":"..."}}. '
                "Reviews, profile links, and awards are managed in Homepage; shared warranty, "
                "values, and professional background are managed in About Page Management."
            ),
        ),
        *seo_override_fields(),
        "published",
    ]
    exclude_fields_from_create = ["id"]
    exclude_fields_from_edit = ["id"]

    def get_list_query(self, request: Request):
        return super().get_list_query(request).where(PageContent.page_key.not_in(["home", "about"]))

    def get_count_query(self, request: Request):
        return (
            super().get_count_query(request).where(PageContent.page_key.not_in(["home", "about"]))
        )

    async def validate(self, request: Request, data: dict) -> None:
        await super().validate(request, data)
        key = str(data.get("page_key", "")).strip().lower()
        if key in {"home", "about"}:
            editor = "Homepage" if key == "home" else "About Page Management"
            raise FormValidationError({"page_key": f"Use {editor} in the menu to edit this page."})
        if key not in PAGE_KEYS:
            raise FormValidationError(
                {"page_key": "Use services, projects, process, contact, or privacy."}
            )
        data["page_key"] = key
        if request.state.action == RequestAction.EDIT:
            with Session(get_engine()) as db:
                previous = db.get(PageContent, request.query_params.get("pk"))
                if previous is not None and previous.page_key != key:
                    raise FormValidationError(
                        {"page_key": "The page key cannot be changed after creation."}
                    )
        try:
            data["structured_data"] = validate_page_sections(key, data.get("structured_data") or {})
        except (ValueError, ValidationError) as exc:
            raise FormValidationError({"structured_data": str(exc)}) from exc

    async def find_by_pk(self, request: Request, pk, **kwargs):
        page = await super().find_by_pk(request, pk, **kwargs)
        if page is not None and page.page_key in {"home", "about"}:
            raise HTTPException(403, "Use the dedicated page editor in the menu.")
        return page

    async def delete(self, request: Request, pks: list):
        for pk in pks:
            await self.find_by_pk(request, pk)
        return await super().delete(request, pks)


class QuoteRequestView(ModelView):
    fields = [
        "id",
        StringField("name", read_only=True),
        StringField("email", read_only=True),
        StringField("phone", read_only=True),
        StringField("location", read_only=True),
        StringField("service_slug", label="Service", read_only=True),
        StringField("project_slug", label="Related project", read_only=True),
        StringField("timing", read_only=True),
        TextAreaField("description", read_only=True, rows=7),
        StringField("budget", read_only=True),
        EnumField(
            "status",
            choices=[
                ("new", "New"),
                ("reviewed", "Reviewed"),
                ("contacted", "Contacted"),
                ("closed", "Closed"),
            ],
        ),
        DateTimeField("created_at", read_only=True),
    ]
    searchable_fields = ["name", "email", "service_slug", "project_slug"]
    page_size = 25

    def can_create(self, request: Request) -> bool:
        return False

    def can_delete(self, request: Request) -> bool:
        return False

    def can_export(self, request: Request) -> bool:
        return False


def configure_admin(app: FastAPI, settings: Settings) -> None:
    if not settings.database_url:
        raise RuntimeError("DATABASE_URL required for CMS")
    if not all([settings.admin_username, settings.admin_password_hash, settings.admin_secret_key]):
        raise RuntimeError("ADMIN_USERNAME, ADMIN_PASSWORD_HASH and ADMIN_SECRET_KEY are required")
    if len(settings.admin_secret_key or "") < 32:
        raise RuntimeError("ADMIN_SECRET_KEY must contain at least 32 characters")

    app.add_middleware(
        SessionMiddleware,
        secret_key=settings.admin_secret_key,
        https_only=settings.environment == "production",
        same_site="lax",
        max_age=60 * 60 * 8,
    )
    media_root = Path(settings.media_dir).resolve()
    media_root.mkdir(parents=True, exist_ok=True)
    storage = OptimizedImageStorage(base_dir=str(media_root), name="torenovate-media")
    mount_admin_tools(app, settings, storage)
    admin = Admin(
        get_engine(),
        templates_dir=TEMPLATES_DIR,
        title="TORENOVATE Content Manager",
        base_url="/admin",
        auth_provider=OwnerAuth(settings),
        secret_key=settings.admin_secret_key,
    )
    ServiceView.fields = [
        "id",
        "slug",
        "title",
        "short_description",
        StringField(
            "overview_heading",
            label="Service overview heading (optional)",
            help_text="Leave blank to use a heading based on the service name.",
            exclude_from_list=True,
        ),
        TextAreaField(
            "description",
            label="Service description",
            help_text="Start each paragraph on a new line.",
            rows=9,
        ),
        TextAreaField("includes_text", label="Scope of work (one item per line)", rows=7),
        TextAreaField(
            "capabilities_text", label="Typical project activities (one per line)", rows=7
        ),
        TextAreaField("expectations_text", label="What clients can expect (one per line)", rows=7),
        JSONField(
            "scope_groups",
            label="Grouped service scope",
            help_text=(
                'Optional list of sections using [{"title": "...", '
                '"items": ["..."]}]. Used for General Contracting subsections.'
            ),
        ),
        "cover_image_alt",
        ImageField(
            "cover_image",
            storage=storage,
            upload_folder="services",
            accept="image/jpeg,image/png,image/webp",
            max_size=MAX_UPLOAD_BYTES,
            thumbnail_size=(480, 320),
        ),
        TextAreaField(
            "cover_image_caption",
            label="Cover photo caption (optional)",
            help_text=(
                "Shown beneath the photo. Describe the real work or identify any virtual staging. "
                "Update the caption when you replace the photo."
            ),
            rows=3,
            exclude_from_list=True,
        ),
        *seo_override_fields(),
        "published",
    ]
    ImageView.fields = [
        "id",
        "project",
        EnumField(
            "stage",
            choices=[
                ("before", "Before"),
                ("during", "During"),
                ("after", "After"),
                ("final", "Final"),
            ],
        ),
        "sort_order",
        "alt_text",
        "caption",
        "illustrative",
        ImageField(
            "file",
            storage=storage,
            upload_folder="projects",
            accept="image/jpeg,image/png,image/webp",
            max_size=MAX_UPLOAD_BYTES,
            thumbnail_size=(320, 220),
        ),
    ]
    admin.add_view(HomepageView(settings, storage))
    admin.add_view(AboutPageView(settings))
    admin.add_view(ServiceView(Service))
    admin.add_view(ProjectView(Project))
    admin.add_view(ImageView(ProjectImage))
    admin.add_view(PageContentView(PageContent))
    admin.add_view(QuoteRequestView(QuoteRequest))
    admin.mount_to(app)
