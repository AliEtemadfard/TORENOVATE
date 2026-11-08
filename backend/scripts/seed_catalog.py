"""Create the five canonical services; owner fills details in /admin."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_engine
from app.models.cms import Service

SERVICES = [
    ("general-contracting", "General Contracting"),
    ("basement-renovation", "Basement Renovation"),
    ("kitchen-renovation", "Kitchen Renovation"),
    ("bathroom-renovation", "Bathroom Renovation"),
    ("exterior-decks", "Decks & Exterior Renovation"),
]

with Session(get_engine()) as db:
    for slug, title in SERVICES:
        if db.scalar(select(Service).where(Service.slug == slug)) is None:
            db.add(Service(slug=slug, title=title, published=False))
    db.commit()
print("Created missing services as unpublished. Edit and publish in /admin.")
