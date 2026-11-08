"""Extend CMS projects, media and structured content for Stage 4.

Revision ID: 20261103_03_stage4_cms
Revises: 20261024_02_service_seo
Create Date: 2026-11-03
"""

import sqlalchemy as sa
from alembic import op

revision = "20261103_03_stage4_cms"
down_revision = "20261024_02_service_seo"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "services", sa.Column("expectations_text", sa.Text(), nullable=False, server_default="")
    )
    op.add_column("services", sa.Column("cover_image", sa.JSON(), nullable=True))
    op.add_column(
        "services", sa.Column("cover_image_alt", sa.String(250), nullable=False, server_default="")
    )

    op.add_column(
        "projects", sa.Column("objectives_text", sa.Text(), nullable=False, server_default="")
    )
    op.add_column(
        "projects", sa.Column("details_text", sa.Text(), nullable=False, server_default="")
    )
    op.add_column(
        "projects",
        sa.Column("gallery_layout", sa.String(32), nullable=False, server_default="final-only"),
    )
    op.create_check_constraint(
        "gallery_layout_valid",
        "projects",
        "gallery_layout IN ('before-during-after','before-after','final-only')",
    )

    op.add_column(
        "project_images", sa.Column("caption", sa.Text(), nullable=False, server_default="")
    )
    op.add_column(
        "project_images",
        sa.Column("illustrative", sa.Boolean(), nullable=False, server_default=sa.false()),
    )
    op.drop_constraint(op.f("ck_project_images_stage_valid"), "project_images", type_="check")
    op.create_check_constraint(
        "stage_valid", "project_images", "stage IN ('before','during','after','final')"
    )
    op.create_index(
        op.f("ix_project_images_project_order"),
        "project_images",
        ["project_id", "sort_order", "id"],
    )

    op.add_column("projects", sa.Column("cover_image_id", sa.Integer(), nullable=True))
    op.create_foreign_key(
        op.f("fk_projects_cover_image_id_project_images"),
        "projects",
        "project_images",
        ["cover_image_id"],
        ["id"],
        ondelete="SET NULL",
    )

    op.create_table(
        "project_related_services",
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("projects.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column(
            "service_id",
            sa.Integer(),
            sa.ForeignKey("services.id", ondelete="RESTRICT"),
            primary_key=True,
        ),
    )
    op.create_table(
        "project_related_projects",
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("projects.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column(
            "related_project_id",
            sa.Integer(),
            sa.ForeignKey("projects.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.CheckConstraint("project_id <> related_project_id", name="related_project_not_self"),
    )

    op.add_column(
        "page_contents",
        sa.Column("structured_data", sa.JSON(), nullable=False, server_default=sa.text("'{}'")),
    )

    # Preserve the legacy records while making the five-category taxonomy canonical.
    op.execute(
        """
        INSERT INTO services (slug, title, published)
        VALUES
          ('general-contracting', 'General Contracting', false),
          ('basement-renovation', 'Basement Renovations', false),
          ('kitchen-renovation', 'Kitchen Renovations', false),
          ('bathroom-renovation', 'Bathroom Renovations', false),
          ('exterior-decks', 'Decks & Exterior', false)
        ON CONFLICT (slug) DO NOTHING
        """
    )
    op.execute(
        """
        INSERT INTO categories (slug, title, sort_order)
        VALUES
          ('general-contracting', 'General Contracting', 0),
          ('basement-renovation', 'Basement Renovations', 1),
          ('kitchen-renovation', 'Kitchen Renovations', 2),
          ('bathroom-renovation', 'Bathroom Renovations', 3),
          ('exterior-decks', 'Decks & Exterior', 4)
        ON CONFLICT (slug) DO NOTHING
        """
    )
    op.execute(
        """
        UPDATE projects
        SET service_id = (SELECT id FROM services WHERE slug = 'general-contracting')
        WHERE service_id = (SELECT id FROM services WHERE slug = 'interior-renovation')
          AND EXISTS (SELECT 1 FROM services WHERE slug = 'general-contracting')
        """
    )
    op.execute(
        """
        UPDATE projects
        SET category_id = (SELECT id FROM categories WHERE slug = 'general-contracting')
        WHERE category_id = (SELECT id FROM categories WHERE slug = 'interior-renovation')
          AND EXISTS (SELECT 1 FROM categories WHERE slug = 'general-contracting')
        """
    )
    op.execute("UPDATE services SET published = false WHERE slug = 'interior-renovation'")
    op.execute(
        """
        UPDATE projects AS project
        SET gallery_layout = CASE
          WHEN EXISTS (
            SELECT 1 FROM project_images AS image
            WHERE image.project_id = project.id AND image.stage = 'during'
          ) THEN 'before-during-after'
          WHEN EXISTS (
            SELECT 1 FROM project_images AS image
            WHERE image.project_id = project.id AND image.stage = 'before'
          ) THEN 'before-after'
          ELSE 'final-only'
        END
        """
    )


def downgrade() -> None:
    op.drop_column("page_contents", "structured_data")
    op.drop_table("project_related_projects")
    op.drop_table("project_related_services")
    op.drop_constraint(
        op.f("fk_projects_cover_image_id_project_images"), "projects", type_="foreignkey"
    )
    op.drop_column("projects", "cover_image_id")
    op.drop_index(op.f("ix_project_images_project_order"), table_name="project_images")
    op.execute("UPDATE project_images SET stage = 'after' WHERE stage = 'final'")
    op.drop_constraint(op.f("ck_project_images_stage_valid"), "project_images", type_="check")
    op.create_check_constraint(
        "stage_valid", "project_images", "stage IN ('before','during','after')"
    )
    op.drop_column("project_images", "illustrative")
    op.drop_column("project_images", "caption")
    op.drop_constraint(op.f("ck_projects_gallery_layout_valid"), "projects", type_="check")
    op.drop_column("projects", "gallery_layout")
    op.drop_column("projects", "details_text")
    op.drop_column("projects", "objectives_text")
    op.drop_column("services", "cover_image_alt")
    op.drop_column("services", "cover_image")
    op.drop_column("services", "expectations_text")
