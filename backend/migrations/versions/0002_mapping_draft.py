"""mapping draft document and creation time

Revision ID: 0002
Revises: 0001
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("mapping_versions", sa.Column("draft_document", postgresql.JSONB(astext_type=sa.Text()), nullable=True))
    op.add_column(
        "mapping_versions",
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("clock_timestamp()"), nullable=False),
    )


def downgrade() -> None:
    op.drop_column("mapping_versions", "created_at")
    op.drop_column("mapping_versions", "draft_document")
