"""Results CSV (FR-M07-05, shared P1): GET /api/teacher/activities/{id}/results.csv."""
from __future__ import annotations

import csv
import io
import uuid

import pytest
from sqlalchemy import text

from app.services import csv_export
from tests.builders import end, scenario, submit, submit_parts
from tests.harness import fixture_workbook

GROUP = "軟工期末專案_題組_範例.xlsx"


def path(s) -> str:
    return f"/api/teacher/activities/{s['id']}/results.csv"


def parse(response) -> list[list[str]]:
    raw = response.content
    assert raw.startswith("﻿".encode("utf-8"))
    return list(csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline="")))


def test_csv_has_one_row_per_valid_submission_matching_the_results(clients):
    s = scenario(clients)
    q1, q2 = s["questions"][:2]
    assert submit(s["b1"], s, q1, "B 先").status_code == 201
    assert submit(s["a1"], s, q1, "A 後").status_code == 201
    assert submit(s["a1"], s, q2, "只有 A").status_code == 201
    end(s)

    response = s["teacher"].get(path(s))
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    assert "attachment" in response.headers["content-disposition"]
    rows = parse(response)
    assert rows[0] == ["題號", "工作表", "小題", "組別", "順位", "是否最快", "答案"]
    assert rows[1:] == [
        [q1["displayNumber"], "", "", "第 2 組", "1", "是", "B 先"],
        [q1["displayNumber"], "", "", "第 1 組", "2", "否", "A 後"],
        [q2["displayNumber"], "", "", "第 1 組", "1", "是", "只有 A"],
    ]
    # Same data as the results page.
    page = s["teacher"].get(f"/api/activities/{s['id']}/results").json()["questions"]
    assert len(rows) - 1 == sum(len(q["submissions"]) for q in page)


def test_group_question_gives_one_row_per_part(clients):
    s = scenario(clients, workbook=fixture_workbook(GROUP).read_bytes())
    q1 = s["questions"][0]
    assert submit_parts(s["a1"], s, q1, ["A 一", "A 二"]).status_code == 201
    assert submit_parts(s["b1"], s, q1, ["B 一", "B 二"]).status_code == 201
    end(s)
    rows = parse(s["teacher"].get(path(s)))[1:]
    assert [(r[2], r[3], r[4], r[5], r[6]) for r in rows] == [
        ("（1）", "第 1 組", "1", "是", "A 一"),
        ("（2）", "第 1 組", "1", "是", "A 二"),
        ("（1）", "第 2 組", "2", "否", "B 一"),
        ("（2）", "第 2 組", "2", "否", "B 二"),
    ]


@pytest.mark.parametrize("answer", ["=1+1", "+SUM(A1)", "-2+3", "@cmd", "\tTAB", "\rCR", "=HYPERLINK(\"http://x\")"])
def test_formula_like_answers_are_neutralised(clients, answer):
    s = scenario(clients)
    assert submit(s["a1"], s, s["questions"][0], answer).status_code == 201
    end(s)
    rows = parse(s["teacher"].get(path(s)))
    assert rows[1][6] == "'" + answer


def test_chinese_commas_quotes_and_line_breaks_survive(clients):
    s = scenario(clients)
    answer = '第一行，有逗號, 和"引號"\n第二行\r\n第三行'
    assert submit(s["a1"], s, s["questions"][0], answer).status_code == 201
    end(s)
    response = s["teacher"].get(path(s))
    assert '"第一行，有逗號, 和""引號""' in response.content.decode("utf-8-sig")
    assert parse(response)[1][6] == answer


def test_no_submissions_gives_only_the_header(clients):
    s = scenario(clients)
    end(s)
    assert parse(s["teacher"].get(path(s))) == [["題號", "工作表", "小題", "組別", "順位", "是否最快", "答案"]]


def test_csv_is_refused_for_an_activity_owned_by_someone_else(clients, session):
    s = scenario(clients)
    end(s)
    session.execute(text("UPDATE activities SET owner_id = :other WHERE id = :id"), {"other": uuid.uuid4(), "id": s["id"]})
    session.commit()
    assert s["teacher"].get(path(s)).status_code == 404


def test_csv_is_only_for_the_owner_after_the_end(clients):
    s = scenario(clients)
    assert submit(s["a1"], s, s["questions"][0], "A").status_code == 201
    early = s["teacher"].get(path(s))
    assert early.status_code == 409
    assert early.json()["error"]["code"] == "NOT_STARTED"
    end(s)
    assert clients("anonymous").get(path(s)).status_code == 401
    assert s["a1"].get(path(s)).status_code == 401  # a student session is not a teacher session
    assert s["teacher"].get("/api/teacher/activities/00000000-0000-0000-0000-000000000000/results.csv").status_code == 404


def test_sheet_column_is_filled_when_the_same_number_repeats_across_sheets():
    results = {
        "questions": [
            {
                "displayNumber": "1",
                "sheetName": "學習單B",
                "submissions": [
                    {"groupName": "第 1 組", "rank": 1, "winner": True, "answers": [{"label": "", "text": "x"}]}
                ],
            }
        ]
    }
    assert csv_export.rows_of(results) == [["1", "學習單B", "", "第 1 組", "1", "是", "x"]]


def test_csv_cell_leaves_ordinary_text_alone():
    assert csv_export.csv_cell("答案 = 2") == "答案 = 2"
    assert csv_export.csv_cell(None) == ""
    assert csv_export.csv_cell("=x") == "'=x"


# ---- 2026-11-17 handbook QF-B02 gaps (T174) ----


def test_text_like_numbers_stay_exact_text(clients):
    s = scenario(clients)
    for question, value in zip(s["questions"][:3], ("007", "1e3", "3.10")):
        assert submit(s["a1"], s, question, value).status_code == 201
    end(s)
    answers = [row[6] for row in parse(s["teacher"].get(path(s)))[1:]]
    assert answers == ["007", "1e3", "3.10"]


def test_a_resent_request_never_adds_a_second_row(clients):
    s = scenario(clients)
    request_id = str(uuid.uuid4())
    assert submit(s["a1"], s, s["questions"][0], "只算一次", request_id=request_id).status_code == 201
    assert submit(s["a1"], s, s["questions"][0], "只算一次", request_id=request_id).status_code == 200
    assert submit(s["a2"], s, s["questions"][0], "同組另一位").status_code in (409, 200)
    end(s)
    rows = parse(s["teacher"].get(path(s)))[1:]
    assert [(r[3], r[6]) for r in rows] == [("第 1 組", "只算一次")]
