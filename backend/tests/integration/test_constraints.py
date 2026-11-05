"""T005: database constraints from specs/_shared/data-model.md, tested on the migrated schema."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

import pytest
from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from sqlalchemy import inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import (
    Activity,
    AnswerTarget,
    Base,
    ExportArtifact,
    Group,
    MappingVersion,
    MemberSession,
    Question,
    QuestionPart,
    Submission,
    SubmissionAnswer,
    TeacherSession,
    Workbook,
)
from tests.conftest import alembic_config

NOW = datetime(2026, 11, 6, tzinfo=timezone.utc)


def add(db: Session, *rows) -> None:
    db.add_all(rows)
    db.flush()


def world(db: Session, code: str) -> dict:
    """One activity with a group, a frozen-ready mapping, one question and one part."""
    activity = Activity(id=uuid.uuid4(), owner_id=uuid.uuid4(), activity_code=code)
    add(db, activity)
    group = Group(
        id=uuid.uuid4(),
        activity_id=activity.id,
        display_name="第 1 組",
        password_verifier="$argon2id$fake",
        password_display_ciphertext=b"fake",
    )
    workbook = Workbook(
        id=uuid.uuid4(),
        activity_id=activity.id,
        source_kind="XLSX",
        immutable_storage_key=f"key-{code}",
        original_filename="a.xlsx",
        original_hash="0" * 64,
        bytes=10,
    )
    add(db, group, workbook)
    mapping = MappingVersion(
        id=uuid.uuid4(), activity_id=activity.id, workbook_id=workbook.id, revision=1, status="FROZEN"
    )
    add(db, mapping)
    question = Question(
        id=uuid.uuid4(),
        activity_id=activity.id,
        mapping_version_id=mapping.id,
        display_number="1",
        source_sheet="學習單",
        display_order=1,
    )
    add(db, question)
    part = QuestionPart(id=uuid.uuid4(), question_id=question.id, label="1", part_order=1)
    add(db, part)
    return {"activity": activity, "group": group, "workbook": workbook, "mapping": mapping, "question": question, "part": part}


def submission(w: dict, *, seq: int = 1, request_id: str = "r1", **overrides) -> Submission:
    values = dict(
        id=uuid.uuid4(),
        activity_id=w["activity"].id,
        question_id=w["question"].id,
        group_id=w["group"].id,
        mapping_version_id=w["mapping"].id,
        request_id=request_id,
        payload_hash="h",
        accepted_event_seq=seq,
        accepted_at=NOW,
    )
    values.update(overrides)
    return Submission(**values)


def rejected(db: Session, *rows) -> None:
    nested = db.begin_nested()
    with pytest.raises(IntegrityError):
        add(db, *rows)
    nested.rollback()


def test_valid_submission_with_answer_is_accepted(session):
    w = world(session, "AAAAAA")
    row = submission(w)
    add(session, row)
    add(session, SubmissionAnswer(submission_id=row.id, question_id=w["question"].id, question_part_id=w["part"].id, answer_text="  原文\n"))
    assert session.get(SubmissionAnswer, (row.id, w["part"].id)).answer_text == "  原文\n"


def test_activity_code_is_unique(session):
    world(session, "AAAAAA")
    rejected(session, Activity(id=uuid.uuid4(), owner_id=uuid.uuid4(), activity_code="AAAAAA"))


def test_same_group_cannot_submit_same_question_twice(session):
    w = world(session, "AAAAAA")
    add(session, submission(w))
    rejected(session, submission(w, seq=2, request_id="r2"))


def test_event_sequence_is_unique_within_activity(session):
    w = world(session, "AAAAAA")
    other_question = Question(
        id=uuid.uuid4(), activity_id=w["activity"].id, mapping_version_id=w["mapping"].id,
        display_number="2", source_sheet="學習單", display_order=2,
    )
    add(session, other_question)
    add(session, submission(w))
    rejected(session, submission(w, seq=1, request_id="r2", question_id=other_question.id))


def test_request_id_is_unique_within_activity_and_group(session):
    w = world(session, "AAAAAA")
    other_question = Question(
        id=uuid.uuid4(), activity_id=w["activity"].id, mapping_version_id=w["mapping"].id,
        display_number="2", source_sheet="學習單", display_order=2,
    )
    add(session, other_question)
    add(session, submission(w))
    rejected(session, submission(w, seq=2, question_id=other_question.id))


def test_submission_cannot_use_group_from_another_activity(session):
    w = world(session, "AAAAAA")
    other = world(session, "BBBBBB")
    rejected(session, submission(w, group_id=other["group"].id))


def test_submission_cannot_use_question_from_another_activity(session):
    w = world(session, "AAAAAA")
    other = world(session, "BBBBBB")
    rejected(session, submission(w, question_id=other["question"].id))


def test_submission_cannot_use_mapping_from_another_activity(session):
    w = world(session, "AAAAAA")
    other = world(session, "BBBBBB")
    rejected(session, submission(w, mapping_version_id=other["mapping"].id))


def test_submission_question_must_belong_to_its_mapping_version(session):
    w = world(session, "AAAAAA")
    newer = MappingVersion(
        id=uuid.uuid4(), activity_id=w["activity"].id, workbook_id=w["workbook"].id, revision=2, status="DRAFT"
    )
    add(session, newer)
    rejected(session, submission(w, mapping_version_id=newer.id))


def test_answer_part_must_belong_to_the_submitted_question(session):
    w = world(session, "AAAAAA")
    other_question = Question(
        id=uuid.uuid4(), activity_id=w["activity"].id, mapping_version_id=w["mapping"].id,
        display_number="2", source_sheet="學習單", display_order=2,
    )
    add(session, other_question)
    other_part = QuestionPart(id=uuid.uuid4(), question_id=other_question.id, label="2", part_order=1)
    add(session, other_part)
    row = submission(w)
    add(session, row)
    rejected(session, SubmissionAnswer(submission_id=row.id, question_id=w["question"].id, question_part_id=other_part.id, answer_text="x"))


def test_answer_is_unique_per_submission_and_part(session):
    w = world(session, "AAAAAA")
    row = submission(w)
    add(session, row)
    add(session, SubmissionAnswer(submission_id=row.id, question_id=w["question"].id, question_part_id=w["part"].id, answer_text="a"))
    ids = dict(submission_id=row.id, question_id=w["question"].id, question_part_id=w["part"].id)
    session.expunge_all()
    rejected(session, SubmissionAnswer(answer_text="b", **ids))


def test_member_session_cannot_mix_activity_and_group(session):
    w = world(session, "AAAAAA")
    other = world(session, "BBBBBB")
    rejected(
        session,
        MemberSession(
            id=uuid.uuid4(), activity_id=w["activity"].id, group_id=other["group"].id,
            token_hash="t", created_at=NOW, last_seen=NOW, expires_at=NOW,
        ),
    )


def test_session_token_hashes_are_unique(session):
    teacher = uuid.uuid4()
    row = dict(teacher_id=teacher, token_hash="same", created_at=NOW, last_seen=NOW, expires_at=NOW)
    add(session, TeacherSession(id=uuid.uuid4(), **row))
    rejected(session, TeacherSession(id=uuid.uuid4(), **row))


def test_answer_target_anchor_is_unique_per_mapping_and_worksheet(session):
    w = world(session, "AAAAAA")
    second = QuestionPart(id=uuid.uuid4(), question_id=w["question"].id, label="2", part_order=2)
    add(session, second)
    target = dict(mapping_version_id=w["mapping"].id, worksheet_identity="學習單#0", sheet_name="學習單", canonical_merged_anchor="G5")
    add(session, AnswerTarget(id=uuid.uuid4(), question_part_id=w["part"].id, **target))
    rejected(session, AnswerTarget(id=uuid.uuid4(), question_part_id=second.id, **target))


def test_each_part_has_at_most_one_target(session):
    w = world(session, "AAAAAA")
    base = dict(mapping_version_id=w["mapping"].id, worksheet_identity="學習單#0", sheet_name="學習單", question_part_id=w["part"].id)
    add(session, AnswerTarget(id=uuid.uuid4(), canonical_merged_anchor="G5", **base))
    rejected(session, AnswerTarget(id=uuid.uuid4(), canonical_merged_anchor="G7", **base))


@pytest.mark.parametrize(
    "values",
    [
        {"state": "PAUSED"},
        {"event_seq": -1},
        {"state": "ENDED", "ended_event_seq": None},
        {"state": "ACTIVE", "ended_event_seq": 3},
    ],
    ids=["unknown-state", "negative-sequence", "ended-without-sequence", "sequence-without-ended"],
)
def test_activity_state_rules(session, values):
    rejected(session, Activity(id=uuid.uuid4(), owner_id=uuid.uuid4(), activity_code="CCCCCC", **values))


def test_started_activity_needs_frozen_mapping(session):
    rejected(session, Activity(id=uuid.uuid4(), owner_id=uuid.uuid4(), activity_code="CCCCCC", state="ACTIVE"))


def test_frozen_mapping_must_belong_to_the_activity(session):
    w = world(session, "AAAAAA")
    other = world(session, "BBBBBB")
    nested = session.begin_nested()
    w["activity"].frozen_mapping_version_id = other["mapping"].id
    with pytest.raises(IntegrityError):
        session.flush()
    nested.rollback()


def test_xlsx_workbook_requires_hash_and_storage_key(session):
    w = world(session, "AAAAAA")
    rejected(session, Workbook(id=uuid.uuid4(), activity_id=w["activity"].id, source_kind="XLSX", original_filename="b.xlsx"))


def test_native_workbook_snapshot_must_differ_from_original(session):
    w = world(session, "AAAAAA")
    rejected(
        session,
        Workbook(id=uuid.uuid4(), activity_id=w["activity"].id, source_kind="NATIVE_SHEETS", original_id="same", snapshot_id="same"),
    )


def test_export_status_and_kind_are_restricted(session):
    w = world(session, "AAAAAA")
    base = dict(activity_id=w["activity"].id, mapping_version_id=w["mapping"].id, operation_id="op")
    rejected(session, ExportArtifact(id=uuid.uuid4(), kind="XLSX", status="DONE", **base))
    rejected(session, ExportArtifact(id=uuid.uuid4(), kind="PDF", status="REQUESTED", **base))


def test_export_cannot_use_mapping_from_another_activity(session):
    w = world(session, "AAAAAA")
    other = world(session, "BBBBBB")
    rejected(
        session,
        ExportArtifact(
            id=uuid.uuid4(), activity_id=w["activity"].id, mapping_version_id=other["mapping"].id,
            operation_id="op", kind="XLSX", status="REQUESTED",
        ),
    )


def test_models_match_the_migration(engine):
    with engine.connect() as connection:
        context = MigrationContext.configure(connection, opts={"compare_type": True})
        assert compare_metadata(context, Base.metadata) == []


def test_migration_downgrades_and_upgrades_cleanly(db_url, engine):
    config = alembic_config(db_url)
    command.downgrade(config, "base")
    assert set(inspect(engine).get_table_names()) <= {"alembic_version"}
    command.upgrade(config, "head")
    assert "submissions" in inspect(engine).get_table_names()
