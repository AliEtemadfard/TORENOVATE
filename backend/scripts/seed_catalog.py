"""Create six blank service/category records; owner fills details in /admin."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_engine
from app.models.cms import Category, Service

SERVICES = [
    ("general-contracting", "General Contracting / Full Home Renovation", "Full Home / General Contracting"),
    ("basement-renovation", "Basement Renovation", "Basement"),
    ("bathroom-renovation", "Bathroom Renovation", "Bathroom"),
    ("kitchen-renovation", "Kitchen Renovation", "Kitchen"),
    ("interior-renovation", "Interior Renovation", "Interior"),
    ("exterior-decks", "Exterior / Decks", "Exterior / Decks"),
]

with Session(get_engine()) as db:
    for index, (slug, title, category_title) in enumerate(SERVICES):
        if db.scalar(select(Service).where(Service.slug == slug)) is None:
            db.add(Service(slug=slug, title=title, published=False))
        if db.scalar(select(Category).where(Category.slug == slug)) is None:
            db.add(Category(slug=slug, title=category_title, sort_order=index))
    db.commit()
print("Created missing service/category records as unpublished. Edit and publish in /admin.")
