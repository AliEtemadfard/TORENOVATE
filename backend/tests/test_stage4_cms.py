import hashlib
import io
import re
from html import escape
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

import app.admin.tools as admin_tools
import app.services.media as media_service
from app.admin.security import OwnerAuth, make_password_hash, owner_session_is_valid
from app.admin.setup import configure_admin
from app.api.v1.endpoints.content import router as content_router
from app.api.v1.endpoints.content import session_dep
from app.core.config import Settings, get_settings
from app.db.base import Base
from app.models.cms import PageContent, Project, ProjectImage, Service
from app.services.media import ImageValidationError, optimize_image_upload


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


@pytest.mark.parametrize("format_name", ["JPEG", "PNG", "WEBP"])
def test_admin_service_image_upload_replace_preserve_and_clear(
    tmp_path: Path, monkeypatch, format_name: str
) -> None:
    """Use real login/edit forms and the public media endpoint, not only storage calls."""
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    monkeypatch.setattr("app.admin.setup.get_engine", lambda: engine)
    settings = Settings(
        _env_file=None,
        environment="test",
        database_url="sqlite://",
        admin_username="owner",
        admin_password_hash=make_password_hash("service-image-test"),
        admin_secret_key="service-image-isolated-test-session-secret-key",
        media_dir=str(tmp_path),
    )

    def db_dep():
        with Session(engine) as db:
            yield db

    with Session(engine) as db:
        service = Service(slug="kitchen-renovation", title="Kitchen Renovation", published=True)
        db.add(service)
        db.commit()
        service_id = service.id
    app = FastAPI()
    app.include_router(content_router, prefix="/api/v1")
    app.dependency_overrides[session_dep] = db_dep
    app.dependency_overrides[get_settings] = lambda: settings
    configure_admin(app, settings)
    with TestClient(app) as client:
        client.get("/admin/login")
        assert (
            client.post(
                "/admin/login",
                data={
                    "username": "owner",
                    "password": "service-image-test",
                    "csrftoken": client.cookies["starlette_admin_csrftoken"],
                },
                follow_redirects=False,
            ).status_code
            == 303
        )
        edit_url = f"/admin/service/edit?pk={service_id}"
        editor = client.get(edit_url)
        assert editor.status_code == 200
        assert 'name="overview_heading"' in editor.text
        assert 'name="cover_image_caption"' in editor.text
        existing_service = client.get("/api/v1/services").json()[0]
        assert existing_service["overviewHeading"] == ""
        assert existing_service["imageCaption"] == ""
        form = {
            "csrftoken": client.cookies["starlette_admin_csrftoken"],
            "slug": "kitchen-renovation",
            "title": "Edited Kitchen Renovation",
            "short_description": "Updated service summary",
            "overview_heading": "Kitchen renovation from design to installation",
            "description": "First paragraph.\r\n\r\nSecond paragraph.",
            "includes_text": "Planning\nFinishing",
            "capabilities_text": "Cabinetry coordination",
            "expectations_text": "A defined scope",
            "scope_groups": "[]",
            "cover_image_alt": "Kitchen service image",
            "cover_image_caption": "Original photograph of the completed kitchen.",
            "seo_title": "",
            "seo_description": "",
            "published": "on",
        }
        response = client.post(
            edit_url,
            data=form,
            files={
                "cover_image": (
                    "service-image." + format_name.lower(),
                    image_bytes(format_name),
                    "image/" + format_name.lower(),
                )
            },
            follow_redirects=False,
        )
        assert response.status_code == 303, response.text
        service = client.get("/api/v1/services").json()[0]
        assert service["title"] == form["title"]
        assert service["overviewHeading"] == form["overview_heading"]
        assert service["description"] == form["description"]
        assert service["imageAlt"] == form["cover_image_alt"]
        assert service["imageCaption"] == form["cover_image_caption"]
        first_url = service["image"]
        image = client.get(first_url)
        assert image.status_code == 200 and image.headers["content-type"] == "image/webp"
        with Image.open(io.BytesIO(image.content)) as decoded:
            assert decoded.size == (80, 60)
        with Session(engine) as db:
            stored = db.get(Service, service_id)
            assert stored.cover_image["thumbnail"]
            thumbnail_key = stored.cover_image["thumbnail"]["key"]
        assert client.get(f"/admin/_files/torenovate-media/{thumbnail_key}").status_code == 200
        assert client.get(edit_url).status_code == 200
        # Saving text without another upload must preserve the selected image.
        assert client.post(edit_url, data=form, follow_redirects=False).status_code == 303
        assert client.get("/api/v1/services").json()[0]["image"] == first_url
        form["cover_image_caption"] = "Virtually staged with digital furnishings."
        replaced = client.post(
            edit_url,
            data=form,
            files={"cover_image": ("replacement.png", image_bytes("PNG", (140, 90)), "image/png")},
            follow_redirects=False,
        )
        assert replaced.status_code == 303, replaced.text
        service = client.get("/api/v1/services").json()[0]
        assert service["imageCaption"] == form["cover_image_caption"]
        replacement_url = service["image"]
        assert replacement_url != first_url
        assert client.get(replacement_url).status_code == 200
        form["overview_heading"] = ""
        form["cover_image_caption"] = " "
        assert client.post(edit_url, data=form, follow_redirects=False).status_code == 303
        service = client.get("/api/v1/services").json()[0]
        assert (service["overviewHeading"], service["imageCaption"]) == ("", "")
        form["cover_image_caption"] = "Caption without a selected photo."
        form["_cover_image-delete"] = "on"
        assert client.post(edit_url, data=form, follow_redirects=False).status_code == 303
        service = client.get("/api/v1/services").json()[0]
        assert service["image"] is None
        assert service["imageCaption"] == ""
        assert client.get(replacement_url).status_code == 404
        assert client.get(edit_url).status_code == 200
    engine.dispose()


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
        project = Project(
            slug="owner-project",
            title="Owner project",
            service=service,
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
        service = Service(
            slug="general-contracting",
            title="General Contracting",
            published=True,
            scope_groups=[
                {"title": "Planning & Coordination", "items": ["Project planning", ""]},
                {"title": "", "items": ["Ignored"]},
            ],
        )
        legacy_service = Service(slug="interior-renovation", title="Legacy", published=True)
        db.add_all([service, legacy_service])
        db.flush()
        published = Project(
            slug="published-project",
            title="Published",
            service=service,
            status="published",
            featured=True,
            gallery_layout="before-after",
        )
        hidden = Project(
            slug="hidden-project",
            title="Hidden",
            service=service,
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
    assert services[0]["primary"] is True
    assert services[0]["scopeGroups"] == [
        {"title": "Planning & Coordination", "items": ["Project planning"]}
    ]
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
        )
        db.add(project)
        db.commit()
        project_id = project.id

    monkeypatch.setattr(admin_tools, "get_engine", lambda: engine)
    monkeypatch.setattr("app.admin.setup.get_engine", lambda: engine)
    # Reproduce Windows hosts with no WebP MIME registration.
    monkeypatch.setattr("mimetypes.guess_type", lambda *args, **kwargs: (None, None))
    password_hash = make_password_hash("admin")
    settings = Settings(
        environment="test",
        admin_username="owner",
        admin_password_hash=password_hash,
        admin_secret_key="s" * 40,
        database_url="sqlite://",
        media_dir=str(tmp_path),
    )
    app = FastAPI()
    configure_admin(app, settings)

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
    preview = client.get(f"/admin-tools/projects/{project_id}/preview")
    assert preview.status_code == 200
    assert preview.headers["x-robots-tag"] == "noindex, nofollow"
    assert '<meta name="robots" content="noindex,nofollow">' in preview.text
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

    uploaded_page = client.get(f"/admin-tools/projects/{project_id}/media")
    assert uploaded_page.status_code == 200
    for key in (old_first_key, second_key):
        url = f"/admin/_files/torenovate-media/{key}"
        assert url in uploaded_page.text
        stored_image = client.get(url)
        assert stored_image.status_code == 200
        assert stored_image.headers["content-type"] == "image/webp"
        with Image.open(io.BytesIO(stored_image.content)) as decoded:
            assert decoded.format == "WEBP"
        anonymous = TestClient(app).get(url, follow_redirects=False)
        assert anonymous.status_code == 303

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


def test_isolated_admin_login_and_three_gallery_publication_lifecycle(
    tmp_path: Path, monkeypatch
) -> None:
    """One deterministic integration flow without touching the developer database or media."""

    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    monkeypatch.setattr("app.admin.setup.get_engine", lambda: engine)
    monkeypatch.setattr(admin_tools, "get_engine", lambda: engine)

    def db_dep():
        with Session(engine) as db:
            yield db

    settings = Settings(
        _env_file=None,
        environment="test",
        admin_username="owner",
        admin_password_hash=make_password_hash("admin-test-password"),
        admin_secret_key="integration-test-secret-key-that-is-long-enough",
        database_url="sqlite://",
        media_dir=str(tmp_path),
    )
    app = FastAPI()
    app.include_router(content_router, prefix="/api/v1")
    app.dependency_overrides[session_dep] = db_dep
    app.dependency_overrides[get_settings] = lambda: settings
    configure_admin(app, settings)

    with TestClient(app) as client:
        assert client.get("/admin/", follow_redirects=False).status_code == 303
        assert client.get("/admin/login").status_code == 200
        csrf = client.cookies.get("starlette_admin_csrftoken")
        assert csrf
        assert (
            client.post(
                "/admin/login",
                data={"username": "owner", "password": "wrong", "csrftoken": csrf},
            ).status_code
            == 400
        )
        login = client.post(
            "/admin/login",
            data={
                "username": "owner",
                "password": "admin-test-password",
                "csrftoken": csrf,
            },
            follow_redirects=False,
        )
        assert login.status_code == 303
        assert client.get("/admin/").status_code == 200

        canonical = [
            ("general-contracting", "General Contracting"),
            ("basement-renovation", "Basement Renovation"),
            ("kitchen-renovation", "Kitchen Renovation"),
            ("bathroom-renovation", "Bathroom Renovation"),
            ("exterior-decks", "Decks and Exterior"),
        ]
        with Session(engine) as db:
            services = {}
            for slug, title in canonical:
                service = Service(slug=slug, title=title, published=True)
                db.add(service)
                services[slug] = service
            db.add_all(
                [
                    Service(slug="interior-renovation", title="Legacy Interior", published=False),
                ]
            )
            db.flush()
            layouts = [
                ("stage5-bda-test", "before-during-after", ["before", "during", "after"]),
                ("stage5-ba-test", "before-after", ["before", "after"]),
                ("stage5-final-test", "final-only", ["final"]),
            ]
            project_ids = {}
            for project_index, (slug, layout, stages) in enumerate(layouts):
                project = Project(
                    slug=slug,
                    title=f"Stage 5 isolated {layout} test",
                    service=services["general-contracting"],
                    status="draft",
                    featured=False,
                    gallery_layout=layout,
                    summary="Isolated validation record; never genuine portfolio content.",
                )
                db.add(project)
                db.flush()
                project_ids[slug] = project.id
                photos = []
                for image_index, stage in enumerate(stages):
                    key = f"projects/{slug}-{stage}.webp"
                    image_path = tmp_path / key
                    image_path.parent.mkdir(parents=True, exist_ok=True)
                    image_path.write_bytes(image_bytes("WEBP", (120, 80)))
                    photo = ProjectImage(
                        project=project,
                        stage=stage,
                        sort_order=(image_index + 1) * 10,
                        alt_text=f"{slug} {stage}",
                        caption="" if image_index == 0 else f"Optional {stage} caption",
                        illustrative=project_index == 0,
                        file={"key": key, "width": 120, "height": 80},
                    )
                    db.add(photo)
                    photos.append(photo)
                db.flush()
                project.cover_image_id = photos[-1].id
            db.commit()

        assert client.get("/api/v1/projects").json() == []
        # Exercise the actual admin pages: ORM-only tests miss permission hooks
        # called by the templates and relation selectors used by the create form.
        for key in ("service", "quote-request", "project"):
            assert client.get(f"/admin/{key}/list").status_code == 200
        for key in ("service", "quote-request"):
            assert client.get(f"/admin/{key}/create").status_code == 403
        assert client.get("/admin/category/list").status_code == 404

        create_form = client.get("/admin/project/create")
        assert create_form.status_code == 200
        assert 'name="slug"' in create_form.text
        assert 'name="service"' in create_form.text
        assert 'name="category"' not in create_form.text
        assert "/admin/category/" not in create_form.text
        for key in ("service", "project"):
            lookup = client.get(f"/admin/_api/{key}/relation-lookup")
            assert lookup.status_code == 200
            items = lookup.json()["items"]
            assert items
            if key == "service":
                assert lookup.json()["total"] == 5
                assert {item["slug"] for item in items} == {slug for slug, _ in canonical}
                legacy_search = client.get(
                    f"/admin/_api/{key}/relation-lookup", params={"q": "Legacy Interior"}
                )
                assert legacy_search.json() == {"items": [], "total": 0}
            for item in items:
                assert item["_meta"]["repr"] == item["title"]
                assert item["_meta"]["select2"] == {
                    "result": f"<span>{escape(item['title'])}</span>",
                    "selection": f"<span>{escape(item['title'])}</span>",
                }
            selected = client.get(
                f"/admin/_api/{key}/relation-lookup", params={"pks": items[0]["id"]}
            )
            assert selected.status_code == 200
            assert selected.json()["items"][0]["_meta"] == items[0]["_meta"]
        with Session(engine) as db:
            service_id = db.scalar(select(Service.id).where(Service.slug == "general-contracting"))
        form_data = {
            "csrftoken": client.cookies.get("starlette_admin_csrftoken"),
            "title": "Admin form regression project",
            "slug": "admin-form-regression-project",
            "service": str(service_id),
            "gallery_layout": "final-only",
            "status": "draft",
            "location": "",
            "summary": "",
            "description": "",
            "objectives_text": "",
            "scope_text": "",
            "details_text": "",
            "seo_title": "",
            "seo_description": "",
        }
        created = client.post("/admin/project/create", data=form_data, follow_redirects=False)
        assert created.status_code == 303, created.text
        with Session(engine) as db:
            project = db.scalar(select(Project).where(Project.slug == form_data["slug"]))
            assert project is not None
            assert project.status == "draft"
            created_id = project.id
        assert client.get("/api/v1/projects").json() == []
        form_data["status"] = "published"
        updated = client.post(
            f"/admin/project/edit?pk={created_id}", data=form_data, follow_redirects=False
        )
        assert updated.status_code == 303, updated.text
        assert [p["slug"] for p in client.get("/api/v1/projects").json()] == [form_data["slug"]]
        with Session(engine) as db:
            kitchen_id = db.scalar(select(Service.id).where(Service.slug == "kitchen-renovation"))
        form_data["service"] = str(kitchen_id)
        # A stale client cannot independently choose a category anymore.
        form_data["category"] = str(service_id)
        changed = client.post(
            f"/admin/project/edit?pk={created_id}", data=form_data, follow_redirects=False
        )
        assert changed.status_code == 303, changed.text
        detail = client.get(f"/api/v1/projects/{form_data['slug']}").json()
        assert detail["serviceSlug"] == detail["categorySlug"] == "kitchen-renovation"
        assert detail["serviceTitle"] == detail["category"] == "Kitchen Renovation"
        with Session(engine) as db:
            db.get(Service, kitchen_id).title = "Updated kitchen service"
            db.commit()
        for result in (
            client.get("/api/v1/projects").json()[0],
            client.get(f"/api/v1/projects/{form_data['slug']}").json(),
        ):
            assert result["serviceTitle"] == result["category"] == "Updated kitchen service"
        edit_form = client.get(f"/admin/project/edit?pk={created_id}")
        assert edit_form.status_code == 200
        assert 'name="category"' not in edit_form.text
        with Session(engine) as db:
            db.delete(db.get(Project, created_id))
            db.commit()

        for project_id in project_ids.values():
            preview = client.get(f"/admin-tools/projects/{project_id}/preview")
            assert preview.status_code == 200
            assert preview.headers["x-robots-tag"] == "noindex, nofollow"

        with Session(engine) as db:
            for project in db.scalars(select(Project)).all():
                project.status = "published"
            db.commit()

        services_payload = client.get("/api/v1/services").json()
        assert {item["slug"] for item in services_payload} == {slug for slug, _ in canonical}
        projects_payload = client.get("/api/v1/projects").json()
        assert len(projects_payload) == 3
        by_slug = {item["slug"]: item for item in projects_payload}
        assert [image["stage"] for image in by_slug["stage5-bda-test"]["images"]] == [
            "before",
            "during",
            "after",
        ]
        assert [image["stage"] for image in by_slug["stage5-ba-test"]["images"]] == [
            "before",
            "after",
        ]
        assert [image["stage"] for image in by_slug["stage5-final-test"]["images"]] == ["final"]
        for payload in projects_payload:
            assert payload["coverImageId"] == payload["images"][-1]["id"]
            assert payload["images"][0]["caption"] == ""
            assert payload["images"][0]["width"] == 120
            assert payload["images"][0]["height"] == 80
            assert client.get(f"/api/v1/projects/{payload['slug']}").status_code == 200
            for image in payload["images"]:
                response = client.get(image["url"])
                assert response.status_code == 200
                assert response.headers["content-type"] == "image/webp"
                with Image.open(io.BytesIO(response.content)) as decoded:
                    assert decoded.format == "WEBP"
        assert all(image["illustrative"] for image in by_slug["stage5-bda-test"]["images"])

        with Session(engine) as db:
            featured = db.scalar(select(Project).where(Project.slug == "stage5-final-test"))
            featured.featured = True
            db.commit()
        assert (
            next(
                item
                for item in client.get("/api/v1/projects").json()
                if item["slug"] == "stage5-final-test"
            )["featured"]
            is True
        )

        with Session(engine) as db:
            hidden = db.scalar(select(Project).where(Project.slug == "stage5-ba-test"))
            hidden.status = "hidden"
            hidden_key = hidden.images[0].file["key"]
            db.commit()
        assert client.get("/api/v1/projects/stage5-ba-test").status_code == 404
        assert client.get(f"/api/v1/media/{hidden_key}").status_code == 404

    engine.dispose()
