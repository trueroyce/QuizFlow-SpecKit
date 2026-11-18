"""Native Google Sheets write-back (2026-11-17): answers go into the original's answer cells.

The course rule and the TA notice of 2026-11-17 (docs/sources/) supersede DEC-010 for native
sources; see the constitution section on writing back to the original. The frozen snapshot is
the backup. `target_id` is the original written; `snapshot_values` holds each target cell's
snapshot value (what a restore puts back); `other_changes` counts non-target cells the teacher
changed and that were kept; `kept_cells` lists the cells a restore left alone because someone
changed them after the write. `completed_id` stays for rows made before this change.

Revision ID: 0011
Revises: 0010
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0011"
down_revision = "0010"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("export_artifacts", sa.Column("target_id", sa.Text(), nullable=True))
    op.add_column("export_artifacts", sa.Column("snapshot_values", postgresql.JSONB(astext_type=sa.Text()), nullable=True))
    op.add_column("export_artifacts", sa.Column("other_changes", sa.Integer(), nullable=True))
    op.add_column("export_artifacts", sa.Column("kept_cells", postgresql.JSONB(astext_type=sa.Text()), nullable=True))
    op.drop_constraint(op.f("ck_export_artifacts_kind_known"), "export_artifacts", type_="check")
    op.create_check_constraint("kind_known", "export_artifacts", "kind IN ('XLSX','NATIVE_SHEETS','NATIVE_RESTORE','CSV')")


def downgrade() -> None:
    op.execute("DELETE FROM export_artifacts WHERE kind = 'NATIVE_RESTORE'")
    op.drop_constraint(op.f("ck_export_artifacts_kind_known"), "export_artifacts", type_="check")
    op.create_check_constraint("kind_known", "export_artifacts", "kind IN ('XLSX','NATIVE_SHEETS','CSV')")
    for column in ("kept_cells", "other_changes", "snapshot_values", "target_id"):
        op.drop_column("export_artifacts", column)
