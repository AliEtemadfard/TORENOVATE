"""Register ready-made, authenticated CRUD views and photo upload."""

from pathlib import Path

from fastapi import FastAPI
from starlette.middleware.sessions import SessionMiddleware
from starlette_admin import EnumField, ImageField, StringField, TextAreaField
from starlette_admin.contrib.sqla import Admin, ModelView
from starlette_admin.storage import LocalStorage

from app.admin.security import OwnerAuth
from app.core.config import Settings
from app.db.session import get_engine
from app.models.cms import Category, PageContent, Project, ProjectImage, Service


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


class ServiceView(ModelView):
    fields = [
        "id",
        "slug",
        "title",
        "short_description",
        "description",
        "includes_text",
        "capabilities_text",
        *seo_override_fields(),
        "published",
    ]
    searchable_fields = ["title", "slug"]
    exclude_fields_from_create = ["id"]
    exclude_fields_from_edit = ["id"]
    page_size = 25


class CategoryView(ModelView):
    fields = ["id", "slug", "title", "sort_order"]
    searchable_fields = ["title"]
    exclude_fields_from_create = ["id"]
    exclude_fields_from_edit = ["id"]


class ProjectView(ModelView):
    fields = [
        "id",
        "title",
        "slug",
        "service",
        "category",
        "location",
        "summary",
        "description",
        "scope_text",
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
        *seo_override_fields(),
    ]
    searchable_fields = ["title", "slug", "location"]
    exclude_fields_from_create = ["id"]
    exclude_fields_from_edit = ["id"]
    page_size = 25


class ImageView(ModelView):
    searchable_fields = ["alt_text"]
    exclude_fields_from_create = ["id"]
    exclude_fields_from_edit = ["id"]


class PageContentView(ModelView):
    fields = ["id", "page_key", "headline", "intro", "body", *seo_override_fields(), "published"]
    exclude_fields_from_create = ["id"]
    exclude_fields_from_edit = ["id"]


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
    storage = LocalStorage(base_dir=str(media_root), name="torenovate-media")
    admin = Admin(
        get_engine(),
        title="TORENOVATE Content Manager",
        base_url="/admin",
        auth_provider=OwnerAuth(settings),
        secret_key=settings.admin_secret_key,
    )
    ImageView.fields = [
        "id",
        "project",
        EnumField(
            "stage", choices=[("before", "Before"), ("during", "During"), ("after", "After")]
        ),
        "sort_order",
        "alt_text",
        ImageField(
            "file",
            storage=storage,
            upload_folder="projects",
            max_size=8 * 1024 * 1024,
            thumbnail_size=(320, 220),
        ),
    ]
    admin.add_view(ServiceView(Service))
    admin.add_view(CategoryView(Category))
    admin.add_view(ProjectView(Project))
    admin.add_view(ImageView(ProjectImage))
    admin.add_view(PageContentView(PageContent))
    admin.mount_to(app)
