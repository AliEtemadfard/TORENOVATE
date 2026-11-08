"""Database-backed public CMS tests (SQLite, no external services)."""

from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.api.v1.endpoints.content import router, session_dep
from app.core.config import Settings, get_settings
from app.db.base import Base
from app.models.cms import PageContent, Project, ProjectImage, Service


@pytest.mark.parametrize(
    ("extension", "content_type"),
    [("png", "image/png"), ("webp", "image/webp"), ("jpg", "image/jpeg")],
)
def test_draft_hidden_published_and_photos(
    tmp_path: Path, monkeypatch, extension: str, content_type: str
) -> None:
    # The host's MIME database must not control whether CMS images are served.
    monkeypatch.setattr("mimetypes.guess_type", lambda *args, **kwargs: (None, None))
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)

    def db_dep():
        with Session(engine) as session:
            yield session

    app = FastAPI()
    app.include_router(router, prefix="/api/v1")
    app.dependency_overrides[session_dep] = db_dep
    app.dependency_overrides[get_settings] = lambda: Settings(
        media_dir=str(tmp_path), environment="test"
    )
    client = TestClient(app)
    with Session(engine) as db:
        service = Service(slug="kitchen-renovation", title="Kitchen", published=True)
        project = Project(
            slug="first-kitchen",
            title="A real renovation",
            service=service,
            status="draft",
            featured=True,
            gallery_layout="final-only",
        )
        db.add(project)
        db.commit()
    assert client.get("/api/v1/projects").json() == []
    with Session(engine) as db:
        project = db.query(Project).one()
        project.status = "published"
        db.add(
            ProjectImage(
                project=project,
                stage="final",
                sort_order=20,
                alt_text="Completed kitchen",
                caption="Approved caption",
                file={"key": f"projects/kitchen.{extension}"},
            )
        )
        db.commit()
    image_path = tmp_path / "projects" / f"kitchen.{extension}"
    image_path.parent.mkdir(parents=True, exist_ok=True)
    image_path.write_bytes(b"demo")
    payload = client.get("/api/v1/projects").json()
    assert len(payload) == 1
    image_url = f"/api/v1/media/projects/kitchen.{extension}"
    assert payload[0]["afterImages"][0]["url"].endswith(image_url)
    assert payload[0]["images"][0]["stage"] == "final"
    assert payload[0]["images"][0]["caption"] == "Approved caption"
    assert payload[0]["galleryLayout"] == "final-only"
    assert client.get("/api/v1/projects/first-kitchen").status_code == 200
    photo = client.get(image_url)
    assert photo.status_code == 200
    assert photo.headers["content-type"] == content_type
    assert photo.content == image_path.read_bytes()
    with Session(engine) as db:
        db.query(Project).one().status = "hidden"
        db.commit()
    assert client.get("/api/v1/projects").json() == []
    assert client.get("/api/v1/projects/first-kitchen").status_code == 404
    assert client.get(image_url).status_code == 404
    assert client.get("/api/v1/media/../secret.txt").status_code != 200
    engine.dispose()


def test_pages_must_be_published() -> None:
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)

    def db_dep():
        with Session(engine) as session:
            yield session

    app = FastAPI()
    app.include_router(router, prefix="/api/v1")
    app.dependency_overrides[session_dep] = db_dep
    client = TestClient(app)
    with Session(engine) as db:
        db.add(PageContent(page_key="home", headline="Hello", published=False))
        db.commit()
    assert client.get("/api/v1/pages/home").status_code == 404
    with Session(engine) as db:
        db.query(PageContent).one().published = True
        db.commit()
    assert client.get("/api/v1/pages/home").json()["headline"] == "Hello"
    engine.dispose()
