from fastapi.responses import Response
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.api.v1.endpoints.content import session_dep
from app.core.config import Settings, get_settings
from app.db.base import Base
from app.main import create_app
from app.models.cms import PageContent


def test_backend_responses_are_excluded_but_successful_public_images_are_crawlable(tmp_path):
    settings = Settings(
        _env_file=None, environment="test", database_url=None, media_dir=str(tmp_path)
    )
    app = create_app(settings)
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)

    def database():
        with Session(engine) as db:
            yield db

    app.dependency_overrides[session_dep] = database
    app.dependency_overrides[get_settings] = lambda: settings
    image_path = tmp_path / "pages" / "indexing-test.webp"
    image_path.parent.mkdir()
    image_path.write_bytes(b"image")
    with Session(engine) as db:
        db.add(
            PageContent(
                page_key="home",
                published=True,
                structured_data={"hero": {"image": {"key": "pages/indexing-test.webp"}}},
            )
        )
        db.commit()

    @app.get("/admin/login")
    def login_page():
        return Response("Login", media_type="text/html")

    with TestClient(app) as client:
        for path, status in [
            ("/admin/login", 200),
            ("/admin-tools/indexing-test", 404),
            ("/api/v1/health", 200),
            ("/api/v1/quote-requests", 405),
            ("/api/v1/media/pages/indexing-error.webp", 404),
        ]:
            response = client.get(path)
            assert response.status_code == status
            assert response.headers["x-robots-tag"] == "noindex, nofollow"
        image = client.get("/api/v1/media/pages/indexing-test.webp")
        assert image.status_code == 200
        assert "x-robots-tag" not in image.headers
        partial_image = client.get(
            "/api/v1/media/pages/indexing-test.webp", headers={"Range": "bytes=0-1"}
        )
        assert partial_image.status_code == 206
        assert "x-robots-tag" not in partial_image.headers
    engine.dispose()
