import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.api.v1.endpoints import quotes
from app.core.config import Settings, get_settings
from app.db.base import Base
from app.models.cms import Project, QuoteRequest, Service


@pytest.fixture
def quote_app():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        service = Service(slug="kitchen-renovation", title="Kitchen Renovation", published=True)
        db.add(
            Project(
                slug="sample-project", title="Test project", status="published", service=service
            )
        )
        db.commit()

    def db_dep():
        with Session(engine) as session:
            yield session

    settings = Settings(
        _env_file=None,
        environment="test",
        database_url="sqlite://",
        quote_rate_limit=5,
        quote_rate_window_seconds=600,
    )
    app = FastAPI()
    app.include_router(quotes.router, prefix="/api/v1")
    app.dependency_overrides[quotes.session_dep] = db_dep
    app.dependency_overrides[get_settings] = lambda: settings
    quotes.rate_limiter.clear()
    yield TestClient(app), engine, settings
    quotes.rate_limiter.clear()
    engine.dispose()


def valid_payload(**overrides):
    payload = {
        "name": "Home Owner",
        "email": "OWNER@Example.com",
        "phone": "416-555-0100",
        "location": "Toronto",
        "service": "kitchen-renovation",
        "project": "sample-project",
        "timing": "Within 6 months",
        "description": "We would like to renovate our kitchen this summer.",
        "budget": "$50,000-$75,000",
        "idempotencyKey": "request-key-1234567890",
        "website": "",
    }
    payload.update(overrides)
    return payload


def test_quote_request_is_validated_stored_and_private(quote_app) -> None:
    client, engine, _ = quote_app
    response = client.post("/api/v1/quote-requests", json=valid_payload())

    assert response.status_code == 201
    assert response.json()["status"] == "received"
    assert isinstance(response.json()["requestId"], int)
    assert client.get("/api/v1/quote-requests").status_code == 405
    with Session(engine) as db:
        stored = db.scalar(select(QuoteRequest))
        assert stored.email == "owner@example.com"
        assert stored.status == "new"
        assert stored.description.startswith("We would like")


def test_quote_request_is_idempotent(quote_app) -> None:
    client, engine, _ = quote_app
    first = client.post("/api/v1/quote-requests", json=valid_payload())
    second = client.post("/api/v1/quote-requests", json=valid_payload())

    assert first.status_code == second.status_code == 201
    assert first.json()["requestId"] == second.json()["requestId"]
    with Session(engine) as db:
        assert db.scalar(select(func.count()).select_from(QuoteRequest)) == 1


@pytest.mark.parametrize(
    "override",
    [
        {"email": "not-an-email"},
        {"description": "too short"},
        {"service": "unapproved-service"},
        {"project": "Unsafe Project"},
    ],
)
def test_quote_request_rejects_invalid_input(quote_app, override) -> None:
    client, engine, _ = quote_app
    response = client.post("/api/v1/quote-requests", json=valid_payload(**override))

    assert response.status_code == 422
    with Session(engine) as db:
        assert db.scalar(select(func.count()).select_from(QuoteRequest)) == 0


def test_honeypot_is_accepted_without_storage(quote_app) -> None:
    client, engine, _ = quote_app
    response = client.post(
        "/api/v1/quote-requests", json=valid_payload(website="https://spam.example")
    )

    assert response.status_code == 201
    assert response.json() == {"status": "received", "requestId": None}
    with Session(engine) as db:
        assert db.scalar(select(func.count()).select_from(QuoteRequest)) == 0


def test_quote_request_rate_limit(quote_app) -> None:
    client, _, settings = quote_app
    settings.quote_rate_limit = 1
    first = client.post("/api/v1/quote-requests", json=valid_payload())
    second = client.post(
        "/api/v1/quote-requests",
        json=valid_payload(idempotencyKey="another-request-key-123456"),
    )

    assert first.status_code == 201
    assert second.status_code == 429


def test_quote_context_tracks_current_publication_and_project_service(quote_app):
    client, engine, _ = quote_app
    with Session(engine) as db:
        db.query(Project).one().status = "hidden"
        db.commit()
    assert client.post("/api/v1/quote-requests", json=valid_payload()).status_code == 422
    with Session(engine) as db:
        db.query(Project).one().status = "published"
        db.query(Service).one().published = False
        db.commit()
    assert client.post("/api/v1/quote-requests", json=valid_payload(project="")).status_code == 422
    with Session(engine) as db:
        db.query(Service).one().published = True
        db.commit()
    assert (
        client.post(
            "/api/v1/quote-requests", json=valid_payload(service="basement-renovation")
        ).status_code
        == 422
    )
    accepted = client.post("/api/v1/quote-requests", json=valid_payload(service=""))
    assert accepted.status_code == 201
    with Session(engine) as db:
        assert db.query(QuoteRequest).one().service_slug == "kitchen-renovation"
        db.query(Project).one().status = "hidden"
        db.commit()
    assert (
        client.post("/api/v1/quote-requests", json=valid_payload()).json()["requestId"]
        == accepted.json()["requestId"]
    )
