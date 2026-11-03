import hashlib
import io
import re
from pathlib import Path

import pytest
from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from starlette.datastructures import Headers, UploadFile
from starlette.middleware.sessions import SessionMiddleware

import app.admin.tools as admin_tools
import app.services.media as media_service
from app.admin.security import OwnerAuth, make_password_hash, owner_session_is_valid
from app.admin.tools import mount_admin_tools
from app.api.v1.endpoints.content import router as content_router
from app.api.v1.endpoints.content import session_dep
from app.core.config import Settings
from app.db.base import Base
from app.models.cms import Category, PageContent, Project, ProjectImage, Service
from app.services.media import ImageValidationError, OptimizedImageStorage, optimize_image_upload


def image_bytes(format_name: str = "JPEG", size: tuple[int, int] = (80, 60)) -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", size, (40, 100, 80)).save(buffer, format=format_name)
    return buffer.getvalue()


def upload(filename: str, content: bytes, content_type: str) -> UploadFile:
    return UploadFile(
        io.BytesIO(content),
        size=len(content),
        filename=filename,
        headers=Headers({"content-type": content_type}),
    )


def test_image_optimization_uses_contents_and_strips_metadata(monkeypatch) -> None:
    content = image_bytes("JPEG", (3000, 1800))
    optimized, width, height = __import__("asyncio").run(
        optimize_image_upload(upload("unsafe name.jpg", content, "application/octet-stream"))
    )
    assert max(width, height) == media_service.MAX_IMAGE_DIMENSION
    with Image.open(io.BytesIO(optimized)) as result:
        assert result.format == "WEBP"
        assert result.getexif() == {}

    gif = image_bytes("GIF")
    with pytest.raises(ImageValidationError, match="JPEG, PNG, and WebP"):
        __import__("asyncio").run(optimize_image_upload(upload("photo.jpg", gif, "image/jpeg")))

    monkeypatch.setattr(media_service, "MAX_IMAGE_PIXELS", 10)
    with pytest.raises(ImageValidationError, match="megapixel"):
        __import__("asyncio").run(
            optimize_image_upload(upload("large.png", image_bytes("PNG", (4, 4)), "image/png"))
        )


def test_owner_authentication_session_contract() -> None:
    password_hash = make_password_hash("correct horse")
    settings = Settings(
        environment="test",
        admin_username="owner",
        admin_password_hash=password_hash,
        admin_secret_key="x" * 40,
        database_url="sqlite://",
    )
    request = Request({"type": "http", "method": "GET", "path": "/", "headers": [], "session": {}})
    auth = OwnerAuth(settings)
    __import__("asyncio").run(auth.login("owner", "correct horse", False, request))
    assert owner_session_is_valid(request, settings)
    assert __import__("asyncio").run(auth.authenticate(request)) is not None
    settings.admin_password_hash = make_password_hash("changed")
    assert not owner_session_is_valid(request, settings)


def test_project_crud_optional_fields_and_taxonomy() -> None:
    engine = create_engine("sqlite://", poolclass=StaticPool)
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        service = Service(slug="general-contracting", title="General Contracting")
        category = Category(slug="general-contracting", title="General Contracting")
        project = Project(
            slug="owner-project",
            title="Owner project",
            service=service,
            category=category,
        )
        db.add(project)
        db.commit()
        assert project.status == "draft"
        project.summary = "Updated summary"
        project.gallery_layout = "before-after"
        db.commit()
        stored = db.scalar(select(Project).where(Project.slug == "owner-project"))
        assert stored.summary == "Updated summary"
        db.delete(project)
        db.commit()
        assert db.scalar(select(Project)) is None
    engine.dispose()

    with pytest.raises(ValueError, match="five primary"):
        Project(
            slug="legacy-project",
            title="Legacy",
            service=Service(slug="interior-renovation", title="Legacy"),
            category=Category(slug="interior-renovation", title="Legacy"),
        )


def test_public_contract_filters_visibility_taxonomy_and_unapproved_content(tmp_path: Path) -> None:
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)

    def db_dep():
        with Session(engine) as session:
            yield session

    app = FastAPI()
    app.include_router(content_router, prefix="/api/v1")
    app.dependency_overrides[session_dep] = db_dep
    client = TestClient(app)
    with Session(engine) as db:
        service = Service(slug="general-contracting", title="General Contracting", published=True)
        category = Category(slug="general-contracting", title="General Contracting")
        legacy_service = Service(slug="interior-renovation", title="Legacy", published=True)
        db.add_all([service, category, legacy_service])
        db.flush()
        published = Project(
            slug="published-project",
            title="Published",
            service=service,
            category=category,
            status="published",
            featured=True,
            gallery_layout="before-after",
        )
        hidden = Project(
            slug="hidden-project",
            title="Hidden",
            service=service,
            category=category,
            status="hidden",
            featured=True,
        )
        db.add_all([published, hidden])
        db.flush()
        later = ProjectImage(
            project=published,
            stage="after",
            sort_order=20,
            alt_text="After",
            file={"key": "projects/after.webp"},
        )
        earlier = ProjectImage(
            project=published,
            stage="before",
            sort_order=10,
            alt_text="Before",
            file={"key": "projects/before.webp"},
        )
        db.add_all([later, earlier])
        db.flush()
        published.cover_image_id = later.id
        later_id = later.id
        db.add(
            PageContent(
                page_key="trust",
                published=True,
                structured_data={
                    "reviews": [
                        {"quote": "Approved", "approved": True},
                        {"quote": "Draft", "approved": False},
                    ],
                    "credibility": [{"text": "Pending", "approved": False}],
                },
            )
        )
        db.commit()
    for filename in ("after.webp", "before.webp"):
        path = tmp_path / "projects" / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(image_bytes("WEBP"))

    services = client.get("/api/v1/services").json()
    assert [service["slug"] for service in services] == ["general-contracting"]
    projects = client.get("/api/v1/projects").json()
    assert [project["slug"] for project in projects] == ["published-project"]
    assert projects[0]["featured"] is True
    assert [image["stage"] for image in projects[0]["images"]] == ["before", "after"]
    assert projects[0]["coverImageId"] == str(later_id)
    assert client.get("/api/v1/projects/hidden-project").status_code == 404
    structured = client.get("/api/v1/pages/trust").json()["structuredData"]
    assert structured["reviews"] == [{"quote": "Approved", "approved": True}]
    assert structured["credibility"] == []
    engine.dispose()


def test_authenticated_batch_upload_replace_cover_reorder_and_remove(
    tmp_path: Path, monkeypatch
) -> None:
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        project = Project(
            slug="draft-project",
            title="Draft project",
            service=Service(slug="general-contracting", title="General Contracting"),
            category=Category(slug="general-contracting", title="General Contracting"),
        )
        db.add(project)
        db.commit()
        project_id = project.id

    monkeypatch.setattr(admin_tools, "get_engine", lambda: engine)
    password_hash = make_password_hash("admin")
    settings = Settings(
        environment="test",
        admin_username="owner",
        admin_password_hash=password_hash,
        admin_secret_key="s" * 40,
        database_url="sqlite://",
        media_dir=str(tmp_path),
    )
    storage = OptimizedImageStorage(tmp_path, name="test-media")
    app = FastAPI()
    app.add_middleware(SessionMiddleware, secret_key=settings.admin_secret_key)
    mount_admin_tools(app, settings, storage)

    @app.get("/test-login")
    async def test_login(request: Request):
        request.session["owner"] = "owner"
        request.session["credential_tag"] = hashlib.sha256(password_hash.encode()).hexdigest()[:24]
        return PlainTextResponse("ok")

    client = TestClient(app)
    assert (
        client.get(f"/admin-tools/projects/{project_id}/media", follow_redirects=False).status_code
        == 303
    )
    assert client.get("/test-login").status_code == 200
    media_page = client.get(f"/admin-tools/projects/{project_id}/media")
    csrf = re.search(r'name="csrf" value="([^"]+)"', media_page.text).group(1)
    response = client.post(
        f"/admin-tools/projects/{project_id}/media/upload",
        data={"csrf": csrf, "stage": "final", "illustrative": "on"},
        files=[
            ("files", ("one.jpg", image_bytes("JPEG"), "image/jpeg")),
            ("files", ("two.png", image_bytes("PNG"), "image/png")),
        ],
        follow_redirects=False,
    )
    assert response.status_code == 303

    with Session(engine) as db:
        images = db.scalars(select(ProjectImage).order_by(ProjectImage.sort_order)).all()
        assert len(images) == 2
        assert [image.sort_order for image in images] == [10, 20]
        assert all(image.file["key"].endswith(".webp") for image in images)
        first_id, second_id = images[0].id, images[1].id
        old_first_key = images[0].file["key"]
        second_key = images[1].file["key"]

    response = client.post(
        f"/admin-tools/projects/{project_id}/media/{first_id}",
        data={
            "csrf": csrf,
            "action": "save",
            "stage": "after",
            "sort_order": "5",
            "alt_text": "Completed room",
            "caption": "Approved caption",
            "cover": "on",
        },
        files={"replacement": ("replacement.png", image_bytes("PNG"), "image/png")},
        follow_redirects=False,
    )
    assert response.status_code == 303
    with Session(engine) as db:
        project = db.get(Project, project_id)
        first = db.get(ProjectImage, first_id)
        assert project.cover_image_id == first_id
        assert (first.stage, first.sort_order, first.alt_text) == ("after", 5, "Completed room")
        assert first.file["key"] != old_first_key
        replacement_key = first.file["key"]
    assert not (tmp_path / old_first_key).exists()
    assert (tmp_path / replacement_key).is_file()

    response = client.post(
        f"/admin-tools/projects/{project_id}/media/{second_id}",
        data={"csrf": csrf, "action": "delete"},
        follow_redirects=False,
    )
    assert response.status_code == 303
    with Session(engine) as db:
        assert db.get(ProjectImage, second_id) is None
    assert not (tmp_path / second_key).exists()
    engine.dispose()
