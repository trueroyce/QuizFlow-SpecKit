"""Results and the completed workbook. Winners come from one frozen mapping and one final result set."""
from __future__ import annotations

import hashlib
import json
import uuid
from pathlib import PurePosixPath
from typing import Any

from sqlalchemy import select
from sqlalchemy.engine import Engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.errors import ApiError
from app.models import Activity, AnswerTarget, ExportArtifact, MappingVersion, MemberSession, Question, Workbook
from app.services import activity as activity_service
from app.services import correctness, csv_export, projection, rounds, summary, xlsx_adapter
from app.services.xlsx_adapter import AnswerWrite, WorkbookRejected
from app.storage.workbooks import StorageError, WorkbookStore


def teacher_results(engine: Engine, activity_id: uuid.UUID, round_number: int | None = None) -> dict[str, Any]:
    """Bonus BF-08: any round up to the current one; None means the current round."""
    with projection.snapshot_session(engine) as db:
        return _final_results(db, activity_id, round_number)


def member_results(engine: Engine, activity_id: uuid.UUID, member: MemberSession) -> dict[str, Any]:
    """The phase is checked in the same snapshot as the data, so results cannot leak early."""
    if member.activity_id != activity_id:
        raise ApiError(404, "RESOURCE_NOT_FOUND", "找不到資源。")
    with projection.snapshot_session(engine) as db:
        activity = db.get(Activity, activity_id)
        if activity is None:
            raise ApiError(404, "RESOURCE_NOT_FOUND", "找不到資源。")
        if activity.state != "ENDED":
            raise ApiError(403, "RESULTS_NOT_PUBLIC", "活動結束後才能查看結果。")
        if rounds.awaiting_publication(db, activity):
            # Bonus BF-05: nothing about winners or verdicts before the teacher publishes.
            raise ApiError(403, "RESULTS_NOT_PUBLIC", "等待教師公布結果。")
        return _final_results(db, activity_id)


def _final_results(db: Session, activity_id: uuid.UUID, round_number: int | None = None) -> dict[str, Any]:
    activity = db.get(Activity, activity_id)
    if activity is None:
        raise ApiError(404, "RESOURCE_NOT_FOUND", "找不到資源。")
    number = rounds.resolve_round(activity, round_number)
    state = rounds.round_state(activity, number)
    groups = [(str(g.id), g.display_name) for g in activity_service.groups_of(db, activity_id)]
    version_id = rounds.frozen_version_id(db, activity, number)
    if version_id is None:
        return {"state": state, "questions": [], "summary": summary.summarize(groups, [])}
    questions = list(
        db.execute(select(Question).where(Question.mapping_version_id == version_id).order_by(Question.display_order)).scalars()
    )
    ranked = projection.ranked_submissions(db, activity_id, questions)
    views = projection.question_views(db, questions)
    output = []
    for view, question in zip(views, questions):
        rows = [
            {
                "groupId": row["groupId"],
                "groupName": row["groupName"],
                "rank": row["rank"],
                "winner": row["winner"],
                "answers": row["answers"],
            }
            for row in ranked[question.id]
        ]
        winner = rows[0] if rows else None
        output.append(
            {
                "id": view["id"],
                "displayNumber": view["displayNumber"],
                **({"sheetName": view["sheetName"]} if "sheetName" in view else {}),
                "winner": {"groupId": winner["groupId"], "groupName": winner["groupName"]} if winner else None,
                "submissions": rows,
            }
        )
    result = {"state": state, "questions": output, "summary": summary.summarize(groups, output)}
    round_row = rounds.get_round(db, activity_id, number)
    if round_row is not None and round_row.mode == "CORRECTNESS":
        _add_correctness(db, result, questions, ranked, round_row.published_at is not None)
    return result


def _add_correctness(db: Session, result: dict[str, Any], questions: list[Question], ranked, published: bool) -> None:
    """Bonus BF-05: extra keys only in correctness mode, so speed-mode results are unchanged."""
    decided = correctness.outcomes(db, questions, ranked)
    wins: dict[str, int] = {}
    for view, question in zip(result["questions"], questions):
        parts = decided[question.id]["parts"]
        view["parts"] = parts
        view["winner"] = parts[0]["winner"] if len(parts) == 1 else None
        winners = {p["winner"]["groupId"] for p in parts if p["winner"]}
        for p in parts:
            if p["winner"]:
                wins[p["winner"]["groupId"]] = wins.get(p["winner"]["groupId"], 0) + 1
        for row in view["submissions"]:
            row["verdicts"] = decided[question.id]["verdicts"].get(row["groupId"], {})
            row["winner"] = row["groupId"] in winners
    for row in result["summary"]:
        row["wins"] = wins.get(row["groupId"], 0)
    result["mode"] = "CORRECTNESS"
    result["published"] = published


def review(engine: Engine, activity_id: uuid.UUID, round_number: int | None = None) -> dict[str, Any]:
    """Bonus BF-07: teacher-only per-question review of one round."""
    with projection.snapshot_session(engine) as db:
        activity = db.get(Activity, activity_id)
        number = rounds.resolve_round(activity, round_number)
        mode = rounds.mode_of(db, activity_id, number)
        version_id = rounds.frozen_version_id(db, activity, number)
        questions = (
            list(db.execute(select(Question).where(Question.mapping_version_id == version_id).order_by(Question.display_order)).scalars())
            if version_id
            else []
        )
        ranked = projection.ranked_submissions(db, activity_id, questions)
        decided = correctness.outcomes(db, questions, ranked) if mode == "CORRECTNESS" else None
        group_count = len(activity_service.groups_of(db, activity_id))
        rows = correctness.review(questions, ranked, group_count, decided, projection._parts_by_question(db, questions))
        return {"round": number, "mode": mode, "questions": rows}


def preview(db: Session, activity: Activity, round_number: int | None = None) -> dict[str, Any]:
    """Bonus BF-06: what the completed workbook and the CSV will contain, from the SAME winner
    write set (`_winner_writes`) and the SAME result rows (`_final_results`) as the real export."""
    number = rounds.resolve_round(activity, round_number)
    rounds.require_ended(activity, number, "活動結束後才能看匯出前統計。")
    version_id = rounds.frozen_version_id(db, activity, number)
    writes = _winner_writes(db, activity, version_id)
    result = _final_results(db, activity.id, number)
    targets = db.execute(select(AnswerTarget).where(AnswerTarget.mapping_version_id == version_id)).scalars().all()
    submitted = [q for q in result["questions"] if q["submissions"]]
    no_winner_questions = no_winner_parts = pending_parts = 0
    if result.get("mode") == "CORRECTNESS":
        # Handbook QF-B06 (BF06-R04): an undecided part is still pending, not "submitted without a winner".
        for question in submitted:
            statuses = [p["status"] for p in question["parts"]]
            pending_parts += statuses.count("UNDETERMINED")
            no_winner_parts += statuses.count("NO_WINNER")
            if "WINNER" not in statuses and "UNDETERMINED" not in statuses:
                no_winner_questions += 1
    view = {
        "round": number,
        "sourceName": _workbook_of(db, version_id).original_filename,
        "questionCount": len(result["questions"]),
        "targetCells": len(targets),
        "fillCells": len(writes),
        "unsubmittedQuestions": len(result["questions"]) - len(submitted),
        "submittedNoWinnerQuestions": no_winner_questions,
        "submittedNoWinnerParts": no_winner_parts,
        "csvRows": len(csv_export.rows_of(result)),
    }
    if result.get("mode") == "CORRECTNESS":
        view["published"] = bool(result.get("published"))
        view["pendingParts"] = pending_parts
    return view


def _winner_writes(db: Session, activity: Activity, version_id: uuid.UUID) -> list[AnswerWrite]:
    """Every part of the first valid submission for each question. Groups are never mixed."""
    questions = list(db.execute(select(Question).where(Question.mapping_version_id == version_id)).scalars())
    ranked = projection.ranked_submissions(db, activity.id, questions)
    targets = {
        str(row.question_part_id): row
        for row in db.execute(select(AnswerTarget).where(AnswerTarget.mapping_version_id == version_id)).scalars()
    }
    writes: list[AnswerWrite] = []
    version = db.get(MappingVersion, version_id)
    if rounds.mode_of(db, activity.id, version.round_number) == "CORRECTNESS":
        # Bonus BF-05: each part is written from its own winner; parts without one stay unchanged.
        decided = correctness.outcomes(db, questions, ranked)
        for question in questions:
            texts = {(row["groupId"], a["partId"]): a["text"] for row in ranked[question.id] for a in row["answers"]}
            for part in decided[question.id]["parts"]:
                if part["winner"]:
                    target = targets[part["partId"]]
                    text = texts[(part["winner"]["groupId"], part["partId"])]
                    writes.append(AnswerWrite(target.worksheet_identity, target.canonical_merged_anchor, text))
        return writes
    for question in questions:
        rows = ranked[question.id]
        if not rows:
            continue
        for answer in rows[0]["answers"]:
            target = targets[answer["partId"]]
            writes.append(AnswerWrite(target.worksheet_identity, target.canonical_merged_anchor, answer["text"]))
    return writes


def _fingerprint(writes: list[AnswerWrite]) -> str:
    canonical = json.dumps(
        sorted([w.worksheet_identity, w.anchor, w.text] for w in writes), ensure_ascii=False, separators=(",", ":")
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _workbook_of(db: Session, mapping_version_id: uuid.UUID) -> Workbook:
    version = db.get(MappingVersion, mapping_version_id)
    return db.get(Workbook, version.workbook_id)


def _view(db: Session, artifact: ExportArtifact, store: WorkbookStore) -> dict[str, Any]:
    objects: list[str] = []
    if artifact.status == "COMPLETE":
        workbook = _workbook_of(db, artifact.mapping_version_id)
        objects = xlsx_adapter.unsupported_objects(store.read(workbook.immutable_storage_key, workbook.original_hash))
    return {
        "id": str(artifact.id),
        "kind": "xlsx",
        "status": artifact.status,
        "errorCode": artifact.error_code,
        "noWinners": not artifact.expected_write_set,
        "writtenCells": len(artifact.written_cells or []),  # bonus BF-06: checked against the preview
        "unpreservedObjects": objects,
        "downloadPath": (
            f"/api/teacher/activities/{artifact.activity_id}/exports/{artifact.id}/download" if artifact.status == "COMPLETE" else None
        ),
    }


def _fail(db: Session, artifact: ExportArtifact, code: str, cause: Exception | None = None) -> ApiError:
    artifact.status = "FAILED"
    artifact.error_code = code
    db.commit()
    error = ApiError(503, "EXPORT_UNAVAILABLE", "完成版無法產生，原學習單未受影響。請確認來源檔後再試一次。", retryable=True, details={"reason": code})
    error.__cause__ = cause
    return error


def create_export(
    db: Session,
    source_store: WorkbookStore,
    export_store: WorkbookStore,
    activity: Activity,
    kind: str,
    operation_id: str,
    round_number: int | None = None,
) -> tuple[int, dict[str, Any]]:
    if kind == "csv":
        # CSV is not a completed workbook; it is a plain GET of the results (results.csv).
        raise ApiError(422, "INVALID_REQUEST", "結果 CSV 請改用 GET /api/teacher/activities/{id}/results.csv 下載。")
    if kind != "xlsx":
        raise ApiError(422, "INVALID_REQUEST", "本輪只提供 xlsx 完成版。")
    number = rounds.resolve_round(activity, round_number)
    rounds.require_ended(activity, number, "活動結束後才能匯出。")
    if rounds.awaiting_publication(db, activity, number):
        raise ApiError(409, "NOT_PUBLISHED", "正確性模式需先公布結果，才能產生完成版。")
    version_id = rounds.frozen_version_id(db, activity, number)
    if _workbook_of(db, version_id).source_kind != "XLSX":
        # The stored .xlsx of a native source is a parsing aid without Google's full formatting.
        raise ApiError(422, "GOOGLE_NATIVE_EXPORT", "這個活動使用原生 Google 試算表，請改用「建立 Google 完成版」。")
    existing = db.execute(
        select(ExportArtifact).where(ExportArtifact.activity_id == activity.id, ExportArtifact.operation_id == operation_id)
    ).scalar_one_or_none()
    if existing is not None:
        return 200, _view(db, existing, source_store)

    writes = _winner_writes(db, activity, version_id)
    artifact = ExportArtifact(
        id=uuid.uuid4(),
        activity_id=activity.id,
        mapping_version_id=version_id,
        round_number=number,
        operation_id=operation_id,
        kind="XLSX",
        status="RUNNING",
        result_fingerprint=_fingerprint(writes),
        expected_write_set=[[w.worksheet_identity, w.anchor] for w in writes],
    )
    db.add(artifact)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        existing = db.execute(
            select(ExportArtifact).where(ExportArtifact.activity_id == activity.id, ExportArtifact.operation_id == operation_id)
        ).scalar_one()
        return 200, _view(db, existing, source_store)

    workbook = _workbook_of(db, version_id)
    artifact.source_hash = workbook.original_hash
    try:
        source = source_store.read(workbook.immutable_storage_key, workbook.original_hash)
    except StorageError as error:
        raise _fail(db, artifact, "SOURCE_UNAVAILABLE", error) from error
    try:
        output = xlsx_adapter.write_answers(source, writes)
        problems = xlsx_adapter.verify_output(source, output, writes)
    except WorkbookRejected as error:
        raise _fail(db, artifact, "WRITE_FAILED", error) from error
    if problems:
        raise _fail(db, artifact, "VERIFY_FAILED")
    try:
        stored = export_store.put(output)
    except StorageError as error:
        raise _fail(db, artifact, "STORAGE_FAILED", error) from error
    artifact.path = stored.key
    artifact.written_cells = artifact.expected_write_set
    artifact.status = "COMPLETE"
    db.commit()
    return 201, _view(db, artifact, source_store)


def owned_export(db: Session, activity: Activity, export_id: uuid.UUID) -> ExportArtifact:
    artifact = db.execute(
        select(ExportArtifact).where(ExportArtifact.id == export_id, ExportArtifact.activity_id == activity.id)
    ).scalar_one_or_none()
    if artifact is None:
        raise ApiError(404, "RESOURCE_NOT_FOUND", "找不到資源。")
    return artifact


def export_status(db: Session, source_store: WorkbookStore, activity: Activity, export_id: uuid.UUID) -> dict[str, Any]:
    return _view(db, owned_export(db, activity, export_id), source_store)


def download_name(db: Session, artifact: ExportArtifact) -> str:
    name = _workbook_of(db, artifact.mapping_version_id).original_filename or "guided-notes.xlsx"
    stem = PurePosixPath(name).stem
    safe = "".join(c for c in stem if c.isprintable() and c not in '"\\/:*?<>|') or "guided-notes"
    return f"{safe}_完成版.xlsx"


def read_export(db: Session, export_store: WorkbookStore, activity: Activity, export_id: uuid.UUID) -> tuple[bytes, str]:
    artifact = owned_export(db, activity, export_id)
    if artifact.status != "COMPLETE" or artifact.path is None:
        raise ApiError(404, "RESOURCE_NOT_FOUND", "這份完成版不可下載。")
    try:
        return export_store.read(artifact.path, artifact.path), download_name(db, artifact)
    except StorageError as error:
        raise ApiError(503, "EXPORT_UNAVAILABLE", "完成版檔案無法讀取，請重新匯出。", retryable=True) from error
