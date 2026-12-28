from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.db.session import get_engine
from app.models.cms import PRIMARY_SERVICE_SLUGS, Project, QuoteRequest, Service
from app.schemas.quote import QuoteRequestAccepted, QuoteRequestCreate
from app.services.quotes import QuoteRateLimiter

router = APIRouter(tags=["Quote requests"])
rate_limiter = QuoteRateLimiter()


def session_dep():
    with Session(get_engine()) as session:
        yield session


@router.post(
    "/quote-requests",
    response_model=QuoteRequestAccepted,
    status_code=status.HTTP_201_CREATED,
)
def create_quote_request(
    payload: QuoteRequestCreate,
    request: Request,
    db: Session = Depends(session_dep),
    settings: Settings = Depends(get_settings),
) -> QuoteRequestAccepted:
    client_key = request.client.host if request.client else "unknown"
    if not rate_limiter.allow(
        client_key, settings.quote_rate_limit, settings.quote_rate_window_seconds
    ):
        raise HTTPException(status_code=429, detail="Too many requests. Please try again later.")

    # Return the normal accepted shape for bot submissions without storing them.
    if payload.website:
        return QuoteRequestAccepted()

    # A stale form must not create an inquiry pointing at hidden or removed content.
    # Preserve the idempotent response even if the original content later changes.
    existing = db.scalar(
        select(QuoteRequest).where(QuoteRequest.idempotency_key == payload.idempotency_key)
    )
    if existing is not None:
        return QuoteRequestAccepted(requestId=existing.id)
    if payload.project_slug:
        project = db.scalar(
            select(Project)
            .join(Project.service)
            .where(
                Project.slug == payload.project_slug,
                Project.status == "published",
                Service.published.is_(True),
                Service.slug.in_(PRIMARY_SERVICE_SLUGS),
            )
        )
        if project is None:
            raise HTTPException(
                422, "This project is no longer available. Refresh the form and try again."
            )
        if payload.service_slug and payload.service_slug != project.service.slug:
            raise HTTPException(422, "The selected project belongs to a different service.")
        payload.service_slug = project.service.slug
    elif payload.service_slug:
        service = db.scalar(
            select(Service).where(Service.slug == payload.service_slug, Service.published.is_(True))
        )
        if service is None:
            raise HTTPException(
                422, "This service is no longer available. Refresh the form and try again."
            )

    inquiry = QuoteRequest(
        name=payload.name,
        email=payload.email,
        phone=payload.phone,
        location=payload.location,
        service_slug=payload.service_slug,
        project_slug=payload.project_slug,
        timing=payload.timing,
        description=payload.description,
        budget=payload.budget,
        idempotency_key=payload.idempotency_key,
    )
    db.add(inquiry)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        existing = db.scalar(
            select(QuoteRequest).where(QuoteRequest.idempotency_key == payload.idempotency_key)
        )
        if existing is None:
            raise
        return QuoteRequestAccepted(requestId=existing.id)
    db.refresh(inquiry)
    return QuoteRequestAccepted(requestId=inquiry.id)
