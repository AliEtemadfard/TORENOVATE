from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import Settings, get_settings


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    application = FastAPI(title=settings.app_name, version="0.2.0")

    @application.middleware("http")
    async def exclude_backend_pages_from_search(request: Request, call_next):
        response = await call_next(request)
        # Published images are discoverable; admin, JSON APIs, and errors are not pages.
        public_image = request.url.path.startswith("/api/v1/media/") and (
            response.status_code == 304
            or (
                200 <= response.status_code < 300
                and response.headers.get("content-type", "").startswith("image/")
            )
        )
        if not public_image:
            response.headers["X-Robots-Tag"] = "noindex, nofollow"
        return response

    origins = settings.cors_origins
    if not origins and settings.environment == "development":
        origins = ["http://localhost:3000", "http://127.0.0.1:3000"]
    application.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
        allow_credentials=False,
    )
    application.include_router(api_router, prefix=settings.api_v1_prefix)
    # Health remains database-independent for local development and tests.
    if (
        any([settings.admin_username, settings.admin_password_hash, settings.admin_secret_key])
        or settings.environment == "production"
    ):
        from app.admin.setup import configure_admin

        configure_admin(application, settings)
    return application


app = create_app()
