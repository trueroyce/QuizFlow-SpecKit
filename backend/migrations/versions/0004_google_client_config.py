"""google_client_configs table: Google OAuth client entered on the teacher page

Revision ID: 0004
Revises: 0003
"""
from alembic import op
import sqlalchemy as sa

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "google_client_configs",
        sa.Column("teacher_id", sa.Uuid(), nullable=False),
        sa.Column("client_id", sa.Text(), nullable=False),
        sa.Column("encrypted_client_secret", sa.LargeBinary(), nullable=False),
        sa.Column("redirect_uri", sa.Text(), nullable=True),
        sa.Column("encrypted_picker_api_key", sa.LargeBinary(), nullable=True),
        sa.Column("project_number", sa.Text(), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("teacher_id", name="pk_google_client_configs"),
    )


def downgrade() -> None:
    op.drop_table("google_client_configs")
