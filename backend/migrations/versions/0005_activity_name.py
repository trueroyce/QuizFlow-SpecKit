"""activities.name: optional label the teacher gives an activity

Revision ID: 0005
Revises: 0004
"""
from alembic import op
import sqlalchemy as sa

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("activities", sa.Column("name", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("activities", "name")
