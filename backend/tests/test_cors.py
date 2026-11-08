import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


@pytest.mark.parametrize(
    ("environment", "origins", "origin", "allowed"),
    [
        ("development", [], "http://localhost:3000", True),
        ("development", [], "http://127.0.0.1:3000", True),
        ("development", [], "https://untrusted.example", False),
        ("production", [], "http://localhost:3000", False),
        ("production", ["https://torenovate.example"], "https://torenovate.example", True),
    ],
)
def test_cors_allowlist(environment, origins, origin, allowed) -> None:
    cms_settings = {}
    if environment == "production":
        cms_settings = {
            "database_url": "postgresql+psycopg://owner:password@localhost/test",
            "admin_username": "owner",
            "admin_password_hash": "pbkdf2_sha256$1$00$00",
            "admin_secret_key": "test-secret-key-with-at-least-thirty-two-characters",
        }
    settings = Settings(
        _env_file=None,
        environment=environment,
        cors_origins=origins,
        **cms_settings,
    )
    with TestClient(create_app(settings)) as client:
        response = client.get("/api/v1/health", headers={"Origin": origin})
        preflight = client.options(
            "/api/v1/health",
            headers={"Origin": origin, "Access-Control-Request-Method": "GET"},
        )

    assert response.status_code == 200
    assert response.headers.get("access-control-allow-origin") == (origin if allowed else None)
    assert preflight.status_code == (200 if allowed else 400)
    assert "access-control-allow-credentials" not in response.headers


def test_cors_allows_quote_post_only_from_configured_origin() -> None:
    settings = Settings(
        _env_file=None,
        environment="test",
        cors_origins=["https://www.torenovate.example"],
    )
    with TestClient(create_app(settings)) as client:
        allowed = client.options(
            "/api/v1/quote-requests",
            headers={
                "Origin": "https://www.torenovate.example",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "content-type",
            },
        )
        denied = client.options(
            "/api/v1/quote-requests",
            headers={
                "Origin": "https://untrusted.example",
                "Access-Control-Request-Method": "POST",
            },
        )

    assert allowed.status_code == 200
    assert allowed.headers["access-control-allow-origin"] == "https://www.torenovate.example"
    assert denied.status_code == 400
