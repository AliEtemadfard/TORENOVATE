"""Initialize missing catalog records and neutral About content without overwriting owner data."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_engine
from app.models.cms import Service
from app.services.about import ensure_about_page

SERVICES = [
    ("general-contracting", "General Contracting"),
    ("basement-renovation", "Basement Renovation"),
    ("kitchen-renovation", "Kitchen Renovation"),
    ("bathroom-renovation", "Bathroom Renovation"),
    ("exterior-decks", "Decks & Exterior Renovation"),
]


def seed_catalog(db: Session) -> bool:
    for slug, title in SERVICES:
        if db.scalar(select(Service).where(Service.slug == slug)) is None:
            db.add(Service(slug=slug, title=title, published=False))
    _, about_created = ensure_about_page(db)
    return about_created


if __name__ == "__main__":
    with Session(get_engine()) as db:
        about_created = seed_catalog(db)
        db.commit()
    print("Initialized missing services as unpublished; existing service data preserved.")
    print(
        "Created neutral published About record."
        if about_created
        else "Existing About record preserved."
    )
