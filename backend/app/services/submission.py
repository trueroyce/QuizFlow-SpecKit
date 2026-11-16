"""First valid submission for each group and question. See plan: 提交與結束的線性化契約."""
from __future__ import annotations

import hashlib
import json
import re
import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.errors import ApiError
from app.limits import MAX_ANSWER_CODE_POINTS
from app.models import Activity, MemberSession, Question, QuestionPart, Submission, SubmissionAnswer
from app.services.auth import SESSION_IDLE

# The shared blank-character set from common/SHARED-LIMITS.md. Python's strip() differs from it.
BLANK_CHARACTERS = "\u0009\u000a\u000b\u000c\u000d   " + "".join(chr(c) for c in range(0x2000, 0x200b)) + "    　﻿"
# Characters that cannot be stored in the database or in a workbook.
UNSTORABLE = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f]")


def is_blank(text: str) -> bool:
    return not text.strip(BLANK_CHARACTERS)


def payload_hash(question_id: uuid.UUID, mapping_version_id: uuid.UUID, answers: list[dict[str, str]]) -> str:
    canonical = json.dumps(
        {
            "questionId": str(question_id),
            "mappingVersionId": str(mapping_version_id),
            "answers": sorted(([a["partId"], a["text"]] for a in answers), key=lambda item: item[0]),
        },
        ensure_ascii=False,
        separators=(",", ":"),
    )
    return hashlib.sha256(canonical.encode("utf-8", "surrogatepass")).hexdigest()


def _answers_of(db: Session, submission_id: uuid.UUID) -> list[dict[str, str]]:
    rows = db.execute(
        select(SubmissionAnswer.question_part_id, SubmissionAnswer.answer_text)
        .join(QuestionPart, QuestionPart.id == SubmissionAnswer.question_part_id)
        .where(SubmissionAnswer.submission_id == submission_id)
        .order_by(QuestionPart.part_order)
    ).all()
    return [{"partId": str(part), "text": text} for part, text in rows]


def _receipt(db: Session, row: Submission) -> dict[str, Any]:
    return {
        "status": "accepted",
        "receiptId": str(row.id),
        "requestId": row.request_id,
        "questionId": str(row.question_id),
        "answers": _answers_of(db, row.id),
    }


def _check_answer_text(answers: list[dict[str, str]]) -> None:
    for answer in answers:
        text = answer["text"]
        try:
            text.encode("utf-8")
        except UnicodeEncodeError as error:
            raise ApiError(422, "INVALID_REQUEST", "答案含有無法儲存的字元。") from error
        if UNSTORABLE.search(text):
            raise ApiError(422, "INVALID_REQUEST", "答案含有無法儲存的控制字元。")
        if is_blank(text):
            raise ApiError(422, "INCOMPLETE_ANSWER", "答案不能空白。", details={"partId": answer["partId"]})
        if len(text) > MAX_ANSWER_CODE_POINTS:
            raise ApiError(422, "INVALID_REQUEST", f"答案不能超過 {MAX_ANSWER_CODE_POINTS} 字。", details={"partId": answer["partId"]})


def submit(
    db: Session,
    member_id: uuid.UUID,
    activity_id: uuid.UUID,
    question_id: uuid.UUID,
    request_id: str,
    mapping_version_id: uuid.UUID,
    answers: list[dict[str, str]],
    now: datetime,
) -> tuple[int, dict[str, Any]]:
    """Returns (HTTP status, receipt). Any failure rolls back, so it takes no sequence number."""
    activity = db.execute(select(Activity).where(Activity.id == activity_id).with_for_update()).scalar_one_or_none()
    if activity is None:
        raise ApiError(404, "RESOURCE_NOT_FOUND", "找不到資源。")

    # The session is read again under the lock: it may have been revoked while waiting.
    member = db.get(MemberSession, member_id)
    if member is None or member.activity_id != activity_id:
        raise ApiError(404, "RESOURCE_NOT_FOUND", "找不到資源。")
    if member.revoked_at is not None or now >= member.expires_at or now - member.last_seen >= SESSION_IDLE:
        raise ApiError(401, "SESSION_EXPIRED", "工作階段已過期，請重新驗證。")
    group_id = member.group_id

    digest = payload_hash(question_id, mapping_version_id, answers)
    previous = db.execute(
        select(Submission).where(
            Submission.activity_id == activity_id, Submission.group_id == group_id, Submission.request_id == request_id
        )
    ).scalar_one_or_none()
    if previous is not None:
        if previous.payload_hash != digest:
            raise ApiError(409, "REQUEST_ID_CONFLICT", "同一請求編號的內容不同，未接受。")
        return 200, _receipt(db, previous)

    if activity.state == "WAITING":
        raise ApiError(409, "NOT_STARTED", "活動尚未開始。")
    if activity.state == "ENDED":
        raise ApiError(409, "ACTIVITY_ENDED", "活動已結束，無法提交。")
    if mapping_version_id != activity.frozen_mapping_version_id:
        raise ApiError(409, "MAPPING_FROZEN", "題目版本不符，請重新整理頁面。")

    question = db.execute(
        select(Question).where(Question.id == question_id, Question.mapping_version_id == activity.frozen_mapping_version_id)
    ).scalar_one_or_none()
    if question is None:
        raise ApiError(404, "RESOURCE_NOT_FOUND", "找不到題目。")
    required = {str(part_id) for part_id in db.execute(select(QuestionPart.id).where(QuestionPart.question_id == question_id)).scalars()}
    given = [a["partId"] for a in answers]
    if len(given) != len(set(given)) or set(given) != required:
        raise ApiError(422, "INVALID_PART_SET", "答案必須包含這題的全部小題。")
    _check_answer_text(answers)

    existing = db.execute(
        select(Submission).where(
            Submission.activity_id == activity_id, Submission.question_id == question_id, Submission.group_id == group_id
        )
    ).scalar_one_or_none()
    if existing is not None:
        raise ApiError(409, "ALREADY_SUBMITTED", "本組已提交這題，不能覆寫。", details={"receiptId": str(existing.id)})

    activity.event_seq += 1
    row = Submission(
        id=uuid.uuid4(),
        activity_id=activity_id,
        question_id=question_id,
        group_id=group_id,
        mapping_version_id=activity.frozen_mapping_version_id,
        request_id=request_id,
        payload_hash=digest,
        accepted_event_seq=activity.event_seq,
        accepted_at=now,
        round_number=activity.current_round,  # bonus BF-08; the foreign key ties it to the mapping's round
    )
    db.add(row)
    try:
        db.flush()
        db.add_all(
            SubmissionAnswer(submission_id=row.id, question_id=question_id, question_part_id=uuid.UUID(a["partId"]), answer_text=a["text"])
            for a in answers
        )
        db.flush()
        receipt = _receipt(db, row)
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise ApiError(409, "ALREADY_SUBMITTED", "本組已提交這題，不能覆寫。") from error
    return 201, receipt
