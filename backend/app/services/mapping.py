"""Workbook import, preview, teacher correction and confirmation. Knows nothing about xlsx objects."""
from __future__ import annotations

import uuid
from datetime import datetime
from pathlib import PurePosixPath
from typing import Any

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session, object_session

from app.errors import ApiError
from app.models import Activity, AnswerTarget, MappingVersion, Question, QuestionPart, Workbook
from app.services import question_text, rounds, xlsx_adapter
from app.services.xlsx_adapter import ParsedWorkbook, WorkbookRejected
from app.storage.workbooks import StorageError, WorkbookStore


def _rejected(error: WorkbookRejected) -> ApiError:
    return ApiError(error.status, error.code, error.message)


def clean_filename(name: str | None) -> str:
    return PurePosixPath((name or "").replace("\\", "/")).name


def _require_waiting(db: Session, activity: Activity) -> int:
    """The editable round (bonus BF-08): the current one while WAITING, or the round being prepared."""
    return rounds.require_editable(db, activity)


def _document(parsed: ParsedWorkbook) -> dict[str, Any]:
    return {
        "sheets": [{"identity": s.identity, "name": s.name, "selected": True} for s in parsed.sheets],
        "questions": [
            {
                "displayNumber": q.display_number,
                "worksheetIdentity": q.worksheet_identity,
                "sheetName": q.sheet_name,
                "questionText": q.question_text,
                "parts": [
                    {
                        "label": p.label,
                        "anchor": p.anchor,
                        "mergedRange": p.merged_range,
                        "previewText": p.preview_text,
                        "reason": p.reason,
                        "blocked": p.blocked,
                        "overwriteConfirmed": False,
                        "needsOverwriteConfirmation": p.needs_overwrite_confirmation,
                        "promptText": p.prompt_text,
                    }
                    for p in q.parts
                ],
            }
            for q in parsed.questions
        ],
        "unsupportedObjects": parsed.unsupported_objects,
        "confirmSheetQualifier": False,
    }


def _selected_sheets(document: dict[str, Any]) -> set[str]:
    return {s["identity"] for s in document["sheets"] if s["selected"]}


def _issues(document: dict[str, Any]) -> dict[int, list[dict[str, str]]]:
    selected = _selected_sheets(document)
    questions = [q for q in document["questions"] if q["worksheetIdentity"] in selected]
    seen: dict[str, set[str]] = {}
    for question in questions:
        seen.setdefault(question["displayNumber"], set()).add(question["worksheetIdentity"])
    issues: dict[int, list[dict[str, str]]] = {}
    per_sheet: set[tuple[str, str]] = set()
    for index, question in enumerate(questions):
        found: list[dict[str, str]] = []
        key = (question["worksheetIdentity"], question["displayNumber"])
        if key in per_sheet:
            found.append({"code": "DUPLICATE_NUMBER", "message": "同一工作表有重複題號。"})
        per_sheet.add(key)
        if len(seen[question["displayNumber"]]) > 1 and not document.get("confirmSheetQualifier"):
            found.append({"code": "AMBIGUOUS_SHEET", "message": "不同工作表有相同題號，請選擇工作表或確認同時使用。"})
        for part in question["parts"]:
            if part["anchor"] is None:
                found.append({"code": part.get("blocked") or "MISSING_TARGET", "message": part["reason"] or "尚未指定答案格。"})
            elif part.get("needsOverwriteConfirmation") and not part["overwriteConfirmed"]:
                found.append({"code": "NEEDS_OVERWRITE_CONFIRMATION", "message": "這格已有文字，確認後才會覆寫。"})
        issues[index] = found
    return issues


def preview(version: MappingVersion) -> dict[str, Any]:
    document = version.draft_document
    selected = _selected_sheets(document)
    issues = _issues(document)
    questions = [q for q in document["questions"] if q["worksheetIdentity"] in selected]
    return {
        "mappingVersionId": str(version.id),
        "revision": version.revision,
        "status": version.status,
        "sourceKind": document.get("sourceKind", "XLSX"),
        "sheets": document["sheets"],
        "confirmSheetQualifier": document.get("confirmSheetQualifier", False),
        "showQuestionText": bool(version.show_question_text),
        "savedAt": version.saved_at.isoformat() if version.saved_at else None,
        # Bonus BF-05 (009a): the mode of this mapping's round, shown where the teacher prepares it.
        "mode": rounds.mode_of(object_session(version), version.activity_id, version.round_number),
        "warnings": {
            "unsupportedObjects": document["unsupportedObjects"],
            # Native sources only: PUBLIC / DOMAIN / PRIVATE / UNKNOWN for the output folder.
            **({"outputFolderSharing": document["outputFolderSharing"]} if "outputFolderSharing" in document else {}),
        },
        "questions": [
            {
                "displayNumber": q["displayNumber"],
                "worksheetIdentity": q["worksheetIdentity"],
                "sheetName": q["sheetName"],
                "questionText": q["questionText"],
                # Bonus BF-01: exactly what students will see, from the same rule as the student snapshot.
                "studentView": question_text.student_view(
                    q["questionText"], [p.get("promptText", "") for p in q["parts"]], bool(version.show_question_text)
                ),
                "issues": issues[index],
                "parts": [
                    {
                        "label": p["label"],
                        "anchor": p["anchor"],
                        "mergedRange": p["mergedRange"],
                        "previewText": p["previewText"],
                        "reason": p["reason"],
                        "overwriteConfirmed": p["overwriteConfirmed"],
                    }
                    for p in q["parts"]
                ],
            }
            for index, q in enumerate(questions)
        ],
    }


def latest_version(db: Session, activity_id: uuid.UUID, round_number: int | None = None) -> MappingVersion | None:
    """Newest mapping of a round; by default the editable round, else the current round (bonus BF-08)."""
    if round_number is None:
        activity = db.get(Activity, activity_id)
        round_number = rounds.display_round(db, activity) if activity is not None else 1
    return db.execute(
        select(MappingVersion)
        .where(MappingVersion.activity_id == activity_id, MappingVersion.round_number == round_number)
        .order_by(MappingVersion.created_at.desc(), MappingVersion.id)
        .limit(1)
    ).scalar_one_or_none()


def import_workbook(db: Session, store: WorkbookStore, activity: Activity, filename: str, data: bytes) -> MappingVersion:
    """`activity` must already be locked by the caller."""
    round_number = _require_waiting(db, activity)
    name = clean_filename(filename)
    if not name.lower().endswith(".xlsx"):
        raise ApiError(422, "UNSUPPORTED_WORKBOOK", "只接受 .xlsx 檔案。")
    try:
        parsed = xlsx_adapter.parse_workbook(data)
    except WorkbookRejected as error:
        raise _rejected(error) from error
    try:
        stored = store.put(data)
    except StorageError as error:
        raise ApiError(503, "TEMPORARILY_UNAVAILABLE", "學習單暫時無法儲存，請再試一次。", retryable=True) from error
    workbook = Workbook(
        id=uuid.uuid4(),
        activity_id=activity.id,
        source_kind="XLSX",
        immutable_storage_key=stored.key,
        original_filename=name,
        original_hash=stored.sha256,
        bytes=stored.size,
        source_sheet_metadata={"sheets": [s.name for s in parsed.sheets]},
    )
    db.add(workbook)
    db.flush()
    version = MappingVersion(
        id=uuid.uuid4(), activity_id=activity.id, workbook_id=workbook.id, revision=1, status="DRAFT", draft_document=_document(parsed),
        round_number=round_number, show_question_text=_inherited_question_text(db, activity, round_number),
    )
    db.add(version)
    db.commit()
    return version


def _inherited_question_text(db: Session, activity: Activity, round_number: int) -> bool:
    """Handbook QF-B01 (BF01-R08): a next round starts with the previous round's choice; round 1 starts off.
    The teacher can still change it before the round starts; starting freezes it with the mapping."""
    if round_number <= 1:
        return False
    previous = rounds.frozen_version_id(db, activity, round_number - 1)
    row = db.get(MappingVersion, previous) if previous is not None else None
    return bool(row is not None and row.show_question_text)


def _source_of(db: Session, store: WorkbookStore, version: MappingVersion) -> bytes:
    workbook = db.get(Workbook, version.workbook_id)
    try:
        return store.read(workbook.immutable_storage_key, workbook.original_hash)
    except StorageError as error:
        raise ApiError(503, "TEMPORARILY_UNAVAILABLE", "來源學習單無法讀取，請聯絡管理者。") from error


def _remove_confirmed_rows(db: Session, version: MappingVersion) -> None:
    question_ids = select(Question.id).where(Question.mapping_version_id == version.id)
    db.execute(delete(AnswerTarget).where(AnswerTarget.mapping_version_id == version.id))
    db.execute(delete(QuestionPart).where(QuestionPart.question_id.in_(question_ids)))
    db.execute(delete(Question).where(Question.mapping_version_id == version.id))


def update_mapping(
    db: Session,
    store: WorkbookStore,
    activity: Activity,
    expected_revision: int,
    selected_sheets: list[str] | None,
    questions: list[dict[str, Any]] | None,
    confirm_sheet_qualifier: bool | None,
    show_question_text: bool | None = None,
) -> MappingVersion:
    round_number = _require_waiting(db, activity)
    version = latest_version(db, activity.id, round_number)
    if version is None:
        raise ApiError(404, "RESOURCE_NOT_FOUND", "尚未匯入學習單。")
    if version.revision != expected_revision:
        raise ApiError(409, "REVISION_CONFLICT", "映射已被更新，請重新載入後再修改。")
    if show_question_text is not None:
        # Bonus BF-01: display only. It changes no answer target, so a confirmed mapping stays confirmed.
        if show_question_text and version.draft_document.get("sourceKind", "XLSX") != "XLSX":
            raise ApiError(422, "QUESTION_TEXT_UNSUPPORTED", "原生 Google 試算表本輪不提供題目文字顯示。")
        version.show_question_text = show_question_text
        if selected_sheets is None and questions is None and confirm_sheet_qualifier is None:
            version.revision += 1
            version.saved_at = func.clock_timestamp()
            db.commit()
            return version

    document = dict(version.draft_document)
    known = {s["identity"]: s for s in document["sheets"]}
    if selected_sheets is not None:
        unknown = set(selected_sheets) - set(known)
        if unknown or not selected_sheets:
            raise ApiError(422, "INVALID_MAPPING", "選擇的工作表不存在。")
        document["sheets"] = [{**s, "selected": s["identity"] in selected_sheets} for s in document["sheets"]]
    if confirm_sheet_qualifier is not None:
        document["confirmSheetQualifier"] = confirm_sheet_qualifier
    if questions is not None:
        document["questions"] = _validated_questions(document, questions, _source_of(db, store, version))

    if version.status == "CONFIRMED":
        _remove_confirmed_rows(db, version)
        version.status = "DRAFT"
        version.confirmed_at = None
    version.draft_document = document
    version.revision += 1
    version.saved_at = func.clock_timestamp()
    db.commit()
    return version


def _validated_questions(document: dict[str, Any], incoming: list[dict[str, Any]], source: bytes) -> list[dict[str, Any]]:
    selected = _selected_sheets(document)
    names = {s["identity"]: s["name"] for s in document["sheets"]}
    previous = {(q["worksheetIdentity"], q["displayNumber"]): q for q in document["questions"]}
    problems: list[dict[str, Any]] = []
    used: dict[tuple[str, str], str] = {}
    result = [q for q in document["questions"] if q["worksheetIdentity"] not in selected]
    for question in incoming:
        identity = question["worksheetIdentity"]
        number = question["displayNumber"].strip()
        if not number:
            problems.append({"displayNumber": number, "anchor": None, "reason": "MISSING_NUMBER"})
            continue
        if identity not in names:
            problems.append({"displayNumber": number, "anchor": None, "reason": "OUT_OF_RANGE"})
            continue
        before = previous.get((identity, number))
        parts = []
        # Bonus BF-01: a part keeps the source prompt of the same label; new parts have none (never invented).
        prompts = {p["label"]: p.get("promptText", "") for p in (before or {}).get("parts", [])}
        for part in question["parts"]:
            old = next((p for p in (before or {}).get("parts", []) if p["label"] == part["label"]), None)
            if part["anchor"] is None:
                parts.append(
                    {
                        "label": part["label"], "anchor": None, "mergedRange": None, "previewText": "",
                        "reason": "尚未指定答案格。", "blocked": None, "overwriteConfirmed": False, "needsOverwriteConfirmation": False,
                        "promptText": prompts.get(part["label"], ""),
                    }
                )
                continue
            info = xlsx_adapter.inspect_target(source, identity, part["anchor"], part["overwriteConfirmed"])
            if info.problem:
                problems.append({"displayNumber": number, "anchor": part["anchor"], "reason": info.problem})
                continue
            owner = used.get((identity, info.anchor))
            if owner is not None:
                problems.append({"displayNumber": number, "anchor": part["anchor"], "reason": "OVERLAP"})
                continue
            used[(identity, info.anchor)] = number
            unchanged = old is not None and old["anchor"] == info.anchor
            parts.append(
                {
                    "label": part["label"], "anchor": info.anchor, "mergedRange": info.merged_range, "previewText": info.preview_text,
                    "reason": old["reason"] if unchanged else "教師校正", "blocked": None,
                    "overwriteConfirmed": part["overwriteConfirmed"], "needsOverwriteConfirmation": info.needs_overwrite_confirmation,
                    "promptText": prompts.get(part["label"], ""),
                }
            )
        result.append(
            {
                "displayNumber": number,
                "worksheetIdentity": identity,
                "sheetName": names[identity],
                "questionText": (before or {}).get("questionText", ""),
                "parts": parts,
            }
        )
    if problems:
        raise ApiError(422, "INVALID_MAPPING", "有不允許的答案格，請修正後再儲存。", details={"problems": problems})
    return result


def confirm_mapping(db: Session, activity: Activity, expected_revision: int, acknowledged: bool, now: datetime) -> MappingVersion:
    round_number = _require_waiting(db, activity)
    version = latest_version(db, activity.id, round_number)
    if version is None:
        raise ApiError(422, "INVALID_MAPPING", "尚未匯入學習單。")
    if version.revision != expected_revision:
        raise ApiError(409, "REVISION_CONFLICT", "映射已被更新，請重新載入後再確認。")
    if version.status == "CONFIRMED":
        return version
    view = preview(version)
    if not view["questions"]:
        raise ApiError(422, "INVALID_MAPPING", "至少需要一題才能確認。")
    codes = {issue["code"] for question in view["questions"] for issue in question["issues"]}
    if codes:
        raise ApiError(422, "INVALID_MAPPING", "映射還有未解決的問題。", details={"codes": sorted(codes)})
    if view["warnings"]["unsupportedObjects"] and not acknowledged:
        raise ApiError(422, "WARNINGS_NOT_ACKNOWLEDGED", "請先確認哪些物件不會保留在完成版。")

    order = 0
    for question in view["questions"]:
        order += 1
        row = Question(
            id=uuid.uuid4(), activity_id=activity.id, mapping_version_id=version.id,
            display_number=question["displayNumber"], source_sheet=question["sheetName"], display_order=order,
            question_text=question["questionText"] or None,
        )
        db.add(row)
        db.flush()
        prompts = question["studentView"]["sourcePrompts"]
        for position, part in enumerate(question["parts"], start=1):
            part_row = QuestionPart(
                id=uuid.uuid4(), question_id=row.id, label=part["label"], part_order=position,
                prompt_text=prompts[position - 1] or None,
            )
            db.add(part_row)
            db.flush()
            db.add(
                AnswerTarget(
                    id=uuid.uuid4(), mapping_version_id=version.id, question_part_id=part_row.id,
                    worksheet_identity=question["worksheetIdentity"], sheet_name=question["sheetName"],
                    canonical_merged_anchor=part["anchor"], merged_range=part["mergedRange"],
                    allowed_reason="OVERWRITE_CONFIRMED" if part["overwriteConfirmed"] else part["reason"],
                )
            )
    version.status = "CONFIRMED"
    version.confirmed_at = now
    version.saved_at = func.clock_timestamp()
    db.commit()
    return version


def start_activity(db: Session, activity: Activity, mapping_version_id: uuid.UUID | None) -> Activity:
    """`activity` must already be locked. Start freezes the confirmed mapping in one transaction.

    Bonus BF-08: from ENDED with a prepared round, this starts that round under the same lock:
    students switch to it only now, and their sessions, groups and passwords stay."""
    if activity.state == "ACTIVE":
        return activity
    next_round = rounds.preparing_round(db, activity)
    if activity.state == "ENDED" and next_round is None:
        raise ApiError(409, "ACTIVITY_ENDED", "活動已結束。")
    version = latest_version(db, activity.id, next_round or activity.current_round)
    if version is None or mapping_version_id is None or version.id != mapping_version_id or version.status != "CONFIRMED":
        raise ApiError(422, "INVALID_MAPPING", "需要先確認完整映射才能開始。")
    has_question = db.execute(select(Question.id).where(Question.mapping_version_id == version.id).limit(1)).first()
    if has_question is None:
        raise ApiError(422, "INVALID_MAPPING", "至少需要一題才能開始。")
    version.status = "FROZEN"
    if next_round is not None:
        activity.current_round = next_round
        activity.ended_event_seq = None
    activity.frozen_mapping_version_id = version.id
    activity.state = "ACTIVE"
    db.commit()
    return activity
