"""Google Drive and Sheets calls for the native path. The only module that talks to them.

Mirrors xlsx_adapter: the rest of the app passes worksheet identities ("index:title"),
anchor cells and answer text, and never sees Google's JSON. Design rules come from
common/SHEETS-FEASIBILITY.md sections 2 and 3: answers are written as stringValue with a
userEnteredValue field mask, copies carry an operation id so a lost reply can be checked
before anything is retried, and a result that cannot be confirmed is reported as unknown.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from typing import Any

import httpx

DRIVE_FILES = "https://www.googleapis.com/drive/v3/files"
SPREADSHEETS = "https://sheets.googleapis.com/v4/spreadsheets"
SHEET_MIME = "application/vnd.google-apps.spreadsheet"
FOLDER_MIME = "application/vnd.google-apps.folder"
XLSX_MIME = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
OPERATION_KEY = "quizflowOperation"
FINGERPRINT_VERSION = "gs-v1"
TIMEOUT = 60.0
GRID_FIELDS = (
    "sheets(properties(sheetId,title,index,sheetType,gridProperties(rowCount,columnCount)),merges,"
    "charts(chartId),slicers(slicerId),tables(tableId),developerMetadata(metadataId),"
    "data(startRow,startColumn,rowData(values(userEnteredValue,userEnteredFormat,note,dataValidation,"
    "pivotTable,dataSourceTable(dataSourceId),chipRuns)),"
    "rowMetadata(pixelSize),columnMetadata(pixelSize))),namedRanges(name),"
    "dataSources(dataSourceId),developerMetadata(metadataId)"
)
# Things a copy carries along but this app does not compare, so it cannot promise they survive.
# Field names are from the Sheets API reference (Sheet and CellData resources).
_SHEET_OBJECTS = (("charts", "圖表"), ("slicers", "篩選器控制項"), ("tables", "表格"), ("developerMetadata", "開發人員中繼資料"))
_CELL_OBJECTS = (("pivotTable", "樞紐分析表"), ("dataSourceTable", "資料來源表格"), ("chipRuns", "智慧型方塊"))
_ANCHOR = re.compile(r"^([A-Z]{1,3})([1-9][0-9]{0,6})$")


class GoogleFailure(Exception):
    """kind: denied, not_found, rate_limited, rejected, or unknown (the call may have happened)."""

    def __init__(self, kind: str) -> None:
        super().__init__(kind)
        self.kind = kind


@dataclass(frozen=True)
class NativeWrite:
    worksheet_identity: str
    anchor: str
    text: str


def _send(method: str, url: str, token: str, params: dict[str, Any] | None, body: dict[str, Any] | None) -> httpx.Response:
    return httpx.request(
        method, url, params=params, json=body, headers={"Authorization": f"Bearer {token}"}, timeout=TIMEOUT
    )


def _call(method: str, url: str, token: str, *, params: dict[str, Any] | None = None, body: dict[str, Any] | None = None) -> httpx.Response:
    try:
        response = _send(method, url, token, params, body)
    except httpx.HTTPError as error:
        # A timeout or dropped connection says nothing about whether Google acted.
        raise GoogleFailure("unknown") from error
    status = response.status_code
    if 200 <= status < 300:
        return response
    if status in (401, 403):
        raise GoogleFailure("denied")
    if status == 404:
        raise GoogleFailure("not_found")
    if status == 429:
        raise GoogleFailure("rate_limited")
    if status >= 500:
        raise GoogleFailure("unknown")
    raise GoogleFailure("rejected")


def file_info(token: str, file_id: str) -> dict[str, Any]:
    return _call(
        "GET", f"{DRIVE_FILES}/{file_id}", token, params={"fields": "id,name,mimeType,capabilities(canCopy,canAddChildren,canEdit)", "supportsAllDrives": "true"}
    ).json()


def folder_sharing(token: str, folder_id: str) -> str:
    """PUBLIC (anyone with the link), DOMAIN, PRIVATE, or UNKNOWN. Advisory only, never raises.

    Asked in a call of its own so that a refusal of the permissions field (possible under
    the drive.file grant, not yet tried against real Google) cannot break file_info.
    """
    try:
        body = _call(
            "GET", f"{DRIVE_FILES}/{folder_id}", token, params={"fields": "permissions(type,role)", "supportsAllDrives": "true"}
        ).json()
    except (GoogleFailure, ValueError):
        return "UNKNOWN"
    permissions = body.get("permissions") if isinstance(body, dict) else None
    if not isinstance(permissions, list):
        return "UNKNOWN"
    kinds = {p.get("type") for p in permissions if isinstance(p, dict)}
    if "anyone" in kinds:
        return "PUBLIC"
    if "domain" in kinds:
        return "DOMAIN"
    return "PRIVATE"


def find_copies(token: str, operation: str) -> list[str]:
    """Files this app created for one operation id. Used before any copy is made or repeated."""
    escaped = operation.replace("\\", "\\\\").replace("'", "\\'")
    query = f"appProperties has {{ key='{OPERATION_KEY}' and value='{escaped}' }} and trashed = false"
    found = _call("GET", DRIVE_FILES, token, params={"q": query, "fields": "files(id)", "pageSize": "10"}).json()
    return [item["id"] for item in found.get("files", [])]


def copy_file(token: str, source_id: str, name: str, folder_id: str, operation: str) -> str:
    body = {"name": name, "parents": [folder_id], "appProperties": {OPERATION_KEY: operation}}
    created = _call(
        "POST", f"{DRIVE_FILES}/{source_id}/copy", token, params={"fields": "id", "supportsAllDrives": "true"}, body=body
    ).json()
    return created["id"]


def export_xlsx(token: str, file_id: str) -> bytes:
    """An .xlsx rendering used only to find questions. It is never the completed output."""
    return _call("GET", f"{DRIVE_FILES}/{file_id}/export", token, params={"mimeType": XLSX_MIME}).content


def column_letters(index: int) -> str:
    letters = ""
    index += 1
    while index:
        index, rest = divmod(index - 1, 26)
        letters = chr(65 + rest) + letters
    return letters


def anchor_indexes(anchor: str) -> tuple[int, int]:
    match = _ANCHOR.match(anchor)
    if match is None:
        raise GoogleFailure("rejected")
    column = 0
    for letter in match.group(1):
        column = column * 26 + ord(letter) - 64
    return int(match.group(2)) - 1, column - 1


def _cell(raw: dict[str, Any]) -> dict[str, Any]:
    kept = {}
    for short, key in (("v", "userEnteredValue"), ("f", "userEnteredFormat"), ("n", "note"), ("d", "dataValidation")):
        if raw.get(key) not in (None, {}, ""):
            kept[short] = raw[key]
    return kept


def read_grid(token: str, spreadsheet_id: str) -> dict[str, Any]:
    """The whole workbook in a form that can be compared: every tab, value, format and merge.

    `unsupported` and `cellCount` describe the file for the import checks. They are not part
    of the fingerprint.
    """
    raw = _call(
        "GET", f"{SPREADSHEETS}/{spreadsheet_id}", token, params={"includeGridData": "true", "fields": GRID_FIELDS}
    ).json()
    sheets = []
    unsupported: set[str] = set()
    cell_count = 0
    if raw.get("dataSources"):
        unsupported.add("外部資料來源")
    if raw.get("developerMetadata"):
        unsupported.add("開發人員中繼資料")
    for sheet in sorted(raw.get("sheets", []), key=lambda s: s["properties"].get("index", 0)):
        properties = sheet["properties"]
        unsupported.update(label for key, label in _SHEET_OBJECTS if sheet.get(key))
        cells: dict[str, dict[str, Any]] = {}
        rows: list[Any] = []
        columns: list[Any] = []
        for block in sheet.get("data", []):
            top, left = block.get("startRow", 0), block.get("startColumn", 0)
            for r, row in enumerate(block.get("rowData", [])):
                for c, value in enumerate(row.get("values", [])):
                    cell_count += 1
                    unsupported.update(label for key, label in _CELL_OBJECTS if value.get(key))
                    kept = _cell(value)
                    if kept:
                        cells[f"{column_letters(left + c)}{top + r + 1}"] = kept
            rows = [item.get("pixelSize") for item in block.get("rowMetadata", [])]
            columns = [item.get("pixelSize") for item in block.get("columnMetadata", [])]
        merges = sorted(
            [m.get("startRowIndex", 0), m.get("endRowIndex", 0), m.get("startColumnIndex", 0), m.get("endColumnIndex", 0)]
            for m in sheet.get("merges", [])
        )
        index = properties.get("index", 0)
        grid = properties.get("gridProperties", {})
        sheets.append(
            {
                "identity": f"{index}:{properties['title']}",
                "title": properties["title"],
                "sheetId": properties.get("sheetId", 0),
                "type": properties.get("sheetType", "GRID"),
                "size": [grid.get("rowCount"), grid.get("columnCount")],
                "merges": merges,
                "rows": rows,
                "columns": columns,
                "cells": cells,
            }
        )
    return {
        "sheets": sheets,
        "namedRanges": sorted(item.get("name", "") for item in raw.get("namedRanges", [])),
        "unsupported": sorted(unsupported),
        "cellCount": cell_count,
    }


def _comparable(grid: dict[str, Any]) -> dict[str, Any]:
    """Drops ids Google assigns per copy; everything else must match."""
    return {
        "sheets": [{key: value for key, value in sheet.items() if key != "sheetId"} for sheet in grid["sheets"]],
        "namedRanges": grid["namedRanges"],
    }


def fingerprint(grid: dict[str, Any]) -> str:
    canonical = json.dumps(_comparable(grid), ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def can_edit(info: dict[str, Any]) -> bool:
    """From file_info. Missing means Google did not say so; treated as no, never assumed."""
    capabilities = info.get("capabilities")
    return isinstance(capabilities, dict) and capabilities.get("canEdit") is True


def differences(source: dict[str, Any], output: dict[str, Any], writes: list[NativeWrite]) -> list[str]:
    """Problems that stop a write from being reported as done.

    Cells named in `writes` must hold exactly the answer as a string and keep everything
    else (format, note, validation). Every other cell, including unanswered answer cells,
    and all structure must equal `source` (the original as read just before the write).
    """
    return value_differences(source, output, {(w.worksheet_identity, w.anchor): {"stringValue": w.text} for w in writes})


def value_differences(source: dict[str, Any], output: dict[str, Any], expected: dict[tuple[str, str], Any]) -> list[str]:
    """Like `differences`, for any expected value per cell; None means the cell must be empty."""
    problems: list[str] = []
    if source["namedRanges"] != output["namedRanges"]:
        problems.append("namedRanges")
    old_sheets = {sheet["identity"]: sheet for sheet in source["sheets"]}
    new_sheets = {sheet["identity"]: sheet for sheet in output["sheets"]}
    if list(old_sheets) != list(new_sheets):
        return problems + ["sheets"]
    for identity, old in old_sheets.items():
        new = new_sheets[identity]
        for key in ("type", "size", "merges", "rows", "columns"):
            if old[key] != new[key]:
                problems.append(f"{identity}:{key}")
        targets = {anchor for sheet, anchor in expected if sheet == identity}
        for anchor in sorted(set(old["cells"]) | set(new["cells"]) | targets):
            before = old["cells"].get(anchor, {})
            after = new["cells"].get(anchor, {})
            if (identity, anchor) not in expected:
                if before != after:
                    problems.append(f"{identity}!{anchor}")
                continue
            if after.get("v") != expected[(identity, anchor)]:
                problems.append(f"{identity}!{anchor}:value")
            if {k: v for k, v in before.items() if k != "v"} != {k: v for k, v in after.items() if k != "v"}:
                problems.append(f"{identity}!{anchor}:format")
    for identity, anchor in expected:
        if identity not in new_sheets:
            problems.append(f"{identity}!{anchor}:missing")
    return problems


def cell_value(grid: dict[str, Any], identity: str, anchor: str) -> Any:
    """The entered value of one cell (a userEnteredValue dict), or None when empty or the tab is gone."""
    for sheet in grid["sheets"]:
        if sheet["identity"] == identity:
            return sheet["cells"].get(anchor, {}).get("v")
    return None


def other_changes(source: dict[str, Any], current: dict[str, Any], targets: set[tuple[str, str]]) -> int:
    """Cells outside the answer targets whose content differs between the snapshot and the original now."""
    old = {sheet["identity"]: sheet["cells"] for sheet in source["sheets"]}
    count = 0
    for sheet in current["sheets"]:
        before = old.get(sheet["identity"])
        if before is None:
            continue
        for anchor in set(before) | set(sheet["cells"]):
            if (sheet["identity"], anchor) not in targets and before.get(anchor, {}) != sheet["cells"].get(anchor, {}):
                count += 1
    return count


def write_answers(token: str, spreadsheet_id: str, grid: dict[str, Any], writes: list[NativeWrite]) -> None:
    """Answers as plain text (stringValue), never formulas."""
    write_values(token, spreadsheet_id, grid, [(w.worksheet_identity, w.anchor, {"stringValue": w.text}) for w in writes])


def write_values(token: str, spreadsheet_id: str, grid: dict[str, Any], cells: list[tuple[str, str, Any]]) -> None:
    """One atomic request touching only userEnteredValue; a None value empties the cell.
    Sheet ids are looked up in the file being written, never assumed from another copy."""
    sheet_ids = {sheet["identity"]: sheet["sheetId"] for sheet in grid["sheets"]}
    requests = []
    for identity, anchor, value in cells:
        if identity not in sheet_ids:
            raise GoogleFailure("rejected")
        row, column = anchor_indexes(anchor)
        requests.append(
            {
                "updateCells": {
                    "range": {
                        "sheetId": sheet_ids[identity],
                        "startRowIndex": row,
                        "endRowIndex": row + 1,
                        "startColumnIndex": column,
                        "endColumnIndex": column + 1,
                    },
                    "rows": [{"values": [{"userEnteredValue": value} if value is not None else {}]}],
                    "fields": "userEnteredValue",
                }
            }
        )
    if requests:
        _call("POST", f"{SPREADSHEETS}/{spreadsheet_id}:batchUpdate", token, body={"requests": requests})
