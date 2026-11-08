"""Make the selected service the sole project taxonomy.

Revision ID: 20261108_06_service_only
Revises: 20261107_05_canonical_services
"""

import sqlalchemy as sa
from alembic import op

revision = "20261108_06_service_only"
down_revision = "20261107_05_canonical_services"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Project service assignments and all project/media content are preserved.
    op.drop_constraint("fk_projects_category_id_categories", "projects", type_="foreignkey")
    op.drop_column("projects", "category_id")
    op.drop_table("categories")


def downgrade() -> None:
    # Reconstruct the former compatibility taxonomy from the authoritative services.
    op.create_table(
        "categories",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("slug", sa.String(120), nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
        sa.UniqueConstraint("slug"),
    )
    op.execute(
        "INSERT INTO categories (slug, title) SELECT slug, LEFT(title, 200) FROM services"
    )
    op.add_column("projects", sa.Column("category_id", sa.Integer(), nullable=True))
    op.execute(
        "UPDATE projects AS p SET category_id = c.id "
        "FROM services AS s JOIN categories AS c ON c.slug = s.slug "
        "WHERE p.service_id = s.id"
    )
    op.alter_column("projects", "category_id", nullable=False)
    op.create_foreign_key(
        "fk_projects_category_id_categories",
        "projects",
        "categories",
        ["category_id"],
        ["id"],
        ondelete="RESTRICT",
    )
