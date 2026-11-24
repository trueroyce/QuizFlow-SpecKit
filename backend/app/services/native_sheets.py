"""Native Google Sheets source, and writing the winning answers back to the original.
See common/SHEETS-FEASIBILITY.md section 2, and the constitution section on writing back to the
original (course rule + TA notice 2026-11-17, docs/sources/), which supersedes DEC-010 here.

Two files, never mixed up:
  original  - the teacher's sheet. Read at import; at export only its answer cells are written.
  snapshot  - a full copy made at import. The activity's frozen source and the backup; never written.
Completed copies (completedId) were made before 2026-11-17 and are no longer created.
"""
from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.errors import ApiError
from app.limits import MAX_NATIVE_CELLS, MAX_NATIVE_SHEETS
from app.models import Activity, ExportArtifact, MappingVersion, Workbook
from app.services import export, mapping, rounds, sheets_adapter, xlsx_adapter
from app.services.sheets_adapter import GoogleFailure, NativeWrite
from app.services.xlsx_adapter import WorkbookRejected
from app.storage.workbooks import StorageError, WorkbookStore

SOURCE_KIND = "NATIVE_SHEETS"
RESTORE_KIND = "NATIVE_RESTORE"


def _no_edit_permission() -> ApiError:
    return ApiError(403, "GOOGLE_NO_EDIT_PERMISSION", "你對這份試算表沒有編輯權，無法把答案寫回。請向擁有者取得編輯權，或改選自己的試算表。")

_MESSAGES = {
    "denied": (403, "GOOGLE_ACCESS_DENIED", "Google 拒絕存取這個檔案或資料夾，請重新選取或重新連結帳號。", False),
    "not_found": (404, "GOOGLE_FILE_NOT_FOUND", "在 Google 找不到這個檔案，或目前帳號沒有權限。", False),
    "rate_limited": (429, "RATE_LIMITED", "Google 暫時限制了請求次數，請稍後再試。", True),
    "rejected": (502, "GOOGLE_REJECTED", "Google 不接受這次操作。", False),
    "unknown": (503, "GOOGLE_RESULT_UNKNOWN", "Google 沒有回應，結果未知。請按同一個按鈕重新查證，不要另外建立新的活動或副本。", True),
}


def _api_error(failure: GoogleFailure) -> ApiError:
    status, code, message, retryable = _MESSAGES[failure.kind]
    return ApiError(status, code, message, retryable=retryable)


def _check_supported(grid: dict[str, Any]) -> None:
    """Refuse before any copy is made, so a rejected file leaves nothing behind in Drive."""
    if len(grid["sheets"]) > MAX_NATIVE_SHEETS:
        raise ApiError(422, "UNSUPPORTED_WORKBOOK", f"這份試算表的工作表超過 {MAX_NATIVE_SHEETS} 張，目前不支援。")
    if any(sheet["type"] != "GRID" for sheet in grid["sheets"]):
        raise ApiError(422, "UNSUPPORTED_WORKBOOK", "這份試算表含有不支援的工作表類型。")
    if grid["cellCount"] > MAX_NATIVE_CELLS:
        raise ApiError(413, "FILE_TOO_LARGE", f"這份試算表超過 {MAX_NATIVE_CELLS:,} 個儲存格，已停止處理，沒有建立任何副本。")
    if grid["unsupported"]:
        names = "、".join(grid["unsupported"])
        raise ApiError(
            422,
            "UNSUPPORTED_WORKBOOK",
            f"這份試算表含有：{names}。系統無法驗證這些內容在完成版中保持不變，所以不接受。請移除後再選取，或改用上傳 .xlsx。",
            details={"objects": grid["unsupported"]},
        )


def _one_copy(token: str, operation: str, source_id: str, name: str, folder_id: str) -> str:
    """Reuse the copy an earlier attempt made; create one only when none exists."""
    existing = sheets_adapter.find_copies(token, operation)
    if len(existing) > 1:
        raise GoogleFailure("unknown")
    if existing:
        return existing[0]
    return sheets_adapter.copy_file(token, source_id, name, folder_id, operation)


def import_source(
    db: Session, store: WorkbookStore, activity: Activity, token: str, original_id: str, folder_id: str, request_id: str
) -> MappingVersion:
    """`activity` must already be locked by the caller."""
    round_number = mapping._require_waiting(db, activity)
    try:
        info = sheets_adapter.file_info(token, original_id)
        if info.get("mimeType") != sheets_adapter.SHEET_MIME:
            raise ApiError(422, "UNSUPPORTED_WORKBOOK", "請選取原生 Google 試算表；Excel 檔請改用上傳。")
        if not sheets_adapter.can_edit(info):
            raise _no_edit_permission()  # answers are written back to this file, so check before any copy
        folder = sheets_adapter.file_info(token, folder_id)
        if folder.get("mimeType") != sheets_adapter.FOLDER_MIME:
            raise ApiError(422, "INVALID_REQUEST", "輸出位置必須是資料夾。")
        sharing = sheets_adapter.folder_sharing(token, folder_id)  # warns, never blocks
        original = sheets_adapter.read_grid(token, original_id)
        _check_supported(original)
        snapshot_id = _one_copy(
            token, f"snapshot:{activity.id}:{request_id}", original_id, f"{info['name']}｜QuizFlow 來源快照", folder_id
        )
        if snapshot_id == original_id:
            raise ApiError(503, "TEMPORARILY_UNAVAILABLE", "快照與原件相同，已停止。")
        snapshot = sheets_adapter.read_grid(token, snapshot_id)
        data = sheets_adapter.export_xlsx(token, snapshot_id)
    except GoogleFailure as failure:
        raise _api_error(failure) from failure

    if any(sheet["type"] != "GRID" for sheet in snapshot["sheets"]):
        raise ApiError(422, "UNSUPPORTED_WORKBOOK", "這份試算表含有不支援的工作表類型。")
    fingerprint = sheets_adapter.fingerprint(snapshot)
    if fingerprint != sheets_adapter.fingerprint(original):
        raise ApiError(503, "TEMPORARILY_UNAVAILABLE", "快照讀回後與原件不一致，未啟用這個來源。請重新選取。", details={"reason": "SNAPSHOT_MISMATCH"})
    try:
        parsed = xlsx_adapter.parse_workbook(data)
    except WorkbookRejected as error:
        raise mapping._rejected(error) from error
    if [sheet.identity for sheet in parsed.sheets] != [sheet["identity"] for sheet in snapshot["sheets"]]:
        raise ApiError(422, "UNSUPPORTED_WORKBOOK", "工作表清單無法對應，這份試算表目前不支援。")
    try:
        stored = store.put(data)
    except StorageError as error:
        raise ApiError(503, "TEMPORARILY_UNAVAILABLE", "學習單暫時無法儲存，請再試一次。", retryable=True) from error

    workbook = Workbook(
        id=uuid.uuid4(),
        activity_id=activity.id,
        source_kind=SOURCE_KIND,
        immutable_storage_key=stored.key,  # parsing aid only; the completed copy is never built from it
        original_filename=mapping.clean_filename(info["name"]),
        original_hash=stored.sha256,
        bytes=stored.size,
        original_id=original_id,
        snapshot_id=snapshot_id,
        source_sheet_metadata={"sheets": [sheet["title"] for sheet in snapshot["sheets"]], "outputFolderId": folder_id},
        canonical_structure_fingerprint=fingerprint,
        fingerprint_version=sheets_adapter.FINGERPRINT_VERSION,
    )
    db.add(workbook)
    db.flush()
    version = MappingVersion(
        id=uuid.uuid4(),
        activity_id=activity.id,
        workbook_id=workbook.id,
        round_number=round_number,
        revision=1,
        status="DRAFT",
        snapshot_id=snapshot_id,
        canonical_structure_fingerprint=fingerprint,
        fingerprint_version=sheets_adapter.FINGERPRINT_VERSION,
        draft_document={**mapping._document(parsed), "sourceKind": SOURCE_KIND, "outputFolderSharing": sharing},
        show_question_text=mapping._inherited_question_text(db, activity, round_number),
    )
    db.add(version)
    db.commit()
    return version


def _cells(pairs) -> list[dict[str, str]]:
    return [{"sheet": identity.split(":", 1)[1], "identity": identity, "anchor": anchor} for identity, anchor in pairs]


def _open_url(file_id: str | None) -> str | None:
    return f"https://docs.google.com/spreadsheets/d/{file_id}/edit" if file_id else None


def _view(artifact: ExportArtifact) -> dict[str, Any]:
    done = artifact.status == "COMPLETE"
    if artifact.kind == RESTORE_KIND:
        return {
            "id": str(artifact.id),
            "kind": "restore",
            "status": artifact.status,
            "errorCode": artifact.error_code,
            "restoredCells": len(artifact.written_cells or []),
            "keptCells": _cells(artifact.kept_cells or []),
            "openUrl": _open_url(artifact.target_id) if done else None,
        }
    return {
        "id": str(artifact.id),
        "kind": "sheets",
        "status": artifact.status,
        "errorCode": artifact.error_code,
        "noWinners": not artifact.expected_write_set,
        "writtenCells": len(artifact.written_cells or []),
        "otherChanges": artifact.other_changes or 0,
        "unpreservedObjects": [],
        "downloadPath": None,
        # Rows made before 2026-11-17 point at their completed copy instead of the original.
        "openUrl": _open_url(artifact.target_id or artifact.completed_id) if done else None,
    }


def _stop(db: Session, artifact: ExportArtifact, status: str, code: str) -> None:
    artifact.status = status
    artifact.error_code = code
    db.commit()


def exportable_workbook(db: Session, activity: Activity, round_number: int | None = None) -> tuple[int, uuid.UUID, Workbook]:
    """Checked before any Google call, so an uploaded workbook never needs a linked account.
    Same round and publication rules as the .xlsx route (bonus BF-08, BF-05)."""
    number = rounds.resolve_round(activity, round_number)
    rounds.require_ended(activity, number, "活動結束後才能匯出。")
    if rounds.awaiting_publication(db, activity, number):
        raise ApiError(409, "NOT_PUBLISHED", "正確性模式需先公布結果，才能把答案寫回試算表。")
    version_id = rounds.frozen_version_id(db, activity, number)
    if version_id is None:
        raise ApiError(404, "RESOURCE_NOT_FOUND", "找不到這一輪。")
    workbook = export._workbook_of(db, version_id)
    if workbook.source_kind != SOURCE_KIND:
        raise ApiError(422, "INVALID_REQUEST", "這一輪的學習單不是 Google 試算表。")
    return number, version_id, workbook


def _require_editable(token: str, file_id: str) -> None:
    if not sheets_adapter.can_edit(sheets_adapter.file_info(token, file_id)):
        raise _no_edit_permission()


def _require_tabs(db: Session, artifact: ExportArtifact, current: dict[str, Any], identities: set[str]) -> None:
    present = {sheet["identity"] for sheet in current["sheets"]}
    if not identities <= present:
        _stop(db, artifact, "FAILED", "SOURCE_CHANGED")
        raise ApiError(
            409, "SOURCE_CHANGED", "原本的試算表有工作表被改名、移動或刪除，無法對應答案格，已停止，沒有寫入任何答案。", details={"reason": "SHEET_MISSING"}
        )


def _find(db: Session, activity: Activity, operation_id: str) -> ExportArtifact | None:
    return db.execute(
        select(ExportArtifact).where(ExportArtifact.activity_id == activity.id, ExportArtifact.operation_id == operation_id)
    ).scalar_one_or_none()


def _create(db: Session, activity: Activity, operation_id: str, **values: Any) -> ExportArtifact:
    artifact = ExportArtifact(id=uuid.uuid4(), activity_id=activity.id, operation_id=operation_id, status="RUNNING", **values)
    db.add(artifact)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        artifact = _find(db, activity, operation_id)
    return artifact


def create_export(
    db: Session, activity: Activity, token: str, operation_id: str, round_number: int | None = None
) -> tuple[int, dict[str, Any]]:
    """Write the round's winning answers back into the teacher's original sheet.

    The frozen snapshot is the backup and is never written. Each target cell is compared as
    snapshot value S, answer A and current value C: any C that is neither stops everything
    (someone typed there); C == A is already done; only C == S is written. Cells outside the
    targets may differ from the snapshot (kept and counted). After the write the whole original
    is read back: targets hold A and everything else equals the pre-write read. Safe to call
    again with the same operation id, and after a lost reply.
    """
    number, version_id, workbook = exportable_workbook(db, activity, round_number)
    answers = export._winner_writes(db, activity, version_id)
    artifact = _find(db, activity, operation_id) or _create(
        db,
        activity,
        operation_id,
        mapping_version_id=version_id,
        round_number=number,
        kind=SOURCE_KIND,
        snapshot_id=workbook.snapshot_id,
        target_id=workbook.original_id,
        result_fingerprint=export._fingerprint(answers),
        expected_write_set=[[w.worksheet_identity, w.anchor] for w in answers],
    )
    if artifact.kind != SOURCE_KIND or artifact.mapping_version_id != version_id:
        raise ApiError(409, "INVALID_REQUEST", "這個操作編號已用於其他匯出。")
    if artifact.status == "COMPLETE":
        return 200, _view(artifact)
    if workbook.original_id == workbook.snapshot_id:
        raise ApiError(503, "EXPORT_UNAVAILABLE", "寫入目標與備份快照相同，已停止。", details={"reason": "WRITE_GUARD"})

    writes = [NativeWrite(w.worksheet_identity, w.anchor, w.text) for w in answers]
    original = workbook.original_id
    try:
        _require_editable(token, original)
        snapshot = sheets_adapter.read_grid(token, workbook.snapshot_id)
        if sheets_adapter.fingerprint(snapshot) != workbook.canonical_structure_fingerprint:
            _stop(db, artifact, "FAILED", "SNAPSHOT_CHANGED")
            raise ApiError(503, "EXPORT_UNAVAILABLE", "備份快照在活動後被修改，已停止，沒有寫入任何答案。", details={"reason": "SNAPSHOT_CHANGED"})
        before = sheets_adapter.read_grid(token, original)
        _require_tabs(db, artifact, before, {w.worksheet_identity for w in writes})

        pending: list[NativeWrite] = []
        changed: list[tuple[str, str]] = []
        backup: dict[str, Any] = {}
        for write in writes:
            saved = sheets_adapter.cell_value(snapshot, write.worksheet_identity, write.anchor)
            now = sheets_adapter.cell_value(before, write.worksheet_identity, write.anchor)
            backup[f"{write.worksheet_identity}!{write.anchor}"] = saved
            if now == {"stringValue": write.text}:
                continue
            if now == saved:
                pending.append(write)
            else:
                changed.append((write.worksheet_identity, write.anchor))
        if changed:
            _stop(db, artifact, "FAILED", "TARGET_CHANGED")
            raise ApiError(
                409,
                "TARGET_CHANGED",
                "原本的試算表中有答案格已被修改，為避免覆蓋，沒有寫入任何答案。請確認下列格子後再試。",
                details={"reason": "TARGET_CHANGED", "cells": _cells(changed)},
            )
        artifact.snapshot_values = backup
        artifact.other_changes = sheets_adapter.other_changes(snapshot, before, {(w.worksheet_identity, w.anchor) for w in writes})
        db.commit()

        after = before
        if pending:
            sheets_adapter.write_answers(token, original, before, pending)
            after = sheets_adapter.read_grid(token, original)
        if sheets_adapter.differences(before, after, writes):
            _stop(db, artifact, "FAILED", "VERIFY_FAILED")
            raise ApiError(503, "EXPORT_UNAVAILABLE", "寫回後讀回核對沒有通過，不視為完成。請到試算表確認內容。", details={"reason": "VERIFY_FAILED"})
    except GoogleFailure as failure:
        _stop(db, artifact, "UNKNOWN" if failure.kind == "unknown" else "FAILED", f"GOOGLE_{failure.kind.upper()}")
        raise _api_error(failure) from failure

    artifact.written_cells = artifact.expected_write_set
    artifact.error_code = None
    artifact.status = "COMPLETE"
    db.commit()
    return 201, _view(artifact)


def restore(db: Session, activity: Activity, token: str, export_id: uuid.UUID, operation_id: str) -> tuple[int, dict[str, Any]]:
    """Put the snapshot values back into target cells that still hold this app's answers.

    Cells someone changed after the write are left alone and listed. The cells to restore are
    fixed on the first attempt, so a repeat (same operation id, or after a lost reply) neither
    writes twice nor touches anything new.
    """
    source = export.owned_export(db, activity, export_id)
    if source.kind != SOURCE_KIND or source.status != "COMPLETE" or not source.target_id or source.snapshot_values is None:
        raise ApiError(409, "INVALID_REQUEST", "只能還原已完成的 Google 試算表寫回。")
    artifact = _find(db, activity, operation_id) or _create(
        db,
        activity,
        operation_id,
        mapping_version_id=source.mapping_version_id,
        round_number=source.round_number,
        kind=RESTORE_KIND,
        snapshot_id=source.snapshot_id,
        target_id=source.target_id,
        snapshot_values=source.snapshot_values,
        result_fingerprint=source.result_fingerprint,
    )
    if artifact.kind != RESTORE_KIND or artifact.target_id != source.target_id:
        raise ApiError(409, "INVALID_REQUEST", "這個操作編號已用於其他匯出。")
    if artifact.status == "COMPLETE":
        return 200, _view(artifact)

    ours = {(w.worksheet_identity, w.anchor): {"stringValue": w.text} for w in export._winner_writes(db, activity, source.mapping_version_id)}
    written = [tuple(cell) for cell in source.written_cells or [] if tuple(cell) in ours]
    saved = {cell: artifact.snapshot_values.get(f"{cell[0]}!{cell[1]}") for cell in written}
    try:
        _require_editable(token, artifact.target_id)
        before = sheets_adapter.read_grid(token, artifact.target_id)
        _require_tabs(db, artifact, before, {identity for identity, _ in written})
        current = {cell: sheets_adapter.cell_value(before, *cell) for cell in written}
        if artifact.expected_write_set is None:
            artifact.expected_write_set = [list(cell) for cell in written if current[cell] == ours[cell]]
            artifact.kept_cells = [list(cell) for cell in written if current[cell] not in (ours[cell], saved[cell])]
            db.commit()
        plan = [tuple(cell) for cell in artifact.expected_write_set]
        if any(current[cell] not in (ours[cell], saved[cell]) for cell in plan):
            _stop(db, artifact, "FAILED", "TARGET_CHANGED")
            raise ApiError(409, "TARGET_CHANGED", "還原途中答案格又被修改，已停止。請確認試算表後再試。", details={"reason": "TARGET_CHANGED"})
        pending = [cell for cell in plan if current[cell] == ours[cell]]
        after = before
        if pending:
            sheets_adapter.write_values(token, artifact.target_id, before, [(*cell, saved[cell]) for cell in pending])
            after = sheets_adapter.read_grid(token, artifact.target_id)
        if sheets_adapter.value_differences(before, after, {cell: saved[cell] for cell in plan}):
            _stop(db, artifact, "FAILED", "VERIFY_FAILED")
            raise ApiError(503, "EXPORT_UNAVAILABLE", "還原後讀回核對沒有通過，不視為完成。請到試算表確認內容。", details={"reason": "VERIFY_FAILED"})
    except GoogleFailure as failure:
        _stop(db, artifact, "UNKNOWN" if failure.kind == "unknown" else "FAILED", f"GOOGLE_{failure.kind.upper()}")
        raise _api_error(failure) from failure

    artifact.written_cells = artifact.expected_write_set
    artifact.error_code = None
    artifact.status = "COMPLETE"
    db.commit()
    return 201, _view(artifact)


def status(artifact: ExportArtifact) -> dict[str, Any]:
    return _view(artifact)
