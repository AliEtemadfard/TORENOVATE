from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.db.session import get_engine
from app.models.cms import QuoteRequest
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
