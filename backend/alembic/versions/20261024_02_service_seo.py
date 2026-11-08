"""Add optional service SEO overrides (automatic SEO needs no values)."""

import sqlalchemy as sa
from alembic import op

revision = "20261024_02_service_seo"
down_revision = "20261020_01"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "services", sa.Column("seo_title", sa.String(length=250), nullable=False, server_default="")
    )
    op.add_column(
        "services", sa.Column("seo_description", sa.Text(), nullable=False, server_default="")
    )


def downgrade() -> None:
    op.drop_column("services", "seo_description")
    op.drop_column("services", "seo_title")
