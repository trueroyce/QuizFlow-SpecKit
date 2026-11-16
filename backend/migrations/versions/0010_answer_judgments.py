"""bonus BF-05: teacher verdicts per submitted part (correctness mode). No row means undecided.

Revision ID: 0010
Revises: 0009
"""
from alembic import op
import sqlalchemy as sa

revision = "0010"
down_revision = "0009"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "answer_judgments",
        sa.Column("submission_id", sa.Uuid(), nullable=False),
        sa.Column("question_part_id", sa.Uuid(), nullable=False),
        sa.Column("verdict", sa.Text(), nullable=False),
        sa.Column("judged_at", sa.DateTime(timezone=True), server_default=sa.text("clock_timestamp()"), nullable=False),
        sa.PrimaryKeyConstraint("submission_id", "question_part_id", name=op.f("pk_answer_judgments")),
        sa.CheckConstraint("verdict IN ('CORRECT','WRONG')", name=op.f("ck_answer_judgments_verdict_known")),
        sa.ForeignKeyConstraint(
            ["submission_id", "question_part_id"],
            ["submission_answers.submission_id", "submission_answers.question_part_id"],
            name=op.f("fk_answer_judgments_submission_id_submission_answers"),
        ),
    )


def downgrade() -> None:
    op.drop_table("answer_judgments")
