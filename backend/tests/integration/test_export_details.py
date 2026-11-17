"""Feature 010 (bonus BF-02 all valid submissions CSV, BF-06 pre-export statistics).

Key invariant: preview fill count = completed workbook written cells = CSV winner rows.
"""
from __future__ import annotations

import csv
import io

from tests.builders import end, scenario, submit, submit_parts
from tests.harness import fixture_workbook
from tests.integration.test_correctness import _grouped_a_then_b, judge, publish

GROUP = "軟工期末專案_題組_範例.xlsx"
SPEED_HEADER = ["題號", "工作表", "小題", "組別", "順位", "是否最快", "答案"]
CORRECTNESS_HEADER = ["題號", "工作表", "小題", "組別", "原始順位", "判定", "本小題勝出", "答案"]


def base(s: dict) -> str:
    return f"/api/teacher/activities/{s['id']}"


def csv_rows(s: dict) -> list[list[str]]:
    response = s["teacher"].get(f"{base(s)}/results.csv")
    assert response.status_code == 200, response.text
    return list(csv.reader(io.StringIO(response.content.decode("utf-8-sig"))))


def preview(s: dict) -> dict:
    response = s["teacher"].get(f"{base(s)}/export-preview")
    assert response.status_code == 200, response.text
    return response.json()


def export_written(s: dict, op: str) -> int:
    created = s["teacher"].post(f"{base(s)}/exports", json={"kind": "xlsx", "operationId": op})
    assert created.status_code == 201, created.text
    return created.json()["writtenCells"]


# ---- BF-02 ----


def test_speed_csv_keeps_its_header_and_has_every_valid_submission(clients):
    s = scenario(clients)
    q = s["questions"][0]
    assert submit(s["a1"], s, q, "A的答案").status_code == 201
    assert submit(s["b1"], s, q, "B的答案").status_code == 201
    end(s)
    rows = csv_rows(s)
    assert rows[0] == SPEED_HEADER
    assert [(r[3], r[4], r[5], r[6]) for r in rows[1:]] == [("第 1 組", "1", "是", "A的答案"), ("第 2 組", "2", "否", "B的答案")]
    assert export_written(s, "speed") == 1  # the workbook only gets A


def test_correctness_csv_keeps_wrong_answers_and_shows_part_winners(clients):
    s = _grouped_a_then_b(clients)
    q = s["questions"][0]
    for args in ((0, 0, "CORRECT"), (0, 1, "WRONG"), (1, 0, "CORRECT"), (1, 1, "CORRECT")):
        judge(s, q, *args)
    rows = csv_rows(s)
    assert rows[0] == CORRECTNESS_HEADER
    body = [(r[2], r[3], r[4], r[5], r[6], r[7]) for r in rows[1:]]
    label1, label2 = q["parts"][0]["label"], q["parts"][1]["label"]
    assert body == [
        (label1, "第 1 組", "1", "對", "是", "ANS-A1"),
        (label2, "第 1 組", "1", "錯", "否", "ANS-A2"),
        (label1, "第 2 組", "2", "對", "否", "ANS-B1"),
        (label2, "第 2 組", "2", "對", "是", "ANS-B2"),
    ]


# ---- BF-06 ----


def _winner_rows(rows: list[list[str]]) -> int:
    column = rows[0].index("本小題勝出") if "本小題勝出" in rows[0] else rows[0].index("是否最快")
    return sum(1 for r in rows[1:] if r[column] == "是")


def test_grouped_with_one_winning_part_counts_as_submitted(clients):
    s = _grouped_a_then_b(clients)
    q = s["questions"][0]
    for args in ((0, 0, "CORRECT"), (0, 1, "WRONG"), (1, 0, "WRONG"), (1, 1, "WRONG")):
        judge(s, q, *args)
    stats = preview(s)
    assert stats["sourceName"] == "notes.xlsx"
    assert (stats["questionCount"], stats["targetCells"]) == (4, 6)
    assert stats["fillCells"] == 1
    assert stats["submittedNoWinnerParts"] == 1
    assert stats["unsubmittedQuestions"] == 3  # the grouped question was answered, so it is not "unanswered"
    assert stats["submittedNoWinnerQuestions"] == 0  # one of its parts has a winner
    assert stats["csvRows"] == 4
    assert stats["published"] is False


def test_all_wrong_is_submitted_without_winner_not_unanswered(clients):
    s = _grouped_a_then_b(clients)
    q = s["questions"][0]
    for args in ((0, 0, "WRONG"), (0, 1, "WRONG"), (1, 0, "WRONG"), (1, 1, "WRONG")):
        judge(s, q, *args)
    stats = preview(s)
    assert (stats["fillCells"], stats["submittedNoWinnerQuestions"], stats["submittedNoWinnerParts"]) == (0, 1, 2)
    assert stats["unsubmittedQuestions"] == 3


def test_preview_equals_workbook_equals_csv_in_correctness_mode(clients):
    s = _grouped_a_then_b(clients)
    q = s["questions"][0]
    for args in ((0, 0, "CORRECT"), (0, 1, "WRONG"), (1, 0, "CORRECT"), (1, 1, "CORRECT")):
        judge(s, q, *args)
    assert publish(s).status_code == 200
    stats, rows = preview(s), csv_rows(s)
    assert stats["fillCells"] == export_written(s, "c") == _winner_rows(rows) == 2
    assert stats["csvRows"] == len(rows) - 1


def test_preview_equals_workbook_equals_csv_in_speed_mode(clients):
    s = scenario(clients, workbook=fixture_workbook(GROUP).read_bytes())
    submit_parts(s["a1"], s, s["questions"][0], ["x1", "x2"])
    submit_parts(s["b1"], s, s["questions"][0], ["y1", "y2"])
    submit(s["b1"], s, s["questions"][2], "z")
    end(s)
    stats, rows = preview(s), csv_rows(s)
    assert stats["fillCells"] == export_written(s, "s") == _winner_rows(rows) == 3
    assert stats["csvRows"] == len(rows) - 1 == 5
    assert (stats["unsubmittedQuestions"], stats["submittedNoWinnerQuestions"]) == (2, 0)
    assert "published" not in stats


def test_preview_needs_an_ended_round(clients):
    s = scenario(clients)
    assert s["teacher"].get(f"{base(s)}/export-preview").status_code == 409


# ---- 2026-11-17 handbook QF-B06: pending is not "no winner" (T172) ----


def test_unpublished_undecided_parts_are_pending_not_without_winner(clients):
    s = _grouped_a_then_b(clients)
    q = s["questions"][0]
    judge(s, q, 0, 0, "CORRECT")  # (1) decided; (2) still undecided for A
    stats = preview(s)
    assert stats["published"] is False
    assert stats["pendingParts"] == 1
    assert stats["submittedNoWinnerParts"] == 0
    assert stats["submittedNoWinnerQuestions"] == 0
    assert stats["unsubmittedQuestions"] == 3


def test_a_question_with_nothing_judged_yet_is_pending_not_without_winner(clients):
    s = _grouped_a_then_b(clients)
    stats = preview(s)
    assert (stats["pendingParts"], stats["submittedNoWinnerParts"], stats["submittedNoWinnerQuestions"]) == (2, 0, 0)
