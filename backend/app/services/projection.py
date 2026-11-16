"""Role-scoped snapshots, read in one read-only REPEATABLE READ transaction.

Student snapshots during WAITING and ACTIVE contain nothing that depends on other groups,
so another group's activity cannot change their payload.
"""
from __future__ import annotations

import uuid
from collections import Counter, defaultdict
from contextlib import contextmanager
from typing import Any, Iterator

from sqlalchemy import func, select, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from app.errors import ApiError
from app.services import question_text, rounds
from app.models import Activity, Group, MappingVersion, MemberSession, Question, QuestionPart, Submission, SubmissionAnswer


@contextmanager
def snapshot_session(engine: Engine) -> Iterator[Session]:
    connection = engine.connect().execution_options(isolation_level="REPEATABLE READ")
    try:
        with Session(bind=connection) as db:
            db.execute(text("SET TRANSACTION READ ONLY"))
            yield db
            db.rollback()
    finally:
        connection.close()


def _questions(db: Session, mapping_version_id: uuid.UUID) -> list[Question]:
    return list(
        db.execute(select(Question).where(Question.mapping_version_id == mapping_version_id).order_by(Question.display_order)).scalars()
    )


def _parts_by_question(db: Session, questions: list[Question]) -> dict[uuid.UUID, list[QuestionPart]]:
    parts: dict[uuid.UUID, list[QuestionPart]] = defaultdict(list)
    if questions:
        rows = db.execute(
            select(QuestionPart).where(QuestionPart.question_id.in_([q.id for q in questions])).order_by(QuestionPart.part_order)
        ).scalars()
        for part in rows:
            parts[part.question_id].append(part)
    return parts


def question_views(db: Session, questions: list[Question], show_text: bool = False) -> list[dict[str, Any]]:
    """Question numbers only. The sheet name appears only when the same number is on two sheets.

    Bonus BF-01: with `show_text` the stem (single question) or per-part prompts (grouped) are
    added, by the same rule as the teacher's preview; empty text adds nothing."""
    counts = Counter(q.display_number for q in questions)
    parts = _parts_by_question(db, questions)
    views = []
    for question in questions:
        own = parts[question.id]
        view: dict[str, Any] = {
            "id": str(question.id),
            "displayNumber": question.display_number,
            "parts": [{"id": str(p.id), "label": p.label} for p in own],
        }
        if counts[question.display_number] > 1:
            view["sheetName"] = question.source_sheet
        if show_text:
            shown = question_text.student_view(question.question_text, [p.prompt_text for p in own], True)
            if shown["text"]:
                view["text"] = shown["text"]
            for part_view, prompt in zip(view["parts"], shown["prompts"]):
                if prompt:
                    part_view["prompt"] = prompt
        views.append(view)
    return views


def answers_by_submission(db: Session, submission_ids: list[uuid.UUID]) -> dict[uuid.UUID, list[dict[str, str]]]:
    answers: dict[uuid.UUID, list[dict[str, str]]] = defaultdict(list)
    if submission_ids:
        rows = db.execute(
            select(SubmissionAnswer.submission_id, SubmissionAnswer.question_part_id, SubmissionAnswer.answer_text, QuestionPart.label)
            .join(QuestionPart, QuestionPart.id == SubmissionAnswer.question_part_id)
            .where(SubmissionAnswer.submission_id.in_(submission_ids))
            .order_by(QuestionPart.part_order)
        ).all()
        for submission_id, part_id, answer_text, label in rows:
            answers[submission_id].append({"partId": str(part_id), "label": label, "text": answer_text})
    return answers


def member_snapshot(engine: Engine, activity_id: uuid.UUID, group_id: uuid.UUID) -> dict[str, Any]:
    with snapshot_session(engine) as db:
        activity = db.get(Activity, activity_id)
        group = db.get(Group, group_id)
        if activity is None or group is None:
            raise ApiError(404, "RESOURCE_NOT_FOUND", "找不到資源。")
        view: dict[str, Any] = {"state": activity.state, "ownGroup": {"id": str(group.id), "name": group.display_name}}
        if activity.current_round > 1:
            view["round"] = activity.current_round  # bonus BF-08; single-round payloads keep their keys
        if activity.state == "WAITING":
            return view
        if rounds.awaiting_publication(db, activity):
            view["awaitingPublication"] = True  # bonus BF-05: no verdicts or winners before publishing

        questions = _questions(db, activity.frozen_mapping_version_id)
        own = list(
            db.execute(
                select(Submission)
                .where(
                    Submission.activity_id == activity_id,
                    Submission.group_id == group_id,
                    Submission.mapping_version_id == activity.frozen_mapping_version_id,  # current round only (BF-08)
                )
                .order_by(Submission.accepted_event_seq)
            ).scalars()
        )
        answers = answers_by_submission(db, [row.id for row in own])
        version = db.get(MappingVersion, activity.frozen_mapping_version_id)
        view["mappingVersionId"] = str(activity.frozen_mapping_version_id)
        view["questions"] = question_views(db, questions, bool(version and version.show_question_text))
        view["ownSubmissions"] = [
            {
                "questionId": str(row.question_id),
                "status": "accepted",
                "receiptId": str(row.id),
                "requestId": row.request_id,
                "answers": [{"partId": a["partId"], "text": a["text"]} for a in answers[row.id]],
            }
            for row in own
        ]
        return view


def ranked_submissions(db: Session, activity_id: uuid.UUID, questions: list[Question]) -> dict[uuid.UUID, list[dict[str, Any]]]:
    """Rank is the order of accepted_event_seq within one question. It is never stored or edited."""
    rows = list(
        db.execute(select(Submission).where(Submission.activity_id == activity_id).order_by(Submission.accepted_event_seq)).scalars()
    )
    groups = {g.id: g.display_name for g in db.execute(select(Group).where(Group.activity_id == activity_id)).scalars()}
    answers = answers_by_submission(db, [row.id for row in rows])
    ranked: dict[uuid.UUID, list[dict[str, Any]]] = {q.id: [] for q in questions}
    for row in rows:
        if row.question_id not in ranked:
            continue
        rank = len(ranked[row.question_id]) + 1
        ranked[row.question_id].append(
            {
                "groupId": str(row.group_id),
                "groupName": groups[row.group_id],
                "rank": rank,
                "winner": rank == 1,
                "acceptedEventSeq": row.accepted_event_seq,
                "answers": answers[row.id],
            }
        )
    return ranked


def projector_view(engine: Engine, activity_id: uuid.UUID, owner_id: uuid.UUID, join_url: str | None) -> dict[str, Any]:
    """Bonus BF-04: what may be shown on the classroom screen. A whitelist built field by field:
    no password, answer text, rank, winner, group of a submission or submission order."""
    with snapshot_session(engine) as db:
        activity = db.execute(select(Activity).where(Activity.id == activity_id, Activity.owner_id == owner_id)).scalar_one_or_none()
        if activity is None:
            raise ApiError(404, "RESOURCE_NOT_FOUND", "找不到資源。")
        groups = list(db.execute(select(Group).where(Group.activity_id == activity_id)).scalars())
        groups.sort(key=lambda g: int(g.display_name.split()[1]))
        joined = set(
            db.execute(
                select(MemberSession.group_id).where(MemberSession.activity_id == activity_id, MemberSession.revoked_at.is_(None))
            ).scalars()
        )
        questions: list[dict[str, Any]] = []
        if activity.state != "WAITING" and activity.frozen_mapping_version_id is not None:
            rows = _questions(db, activity.frozen_mapping_version_id)
            counts = dict(
                db.execute(
                    select(Submission.question_id, func.count())
                    .where(Submission.activity_id == activity_id, Submission.question_id.in_([q.id for q in rows]))
                    .group_by(Submission.question_id)
                ).all()
            ) if rows else {}
            numbers = Counter(q.display_number for q in rows)
            for question in rows:
                item: dict[str, Any] = {"displayNumber": question.display_number, "submittedGroups": counts.get(question.id, 0)}
                if numbers[question.display_number] > 1:
                    item["sheetName"] = question.source_sheet
                questions.append(item)
        return {
            "state": activity.state,
            "activityCode": activity.activity_code,
            "joinUrl": join_url,
            "groupCount": len(groups),
            "groups": [{"name": g.display_name, "joined": g.id in joined} for g in groups],
            "questions": questions,
            "awaitingPublication": rounds.awaiting_publication(db, activity),
            "round": activity.current_round,
        }


def teacher_snapshot(engine: Engine, activity_id: uuid.UUID, owner_id: uuid.UUID) -> dict[str, Any]:
    with snapshot_session(engine) as db:
        activity = db.execute(select(Activity).where(Activity.id == activity_id, Activity.owner_id == owner_id)).scalar_one_or_none()
        if activity is None:
            raise ApiError(404, "RESOURCE_NOT_FOUND", "找不到資源。")
        version_id = activity.frozen_mapping_version_id
        if version_id is None:
            version_id = db.execute(
                select(MappingVersion.id)
                .where(MappingVersion.activity_id == activity_id)
                .order_by(MappingVersion.created_at.desc())
                .limit(1)
            ).scalar_one_or_none()
        questions = _questions(db, version_id) if version_id else []
        ranked = ranked_submissions(db, activity_id, questions)
        if rounds.mode_of(db, activity_id, activity.current_round) == "CORRECTNESS":
            # Bonus BF-05: rank 1 is not the winner in correctness mode; winners come only from verdicts.
            for rows in ranked.values():
                for row in rows:
                    row["winner"] = False
        views = question_views(db, questions)
        members = dict(
            db.execute(
                select(MemberSession.group_id, func.count())
                .where(MemberSession.activity_id == activity_id, MemberSession.revoked_at.is_(None))
                .group_by(MemberSession.group_id)
            ).all()
        )
        groups = list(db.execute(select(Group).where(Group.activity_id == activity_id)).scalars())
        groups.sort(key=lambda g: int(g.display_name.split()[1]))
        return {
            "state": activity.state,
            "mappingVersionId": str(version_id) if version_id else None,
            "questions": [
                {**view, "sheetName": question.source_sheet, "submitCount": len(ranked[question.id]), "submissions": ranked[question.id]}
                for view, question in zip(views, questions)
            ],
            "groups": [{"id": str(g.id), "name": g.display_name, "memberCount": members.get(g.id, 0)} for g in groups],
            "round": rounds.round_info(db, activity),  # bonus BF-08
        }
