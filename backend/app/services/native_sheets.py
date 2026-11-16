"""Native Google Sheets source and completed copy. See common/SHEETS-FEASIBILITY.md section 2.

Three different files, never mixed up:
  original  - the teacher's sheet. Read and copied once, never written.
  snapshot  - a full copy made at import. The activity uses it; never written.
  completed - a copy of the snapshot made after the activity ends. The only write target.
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
from app.services import export, mapping, sheets_adapter, xlsx_adapter
from app.services.sheets_adapter import GoogleFailure, NativeWrite
from app.services.xlsx_adapter import WorkbookRejected
from app.storage.workbooks import StorageError, WorkbookStore

SOURCE_KIND = "NATIVE_SHEETS"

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


def _guard_write_target(workbook: Workbook, target_id: str) -> None:
    if target_id in (workbook.original_id, workbook.snapshot_id):
        raise ApiError(503, "EXPORT_UNAVAILABLE", "完成版目標與來源相同，已停止寫入。", details={"reason": "WRITE_GUARD"})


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
    )
    db.add(version)
    db.commit()
    return version


def _view(artifact: ExportArtifact) -> dict[str, Any]:
    done = artifact.status == "COMPLETE"
    return {
        "id": str(artifact.id),
        "kind": "sheets",
        "status": artifact.status,
        "errorCode": artifact.error_code,
        "noWinners": not artifact.expected_write_set,
        "unpreservedObjects": [],
        "downloadPath": None,
        "openUrl": f"https://docs.google.com/spreadsheets/d/{artifact.completed_id}/edit" if done else None,
    }


def _stop(db: Session, artifact: ExportArtifact, status: str, code: str) -> None:
    artifact.status = status
    artifact.error_code = code
    db.commit()


def exportable_workbook(db: Session, activity: Activity) -> Workbook:
    """Checked before any Google call, so an uploaded workbook never needs a linked account."""
    if activity.state != "ENDED":
        raise ApiError(409, "NOT_STARTED", "活動結束後才能匯出。")
    workbook = export._workbook_of(db, activity.frozen_mapping_version_id)
    if workbook.source_kind != SOURCE_KIND:
        raise ApiError(422, "INVALID_REQUEST", "這個活動的學習單不是原生 Google 試算表。")
    return workbook


def create_export(db: Session, activity: Activity, token: str, operation_id: str) -> tuple[int, dict[str, Any]]:
    """Safe to call again with the same operation id: it checks what already exists first."""
    workbook = exportable_workbook(db, activity)

    def find() -> ExportArtifact | None:
        return db.execute(
            select(ExportArtifact).where(ExportArtifact.activity_id == activity.id, ExportArtifact.operation_id == operation_id)
        ).scalar_one_or_none()

    artifact = find()
    answers = export._winner_writes(db, activity, activity.frozen_mapping_version_id)  # current round only
    if artifact is None:
        artifact = ExportArtifact(
            id=uuid.uuid4(),
            activity_id=activity.id,
            mapping_version_id=activity.frozen_mapping_version_id,
            round_number=activity.current_round,
            operation_id=operation_id,
            kind=SOURCE_KIND,
            status="RUNNING",
            snapshot_id=workbook.snapshot_id,
            result_fingerprint=export._fingerprint(answers),
            expected_write_set=[[w.worksheet_identity, w.anchor] for w in answers],
        )
        db.add(artifact)
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            artifact = find()
    if artifact.kind != SOURCE_KIND:
        raise ApiError(409, "INVALID_REQUEST", "這個操作編號已用於其他匯出。")
    if artifact.status == "COMPLETE":
        return 200, _view(artifact)

    writes = [NativeWrite(w.worksheet_identity, w.anchor, w.text) for w in answers]
    try:
        snapshot = sheets_adapter.read_grid(token, workbook.snapshot_id)
        if sheets_adapter.fingerprint(snapshot) != workbook.canonical_structure_fingerprint:
            _stop(db, artifact, "FAILED", "SNAPSHOT_CHANGED")
            raise ApiError(503, "EXPORT_UNAVAILABLE", "來源快照在活動後被修改，已停止輸出，沒有寫入任何答案。", details={"reason": "SNAPSHOT_CHANGED"})
        completed_id = artifact.completed_id or _one_copy(
            token,
            f"completed:{activity.id}:{operation_id}",
            workbook.snapshot_id,
            f"{workbook.original_filename}_完成版",
            workbook.source_sheet_metadata["outputFolderId"],
        )
        _guard_write_target(workbook, completed_id)
        if artifact.completed_id is None:
            artifact.completed_id = completed_id
            db.commit()
        current = sheets_adapter.read_grid(token, completed_id)
        if sheets_adapter.differences(snapshot, current, writes):
            # Not finished yet. Writing is safe only on an untouched copy of the snapshot.
            if sheets_adapter.differences(snapshot, current, []):
                _stop(db, artifact, "FAILED", "COMPLETED_DIVERGED")
                raise ApiError(503, "EXPORT_UNAVAILABLE", "完成版副本的內容和預期不同，已停止，不會覆蓋。", details={"reason": "COMPLETED_DIVERGED"})
            sheets_adapter.write_answers(token, completed_id, current, writes)
            current = sheets_adapter.read_grid(token, completed_id)
        if sheets_adapter.differences(snapshot, current, writes):
            _stop(db, artifact, "FAILED", "VERIFY_FAILED")
            raise ApiError(503, "EXPORT_UNAVAILABLE", "完成版讀回驗證沒有通過，不提供連結。", details={"reason": "VERIFY_FAILED"})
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
