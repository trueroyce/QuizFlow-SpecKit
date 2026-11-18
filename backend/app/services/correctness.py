"""Bonus BF-05 correctness mode and BF-07 review: the ONE place that decides per-part winners.

Results, the completed workbook, win counts, the review table and the export preview (010) all
call `outcomes()`, so they cannot disagree. Speed mode never calls this module.

Per part, walk the valid submissions in their original order (accepted_event_seq):
CORRECT -> that group wins the part; WRONG -> try the next; no verdict yet -> UNDETERMINED.
No submissions -> NO_SUBMISSION; every one WRONG -> NO_WINNER. Different parts of one grouped
question may be won by different groups. The teacher decides; the system never compares text.
"""
from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.errors import ApiError
from app.models import Activity, AnswerJudgment, Question, Round, Submission, SubmissionAnswer
from app.services import projection

VERDICTS = ("CORRECT", "WRONG")


def verdict_map(db: Session, questions: list[Question]) -> dict[tuple[str, str, str], str]:
    """(questionId, groupId, partId) -> verdict. Question + group identifies one submission."""
    if not questions:
        return {}
    rows = db.execute(
        select(Submission.question_id, Submission.group_id, AnswerJudgment.question_part_id, AnswerJudgment.verdict)
        .join(AnswerJudgment, AnswerJudgment.submission_id == Submission.id)
        .where(Submission.question_id.in_([q.id for q in questions]))
    ).all()
    return {(str(q), str(g), str(p)): v for q, g, p, v in rows}


def outcomes(db: Session, questions: list[Question], ranked: dict[uuid.UUID, list[dict[str, Any]]]) -> dict[uuid.UUID, dict[str, Any]]:
    parts_of = projection._parts_by_question(db, questions)
    verdicts = verdict_map(db, questions)
    result: dict[uuid.UUID, dict[str, Any]] = {}
    for question in questions:
        rows = ranked[question.id]
        parts = []
        for part in parts_of[question.id]:
            status, winner = ("NO_SUBMISSION" if not rows else "NO_WINNER"), None
            for row in rows:
                verdict = verdicts.get((str(question.id), row["groupId"], str(part.id)))
                if verdict == "CORRECT":
                    status, winner = "WINNER", {"groupId": row["groupId"], "groupName": row["groupName"]}
                    break
                if verdict is None:
                    status = "UNDETERMINED"
                    break
            parts.append({"partId": str(part.id), "label": part.label, "status": status, "winner": winner})
        by_group = {
            row["groupId"]: {str(p.id): verdicts.get((str(question.id), row["groupId"], str(p.id))) for p in parts_of[question.id]}
            for row in rows
        }
        result[question.id] = {"parts": parts, "verdicts": by_group}
    return result


def undetermined(questions: list[Question], decided: dict[uuid.UUID, dict[str, Any]]) -> list[dict[str, str]]:
    return [
        {"displayNumber": q.display_number, "label": p["label"]}
        for q in questions
        for p in decided[q.id]["parts"]
        if p["status"] == "UNDETERMINED"
    ]


def review(
    questions: list[Question],
    ranked: dict[uuid.UUID, list[dict[str, Any]]],
    group_count: int,
    decided: dict[uuid.UUID, dict[str, Any]] | None,
    parts_of: dict[uuid.UUID, list[Any]],
) -> list[dict[str, Any]]:
    """BF-07. Speed mode (`decided` None): only submitted / not submitted counts, no rates."""
    rows = []
    for question in questions:
        submitted = len(ranked[question.id])
        row: dict[str, Any] = {
            "id": str(question.id),
            "displayNumber": question.display_number,
            "sheetName": question.source_sheet,
            "submittedGroups": submitted,
            "notSubmittedGroups": max(group_count - submitted, 0),
        }
        if decided is not None:
            verdicts = decided[question.id]["verdicts"]
            parts = []
            for part in parts_of[question.id]:
                values = [v[str(part.id)] for v in verdicts.values()]
                correct, wrong = values.count("CORRECT"), values.count("WRONG")
                open_count = values.count(None)
                parts.append(
                    {
                        "label": part.label,
                        "correct": correct,
                        "wrong": wrong,
                        "undetermined": open_count,
                        # Only when there are valid submissions and every one of them is judged.
                        "accuracy": round(correct / len(values), 4) if values and open_count == 0 else None,
                    }
                )
            row["parts"] = parts
        rows.append(row)
    return rows


def _require_judging(db: Session, activity: Activity) -> Round:
    """Current round, ended, correctness mode, not yet published. `activity` must be locked."""
    from app.services import rounds

    row = rounds.get_round(db, activity.id, activity.current_round)
    if row is None or row.mode != "CORRECTNESS":
        raise ApiError(409, "NOT_CORRECTNESS_MODE", "只有正確性模式需要判定。")
    if activity.state != "ENDED":
        raise ApiError(409, "NOT_STARTED", "本輪結束後才能判定。")
    if row.published_at is not None:
        raise ApiError(409, "JUDGMENT_LOCKED", "結果已公布，判定已鎖定。")
    return row


def set_verdict(
    db: Session, activity: Activity, question_id: uuid.UUID, group_id: uuid.UUID, part_id: uuid.UUID, verdict: str | None
) -> None:
    _require_judging(db, activity)
    if verdict is not None and verdict not in VERDICTS:
        raise ApiError(422, "INVALID_REQUEST", "判定只能是對、錯或未判定。")
    answer = db.execute(
        select(SubmissionAnswer)
        .join(Submission, Submission.id == SubmissionAnswer.submission_id)
        .where(
            Submission.activity_id == activity.id,
            Submission.mapping_version_id == activity.frozen_mapping_version_id,
            Submission.question_id == question_id,
            Submission.group_id == group_id,
            SubmissionAnswer.question_part_id == part_id,
        )
    ).scalar_one_or_none()
    if answer is None:
        raise ApiError(404, "RESOURCE_NOT_FOUND", "找不到這份提交的這個小題。")
    existing = db.get(AnswerJudgment, (answer.submission_id, part_id))
    if verdict is None:
        if existing is not None:
            db.delete(existing)
    elif existing is None:
        db.add(AnswerJudgment(submission_id=answer.submission_id, question_part_id=part_id, verdict=verdict))
    else:
        existing.verdict = verdict
        existing.judged_at = func.clock_timestamp()
    db.commit()


def publish(db: Session, activity: Activity) -> None:
    row = _require_judging(db, activity)
    questions = list(
        db.execute(
            select(Question).where(Question.mapping_version_id == activity.frozen_mapping_version_id).order_by(Question.display_order)
        ).scalars()
    )
    ranked = projection.ranked_submissions(db, activity.id, questions)
    missing = undetermined(questions, outcomes(db, questions, ranked))
    if missing:
        raise ApiError(409, "UNDETERMINED_PARTS", "還有小題未判定到能確定結果，請先判定。", details={"undetermined": missing})
    row.published_at = func.clock_timestamp()
    db.commit()
