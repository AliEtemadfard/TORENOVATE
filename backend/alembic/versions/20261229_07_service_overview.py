"""Add an editable service overview heading and cover photo caption.

Revision ID: 20261229_07_service_overview
Revises: 20261108_06_service_only
"""

import sqlalchemy as sa
from alembic import op

revision = "20261229_07_service_overview"
down_revision = "20261108_06_service_only"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("services", sa.Column("overview_heading", sa.Text(), nullable=True))
    op.add_column("services", sa.Column("cover_image_caption", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("services", "cover_image_caption")
    op.drop_column("services", "overview_heading")
