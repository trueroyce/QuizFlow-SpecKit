"""Database schema. Field names follow diagrams/class.puml and specs/_shared/data-model.md.

Composite foreign keys keep every reference inside one activity, so a wrong join is
rejected by the database even if application code has a bug.
"""
from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Optional

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Integer,
    LargeBinary,
    MetaData,
    Text,
    UniqueConstraint,
    Uuid,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

NAMING = {
    "ix": "ix_%(table_name)s_%(column_0_N_name)s",
    "uq": "uq_%(table_name)s_%(column_0_N_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_N_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING)


def _uuid_pk() -> Mapped[uuid.UUID]:
    return mapped_column(Uuid, primary_key=True, default=uuid.uuid4)


class Activity(Base):
    __tablename__ = "activities"

    id: Mapped[uuid.UUID] = _uuid_pk()
    owner_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    activity_code: Mapped[str] = mapped_column(Text, unique=True)
    # Optional label shown only to the owning teacher (migration 0005).
    name: Mapped[Optional[str]] = mapped_column(Text)
    state: Mapped[str] = mapped_column(Text, default="WAITING", server_default="WAITING")
    event_seq: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0")
    frozen_mapping_version_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid)
    ended_event_seq: Mapped[Optional[int]] = mapped_column(BigInteger)
    # Hidden from the teacher's list when set (migration 0006). Nothing is deleted and the phase is untouched.
    archived_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    # Bonus BF-08 (migration 0009): the round students see. This row stays that round's live state and lock.
    current_round: Mapped[int] = mapped_column(Integer, default=1, server_default="1")

    __table_args__ = (
        CheckConstraint("current_round >= 1", name="current_round_positive"),
        CheckConstraint("state IN ('WAITING','ACTIVE','ENDED')", name="state_known"),
        CheckConstraint("event_seq >= 0", name="event_seq_not_negative"),
        CheckConstraint("(state = 'ENDED') = (ended_event_seq IS NOT NULL)", name="ended_has_sequence"),
        CheckConstraint("state = 'WAITING' OR frozen_mapping_version_id IS NOT NULL", name="started_has_frozen_mapping"),
        ForeignKeyConstraint(
            ["id", "frozen_mapping_version_id"],
            ["mapping_versions.activity_id", "mapping_versions.id"],
            use_alter=True,
            name="fk_activities_frozen_mapping",
        ),
    )


class Round(Base):
    """Bonus BF-08: one round of an activity. Past rounds are ended and read-only; at most one
    round after the current one is being prepared. Mode and publication belong to bonus BF-05."""

    __tablename__ = "rounds"

    activity_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("activities.id"), primary_key=True)
    number: Mapped[int] = mapped_column(Integer, primary_key=True)
    mode: Mapped[str] = mapped_column(Text, default="SPEED", server_default="SPEED")
    published_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=text("clock_timestamp()"))

    __table_args__ = (
        CheckConstraint("number >= 1", name="number_positive"),
        CheckConstraint("mode IN ('SPEED','CORRECTNESS')", name="mode_known"),
    )


class Group(Base):
    __tablename__ = "groups"

    id: Mapped[uuid.UUID] = _uuid_pk()
    activity_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("activities.id"))
    display_name: Mapped[str] = mapped_column(Text)
    password_verifier: Mapped[str] = mapped_column(Text)
    password_version: Mapped[int] = mapped_column(Integer, default=1, server_default="1")
    password_display_ciphertext: Mapped[bytes] = mapped_column(LargeBinary)

    __table_args__ = (
        UniqueConstraint("activity_id", "id"),
        UniqueConstraint("activity_id", "display_name"),
        CheckConstraint("password_version >= 1", name="password_version_positive"),
    )


class TeacherSession(Base):
    __tablename__ = "teacher_sessions"

    id: Mapped[uuid.UUID] = _uuid_pk()
    teacher_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    token_hash: Mapped[str] = mapped_column(Text, unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    last_seen: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    revoked_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))


class MemberSession(Base):
    __tablename__ = "member_sessions"

    id: Mapped[uuid.UUID] = _uuid_pk()
    activity_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    group_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    token_hash: Mapped[str] = mapped_column(Text, unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    last_seen: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    revoked_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    __table_args__ = (
        ForeignKeyConstraint(["activity_id", "group_id"], ["groups.activity_id", "groups.id"]),
    )


class Workbook(Base):
    __tablename__ = "workbooks"

    id: Mapped[uuid.UUID] = _uuid_pk()
    activity_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("activities.id"))
    source_kind: Mapped[str] = mapped_column(Text)
    immutable_storage_key: Mapped[Optional[str]] = mapped_column(Text)
    original_filename: Mapped[Optional[str]] = mapped_column(Text)
    original_hash: Mapped[Optional[str]] = mapped_column(Text)
    bytes: Mapped[Optional[int]] = mapped_column(BigInteger)
    original_id: Mapped[Optional[str]] = mapped_column(Text)
    snapshot_id: Mapped[Optional[str]] = mapped_column(Text)
    source_sheet_metadata: Mapped[Optional[dict[str, Any]]] = mapped_column(JSONB)
    canonical_structure_fingerprint: Mapped[Optional[str]] = mapped_column(Text)
    fingerprint_version: Mapped[Optional[str]] = mapped_column(Text)

    __table_args__ = (
        UniqueConstraint("activity_id", "id"),
        CheckConstraint("source_kind IN ('XLSX','NATIVE_SHEETS')", name="source_kind_known"),
        CheckConstraint(
            "source_kind <> 'XLSX' OR (immutable_storage_key IS NOT NULL AND original_hash IS NOT NULL AND bytes IS NOT NULL)",
            name="xlsx_has_stored_bytes",
        ),
        CheckConstraint(
            "source_kind <> 'NATIVE_SHEETS' OR (original_id IS NOT NULL AND snapshot_id IS NOT NULL AND original_id <> snapshot_id)",
            name="native_ids_distinct",
        ),
    )


class MappingVersion(Base):
    __tablename__ = "mapping_versions"

    id: Mapped[uuid.UUID] = _uuid_pk()
    activity_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    workbook_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    revision: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(Text, default="DRAFT", server_default="DRAFT")
    confirmed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    snapshot_id: Mapped[Optional[str]] = mapped_column(Text)
    canonical_structure_fingerprint: Mapped[Optional[str]] = mapped_column(Text)
    fingerprint_version: Mapped[Optional[str]] = mapped_column(Text)
    # Candidates and teacher edits before confirmation. Confirmed targets are real rows.
    draft_document: Mapped[Optional[dict[str, Any]]] = mapped_column(JSONB)
    # Bonus BF-01 (migration 0007): show question text to students. Off by default; frozen with the mapping.
    show_question_text: Mapped[bool] = mapped_column(Boolean, default=False, server_default=text("false"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=text("clock_timestamp()"))
    # Bonus BF-09 (migration 0008): last successful manual save, set by the database clock.
    saved_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=text("clock_timestamp()"))
    # Bonus BF-08: the round this mapping belongs to. Default 1 keeps single-round data unchanged.
    round_number: Mapped[int] = mapped_column(Integer, default=1, server_default="1")

    __table_args__ = (
        UniqueConstraint("activity_id", "id"),
        UniqueConstraint("activity_id", "round_number", "id"),
        UniqueConstraint("activity_id", "workbook_id", "revision"),
        CheckConstraint("status IN ('DRAFT','CONFIRMED','FROZEN')", name="status_known"),
        ForeignKeyConstraint(["activity_id", "workbook_id"], ["workbooks.activity_id", "workbooks.id"]),
    )


class Question(Base):
    __tablename__ = "questions"

    id: Mapped[uuid.UUID] = _uuid_pk()
    activity_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    mapping_version_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    display_number: Mapped[str] = mapped_column(Text)
    source_sheet: Mapped[str] = mapped_column(Text)
    display_order: Mapped[int] = mapped_column(Integer)
    # Bonus BF-01: source stem, copied at confirmation; shown only when the mapping enables it.
    question_text: Mapped[Optional[str]] = mapped_column(Text)

    __table_args__ = (
        UniqueConstraint("activity_id", "id"),
        UniqueConstraint("mapping_version_id", "id"),
        UniqueConstraint("mapping_version_id", "source_sheet", "display_number"),
        ForeignKeyConstraint(["activity_id", "mapping_version_id"], ["mapping_versions.activity_id", "mapping_versions.id"]),
    )


class QuestionPart(Base):
    __tablename__ = "question_parts"

    id: Mapped[uuid.UUID] = _uuid_pk()
    question_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("questions.id"))
    label: Mapped[str] = mapped_column(Text)
    part_order: Mapped[int] = mapped_column(Integer)
    # Bonus BF-01: this part's own source prompt (grouped questions have no common stem).
    prompt_text: Mapped[Optional[str]] = mapped_column(Text)

    __table_args__ = (
        UniqueConstraint("id", "question_id"),
        UniqueConstraint("question_id", "part_order"),
    )


class AnswerTarget(Base):
    __tablename__ = "answer_targets"

    id: Mapped[uuid.UUID] = _uuid_pk()
    mapping_version_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("mapping_versions.id"))
    question_part_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("question_parts.id"), unique=True)
    worksheet_identity: Mapped[str] = mapped_column(Text)
    snapshot_sheet_id: Mapped[Optional[str]] = mapped_column(Text)
    sheet_name: Mapped[str] = mapped_column(Text)
    canonical_merged_anchor: Mapped[str] = mapped_column(Text)
    merged_range: Mapped[Optional[str]] = mapped_column(Text)
    canonical_structure_fingerprint: Mapped[Optional[str]] = mapped_column(Text)
    allowed_reason: Mapped[Optional[str]] = mapped_column(Text)

    __table_args__ = (
        UniqueConstraint("mapping_version_id", "worksheet_identity", "canonical_merged_anchor"),
    )


class Submission(Base):
    __tablename__ = "submissions"

    id: Mapped[uuid.UUID] = _uuid_pk()
    activity_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    question_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    group_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    mapping_version_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    request_id: Mapped[str] = mapped_column(Text)
    payload_hash: Mapped[str] = mapped_column(Text)
    accepted_event_seq: Mapped[int] = mapped_column(BigInteger)
    accepted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    # Bonus BF-08: must equal the round of its mapping version (composite foreign key below).
    round_number: Mapped[int] = mapped_column(Integer, default=1, server_default="1")

    __table_args__ = (
        ForeignKeyConstraint(
            ["activity_id", "round_number", "mapping_version_id"],
            ["mapping_versions.activity_id", "mapping_versions.round_number", "mapping_versions.id"],
            name="fk_submissions_round_mapping",
        ),
        UniqueConstraint("activity_id", "question_id", "group_id"),
        UniqueConstraint("activity_id", "accepted_event_seq"),
        UniqueConstraint("activity_id", "group_id", "request_id"),
        UniqueConstraint("id", "question_id"),
        ForeignKeyConstraint(["activity_id", "question_id"], ["questions.activity_id", "questions.id"]),
        ForeignKeyConstraint(["activity_id", "group_id"], ["groups.activity_id", "groups.id"]),
        ForeignKeyConstraint(["activity_id", "mapping_version_id"], ["mapping_versions.activity_id", "mapping_versions.id"]),
        ForeignKeyConstraint(["mapping_version_id", "question_id"], ["questions.mapping_version_id", "questions.id"]),
    )


class SubmissionAnswer(Base):
    __tablename__ = "submission_answers"

    submission_id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    question_part_id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    question_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    answer_text: Mapped[str] = mapped_column(Text)

    __table_args__ = (
        ForeignKeyConstraint(["submission_id", "question_id"], ["submissions.id", "submissions.question_id"]),
        ForeignKeyConstraint(["question_part_id", "question_id"], ["question_parts.id", "question_parts.question_id"]),
    )


class AnswerJudgment(Base):
    """Bonus BF-05: the teacher's verdict on one submitted part in correctness mode. No row = undecided."""

    __tablename__ = "answer_judgments"

    submission_id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    question_part_id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    verdict: Mapped[str] = mapped_column(Text)
    judged_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=text("clock_timestamp()"))

    __table_args__ = (
        CheckConstraint("verdict IN ('CORRECT','WRONG')", name="verdict_known"),
        ForeignKeyConstraint(
            ["submission_id", "question_part_id"],
            ["submission_answers.submission_id", "submission_answers.question_part_id"],
            name="fk_answer_judgments_submission_id_submission_answers",
        ),
    )


class GoogleAccount(Base):
    """One teacher's linked Google OAuth grant for the native Sheets path.

    Single-teacher app, so teacher_id doubles as the primary key. The refresh token is
    stored encrypted (DisplayCipher) and is never logged or returned to the client; see
    common/SHEETS-FEASIBILITY.md section 3 on token handling. Scope stays drive.file —
    never a blanket Drive/Sheets grant.
    """

    __tablename__ = "google_accounts"

    teacher_id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    google_email: Mapped[Optional[str]] = mapped_column(Text)
    scope: Mapped[str] = mapped_column(Text)
    encrypted_refresh_token: Mapped[bytes] = mapped_column(LargeBinary)
    connected_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class GoogleClientConfig(Base):
    """The teacher's own Google Cloud OAuth client, typed into the teacher page instead of
    environment variables. The client secret and the Picker API key are stored encrypted
    (DisplayCipher) and are never returned by any endpoint. Environment variables, when
    set, take precedence over this row (see app/services/google_config.py).
    """

    __tablename__ = "google_client_configs"

    teacher_id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    client_id: Mapped[str] = mapped_column(Text)
    encrypted_client_secret: Mapped[bytes] = mapped_column(LargeBinary)
    redirect_uri: Mapped[Optional[str]] = mapped_column(Text)
    encrypted_picker_api_key: Mapped[Optional[bytes]] = mapped_column(LargeBinary)
    project_number: Mapped[Optional[str]] = mapped_column(Text)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class ExportArtifact(Base):
    __tablename__ = "export_artifacts"

    id: Mapped[uuid.UUID] = _uuid_pk()
    activity_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    mapping_version_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    source_hash: Mapped[Optional[str]] = mapped_column(Text)
    snapshot_id: Mapped[Optional[str]] = mapped_column(Text)
    completed_id: Mapped[Optional[str]] = mapped_column(Text)
    operation_id: Mapped[str] = mapped_column(Text)
    result_fingerprint: Mapped[Optional[str]] = mapped_column(Text)
    kind: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(Text, default="REQUESTED", server_default="REQUESTED")
    path: Mapped[Optional[str]] = mapped_column(Text)
    error_code: Mapped[Optional[str]] = mapped_column(Text)
    worksheet_identity_map: Mapped[Optional[dict[str, Any]]] = mapped_column(JSONB)
    expected_write_set: Mapped[Optional[list[Any]]] = mapped_column(JSONB)
    written_cells: Mapped[Optional[list[Any]]] = mapped_column(JSONB)
    # Bonus BF-08: each round exports on its own and never overwrites another round's file.
    round_number: Mapped[int] = mapped_column(Integer, default=1, server_default="1")
    # Native write-back (2026-11-17, migration 0011): the original written, each target's snapshot
    # value (the backup a restore puts back), non-target edits kept, and cells a restore left alone.
    # completed_id above is only for completed copies made before this change.
    target_id: Mapped[Optional[str]] = mapped_column(Text)
    snapshot_values: Mapped[Optional[dict[str, Any]]] = mapped_column(JSONB)
    other_changes: Mapped[Optional[int]] = mapped_column(Integer)
    kept_cells: Mapped[Optional[list[Any]]] = mapped_column(JSONB)

    __table_args__ = (
        ForeignKeyConstraint(
            ["activity_id", "round_number", "mapping_version_id"],
            ["mapping_versions.activity_id", "mapping_versions.round_number", "mapping_versions.id"],
            name="fk_export_artifacts_round_mapping",
        ),
        UniqueConstraint("activity_id", "operation_id"),
        CheckConstraint("kind IN ('XLSX','NATIVE_SHEETS','NATIVE_RESTORE','CSV')", name="kind_known"),
        CheckConstraint("status IN ('REQUESTED','RUNNING','COMPLETE','FAILED','UNKNOWN')", name="status_known"),
        ForeignKeyConstraint(["activity_id", "mapping_version_id"], ["mapping_versions.activity_id", "mapping_versions.id"]),
    )
