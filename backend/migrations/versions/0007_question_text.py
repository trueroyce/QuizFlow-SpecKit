"""bonus BF-01: optional question text for students (off by default, frozen with the mapping)

Revision ID: 0007
Revises: 0006
"""
from alembic import op
import sqlalchemy as sa

revision = "0007"
down_revision = "0006"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("mapping_versions", sa.Column("show_question_text", sa.Boolean(), server_default=sa.text("false"), nullable=False))
    op.add_column("questions", sa.Column("question_text", sa.Text(), nullable=True))
    op.add_column("question_parts", sa.Column("prompt_text", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("question_parts", "prompt_text")
    op.drop_column("questions", "question_text")
    op.drop_column("mapping_versions", "show_question_text")
