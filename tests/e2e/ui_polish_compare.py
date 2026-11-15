"""Cell-by-cell comparison of an original workbook and its downloaded completed copy (UI polish acceptance).

Read only: both files are opened with openpyxl and nothing is saved. Run with the backend's Python:
    uv run python ui_polish_compare.py ORIGINAL COMPLETED EXPECTED_JSON
EXPECTED_JSON maps sheet title -> {anchor: winner text}; these are the only cells whose value may change.
Prints one JSON report on stdout.
"""
from __future__ import annotations

import json
import sys

import openpyxl


def style_of(cell) -> dict:
    return {
        "number_format": cell.number_format,
        "font": repr(cell.font),
        "fill": repr(cell.fill),
        "border": repr(cell.border),
        "alignment": repr(cell.alignment),
        "protection": repr(cell.protection),
    }


def only_shrink_to_fit_default(before, after) -> bool:
    """True when two alignments differ only by shrinkToFit False vs None.

    In OOXML an absent shrinkToFit attribute means false, so this pair renders the same. This is the
    only equivalence allowed; every raw difference is still reported."""
    a, b = before.alignment, after.alignment
    if bool(a.shrink_to_fit) != bool(b.shrink_to_fit) or a.shrink_to_fit == b.shrink_to_fit:
        return False
    fields = ("horizontal", "vertical", "textRotation", "wrapText", "indent", "relativeIndent", "justifyLastLine", "readingOrder")
    return all(getattr(a, f) == getattr(b, f) for f in fields)


def main(original_path: str, completed_path: str, expected_path: str) -> None:
    with open(expected_path, encoding="utf-8") as handle:
        expected: dict[str, dict[str, str]] = json.load(handle)
    original = openpyxl.load_workbook(original_path)
    completed = openpyxl.load_workbook(completed_path)
    report: dict = {
        "sheets": {"original": original.sheetnames, "completed": completed.sheetnames},
        "cellsCompared": 0,
        "changed": [],
        "unexpectedValueChanges": [],
        "missingOrWrongExpected": [],
        "styleDiffsOutsideTargets": [],
        "styleDiffsOutsideTargetsBeyondShrinkToFitDefault": [],
        "targetStyleDiffs": [],
        "mergeDiffs": [],
        "dimensionDiffs": [],
        "probe": {},
    }
    for title in original.sheetnames:
        if title not in completed.sheetnames:
            continue
        before, after = original[title], completed[title]
        targets = expected.get(title, {})
        max_row = max(before.max_row, after.max_row)
        max_col = max(before.max_column, after.max_column)
        for row in range(1, max_row + 1):
            for col in range(1, max_col + 1):
                a, b = before.cell(row, col), after.cell(row, col)
                ref = a.coordinate
                report["cellsCompared"] += 1
                if a.value != b.value:
                    report["changed"].append({"sheet": title, "cell": ref, "before": a.value, "after": b.value})
                    if ref not in targets:
                        report["unexpectedValueChanges"].append({"sheet": title, "cell": ref, "before": a.value, "after": b.value})
                sa, sb = style_of(a), style_of(b)
                if sa != sb:
                    diff = {k: [sa[k], sb[k]] for k in sa if sa[k] != sb[k]}
                    bucket = "targetStyleDiffs" if ref in targets else "styleDiffsOutsideTargets"
                    report[bucket].append({"sheet": title, "cell": ref, "diff": diff})
                    if ref not in targets and not (set(diff) == {"alignment"} and only_shrink_to_fit_default(a, b)):
                        report["styleDiffsOutsideTargetsBeyondShrinkToFitDefault"].append({"sheet": title, "cell": ref, "diff": diff})
        for ref, text in targets.items():
            if after[ref].value != text:
                report["missingOrWrongExpected"].append({"sheet": title, "cell": ref, "expected": text, "actual": after[ref].value})
        merges_before = sorted(str(r) for r in before.merged_cells.ranges)
        merges_after = sorted(str(r) for r in after.merged_cells.ranges)
        if merges_before != merges_after:
            report["mergeDiffs"].append({"sheet": title, "before": merges_before, "after": merges_after})
        widths_before = {k: v.width for k, v in before.column_dimensions.items() if v.width}
        widths_after = {k: v.width for k, v in after.column_dimensions.items() if v.width}
        heights_before = {k: v.height for k, v in before.row_dimensions.items() if v.height}
        heights_after = {k: v.height for k, v in after.row_dimensions.items() if v.height}
        if widths_before != widths_after or heights_before != heights_after:
            report["dimensionDiffs"].append({"sheet": title, "widths": [widths_before, widths_after], "heights": [heights_before, heights_after]})
        for ref in ("G5", "I8", "I10", "H5", "H6", "G11"):
            report["probe"][f"{title}!{ref}"] = {"before": before[ref].value, "after": after[ref].value}
    print(json.dumps(report, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main(*sys.argv[1:4])
