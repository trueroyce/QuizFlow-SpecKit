"""Build workbook test variants from the two official templates (T006).

Run from the repo root: python -X utf8 tests/fixtures/workbooks/build_variants.py
Official files are read only. The oracle below is written by hand from the human
inspection in docs/evidence/official-workbooks-inspection.txt, not from a parser, and
exists only for tests: product code must never contain these coordinates.
"""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

import openpyxl
from openpyxl.utils import get_column_letter, range_boundaries

HERE = Path(__file__).resolve().parent
OUT = HERE / "variants"
SINGLE = HERE / "軟工期末專案_單題_範例.xlsx"
GROUP = HERE / "軟工期末專案_題組_範例.xlsx"
SINGLE_TARGETS = {str(n): [a] for n, a in zip(range(1, 7), ["G5", "G7", "G9", "G11", "G13", "G15"])}
GROUP_TARGETS = {"1": ["H5", "H6"], "2": ["H8", "H9"], "3": ["G11"], "4": ["G13"]}
SINGLE_MERGES = {"G5": "G5:H5", "G7": "G7:H7", "G9": "G9:H9", "G11": "G11:H11", "G13": "G13:H13", "G15": "G15:H15"}
GROUP_MERGES = {"G11": "G11:H11", "G13": "G13:H13"}


def shift_address(address: str, rows: int, cols: int) -> str:
    min_col, min_row, max_col, max_row = range_boundaries(address)
    start = f"{get_column_letter(min_col + cols)}{min_row + rows}"
    if (min_col, min_row) == (max_col, max_row):
        return start
    return f"{start}:{get_column_letter(max_col + cols)}{max_row + rows}"


def shift_sheet(ws, rows: int, cols: int) -> None:
    merges = [str(r) for r in ws.merged_cells.ranges]
    for merge in merges:
        ws.unmerge_cells(merge)
    heights = {k: v.height for k, v in ws.row_dimensions.items() if v.height and k <= 40}
    widths = {k: v.width for k, v in ws.column_dimensions.items() if v.width}
    ws.move_range(ws.calculate_dimension(), rows=rows, cols=cols)
    for merge in merges:
        ws.merge_cells(shift_address(merge, rows, cols))
    for row, height in sorted(heights.items(), reverse=True):
        ws.row_dimensions[row + rows].height = height
    for letter, width in widths.items():
        index = openpyxl.utils.column_index_from_string(letter)
        ws.column_dimensions[get_column_letter(index + cols)].width = width


def copy_sheet_with_new_title(wb, source, title: str):
    target = wb.copy_worksheet(source)
    target.title = title
    return target


def save(wb, name: str) -> Path:
    path = OUT / name
    wb.save(path)
    return path


def shifted(targets, merges, rows, cols):
    return (
        {q: [shift_address(a, rows, cols) for a in anchors] for q, anchors in targets.items()},
        {shift_address(a, rows, cols): shift_address(r, rows, cols) for a, r in merges.items()},
    )


def main() -> None:
    OUT.mkdir(exist_ok=True)
    oracle: dict[str, dict] = {
        SINGLE.name: {"role": "official", "questions": 6, "answer_cells": 6, "sheet": "學習單",
                      "targets": SINGLE_TARGETS, "merged": SINGLE_MERGES},
        GROUP.name: {"role": "official", "questions": 4, "answer_cells": 6, "sheet": "學習單",
                     "targets": GROUP_TARGETS, "merged": GROUP_MERGES,
                     "labels_not_answers": ["G5", "G6", "G8", "G9"]},
    }

    wb = openpyxl.load_workbook(SINGLE)
    ws = wb.worksheets[0]
    shift_sheet(ws, 3, 2)
    ws.title = "第二週學習單"
    save(wb, "single_shifted.xlsx")
    targets, merged = shifted(SINGLE_TARGETS, SINGLE_MERGES, 3, 2)
    oracle["variants/single_shifted.xlsx"] = {
        "role": "moved rows and columns, renamed sheet (QF-M02-03)", "questions": 6, "answer_cells": 6,
        "sheet": "第二週學習單", "targets": targets, "merged": merged,
        "old_coordinates_must_not_be_used": ["G5", "G7"]}

    wb = openpyxl.load_workbook(GROUP)
    ws = wb.worksheets[0]
    shift_sheet(ws, 2, 1)
    ws.title = "題組移位"
    save(wb, "group_shifted.xlsx")
    targets, merged = shifted(GROUP_TARGETS, GROUP_MERGES, 2, 1)
    oracle["variants/group_shifted.xlsx"] = {
        "role": "moved group template; P0 must block with group-unsupported, never split", "questions": 4,
        "answer_cells": 6, "sheet": "題組移位", "targets": targets, "merged": merged,
        "labels_not_answers": [shift_address(a, 2, 1) for a in ["G5", "G6", "G8", "G9"]]}

    wb = openpyxl.load_workbook(SINGLE)
    ws = wb.worksheets[0]
    ws.unmerge_cells("B6:H6")
    ws.unmerge_cells("G5:H5")
    ws.merge_cells("G5:H6")
    save(wb, "single_merged_answer.xlsx")
    oracle["variants/single_merged_answer.xlsx"] = {
        "role": "answer cell merged across two rows; must write to the top-left anchor (QF-M02-04)",
        "questions": 6, "answer_cells": 6, "sheet": "學習單", "targets": SINGLE_TARGETS,
        "merged": {**SINGLE_MERGES, "G5": "G5:H6"}}

    wb = openpyxl.load_workbook(SINGLE)
    copy_sheet_with_new_title(wb, wb.worksheets[0], "學習單B")
    save(wb, "multi_sheet_same_numbers.xlsx")
    oracle["variants/multi_sheet_same_numbers.xlsx"] = {
        "role": "two sheets with the same question numbers; must flag ambiguity, never default to the first (QF-S05)",
        "sheets": ["學習單", "學習單B"], "expect": "ambiguous"}

    wb = openpyxl.load_workbook(SINGLE)
    ws = wb.worksheets[0]
    ws["G7"] = "=1+1"
    ws["J2"] = "=SUM(1,2)"
    save(wb, "formula_cells.xlsx")
    oracle["variants/formula_cells.xlsx"] = {
        "role": "formula in an answer position must be rejected; formula outside targets must be preserved (QF-S07)",
        "sheet": "學習單", "rejected_targets": ["G7"], "preserved_formulas": {"J2": "=SUM(1,2)"}}

    wb = openpyxl.load_workbook(SINGLE)
    ws = wb.worksheets[0]
    ws["C5"] = "<script>alert(1)</script> 這題文字不可被當成 HTML"
    ws["C7"] = "=1+1 這題文字開頭像公式"
    ws["C9"] = "@SUM(A1:A2) 這題文字開頭像函式"
    ws["C11"] = "+1 -1 這題文字開頭是運算子"
    save(wb, "malicious_text.xlsx")
    oracle["variants/malicious_text.xlsx"] = {
        "role": "untrusted text stays literal text, never executed (QF-S08)", "questions": 6, "answer_cells": 6,
        "sheet": "學習單", "targets": SINGLE_TARGETS, "merged": SINGLE_MERGES}

    wb = openpyxl.load_workbook(SINGLE)
    ws = wb.worksheets[0]
    for row in (5, 7, 9, 11, 13, 15):
        ws[f"B{row}"] = None
    save(wb, "no_question_numbers.xlsx")
    oracle["variants/no_question_numbers.xlsx"] = {
        "role": "no recognisable question numbers; import must fail clearly (QF-M02-10)", "expect": "import_failure"}

    corrupt = OUT / "corrupt.xlsx"
    data = SINGLE.read_bytes()
    corrupt.write_bytes(data[: len(data) // 2])
    oracle["variants/corrupt.xlsx"] = {"role": "truncated zip; must be rejected (SK-FAIL01)", "expect": "import_failure"}

    source = {
        SINGLE.name: "https://docs.google.com/spreadsheets/d/12uh5xhIx2wXFMy42KU8lN7rLFQ8GDugt9zfAFEvu-1E/edit",
        GROUP.name: "https://docs.google.com/spreadsheets/d/1PXXwWiBKJNpPkLRoJLMzZWsAh4Jzn2bThHTeRAiq3Hg/edit",
    }
    files = []
    for name, entry in oracle.items():
        path = HERE / name
        files.append({
            "file": name,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "bytes": path.stat().st_size,
            "source": source.get(name, "generated by build_variants.py from an official template"),
            **copy.deepcopy(entry),
        })
    manifest = {
        "note": "Test oracle only; product code must not use these coordinates. Official source is as stated by the user.",
        "files": files,
    }
    (HERE / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {len(files)} entries")


if __name__ == "__main__":
    main()
