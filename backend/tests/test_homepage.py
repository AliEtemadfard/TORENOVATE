"""Actual owner forms, media authorization, and public homepage contract."""

import io
import re
from html import unescape

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.admin.security import make_password_hash
from app.admin.setup import configure_admin
from app.api.v1.endpoints.content import router, session_dep
from app.core.config import Settings, get_settings
from app.db.base import Base
from app.models.cms import PageContent


@pytest.fixture
def homepage_client(tmp_path, monkeypatch):
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    for module in ("setup", "tools", "homepage"):
        monkeypatch.setattr(f"app.admin.{module}.get_engine", lambda: engine)
    settings = Settings(
        _env_file=None,
        environment="test",
        database_url="sqlite://",
        admin_username="owner",
        admin_password_hash=make_password_hash("homepage-test-only"),
        admin_secret_key="homepage-isolated-test-secret-key-123456",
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
        yield client, engine, tmp_path
    engine.dispose()


def login(client):
    client.get("/admin/login")
    response = client.post(
        "/admin/login",
        data={
            "username": "owner",
            "password": "homepage-test-only",
            "csrftoken": client.cookies["starlette_admin_csrftoken"],
        },
        follow_redirects=False,
    )
    assert response.status_code == 303


def form_values(client):
    response = client.get("/admin/homepage")
    assert response.status_code == 200, response.text
    fields = {
        name: unescape(value)
        for name, value in re.findall(
            r'<input[^>]*name="([^"]+)"[^>]*value="([^"]*)"', response.text
        )
        if not name.startswith("review_")
    }
    for name, value in re.findall(
        r'<textarea[^>]*name="([^"]+)"[^>]*>(.*?)</textarea>', response.text, re.S
    ):
        if not name.startswith("review_"):
            fields[name] = unescape(value)
    fields["action"] = "publish"
    return fields


def save(client, data=None, files=None, **changes):
    fields = form_values(client) if data is None else data.copy()
    fields.update(changes)
    return client.post("/admin/homepage", data=fields, files=files, follow_redirects=False)


def add_review(data, key, *, approved=False, **changes):
    ids = data.setdefault("review_id", [])
    ids.append(key)
    values = {
        "reviewer": "Test customer",
        "text": "Approved test quotation.",
        "source": "Google",
        "rating": "5",
        "date": "2026-11-15",
        "href": "https://example.com/review",
        **changes,
    }
    data.update({f"review_{key}_{name}": value for name, value in values.items()})
    if approved:
        data[f"review_{key}_approved"] = "on"


def public(client):
    response = client.get("/api/v1/pages/home")
    assert response.status_code == 200, response.text
    return response.json()


def png(format_name="PNG"):
    output = io.BytesIO()
    Image.new("RGB", (120, 80), "navy").save(output, format=format_name)
    return output.getvalue()


def test_owner_copy_publication_and_preservation(homepage_client):
    client, engine, _ = homepage_client
    with Session(engine) as db:
        db.add(
            PageContent(
                page_key="home",
                published=True,
                headline="Existing heading",
                body="Keep body",
                seo_title="Keep SEO",
                structured_data={
                    "credibility": [{"title": "Approved", "text": "Evidence", "approved": True}],
                    "awards": [{"title": "Keep award", "approved": True}],
                    "warranty": {"title": "Keep warranty"},
                    "custom": {"keep": True},
                },
            )
        )
        db.commit()
    login(client)
    editor = client.get("/admin/homepage")
    assert all(
        title in editor.text
        for title in (
            "Hero Section",
            "Company Introduction",
            "Customer Reviews",
            "Review Platform Links",
        )
    )
    assert 'name="page_key"' not in editor.text
    assert 'name="structured_data"' not in editor.text
    response = save(
        client,
        headline="New hero",
        intro="New description",
        label="New label",
        heading="A longer company introduction",
        description="Long copy " * 200,
        link_text="Meet our team",
        link_url="/about?from=home",
        action="save",
    )
    assert response.status_code == 303, response.text
    assert client.get(response.headers["location"]).status_code == 200
    payload = public(client)
    assert (payload["headline"], payload["intro"]) == ("New hero", "New description")
    assert payload["structuredData"]["introduction"]["link_text"] == "Meet our team"
    assert payload["body"] == "Keep body" and payload["seoTitle"] == "Keep SEO"
    assert payload["structuredData"]["custom"] == {"keep": True}
    assert payload["structuredData"]["warranty"] == {"title": "Keep warranty"}
    assert payload["structuredData"]["awards"][0]["title"] == "Keep award"
    assert save(client, action="unpublish").status_code == 303
    assert client.get("/api/v1/pages/home").status_code == 404
    assert save(client, action="publish").status_code == 303


def test_reviews_approval_edit_order_disable_delete_and_empty_links(homepage_client):
    client, engine, _ = homepage_client
    with Session(engine) as db:
        db.add(
            PageContent(
                page_key="home",
                published=True,
                structured_data={
                    "reviews": [
                        {
                            "id": "keep-original-id",
                            "reviewer": "Legacy customer",
                            "text": "Keep verified content",
                            "source": "HomeStars",
                            "approved": True,
                            "extra": "Keep extra",
                        },
                        {"reviewer": "Unapproved legacy", "text": "Private", "source": "Other"},
                    ]
                },
            )
        )
        db.commit()
    login(client)
    assert len(public(client)["structuredData"]["reviews"]) == 1
    data = form_values(client)
    add_review(
        data,
        "existing-0",
        approved=True,
        reviewer="Legacy customer",
        text="Edited quotation",
        rating="4",
        href="https://example.com/edited",
    )
    add_review(data, "existing-1", reviewer="Unapproved legacy")
    add_review(data, "new-test")
    data.update(
        googleReviews="https://example.com/google", homeStars="https://example.com/homestars"
    )
    assert save(client, data).status_code == 303
    managed = public(client)["structuredData"]
    assert len(managed["reviews"]) == 1
    assert managed["reviews"][0]["rating"] == 4
    with Session(engine) as db:
        stored = db.scalar(select(PageContent)).structured_data["reviews"]
        assert stored[0]["id"] == "keep-original-id" and stored[0]["extra"] == "Keep extra"
        assert stored[1]["approved"] is False
        assert len(stored) == 3
    data = form_values(client)
    add_review(data, "existing-2", approved=True, reviewer="Second approved")
    add_review(data, "existing-0", approved=True, reviewer="First approved")
    assert save(client, data).status_code == 303
    assert [item["reviewer"] for item in public(client)["structuredData"]["reviews"]] == [
        "Second approved",
        "First approved",
    ]
    data = form_values(client)
    add_review(data, "existing-0", reviewer="Disabled")
    assert save(client, data, googleReviews="", homeStars="").status_code == 303
    assert public(client)["structuredData"]["reviews"] == []
    assert public(client)["structuredData"]["profiles"] == {"googleReviews": "", "homeStars": ""}
    assert save(client).status_code == 303
    with Session(engine) as db:
        assert db.scalar(select(PageContent)).structured_data["reviews"] == []


@pytest.mark.parametrize("format_name", ["PNG", "JPEG", "WEBP"])
def test_hero_upload_replace_remove_and_public_authorization(homepage_client, format_name):
    client, _, media_root = homepage_client
    login(client)
    response = save(
        client,
        files={"hero_image": ("photo.jpg", png(format_name), "image/jpeg")},
        hero_alt="Real company photo",
        action="save",
    )
    assert response.status_code == 303, response.text
    assert client.get("/api/v1/pages/home").status_code == 404
    paths = list((media_root / "pages").glob("*.webp"))
    assert len(paths) == 1
    first_key = f"pages/{paths[0].name}"
    assert client.get(f"/api/v1/media/{first_key}").status_code == 404
    assert save(client).status_code == 303
    hero = public(client)["structuredData"]["hero"]
    assert hero["illustrative"] is False and hero["alt"] == "Real company photo"
    image = client.get(hero["imageUrl"])
    assert image.status_code == 200 and image.headers["content-type"] == "image/webp"
    with Image.open(io.BytesIO(image.content)) as decoded:
        assert decoded.size == (120, 80) and decoded.getexif() == {}
    assert "Current custom hero image" in client.get("/admin/homepage").text
    assert (
        save(client, files={"hero_image": ("replacement.png", png(), "image/png")}).status_code
        == 303
    )
    assert public(client)["structuredData"]["hero"]["imageUrl"] != hero["imageUrl"]
    assert client.get(hero["imageUrl"]).status_code == 404
    # Retained files cannot be deleted accidentally if another record references them.
    assert paths[0].is_file()
    assert save(client, remove_image="on").status_code == 303
    assert public(client)["structuredData"]["hero"]["imageUrl"] is None


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("link_url", "javascript:alert(1)"),
        ("link_url", "//evil.example/path"),
        ("googleReviews", "javascript:alert(1)"),
        ("homeStars", "https://user:pass@example.com"),
        ("homeStars", "https://example.com:99999"),
        ("homeStars", "https://%"),
        ("homeStars", "https://exa<mple.com"),
        ("headline", "x" * 301),
    ],
)
def test_backend_rejects_invalid_values(homepage_client, field, value):
    client, _, _ = homepage_client
    login(client)
    response = save(client, **{field: value})
    assert response.status_code == 422
    assert "Please correct the following" in response.text
    assert client.get("/api/v1/pages/home").status_code == 404


def test_permissions_csrf_stale_writes_and_generic_editor_guard(homepage_client):
    client, engine, _ = homepage_client
    assert client.get("/admin/homepage", follow_redirects=False).status_code == 303
    assert client.post("/admin/homepage", data={}).status_code in {303, 403}
    login(client)
    data = form_values(client)
    assert save(client, data, csrf="invalid").status_code == 403
    assert save(client, data).status_code == 303
    assert save(client, data, headline="Stale copy").status_code == 409
    assert public(client)["headline"] != "Stale copy"
    with Session(engine) as db:
        page_id = db.scalar(select(PageContent.id))
    assert client.get(f"/admin/page-content/edit?pk={page_id}").status_code in {403, 404}
    assert (
        client.post(
            "/admin/page-content/create",
            data={
                "csrftoken": client.cookies["starlette_admin_csrftoken"],
                "page_key": "home",
                "headline": "Other editor",
                "intro": "",
                "body": "",
                "structured_data": "{}",
                "seo_title": "",
                "seo_description": "",
            },
        ).status_code
        == 422
    )


def test_invalid_upload_and_review_rejected_without_saving(homepage_client):
    client, _, media_root = homepage_client
    login(client)
    response = save(client, files={"hero_image": ("fake.png", b"not an image", "image/png")})
    assert response.status_code == 422
    assert "not a safe, supported image" in response.text
    assert not list(media_root.rglob("*.webp"))
    data = form_values(client)
    add_review(data, "new-invalid", approved=True, rating="6", href="javascript:alert(1)")
    assert save(client, data).status_code == 422
    assert client.get("/api/v1/pages/home").status_code == 404
