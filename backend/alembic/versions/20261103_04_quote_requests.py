"""Add private quote-request storage for the Version 1 contact workflow.

Revision ID: 20261103_04_quote_requests
Revises: 20261103_03_stage4_cms
Create Date: 2026-11-03
"""

import sqlalchemy as sa
from alembic import op

revision = "20261103_04_quote_requests"
down_revision = "20261103_03_stage4_cms"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "quote_requests",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("email", sa.String(254), nullable=False),
        sa.Column("phone", sa.String(50), nullable=False, server_default=""),
        sa.Column("location", sa.String(200), nullable=False, server_default=""),
        sa.Column("service_slug", sa.String(120), nullable=False, server_default=""),
        sa.Column("project_slug", sa.String(160), nullable=False, server_default=""),
        sa.Column("timing", sa.String(80), nullable=False, server_default=""),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("budget", sa.String(120), nullable=False, server_default=""),
        sa.Column("status", sa.String(20), nullable=False, server_default="new"),
        sa.Column("idempotency_key", sa.String(80), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.CheckConstraint(
            "status IN ('new','reviewed','contacted','closed')", name="status_valid"
        ),
        sa.UniqueConstraint("idempotency_key"),
    )
    op.create_index(op.f("ix_quote_requests_status"), "quote_requests", ["status"])
    op.create_index(op.f("ix_quote_requests_created_at"), "quote_requests", ["created_at"])


def downgrade() -> None:
    op.drop_index(op.f("ix_quote_requests_created_at"), table_name="quote_requests")
    op.drop_index(op.f("ix_quote_requests_status"), table_name="quote_requests")
    op.drop_table("quote_requests")
