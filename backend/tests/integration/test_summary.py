"""Participation summary in GET /api/activities/{id}/results (FR-M07-06, shared P1)."""
from __future__ import annotations

from tests.builders import end, scenario, submit, submit_parts
from tests.harness import fixture_workbook


def results(client, s):
    return client.get(f"/api/activities/{s['id']}/results")


def recount(questions):
    """Independent count from the per-question rows, the oracle for the summary."""
    out: dict[str, list[int]] = {}
    for question in questions:
        for row in question["submissions"]:
            entry = out.setdefault(row["groupName"], [0, 0])
            entry[0] += 1
            entry[1] += int(row["winner"])
    return out


def test_summary_counts_match_the_per_question_results(clients):
    s = scenario(clients, groups=3)
    q1, q2, q3 = s["questions"][:3]
    assert submit(s["b1"], s, q1, "B").status_code == 201
    assert submit(s["a1"], s, q1, "A").status_code == 201
    assert submit(s["a1"], s, q2, "A").status_code == 201
    assert submit(s["b1"], s, q3, "B").status_code == 201
    assert submit(s["a2"], s, q3, "A2").status_code == 201
    end(s)

    body = results(s["teacher"], s).json()
    summary = body["summary"]
    assert [row["groupName"] for row in summary] == ["第 1 組", "第 2 組", "第 3 組"]
    assert {row["groupName"]: (row["submitted"], row["fastest"]) for row in summary} == {
        "第 1 組": (3, 1),
        "第 2 組": (2, 2),
        "第 3 組": (0, 0),
    }
    oracle = recount(body["questions"])
    for row in summary:
        assert oracle.get(row["groupName"], [0, 0]) == [row["submitted"], row["fastest"]]
    assert set(summary[0]) == {"groupId", "groupName", "submitted", "fastest"}  # no accuracy-like field


def test_group_question_counts_once_per_question(clients):
    s = scenario(clients, workbook=fixture_workbook("軟工期末專案_題組_範例.xlsx").read_bytes())
    assert submit_parts(s["a1"], s, s["questions"][0], ["一", "二"]).status_code == 201
    end(s)
    summary = results(s["teacher"], s).json()["summary"]
    assert (summary[0]["submitted"], summary[0]["fastest"]) == (1, 1)


def test_summary_with_no_submissions_shows_zero_for_every_group(clients):
    s = scenario(clients)
    end(s)
    summary = results(s["b1"], s).json()["summary"]
    assert [(r["groupName"], r["submitted"], r["fastest"]) for r in summary] == [("第 1 組", 0, 0), ("第 2 組", 0, 0)]


def test_students_still_get_no_summary_before_the_end(clients):
    s = scenario(clients)
    assert submit(s["a1"], s, s["questions"][0], "A").status_code == 201
    early = results(s["b1"], s)
    assert early.status_code == 403
    assert "summary" not in early.text
    assert results(s["teacher"], s).json()["summary"][0]["submitted"] == 1  # owner may watch while active
