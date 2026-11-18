"""bonus BF-08: rounds. Every activity starts in round 1; each round has its own mapping,
submissions, ranks and exports. Existing activities become round 1 without other changes.

Revision ID: 0009
Revises: 0008
"""
from alembic import op
import sqlalchemy as sa

revision = "0009"
down_revision = "0008"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "rounds",
        sa.Column("activity_id", sa.Uuid(), sa.ForeignKey("activities.id", name=op.f("fk_rounds_activity_id_activities")), nullable=False),
        sa.Column("number", sa.Integer(), nullable=False),
        sa.Column("mode", sa.Text(), server_default="SPEED", nullable=False),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("clock_timestamp()"), nullable=False),
        sa.PrimaryKeyConstraint("activity_id", "number", name=op.f("pk_rounds")),
        sa.CheckConstraint("number >= 1", name=op.f("ck_rounds_number_positive")),
        sa.CheckConstraint("mode IN ('SPEED','CORRECTNESS')", name=op.f("ck_rounds_mode_known")),
    )
    op.add_column("activities", sa.Column("current_round", sa.Integer(), server_default="1", nullable=False))
    op.create_check_constraint("current_round_positive", "activities", "current_round >= 1")
    op.execute("INSERT INTO rounds (activity_id, number) SELECT id, 1 FROM activities")

    op.add_column("mapping_versions", sa.Column("round_number", sa.Integer(), server_default="1", nullable=False))
    op.create_unique_constraint(
        op.f("uq_mapping_versions_activity_id_round_number_id"), "mapping_versions", ["activity_id", "round_number", "id"]
    )
    for table in ("submissions", "export_artifacts"):
        op.add_column(table, sa.Column("round_number", sa.Integer(), server_default="1", nullable=False))
        op.create_foreign_key(
            op.f(f"fk_{table}_round_mapping"),
            table,
            "mapping_versions",
            ["activity_id", "round_number", "mapping_version_id"],
            ["activity_id", "round_number", "id"],
        )


def downgrade() -> None:
    for table in ("export_artifacts", "submissions"):
        op.drop_constraint(op.f(f"fk_{table}_round_mapping"), table, type_="foreignkey")
        op.drop_column(table, "round_number")
    op.drop_constraint(op.f("uq_mapping_versions_activity_id_round_number_id"), "mapping_versions", type_="unique")
    op.drop_column("mapping_versions", "round_number")
    op.drop_constraint(op.f("ck_activities_current_round_positive"), "activities", type_="check")
    op.drop_column("activities", "current_round")
    op.drop_table("rounds")
