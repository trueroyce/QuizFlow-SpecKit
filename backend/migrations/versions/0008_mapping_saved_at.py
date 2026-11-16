"""bonus BF-09: last manual save time of a mapping draft

Revision ID: 0008
Revises: 0007
"""
from alembic import op
import sqlalchemy as sa

revision = "0008"
down_revision = "0007"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "mapping_versions",
        sa.Column("saved_at", sa.DateTime(timezone=True), server_default=sa.text("clock_timestamp()"), nullable=False),
    )
    op.execute("UPDATE mapping_versions SET saved_at = created_at")


def downgrade() -> None:
    op.drop_column("mapping_versions", "saved_at")
