"""Seed the disposable ``torenovate_stage5_qa`` database for integration QA only."""

from pathlib import Path

from PIL import Image
from sqlalchemy import select
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.session import get_engine
from app.models.cms import PageContent, Project, ProjectImage, Service

EXPECTED_DATABASE = "torenovate_stage5_qa"
CANONICAL_SERVICES = [
    ("general-contracting", "General Contracting"),
    ("basement-renovation", "Basement Renovation"),
    ("kitchen-renovation", "Kitchen Renovation"),
    ("bathroom-renovation", "Bathroom Renovation"),
    ("exterior-decks", "Decks & Exterior Renovation"),
]


def main() -> None:
    settings = get_settings()
    database_name = make_url(settings.database_url or "").database
    if database_name != EXPECTED_DATABASE:
        raise RuntimeError(f"Refusing to seed non-QA database: {database_name!r}")

    media_root = Path(settings.media_dir).resolve()
    media_root.mkdir(parents=True, exist_ok=True)
    with Session(get_engine()) as db:
        if (
            db.scalar(select(Project.id).limit(1)) is not None
            or db.scalar(select(PageContent.id).limit(1)) is not None
        ):
            raise RuntimeError("QA database already contains seeded content")

        services: dict[str, Service] = {}
        for slug, title in CANONICAL_SERVICES:
            service = db.scalar(select(Service).where(Service.slug == slug))
            if service is None:
                raise RuntimeError(f"Canonical migration seed is missing {slug!r}")
            service.title = title
            service.short_description = f"CMS QA service content for {title}."
            service.description = f"CMS Stage 5 integration marker for {title}."
            service.includes_text = "Planning\nCoordination\nCompletion"
            service.capabilities_text = "Residential renovation"
            service.expectations_text = "Clear scope\nManaged delivery"
            service.published = True
            services[slug] = service

        process = [
            {"title": title, "summary": f"CMS QA {title}", "detail": f"Stage {index}."}
            for index, title in enumerate(
                [
                    "Site Visit & Consultation",
                    "Estimate",
                    "Contract",
                    "Construction",
                    "Handover",
                    "Warranty & Support",
                ],
                start=1,
            )
        ]
        db.add_all(
            [
                PageContent(
                    page_key="home",
                    headline="CMS Stage 5 Home Marker",
                    intro="Published content from the isolated PostgreSQL CMS.",
                    structured_data={
                        "reviews": [
                            {
                                "reviewer": "QA reviewer",
                                "text": "Approved CMS QA review.",
                                "source": "Isolated test",
                                "approved": True,
                            },
                            {
                                "reviewer": "Unapproved QA reviewer",
                                "text": "Must not render",
                                "source": "Isolated test",
                                "approved": False,
                            },
                        ],
                    },
                    published=True,
                ),
                PageContent(
                    page_key="about",
                    headline="CMS Stage 5 About Marker",
                    intro="CMS-managed about content.",
                    structured_data={
                        "credibility": [
                            {"title": "QA only", "text": "Approved QA marker", "approved": True},
                            {"title": "Hidden", "text": "Must not render", "approved": False},
                        ],
                        "reviews": [
                            {
                                "reviewer": "QA reviewer",
                                "text": "Legacy About review must not render.",
                                "source": "Isolated test",
                                "approved": True,
                            }
                        ],
                        "warranty": {"title": "QA warranty marker", "text": "Test content only."},
                    },
                    published=True,
                ),
                PageContent(
                    page_key="process",
                    headline="CMS Stage 5 Process Marker",
                    intro="Six CMS-managed stages.",
                    structured_data={"process": process},
                    published=True,
                ),
                PageContent(
                    page_key="contact",
                    headline="CMS Stage 5 Contact Marker",
                    intro="Submit an isolated QA quote request.",
                    body="No real customer contact details are used in this test.",
                    published=True,
                ),
            ]
        )
        db.flush()

        layouts = [
            ("cms-stage5-bda", "before-during-after", ["before", "during", "after"]),
            ("cms-stage5-ba", "before-after", ["before", "after"]),
            ("cms-stage5-final", "final-only", ["final"]),
        ]
        for project_index, (slug, layout, stages) in enumerate(layouts):
            project = Project(
                slug=slug,
                title=f"CMS QA {layout}",
                service=services["general-contracting"],
                location="Isolated QA environment",
                summary="CMS Stage 5 project marker; not genuine TORENOVATE work.",
                description="End-to-end PostgreSQL and Next.js integration record.",
                scope_text="Integration test\nGallery verification",
                gallery_layout=layout,
                status="published",
                featured=project_index == 2,
            )
            db.add(project)
            db.flush()
            images = []
            for image_index, stage in enumerate(stages):
                key = f"projects/{slug}-{stage}.webp"
                path = media_root / key
                path.parent.mkdir(parents=True, exist_ok=True)
                Image.new("RGB", (640, 420), (42 + project_index * 25, 95, 78)).save(path, "WEBP")
                image = ProjectImage(
                    project=project,
                    stage=stage,
                    sort_order=(image_index + 1) * 10,
                    alt_text=f"{slug} {stage} QA image",
                    caption="" if image_index == 0 else f"{stage.title()} QA caption",
                    illustrative=True,
                    file={"key": key, "width": 640, "height": 420},
                )
                db.add(image)
                images.append(image)
            db.flush()
            project.cover_image_id = images[-1].id

        db.add(
            Project(
                slug="cms-stage5-draft-hidden",
                title="CMS QA draft must stay private",
                service=services["general-contracting"],
                summary="This marker must not appear publicly.",
                status="draft",
            )
        )
        db.commit()

    print("Seeded isolated Stage 5 PostgreSQL QA content.")


if __name__ == "__main__":
    main()
