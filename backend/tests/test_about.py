"""The real About owner form, neutral initialization, and publication contract."""

import re
from html import unescape

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.admin.security import make_password_hash
from app.admin.setup import configure_admin
from app.api.v1.endpoints.content import router, session_dep
from app.core.config import Settings, get_settings
from app.db.base import Base
from app.models.cms import PageContent, Project, Service
from app.schemas.about import AboutFields
from app.services.about import about_editor_values, ensure_about_page
from scripts.seed_catalog import seed_catalog


@pytest.fixture
def about_client(tmp_path, monkeypatch):
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    for module in ("setup", "tools", "homepage", "about"):
        monkeypatch.setattr(f"app.admin.{module}.get_engine", lambda: engine)
    settings = Settings(
        _env_file=None,
        environment="test",
        database_url="sqlite://",
        admin_username="owner",
        admin_password_hash=make_password_hash("about-test-only"),
        admin_secret_key="isolated-about-page-test-session-secret-123456",
        media_dir=str(tmp_path),
    )

    def db_dep():
        with Session(engine) as db:
            yield db

    app = FastAPI()
    app.include_router(router, prefix="/api/v1")
    app.dependency_overrides[session_dep] = db_dep
    app.dependency_overrides[get_settings] = lambda: settings
    configure_admin(app, settings)
    with TestClient(app) as client:
        yield client, engine
    engine.dispose()


def login(client):
    client.get("/admin/login")
    assert (
        client.post(
            "/admin/login",
            data={
                "username": "owner",
                "password": "about-test-only",
                "csrftoken": client.cookies["starlette_admin_csrftoken"],
            },
            follow_redirects=False,
        ).status_code
        == 303
    )


def form(client):
    response = client.get("/admin/about-page")
    assert response.status_code == 200, response.text
    fields = {
        name: unescape(value)
        for name, value in re.findall(
            r'<input[^>]*name="([^"]+)"[^>]*value="([^"]*)"', response.text
        )
    }
    fields.update(
        {
            name: unescape(value)
            for name, value in re.findall(
                r'<textarea[^>]*name="([^"]+)"[^>]*>(.*?)</textarea>', response.text, re.S
            )
        }
    )
    assert set(AboutFields.model_fields) <= fields.keys()
    fields["action"] = "publish"
    return fields


def save(client, fields=None, **changes):
    values = form(client) if fields is None else fields.copy()
    values.update(changes)
    return client.post("/admin/about-page", data=values, follow_redirects=False)


def test_catalog_initializes_about_once_without_claims_or_overwriting(about_client):
    client, engine = about_client
    with Session(engine) as db:
        existing = Service(slug="kitchen-renovation", title="Owner title", published=True)
        db.add(existing)
        db.commit()
        assert seed_catalog(db) is True
        db.commit()
        assert seed_catalog(db) is False
        db.commit()
        assert db.scalar(select(func.count()).select_from(PageContent)) == 1
        assert db.scalar(select(func.count()).select_from(Service)) == 5
        assert existing.title == "Owner title" and existing.published
    response = client.get("/api/v1/pages/about")
    assert response.status_code == 200
    page = response.json()
    assert page["headline"] == "About TORENOVATE"
    assert page["structuredData"]["nameRoots"]["text"] == ""
    assert page["structuredData"]["mission"]["text"] == ""
    assert page["structuredData"]["warranty"]["text"] == ""
    assert "credibility" not in page["structuredData"]
    assert "reviews" not in page["structuredData"]


def test_real_about_fields_save_publish_and_shared_sources_preserved(about_client):
    client, engine = about_client
    with Session(engine) as db:
        home = PageContent(
            page_key="home",
            headline="Keep Home",
            published=True,
            structured_data={
                "reviews": [
                    {
                        "reviewer": "Shared",
                        "text": "Keep review",
                        "source": "Test",
                        "approved": True,
                    }
                ]
            },
        )
        service = Service(slug="general-contracting", title="General Contracting", published=True)
        db.add_all(
            [
                home,
                Project(
                    slug="shared-project",
                    title="Keep project",
                    service=service,
                    featured=True,
                    status="published",
                ),
            ]
        )
        db.commit()
    login(client)
    editor = client.get("/admin/about-page")
    assert 'name="page_key"' not in editor.text and 'name="structured_data"' not in editor.text
    assert "About Page Management" in client.get("/admin/").text
    assert save(client, headline="Prepared privately", action="save").status_code == 303
    assert client.get("/api/v1/pages/about").status_code == 404
    response = save(
        client,
        headline="Owner About heading",
        intro="Owner introduction",
        story_text="Approved company story.",
        mission_text="Approved mission.",
        positioning_text="Approved positioning.",
        value_1_title="First value",
        value_1_text="Approved first value.",
        credibility_text="Verified background.",
        warranty_text="Approved agreement-specific support.",
        projects_title="Our projects",
        cta_title="Talk with us",
        seo_title="Owner SEO title",
        seo_description="Owner SEO description",
    )
    assert response.status_code == 303, response.text
    assert "saved successfully" in client.get(response.headers["location"]).text
    page = client.get("/api/v1/pages/about").json()
    assert page["headline"] == "Owner About heading" and page["seoTitle"] == "Owner SEO title"
    assert page["structuredData"]["nameRoots"]["text"] == "Approved company story."
    assert page["structuredData"]["mission"]["text"] == "Approved mission."
    assert page["structuredData"]["positioning"]["text"] == "Approved positioning."
    assert page["structuredData"]["workingApproach"]["items"][0]["title"] == "First value"
    assert page["structuredData"]["about"]["ctaTitle"] == "Talk with us"
    assert (
        client.get("/api/v1/pages/home").json()["structuredData"]["reviews"][0]["reviewer"]
        == "Shared"
    )
    assert client.get("/api/v1/projects").json()[0]["slug"] == "shared-project"
    assert len(client.get("/api/v1/services").json()) == 1
    assert save(client, action="unpublish").status_code == 303
    assert client.get("/api/v1/pages/about").status_code == 404
    with Session(engine) as db:
        assert ensure_about_page(db)[1] is False
        db.commit()
    assert client.get("/api/v1/pages/about").status_code == 404


def test_legacy_content_extras_and_draft_survive_seed_and_edit(about_client):
    client, engine = about_client
    structured = {
        "nameRoots": {"title": "Legacy story", "text": "Existing history", "extra": 7},
        "positioning": {"title": "Existing approach", "text": "Existing position"},
        "warranty": {"title": "Existing terms", "text": "Existing coverage"},
        "credibility": [{"title": "Existing evidence", "text": "Keep", "approved": True}],
        "reviews": [{"text": "Legacy stored review", "approved": False}],
        "configuration": {"preserve": True},
    }
    with Session(engine) as db:
        page = PageContent(
            page_key="about",
            headline="Existing heading",
            body="Keep body",
            structured_data=structured,
            published=False,
        )
        db.add(page)
        db.commit()
        assert ensure_about_page(db) == (page, False)
        assert page.structured_data == structured and not page.published
        assert about_editor_values(page)["story_text"] == "Existing history"
    login(client)
    assert save(client, headline="Updated heading").status_code == 303
    data = client.get("/api/v1/pages/about").json()
    assert data["body"] == "Keep body"
    assert data["structuredData"]["nameRoots"]["extra"] == 7
    assert data["structuredData"]["nameRoots"]["text"] == "Existing history"
    assert data["structuredData"]["configuration"] == {"preserve": True}
    with Session(engine) as db:
        assert db.scalar(select(PageContent)).structured_data["reviews"] == structured["reviews"]


def test_about_permissions_validation_stale_form_and_generic_guard(about_client):
    client, engine = about_client
    assert client.get("/admin/about-page", follow_redirects=False).status_code == 303
    assert client.post("/admin/about-page", data={}).status_code == 403
    login(client)
    data = form(client)
    assert save(client, data, csrf="invalid").status_code == 403
    assert save(client, data, headline="x" * 301).status_code == 422
    assert save(client, data).status_code == 303
    assert save(client, data, headline="Stale copy").status_code == 409
    with Session(engine) as db:
        page = db.scalar(select(PageContent))
        page_id = page.id
    assert client.get(f"/admin/page-content/edit?pk={page_id}").status_code in {403, 404}
    response = client.post(
        "/admin/page-content/create",
        data={
            "csrftoken": client.cookies["starlette_admin_csrftoken"],
            "page_key": "about",
            "headline": "Duplicate",
            "intro": "",
            "body": "",
            "structured_data": "{}",
            "seo_title": "",
            "seo_description": "",
        },
    )
    assert response.status_code == 422
    with Session(engine) as db:
        assert db.scalar(select(func.count()).select_from(PageContent)) == 1
