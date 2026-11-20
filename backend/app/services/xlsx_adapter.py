"""The only module allowed to read or write xlsx (see specs/_shared/plan.md, 工作簿格式隔離).

Everything crossing this boundary is plain data: worksheet identity, anchor, merged range,
preview text and answer text. Cells are found from each file's own structure; no template
coordinate is ever used. A future SheetsAdapter can provide the same plain data.
"""
from __future__ import annotations

import io
import re
import zipfile
from dataclasses import dataclass, field

import openpyxl
from openpyxl.cell.cell import MergedCell
from openpyxl.utils import get_column_letter
from openpyxl.utils.cell import coordinate_from_string, column_index_from_string

from app.limits import MAX_ANSWER_CELLS, MAX_EXPANDED_BYTES, MAX_QUESTIONS, MAX_WORKBOOK_BYTES

MAX_ARCHIVE_ENTRIES = 5000
ADDRESS = re.compile(r"[A-Z]{1,3}[1-9][0-9]{0,6}")
NUMBER_TEXT = re.compile(r"\s*(\d{1,4})\s*[.、)）]?\s*")
LABEL_TEXT = re.compile(r"\s*(?:[（(]\s*[0-9a-zA-Z一二三四五六七八九十]{1,3}\s*[）)]|[0-9a-zA-Z]{1,3}[.)）])\s*")
HEADER_NUMBER = ("題號", "編號")
HEADER_ANSWER = ("作答", "答案", "回答")
HEADER_QUESTION = ("題目", "問題")
FORBIDDEN_PARTS = ("xl/vbaProject", "xl/externalLinks/", "xl/activeX/", "xl/embeddings/", "customUI/")


class WorkbookRejected(Exception):
    """The file cannot be used. The message is safe to show to the teacher."""

    def __init__(self, status: int, code: str, message: str) -> None:
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message


@dataclass(frozen=True)
class Sheet:
    identity: str
    name: str


@dataclass
class ParsedPart:
    label: str
    anchor: str | None
    merged_range: str | None
    preview_text: str
    reason: str
    blocked: str | None = None
    needs_overwrite_confirmation: bool = False
    # Bonus BF-01: the question cell on this part's own row (a grouped question's per-part prompt).
    prompt_text: str = ""


@dataclass
class ParsedQuestion:
    display_number: str
    worksheet_identity: str
    sheet_name: str
    question_text: str
    parts: list[ParsedPart] = field(default_factory=list)


@dataclass
class ParsedWorkbook:
    sheets: list[Sheet]
    questions: list[ParsedQuestion]
    unsupported_objects: list[str]


@dataclass(frozen=True)
class TargetInfo:
    anchor: str | None
    merged_range: str | None
    preview_text: str
    problem: str | None
    needs_overwrite_confirmation: bool = False


@dataclass(frozen=True)
class AnswerWrite:
    worksheet_identity: str
    anchor: str
    text: str


def _unusable(message: str = "無法讀取這個檔案，請確認它是未損毀的 .xlsx。") -> WorkbookRejected:
    return WorkbookRejected(422, "UNSUPPORTED_WORKBOOK", message)


def check_archive(data: bytes) -> None:
    """Check the zip before parsing. Sizes are measured while reading, not taken from headers."""
    if len(data) > MAX_WORKBOOK_BYTES:
        raise WorkbookRejected(413, "FILE_TOO_LARGE", "檔案超過大小上限。")
    try:
        archive = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile as error:
        raise _unusable() from error
    with archive:
        entries = archive.infolist()
        names = {entry.filename for entry in entries}
        if len(entries) > MAX_ARCHIVE_ENTRIES or "xl/workbook.xml" not in names or "[Content_Types].xml" not in names:
            raise _unusable()
        expanded = 0
        for entry in entries:
            name = entry.filename
            if name.startswith(("/", "\\")) or ".." in name.replace("\\", "/").split("/") or re.match(r"[A-Za-z]:", name):
                raise _unusable("檔案內含不安全的路徑。")
            if name.startswith(FORBIDDEN_PARTS):
                raise _unusable("不接受含巨集、外部連結或內嵌程式的檔案。")
            content = bytearray()
            try:
                with archive.open(entry) as stream:
                    while chunk := stream.read(1024 * 1024):
                        expanded += len(chunk)
                        if expanded > MAX_EXPANDED_BYTES:
                            raise WorkbookRejected(413, "EXPANSION_TOO_LARGE", "檔案解壓後超過大小上限。")
                        if name.endswith((".xml", ".rels", ".vml")):
                            content.extend(chunk)
            except (zipfile.BadZipFile, EOFError, RuntimeError, OSError) as error:
                raise _unusable() from error
            if b"<!DOCTYPE" in content or b"<!ENTITY" in content:
                raise _unusable("檔案內含不允許的 XML 宣告。")
            if name == "[Content_Types].xml" and b"macroEnabled" in content:
                raise _unusable("不接受含巨集的檔案。")


def _load(data: bytes):
    try:
        return openpyxl.load_workbook(io.BytesIO(data))
    except Exception as error:  # openpyxl raises many types on damaged files
        raise _unusable() from error


def _identity(index: int, title: str) -> str:
    return f"{index}:{title}"


def _sheet_by_identity(book, identity: str):
    for index, sheet in enumerate(book.worksheets):
        if _identity(index, sheet.title) == identity:
            return sheet
    return None


def _merge_lookup(sheet) -> dict[str, str]:
    lookup: dict[str, str] = {}
    for merged in sheet.merged_cells.ranges:
        for row in range(merged.min_row, merged.max_row + 1):
            for column in range(merged.min_col, merged.max_col + 1):
                lookup[f"{get_column_letter(column)}{row}"] = str(merged)
    return lookup


def _anchor_of(range_text: str) -> str:
    return range_text.split(":")[0]


def _number_of(value) -> str | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return str(value) if value > 0 else None
    if isinstance(value, float) and value.is_integer() and value > 0:
        return str(int(value))
    if isinstance(value, str):
        match = NUMBER_TEXT.fullmatch(value)
        if match:
            return match.group(1)
    return None


def _is_formula(cell) -> bool:
    return cell.data_type == "f"


def _text(value) -> str:
    return "" if value is None else str(value)


def _is_question_text(value) -> bool:
    return isinstance(value, str) and bool(value.strip()) and _number_of(value) is None and not LABEL_TEXT.fullmatch(value)


def _find_header(sheet):
    """Return (row, number column, question column, answer columns) when a header row exists."""
    merges = _merge_lookup(sheet)
    for row in sheet.iter_rows():
        number_column = answer_columns = question_column = None
        for cell in row:
            if not isinstance(cell.value, str):
                continue
            text = cell.value.strip()
            if text in HEADER_NUMBER:
                number_column = cell.column
            elif text in HEADER_QUESTION:
                question_column = cell.column
            elif text in HEADER_ANSWER:
                merged = merges.get(cell.coordinate)
                if merged:
                    bounds = sheet.merged_cells.ranges
                    target = next(r for r in bounds if str(r) == merged)
                    answer_columns = list(range(target.min_col, target.max_col + 1))
                else:
                    answer_columns = [cell.column]
        if number_column is not None and answer_columns:
            return row[0].row, number_column, question_column, answer_columns
    return None


def _guess_number_column(sheet) -> int | None:
    """Without a header, use the column that holds the most numbers followed by text."""
    scores: dict[int, int] = {}
    for row in sheet.iter_rows():
        for index, cell in enumerate(row):
            if _number_of(cell.value) is None:
                continue
            if any(not _is_formula(right) and _is_question_text(right.value) for right in row[index + 1:]):
                scores[cell.column] = scores.get(cell.column, 0) + 1
    if not scores:
        return None
    return max(sorted(scores), key=lambda column: scores[column])


def _protected_cells(sheet) -> set[str]:
    """Header, question number and question text cells. These can never be answer targets."""
    protected: set[str] = set()
    merges = _merge_lookup(sheet)
    header = _find_header(sheet)
    if header:
        for cell in sheet[header[0]]:
            if cell.value is not None:
                protected.add(cell.coordinate)
    number_column = header[1] if header else _guess_number_column(sheet)
    if number_column is None:
        return protected
    first_row = header[0] + 1 if header else 1
    prompt_start = (header[2] or number_column + 1) if header else number_column + 1
    prompt_end = min(header[3]) - 1 if header else sheet.max_column
    for row in sheet.iter_rows(min_row=first_row):
        number_cell = sheet.cell(row=row[0].row, column=number_column)
        if _number_of(number_cell.value) is None:
            continue
        protected.add(number_cell.coordinate)
        rows = _rows_of(sheet, number_cell, merges)
        first = _question_cell_in_row(sheet, rows[0], prompt_start, prompt_end, allow_formula=header is not None)
        end = _prompt_end(sheet, first, merges) if header is None and first is not None else prompt_end
        for row_index in rows:
            text_cell = _question_cell_in_row(sheet, row_index, prompt_start, end, allow_formula=header is not None)
            if text_cell is not None:
                protected.add(text_cell.coordinate)
    return protected


def _rows_of(sheet, number_cell, merges: dict[str, str]) -> list[int]:
    merged = merges.get(number_cell.coordinate)
    if merged:
        target = next(r for r in sheet.merged_cells.ranges if str(r) == merged)
        return list(range(target.min_row, target.max_row + 1))
    return [number_cell.row]


def _question_cell_in_row(sheet, row_index: int, first_column: int, last_column: int, *, allow_formula: bool = False):
    for column in range(first_column, last_column + 1):
        cell = sheet.cell(row=row_index, column=column)
        if not isinstance(cell, MergedCell) and (allow_formula or not _is_formula(cell)) and _is_question_text(cell.value):
            return cell
    return None


def _prompt_end(sheet, text_cell, merges: dict[str, str]) -> int:
    merged = merges.get(text_cell.coordinate)
    if merged:
        return next(r for r in sheet.merged_cells.ranges if str(r) == merged).max_col
    return text_cell.column


def _marked_answer_box(sheet, rows: list[int], columns: list[int], merges: dict[str, str]) -> bool:
    """A merged or bordered answer slot is positive structural evidence, even with no prompt."""
    for row in rows:
        for column in columns:
            cell = sheet.cell(row=row, column=column)
            if isinstance(cell, MergedCell):
                continue
            if cell.coordinate in merges or any(
                getattr(cell.border, side, None) and getattr(cell.border, side).style
                for side in ("left", "right", "top", "bottom")
            ):
                return True
    return False


def _find_part(sheet, row_index: int, columns: list[int], label: str, merges: dict[str, str]) -> ParsedPart:
    pending_label = None
    for column in columns:
        cell = sheet.cell(row=row_index, column=column)
        if isinstance(cell, MergedCell):
            continue
        merged = merges.get(cell.coordinate)
        if cell.value is None:
            return ParsedPart(
                label=pending_label or label,
                anchor=cell.coordinate,
                merged_range=merged,
                preview_text="",
                reason="小題標記旁的空白格" if pending_label else "作答區的空白格",
            )
        if _is_formula(cell):
            return ParsedPart(label=label, anchor=None, merged_range=None, preview_text="", reason="作答位置含公式", blocked="FORMULA_TARGET")
        if isinstance(cell.value, str) and LABEL_TEXT.fullmatch(cell.value):
            pending_label = cell.value.strip()
            continue
        return ParsedPart(
            label=pending_label or label,
            anchor=cell.coordinate,
            merged_range=merged,
            preview_text=_text(cell.value),
            reason="作答區已有文字，需確認是否覆寫",
            needs_overwrite_confirmation=True,
        )
    reason = "小題標記旁沒有空白格，請校正" if pending_label else "找不到答案格，請校正"
    return ParsedPart(label=pending_label or label, anchor=None, merged_range=None, preview_text="", reason=reason, blocked="MISSING_TARGET")


def _parse_sheet(sheet, identity: str) -> list[ParsedQuestion]:
    merges = _merge_lookup(sheet)
    header = _find_header(sheet)
    number_column = header[1] if header else _guess_number_column(sheet)
    if number_column is None:
        return []
    first_row = header[0] + 1 if header else 1
    prompt_start = (header[2] or number_column + 1) if header else number_column + 1
    prompt_end = min(header[3]) - 1 if header else sheet.max_column
    candidates = []
    for row in range(first_row, sheet.max_row + 1):
        number_cell = sheet.cell(row=row, column=number_column)
        if isinstance(number_cell, MergedCell):
            continue
        number = _number_of(number_cell.value)
        if number is None:
            continue
        rows = _rows_of(sheet, number_cell, merges)
        if header:
            columns = header[3]
            # In a known prompt region, formula-like question text remains literal; answer-region
            # cells are never candidates, and this loader does not evaluate workbook formulas.
            prompts = [_question_cell_in_row(sheet, r, prompt_start, prompt_end, allow_formula=True) for r in rows]
            supported = any(p is not None for p in prompts) or _marked_answer_box(sheet, rows, columns, merges)
        else:
            # Keep legacy mapping discovery (including a correctable missing target). With
            # no header, the first nonempty text is a guess and could be an existing answer.
            first = _question_cell_in_row(sheet, rows[0], prompt_start, prompt_end)
            if first is None:
                continue
            end = _prompt_end(sheet, first, merges)
            columns = list(range(end + 1, sheet.max_column + 1))
            prompts = [None] * len(rows)
            supported = True
        candidates.append((number, rows, columns, prompts, supported))

    # Unformatted numbers by themselves could be footers. A run of them is only part
    # of the quiz when bounded by recognized question rows with no separator. Walk each
    # run once, so long stretches of blank stems do not make an import quadratic.
    bounded = set()
    left = 0
    while left < len(candidates):
        if candidates[left][4]:
            left += 1
            continue
        right = left
        while right + 1 < len(candidates) and not candidates[right + 1][4]:
            right += 1
        if left > 0 and right + 1 < len(candidates) and all(
            candidates[i][1][-1] + 1 == candidates[i + 1][1][0] for i in range(left - 1, right + 1)
        ):
            bounded.update(range(left, right + 1))
        left = right + 1

    questions: list[ParsedQuestion] = []
    for i, (number, rows, columns, prompts, supported) in enumerate(candidates):
        if not supported and i not in bounded:
            continue
        parts = [_find_part(sheet, r, columns, number, merges) for r in rows]
        for prompt_cell, part in zip(prompts, parts):
            part.prompt_text = _text(prompt_cell.value).strip() if prompt_cell is not None else ""
        questions.append(
            ParsedQuestion(
                display_number=number,
                worksheet_identity=identity,
                sheet_name=sheet.title,
                question_text=_text(prompts[0].value) if prompts[0] is not None else "",
                parts=parts,
            )
        )
    return questions


def unsupported_objects(data: bytes) -> list[str]:
    """Objects the writer may lose. Empty drawing parts from Google Sheets exports do not count."""
    found: list[str] = []
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        for name in archive.namelist():
            if name.startswith("xl/media/"):
                found.append(f"圖片：{name.rsplit('/', 1)[-1]}")
            elif name.startswith("xl/charts/chart"):
                found.append(f"圖表：{name.rsplit('/', 1)[-1]}")
            elif name.startswith("xl/pivotTables/"):
                found.append(f"樞紐分析表：{name.rsplit('/', 1)[-1]}")
            elif name.startswith(("xl/comments", "xl/threadedComments/")):
                found.append(f"註解：{name.rsplit('/', 1)[-1]}")
            elif name.startswith("xl/drawings/drawing") and name.endswith(".xml"):
                if re.search(rb"<xdr:(pic|graphicFrame|sp|cxnSp)\b", archive.read(name)):
                    found.append(f"繪圖物件：{name.rsplit('/', 1)[-1]}")
    return found


def parse_workbook(data: bytes) -> ParsedWorkbook:
    check_archive(data)
    book = _load(data)
    sheets = [Sheet(_identity(i, s.title), s.title) for i, s in enumerate(book.worksheets)]
    questions: list[ParsedQuestion] = []
    for sheet, ref in zip(book.worksheets, sheets):
        questions.extend(_parse_sheet(sheet, ref.identity))
    if not questions:
        raise _unusable("找不到可辨識的題號，無法匯入。請確認學習單內有題號與題目。")
    if len(questions) > MAX_QUESTIONS:
        raise _unusable(f"題目數超過上限 {MAX_QUESTIONS} 題。")
    if sum(len(q.parts) for q in questions) > MAX_ANSWER_CELLS:
        raise _unusable(f"答案格數超過上限 {MAX_ANSWER_CELLS} 格。")
    return ParsedWorkbook(sheets=sheets, questions=questions, unsupported_objects=unsupported_objects(data))


def inspect_target(data: bytes, worksheet_identity: str, address: str | None, overwrite_confirmed: bool) -> TargetInfo:
    """Validate a cell chosen by the teacher and resolve it to its merged anchor."""
    book = _load(data)
    sheet = _sheet_by_identity(book, worksheet_identity)
    if sheet is None or not isinstance(address, str) or not ADDRESS.fullmatch(address.strip().upper()):
        return TargetInfo(None, None, "", "OUT_OF_RANGE")
    address = address.strip().upper()
    letters, row = coordinate_from_string(address)
    if column_index_from_string(letters) > sheet.max_column or row > sheet.max_row:
        return TargetInfo(None, None, "", "OUT_OF_RANGE")
    merged = _merge_lookup(sheet).get(address)
    anchor = _anchor_of(merged) if merged else address
    cell = sheet[anchor]
    if _is_formula(cell):
        return TargetInfo(anchor, merged, "", "FORMULA")
    if anchor in _protected_cells(sheet):
        return TargetInfo(anchor, merged, _text(cell.value), "QUESTION_TEXT")
    if isinstance(cell.value, str) and LABEL_TEXT.fullmatch(cell.value):
        return TargetInfo(anchor, merged, cell.value, "LABEL")
    if cell.value is None:
        return TargetInfo(anchor, merged, "", None)
    problem = None if overwrite_confirmed else "NEEDS_OVERWRITE_CONFIRMATION"
    return TargetInfo(anchor, merged, _text(cell.value), problem, needs_overwrite_confirmation=True)


def write_answers(data: bytes, writes: list[AnswerWrite]) -> bytes:
    """Return a new workbook with the answers as literal text. The input bytes are not changed."""
    book = _load(data)
    for write in writes:
        sheet = _sheet_by_identity(book, write.worksheet_identity)
        if sheet is None:
            raise _unusable("找不到映射指定的工作表。")
        cell = sheet[write.anchor]
        if isinstance(cell, MergedCell):
            raise _unusable("映射指定的位置不是合併格主格。")
        cell.value = write.text
        cell.data_type = "s"
    buffer = io.BytesIO()
    book.save(buffer)
    return buffer.getvalue()


CELL_STYLE_FIELDS = ("font", "fill", "border", "number_format", "protection")


def _alignment(cell) -> tuple:
    """Compare meaning, not spelling: an absent value equals the OOXML default.

    The defaults are horizontal "general" and vertical "bottom" (ECMA-376 CT_CellAlignment).
    """
    a = cell.alignment
    return (
        a.horizontal or "general", a.vertical or "bottom", a.textRotation or 0, bool(a.wrapText), bool(a.shrinkToFit),
        a.indent or 0, a.relativeIndent or 0, bool(a.justifyLastLine), a.readingOrder or 0,
    )


def verify_output(source: bytes, output: bytes, writes: list[AnswerWrite]) -> list[str]:
    """Compare the reopened output with the source. Returns problems; an empty list means verified."""
    before, after = _load(source), _load(output)
    problems: list[str] = []
    if [s.title for s in before.worksheets] != [s.title for s in after.worksheets]:
        return ["工作表清單不同"]
    expected = {(w.worksheet_identity, w.anchor): w.text for w in writes}
    for index, (old, new) in enumerate(zip(before.worksheets, after.worksheets)):
        identity = _identity(index, old.title)
        problems.extend(_compare_sheet(old, new, identity, expected))
    return problems


def _compare_sheet(old, new, identity: str, expected: dict[tuple[str, str], str]) -> list[str]:
    problems: list[str] = []
    name = old.title
    if sorted(map(str, old.merged_cells.ranges)) != sorted(map(str, new.merged_cells.ranges)):
        problems.append(f"{name}：合併範圍不同")
    for key in set(old.column_dimensions) | set(new.column_dimensions):
        if _column(old, key) != _column(new, key):
            problems.append(f"{name}：欄寬不同（{key}）")
    for key in set(old.row_dimensions) | set(new.row_dimensions):
        if _row(old, key) != _row(new, key):
            problems.append(f"{name}：列高不同（{key}）")
    if _print_settings(old) != _print_settings(new):
        problems.append(f"{name}：列印設定不同")
    max_row, max_column = max(old.max_row, new.max_row), max(old.max_column, new.max_column)
    for row in range(1, max_row + 1):
        for column in range(1, max_column + 1):
            first, second = old.cell(row=row, column=column), new.cell(row=row, column=column)
            coordinate = first.coordinate
            if (identity, coordinate) in expected:
                if second.value != expected[(identity, coordinate)] or second.data_type != "s":
                    problems.append(f"{name}：{coordinate} 的答案與預期不符")
            elif first.value != second.value or first.data_type != second.data_type:
                problems.append(f"{name}：{coordinate} 的內容被更動")
            if _alignment(first) != _alignment(second):
                problems.append(f"{name}：{coordinate} 的格式被更動（alignment）")
            for attribute in CELL_STYLE_FIELDS:
                if repr(getattr(first, attribute)) != repr(getattr(second, attribute)):
                    problems.append(f"{name}：{coordinate} 的格式被更動（{attribute}）")
    return problems


def _column(sheet, key: str):
    item = sheet.column_dimensions[key] if key in sheet.column_dimensions else None
    return (item.width, item.hidden) if item is not None else None


def _row(sheet, key: int):
    item = sheet.row_dimensions[key] if key in sheet.row_dimensions else None
    return (item.height, item.hidden) if item is not None else None


def _print_settings(sheet):
    setup = sheet.page_setup
    return (setup.orientation, setup.paperSize, setup.fitToWidth, setup.fitToHeight, str(sheet.print_area), sheet.print_title_rows, sheet.print_title_cols, sheet.freeze_panes, sheet.sheet_state)
