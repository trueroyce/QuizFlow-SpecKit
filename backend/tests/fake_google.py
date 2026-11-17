"""An in-memory stand-in for Google Drive and Sheets, at the HTTP level.

It replaces sheets_adapter._send, so the adapter's own error mapping and request
building run for real. It is a model written from Google's public API reference, not
proof of how the live service behaves: GS-F01..08 still need a real account.
"""
from __future__ import annotations

import copy
import io
import itertools
import re
from typing import Any

import httpx
import openpyxl

from app.services import sheets_adapter as adapter


def _cells_from_xlsx(sheet) -> dict[str, dict[str, Any]]:
    cells: dict[str, dict[str, Any]] = {}
    for row in sheet.iter_rows():
        for cell in row:
            if cell.value is None:
                continue
            value = cell.value
            if isinstance(value, bool):
                entered: dict[str, Any] = {"boolValue": value}
            elif isinstance(value, (int, float)):
                entered = {"numberValue": value}
            elif isinstance(value, str) and value.startswith("="):
                entered = {"formulaValue": value}
            else:
                entered = {"stringValue": str(value)}
            raw: dict[str, Any] = {"userEnteredValue": entered}
            if cell.font is not None and cell.font.b:
                raw["userEnteredFormat"] = {"textFormat": {"bold": True}}
            cells[cell.coordinate] = raw
    return cells


class FakeGoogle:
    def __init__(self) -> None:
        self.files: dict[str, dict[str, Any]] = {}
        self.calls: list[str] = []
        self._ids = itertools.count(1)
        self._lose: list[str] = []
        self._status: list[tuple[str, int]] = []

    # --- test setup -------------------------------------------------------
    def add_folder(self, file_id: str = "folder-1") -> str:
        self.files[file_id] = {"id": file_id, "name": "輸出", "mimeType": adapter.FOLDER_MIME, "parents": [], "appProperties": {}}
        return file_id

    def add_sheet(self, data: bytes, file_id: str = "original-1", name: str = "學習單") -> str:
        book = openpyxl.load_workbook(io.BytesIO(data))
        sheets = []
        for index, sheet in enumerate(book.worksheets):
            merges = [
                {"startRowIndex": m.min_row - 1, "endRowIndex": m.max_row, "startColumnIndex": m.min_col - 1, "endColumnIndex": m.max_col}
                for m in sheet.merged_cells.ranges
            ]
            sheets.append({"sheetId": 100 + index, "title": sheet.title, "index": index, "cells": _cells_from_xlsx(sheet), "merges": merges})
        self.files[file_id] = {
            "id": file_id, "name": name, "mimeType": adapter.SHEET_MIME, "parents": [], "appProperties": {}, "sheets": sheets, "xlsx": data,
        }
        return file_id

    def add_other_file(self, file_id: str = "doc-1") -> str:
        self.files[file_id] = {"id": file_id, "name": "文件", "mimeType": "application/pdf", "parents": [], "appProperties": {}}
        return file_id

    def lose_reply_once(self, operation: str) -> None:
        """The next `operation` happens, but the caller never hears back."""
        self._lose.append(operation)

    def respond_once(self, operation: str, status: int) -> None:
        """The next `operation` is refused with this status and does nothing."""
        self._status.append((operation, status))

    def copies_of(self, prefix: str) -> list[str]:
        return [f["id"] for f in self.files.values() if f["appProperties"].get(adapter.OPERATION_KEY, "").startswith(prefix)]

    def edit_cell(self, file_id: str, anchor: str, text: str, sheet: int = 0) -> None:
        """Someone else types into the file directly in Google Sheets."""
        self.files[file_id]["sheets"][sheet]["cells"].setdefault(anchor, {})["userEnteredValue"] = {"stringValue": text}

    def cell(self, file_id: str, anchor: str, sheet: int = 0) -> dict[str, Any]:
        return self.files[file_id]["sheets"][sheet]["cells"].get(anchor, {})

    def count(self, operation: str) -> int:
        return self.calls.count(operation)

    # --- HTTP -------------------------------------------------------------
    def send(self, method: str, url: str, token: str, params: dict[str, Any] | None, body: dict[str, Any] | None) -> httpx.Response:
        assert token, "every call must carry an access token"
        operation, handler = self._route(method, url)
        self.calls.append(operation)
        for index, (name, status) in enumerate(self._status):
            if name == operation:
                del self._status[index]
                return httpx.Response(status, json={"error": {"code": status}})
        response = handler(params or {}, body or {})
        if operation in self._lose:
            self._lose.remove(operation)
            raise httpx.ReadTimeout("reply lost after the server acted")
        return response

    def _route(self, method: str, url: str):
        if method == "GET" and url == adapter.DRIVE_FILES:
            return "list", self._list
        if match := re.fullmatch(re.escape(adapter.DRIVE_FILES) + r"/([^/]+)/copy", url):
            return "copy", lambda p, b: self._copy(match.group(1), b)
        if match := re.fullmatch(re.escape(adapter.DRIVE_FILES) + r"/([^/]+)/export", url):
            return "export", lambda p, b: self._export(match.group(1))
        if match := re.fullmatch(re.escape(adapter.DRIVE_FILES) + r"/([^/]+)", url):
            return "info", lambda p, b: self._info(match.group(1), p)
        if match := re.fullmatch(re.escape(adapter.SPREADSHEETS) + r"/([^/:]+):batchUpdate", url):
            return "write", lambda p, b: self._write(match.group(1), b)
        if match := re.fullmatch(re.escape(adapter.SPREADSHEETS) + r"/([^/:]+)", url):
            return "grid", lambda p, b: self._grid(match.group(1))
        raise AssertionError(f"unexpected Google call: {method} {url}")

    def _missing(self) -> httpx.Response:
        return httpx.Response(404, json={"error": {"code": 404}})

    def set_sharing(self, file_id: str, permissions: list[dict[str, str]] | None = None, *, status: int | None = None) -> None:
        """Permissions Google reports for a file; `status` makes the permissions request fail instead."""
        self.files[file_id]["permissions"] = permissions
        self.files[file_id]["permissions_status"] = status

    def _info(self, file_id: str, params: dict[str, Any] | None = None) -> httpx.Response:
        file = self.files.get(file_id)
        if file is None:
            return self._missing()
        if "permissions" in (params or {}).get("fields", ""):
            if file.get("permissions_status"):
                return httpx.Response(file["permissions_status"], json={"error": {"code": file["permissions_status"]}})
            # Unknown to the model unless a test set it: Google may omit the field.
            return httpx.Response(200, json={} if file.get("permissions") is None else {"permissions": file["permissions"]})
        body = {"id": file["id"], "name": file["name"], "mimeType": file["mimeType"]}
        if "capabilities" in (params or {}).get("fields", ""):
            # Google reports what the signed-in account may do with this file; a test can take edit away.
            body["capabilities"] = {"canEdit": file.get("canEdit", True), "canCopy": True, "canAddChildren": True}
        return httpx.Response(200, json=body)

    def _list(self, params: dict[str, Any], body: dict[str, Any]) -> httpx.Response:
        match = re.search(r"value='((?:[^'\\]|\\.)*)'", params["q"])
        wanted = match.group(1).replace("\\'", "'").replace("\\\\", "\\")
        found = [{"id": f["id"]} for f in self.files.values() if f["appProperties"].get(adapter.OPERATION_KEY) == wanted]
        return httpx.Response(200, json={"files": found})

    def _copy(self, source_id: str, body: dict[str, Any]) -> httpx.Response:
        source = self.files.get(source_id)
        if source is None or body["parents"][0] not in self.files:
            return self._missing()
        new_id = f"copy-{next(self._ids)}"
        created = copy.deepcopy(source)
        created.update(id=new_id, name=body["name"], parents=list(body["parents"]), appProperties=dict(body.get("appProperties", {})))
        for sheet in created.get("sheets", []):
            sheet["sheetId"] += 1000  # a copy is not guaranteed to keep sheet ids
        self.files[new_id] = created
        return httpx.Response(200, json={"id": new_id})

    def _export(self, file_id: str) -> httpx.Response:
        file = self.files.get(file_id)
        if file is None:
            return self._missing()
        return httpx.Response(200, content=file["xlsx"])

    def _grid(self, file_id: str) -> httpx.Response:
        file = self.files.get(file_id)
        if file is None or "sheets" not in file:
            return self._missing()
        sheets = []
        for sheet in file["sheets"]:
            height = width = 0
            for anchor in sheet["cells"]:
                row, column = adapter.anchor_indexes(anchor)
                height, width = max(height, row + 1), max(width, column + 1)
            rows = [
                {"values": [copy.deepcopy(sheet["cells"].get(f"{adapter.column_letters(c)}{r + 1}", {})) for c in range(width)]}
                for r in range(height)
            ]
            sheets.append(
                {
                    "properties": {
                        "sheetId": sheet["sheetId"], "title": sheet["title"], "index": sheet["index"], "sheetType": "GRID",
                        "gridProperties": {"rowCount": 1000, "columnCount": 26},
                    },
                    "merges": [{"sheetId": sheet["sheetId"], **m} for m in sheet["merges"]],
                    **{key: copy.deepcopy(sheet[key]) for key in ("charts", "slicers", "tables", "developerMetadata") if sheet.get(key)},
                    # Size metadata covers the whole grid, not only the filled part, as in the Sheets API's GridData.
                    "data": [{"rowData": rows, "rowMetadata": [{"pixelSize": 21}] * 1000, "columnMetadata": [{"pixelSize": 100}] * 26}],
                }
            )
        extra = {key: copy.deepcopy(file[key]) for key in ("dataSources", "developerMetadata") if file.get(key)}
        return httpx.Response(200, json={"sheets": sheets, **extra})

    def _write(self, file_id: str, body: dict[str, Any]) -> httpx.Response:
        file = self.files.get(file_id)
        if file is None:
            return self._missing()
        by_id = {sheet["sheetId"]: sheet for sheet in file["sheets"]}
        staged = []
        for request in body["requests"]:
            update = request["updateCells"]
            assert update["fields"] == "userEnteredValue", "only the value may be touched"
            area = update["range"]
            if area["sheetId"] not in by_id:
                return httpx.Response(400, json={"error": {"code": 400}})
            anchor = f"{adapter.column_letters(area['startColumnIndex'])}{area['startRowIndex'] + 1}"
            # With the userEnteredValue mask, a cell given no value is emptied (Sheets API updateCells).
            staged.append((by_id[area["sheetId"]], anchor, update["rows"][0]["values"][0].get("userEnteredValue")))
        for sheet, anchor, value in staged:
            if value is None:
                sheet["cells"].get(anchor, {}).pop("userEnteredValue", None)
            else:
                sheet["cells"].setdefault(anchor, {})["userEnteredValue"] = value
        return httpx.Response(200, json={"replies": [{}] * len(staged)})
