"""Publish the five canonical services with safe editable defaults.

Revision ID: 20261107_05_canonical_services
Revises: 20261103_04_quote_requests
Create Date: 2026-11-07
"""

import sqlalchemy as sa
from alembic import op

revision = "20261107_05_canonical_services"
down_revision = "20261103_04_quote_requests"
branch_labels = None
depends_on = None


def _lines(*values: str) -> str:
    return "\n".join(values)


SERVICES = [
    {
        "slug": "general-contracting",
        "title": "General Contracting",
        "short_description": (
            "Project planning, construction coordination, and connected residential "
            "renovation delivery."
        ),
        "description": (
            "TORENOVATE organizes the overall renovation scope, sequences the work, "
            "and coordinates specialist subcontractors where required."
        ),
        "includes_text": _lines(
            "Scope and project planning",
            "Site coordination",
            "Trade and subcontractor coordination",
            "Construction sequencing",
            "Finish coordination",
            "Project communication",
        ),
        "capabilities_text": _lines(
            "Full-home renovations",
            "Connected interior renovations",
            "Structural and layout changes",
            "Phased residential projects",
        ),
        "expectations_text": _lines(
            "A documented project scope",
            "Transparent coordination of specialist trades",
            "Clear project-stage communication",
            "A final walkthrough and handover discussion",
        ),
        "scope_groups": [
            {
                "title": "Planning & Coordination",
                "items": [
                    "Project planning",
                    "Design and permit coordination where applicable",
                    "Trade and subcontractor coordination",
                    "Site sequencing",
                ],
            },
            {
                "title": "Construction & Building Work",
                "items": [
                    "Framing and carpentry",
                    "Drywall and taping",
                    "Insulation",
                    "Doors and windows",
                    "Roofing coordination where relevant",
                ],
            },
            {
                "title": "Mechanical & Finishing Trades",
                "items": [
                    "Plumbing, electrical, and HVAC coordination",
                    "Flooring and tiling",
                    "Trim and finish carpentry",
                    "Interior and exterior painting",
                ],
            },
        ],
    },
    {
        "slug": "basement-renovation",
        "title": "Basement Renovation",
        "short_description": (
            "Coordinated lower-level renovations designed around practical residential use."
        ),
        "description": (
            "Basement projects bring together layout planning, building systems, "
            "insulation, finishes, and multiple trades within one coordinated "
            "renovation scope."
        ),
        "includes_text": _lines(
            "Existing-condition review",
            "Framing and insulation",
            "Drywall and finishing",
            "Flooring",
            "Bathroom coordination where included",
            "Trim and painting",
        ),
        "capabilities_text": _lines(
            "Family and recreation rooms",
            "Home offices",
            "Guest spaces",
            "Multi-purpose lower levels",
        ),
        "expectations_text": _lines(
            "Scope discussion based on existing conditions",
            "Sequenced trade coordination",
            "Finish and layout decisions documented before construction",
            "Final walkthrough",
        ),
        "scope_groups": [],
    },
    {
        "slug": "kitchen-renovation",
        "title": "Kitchen Renovation",
        "short_description": (
            "Organized kitchen renovations connecting layout, cabinetry, surfaces, and trades."
        ),
        "description": (
            "Kitchen renovations require careful coordination across cabinetry, "
            "electrical and plumbing work, surfaces, flooring, lighting, appliances, "
            "and finish details."
        ),
        "includes_text": _lines(
            "Layout and scope planning",
            "Demolition coordination",
            "Cabinetry coordination",
            "Electrical and plumbing coordination",
            "Tile, flooring, and surfaces",
            "Finish carpentry",
        ),
        "capabilities_text": _lines(
            "Full kitchen renovations",
            "Main-floor kitchen updates",
            "Open-plan reconfiguration",
            "Cabinet and surface coordination",
        ),
        "expectations_text": _lines(
            "A defined kitchen scope",
            "Coordination around lead-time items",
            "Trade sequencing",
            "Installation and finish review",
        ),
        "scope_groups": [],
    },
    {
        "slug": "bathroom-renovation",
        "title": "Bathroom Renovation",
        "short_description": (
            "Bathroom renovation planning from layout and waterproofing to final fixtures."
        ),
        "description": (
            "Bathroom projects combine demolition, plumbing and electrical "
            "coordination, waterproofing, tile, fixtures, cabinetry, and finishing "
            "work in a compact technical space."
        ),
        "includes_text": _lines(
            "Layout review",
            "Demolition coordination",
            "Plumbing and electrical coordination",
            "Waterproofing and tile",
            "Vanities and fixtures",
            "Painting and finishing",
        ),
        "capabilities_text": _lines(
            "Primary bathrooms",
            "Ensuites",
            "Powder rooms",
            "Basement bathrooms",
        ),
        "expectations_text": _lines(
            "Scope and fixture planning",
            "Trade sequencing",
            "Waterproofing and finish coordination",
            "Final review",
        ),
        "scope_groups": [],
    },
    {
        "slug": "exterior-decks",
        "title": "Decks & Exterior Renovation",
        "short_description": (
            "Residential deck and exterior construction planned for durable everyday use."
        ),
        "description": (
            "Deck and exterior scopes are organized around existing conditions, "
            "intended use, material selections, site access, and coordinated "
            "construction details."
        ),
        "includes_text": _lines(
            "Site and scope review",
            "Deck framing",
            "Decking and stairs",
            "Railings",
            "Exterior carpentry",
            "Related finish coordination",
        ),
        "capabilities_text": _lines(
            "New residential decks",
            "Deck replacements",
            "Outdoor living areas",
            "Exterior carpentry and entry updates",
        ),
        "expectations_text": _lines(
            "Existing-condition review",
            "Documented material and scope decisions",
            "Coordinated construction sequence",
            "Final walkthrough",
        ),
        "scope_groups": [],
    },
]


def upgrade() -> None:
    op.add_column(
        "services",
        sa.Column("scope_groups", sa.JSON(), nullable=False, server_default=sa.text("'[]'")),
    )
    bind = op.get_bind()
    services = sa.table(
        "services",
        sa.column("slug", sa.String()),
        sa.column("title", sa.String()),
        sa.column("short_description", sa.Text()),
        sa.column("description", sa.Text()),
        sa.column("includes_text", sa.Text()),
        sa.column("capabilities_text", sa.Text()),
        sa.column("expectations_text", sa.Text()),
        sa.column("scope_groups", sa.JSON()),
        sa.column("published", sa.Boolean()),
    )
    categories = sa.table(
        "categories",
        sa.column("slug", sa.String()),
        sa.column("title", sa.String()),
        sa.column("sort_order", sa.Integer()),
    )

    for sort_order, defaults in enumerate(SERVICES):
        current = (
            bind.execute(sa.select(services).where(services.c.slug == defaults["slug"]))
            .mappings()
            .first()
        )
        if current is None:
            bind.execute(services.insert().values(**defaults, published=True))
        else:
            values = {"title": defaults["title"], "published": True}
            for field in (
                "short_description",
                "description",
                "includes_text",
                "capabilities_text",
                "expectations_text",
            ):
                if not (current[field] or "").strip():
                    values[field] = defaults[field]
            if not current["scope_groups"]:
                values["scope_groups"] = defaults["scope_groups"]
            bind.execute(
                services.update().where(services.c.slug == defaults["slug"]).values(**values)
            )

        category = (
            bind.execute(sa.select(categories).where(categories.c.slug == defaults["slug"]))
            .mappings()
            .first()
        )
        if category is None:
            bind.execute(
                categories.insert().values(
                    slug=defaults["slug"], title=defaults["title"], sort_order=sort_order
                )
            )
        else:
            bind.execute(
                categories.update()
                .where(categories.c.slug == defaults["slug"])
                .values(title=defaults["title"], sort_order=sort_order)
            )


def downgrade() -> None:
    # Published content may be edited after migration; never roll it back destructively.
    op.drop_column("services", "scope_groups")
