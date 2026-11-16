"""Results as CSV (FR-M07-05, shared P1). Same data as the results page, never re-ranked here.

One row per valid submission and part: a group question with three parts gives three
rows for each submission. Student text is data, not a formula: a cell that starts with
=, +, -, @, Tab or CR gets a leading apostrophe (FR text in common/CURRENT-FRD.md §15).
Commas, quotes and line breaks are quoted by the csv module. A UTF-8 BOM lets Excel
detect the encoding.
"""
from __future__ import annotations

import csv
import io
from typing import Any

FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")
HEADER = ["題號", "工作表", "小題", "組別", "順位", "是否最快", "答案"]
# Bonus BF-02: correctness mode (BF-05) needs the verdict and the winner of each part.
CORRECTNESS_HEADER = ["題號", "工作表", "小題", "組別", "原始順位", "判定", "本小題勝出", "答案"]
VERDICT_TEXT = {"CORRECT": "對", "WRONG": "錯", None: "未判定"}
BOM = "﻿"


def csv_cell(value: Any) -> str:
    text = "" if value is None else str(value)
    return f"'{text}" if text.startswith(FORMULA_PREFIXES) else text


def header_of(results: dict[str, Any]) -> list[str]:
    return CORRECTNESS_HEADER if results.get("mode") == "CORRECTNESS" else HEADER


def rows_of(results: dict[str, Any]) -> list[list[str]]:
    rows: list[list[str]] = []
    if results.get("mode") == "CORRECTNESS":
        for question in results["questions"]:
            winners = {p["partId"]: (p["winner"] or {}).get("groupId") for p in question.get("parts", [])}
            for submission in question["submissions"]:
                answers = submission["answers"]
                for answer in answers:
                    rows.append(
                        [
                            question["displayNumber"],
                            question.get("sheetName", ""),
                            answer["label"] if len(answers) > 1 else "",
                            submission["groupName"],
                            str(submission["rank"]),
                            VERDICT_TEXT[submission.get("verdicts", {}).get(answer["partId"])],
                            "是" if winners.get(answer["partId"]) == submission["groupId"] else "否",
                            answer["text"],
                        ]
                    )
        return rows
    for question in results["questions"]:
        for submission in question["submissions"]:
            answers = submission["answers"]
            for answer in answers:
                rows.append(
                    [
                        question["displayNumber"],
                        question.get("sheetName", ""),
                        answer["label"] if len(answers) > 1 else "",
                        submission["groupName"],
                        str(submission["rank"]),
                        "是" if submission["winner"] else "否",
                        answer["text"],
                    ]
                )
    return rows


def render(results: dict[str, Any]) -> bytes:
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\r\n", quoting=csv.QUOTE_MINIMAL)
    writer.writerow(header_of(results))
    for row in rows_of(results):
        writer.writerow([csv_cell(cell) for cell in row])
    return (BOM + buffer.getvalue()).encode("utf-8")


def filename(activity_code: str) -> str:
    safe = "".join(c for c in activity_code if c.isalnum()) or "activity"
    return f"QuizFlow_{safe}_結果.csv"
