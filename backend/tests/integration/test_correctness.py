"""Feature 009 (bonus BF-05 correctness mode, BF-07 per-question review).

The worked examples of docs/bonus-features-2026-11-16.md ⑤ and ⑦ are tests here.
"""
from __future__ import annotations

import io
import json

import openpyxl

from tests.builders import end, member_of, scenario, submit, submit_parts, workbook_bytes
from tests.harness import fixture_workbook

GROUP = "軟工期末專案_題組_範例.xlsx"


def base(s: dict) -> str:
    return f"/api/teacher/activities/{s['id']}"


def set_mode(s: dict, mode: str):
    return s["teacher"].put(f"{base(s)}/mode", json={"mode": mode})


def start(s: dict) -> dict:
    started = s["teacher"].post(f"{base(s)}/start", json={"mappingVersionId": s["mappingVersionId"]})
    assert started.status_code == 200, started.text
    s["questions"] = s["a1"].get(f"/api/activities/{s['id']}/self").json()["questions"]
    return s


def correctness(clients, *, groups: int = 2, workbook: bytes | None = None) -> dict:
    s = scenario(clients, start=False, groups=groups, workbook=workbook or fixture_workbook(GROUP).read_bytes())
    assert set_mode(s, "CORRECTNESS").status_code == 200
    return start(s)


def judge(s: dict, question: dict, group_index: int, part_index: int, verdict: str | None):
    return s["teacher"].put(
        f"{base(s)}/judgments",
        json={"questionId": question["id"], "groupId": s["groups"][group_index]["id"], "partId": question["parts"][part_index]["id"], "verdict": verdict},
    )


def results(s: dict) -> dict:
    return s["teacher"].get(f"/api/activities/{s['id']}/results").json()


def publish(s: dict):
    return s["teacher"].post(f"{base(s)}/publish")


def written_cells(s: dict, op: str) -> dict[str, str]:
    created = s["teacher"].post(f"{base(s)}/exports", json={"kind": "xlsx", "operationId": op})
    assert created.status_code == 201, created.text
    sheet = openpyxl.load_workbook(io.BytesIO(s["teacher"].get(created.json()["downloadPath"]).content)).active
    return {c.coordinate: c.value for row in sheet.iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith("ANS-")}


# ---- 009a choose the mode before start ----


def test_mode_defaults_to_speed_and_locks_at_start(clients):
    s = scenario(clients, start=False)
    assert s["teacher"].get(f"{base(s)}/mapping").json()["mode"] == "SPEED"
    assert set_mode(s, "WEIGHTED").status_code == 422
    assert set_mode(s, "CORRECTNESS").status_code == 200
    assert s["teacher"].get(f"{base(s)}/mapping").json()["mode"] == "CORRECTNESS"
    assert set_mode(s, "SPEED").status_code == 200
    start(s)
    assert set_mode(s, "CORRECTNESS").status_code == 409
    assert s["teacher"].get(f"{base(s)}/snapshot").json()["round"]["rounds"][0]["mode"] == "SPEED"


def test_mode_of_a_prepared_round_can_change_before_it_starts(clients):
    s = scenario(clients)
    end(s)
    assert s["teacher"].post(f"{base(s)}/rounds").status_code == 201
    assert set_mode(s, "CORRECTNESS").status_code == 200
    modes = [r["mode"] for r in s["teacher"].get(f"{base(s)}/snapshot").json()["round"]["rounds"]]
    assert modes == ["SPEED", "CORRECTNESS"]


# ---- 009b per-part judging and fallback: the ⑤ examples ----


def _grouped_a_then_b(clients) -> dict:
    s = correctness(clients)
    grouped = s["questions"][0]
    assert len(grouped["parts"]) == 2
    assert submit_parts(s["a1"], s, grouped, ["ANS-A1", "ANS-A2"]).status_code == 201
    assert submit_parts(s["b1"], s, grouped, ["ANS-B1", "ANS-B2"]).status_code == 201
    assert end(s).status_code == 200
    return s


def test_example5_each_part_falls_back_to_the_first_correct_group(clients):
    s = _grouped_a_then_b(clients)
    q = s["questions"][0]
    for args in ((0, 0, "CORRECT"), (0, 1, "WRONG"), (1, 0, "CORRECT"), (1, 1, "CORRECT")):
        assert judge(s, q, *args).status_code == 200
    view = results(s)
    parts = view["questions"][0]["parts"]
    assert [(p["status"], p["winner"]["groupName"]) for p in parts] == [("WINNER", "第 1 組"), ("WINNER", "第 2 組")]
    assert view["questions"][0]["winner"] is None  # a grouped question has per-part winners only
    wins = {row["groupName"]: row["wins"] for row in view["summary"]}
    assert wins == {"第 1 組": 1, "第 2 組": 1}  # one win per part, no extra win for the whole group question
    assert publish(s).status_code == 200
    cells = written_cells(s, "ex5")
    assert sorted(cells.values()) == ["ANS-A1", "ANS-B2"]


def test_example5_an_undecided_earlier_group_blocks_the_later_one(clients):
    s = _grouped_a_then_b(clients)
    q = s["questions"][0]
    judge(s, q, 0, 0, "CORRECT")  # A (2) left undecided
    judge(s, q, 1, 0, "CORRECT")
    judge(s, q, 1, 1, "CORRECT")
    parts = results(s)["questions"][0]["parts"]
    assert parts[1]["status"] == "UNDETERMINED" and parts[1]["winner"] is None


def test_example5_all_wrong_part_has_no_winner_and_is_not_written(clients):
    s = _grouped_a_then_b(clients)
    q = s["questions"][0]
    for args in ((0, 0, "CORRECT"), (0, 1, "WRONG"), (1, 0, "WRONG"), (1, 1, "WRONG")):
        judge(s, q, *args)
    parts = results(s)["questions"][0]["parts"]
    assert parts[1]["status"] == "NO_WINNER"
    assert publish(s).status_code == 200
    assert sorted(written_cells(s, "allwrong").values()) == ["ANS-A1"]


def test_single_question_win_counts_once(clients):
    s = correctness(clients)
    single = s["questions"][2]
    submit(s["b1"], s, single, "ANS-B")
    submit(s["a1"], s, single, "ANS-A")
    end(s)
    judge(s, single, 1, 0, "WRONG")
    judge(s, single, 0, 0, "CORRECT")
    view = results(s)
    assert view["questions"][2]["winner"]["groupName"] == "第 1 組"
    assert {row["groupName"]: row["wins"] for row in view["summary"]} == {"第 1 組": 1, "第 2 組": 0}


def test_speed_mode_cannot_be_judged_and_keeps_its_results(clients):
    s = scenario(clients, workbook=fixture_workbook(GROUP).read_bytes())
    submit_parts(s["a1"], s, s["questions"][0], ["x", "y"])
    end(s)
    before = results(s)
    assert judge(s, s["questions"][0], 0, 0, "CORRECT").status_code == 409
    assert publish(s).status_code == 409
    assert results(s) == before
    assert "mode" not in before and "parts" not in before["questions"][0]


def test_judging_needs_a_real_submission_and_part(clients):
    s = _grouped_a_then_b(clients)
    q = s["questions"][2]  # nobody submitted this one
    assert judge(s, q, 0, 0, "CORRECT").status_code == 404


# ---- 009c publish and lock ----


def test_publish_needs_every_part_decided_and_then_locks(clients):
    s = _grouped_a_then_b(clients)
    q = s["questions"][0]
    judge(s, q, 0, 0, "CORRECT")
    refused = publish(s)
    assert refused.status_code == 409
    assert refused.json()["error"]["details"]["undetermined"] == [{"displayNumber": "1", "label": q["parts"][1]["label"]}]
    judge(s, q, 0, 1, "WRONG")
    judge(s, q, 0, 1, "CORRECT")  # corrections before publishing are fine
    assert publish(s).status_code == 200
    assert judge(s, q, 0, 1, "WRONG").status_code == 409
    assert results(s)["questions"][0]["parts"][1]["winner"]["groupName"] == "第 1 組"


def test_students_only_see_waiting_before_publication(clients):
    s = _grouped_a_then_b(clients)
    q = s["questions"][0]
    judge(s, q, 0, 0, "CORRECT")
    judge(s, q, 0, 1, "CORRECT")
    student = s["b1"]
    denied = student.get(f"/api/activities/{s['id']}/results")
    assert denied.status_code == 403
    snapshot = student.get(f"/api/activities/{s['id']}/self").json()
    assert snapshot["awaitingPublication"] is True
    assert "CORRECT" not in json.dumps(snapshot) and "winner" not in json.dumps(snapshot)
    assert s["teacher"].get(f"{base(s)}/projection").json()["awaitingPublication"] is True
    assert s["teacher"].post(f"{base(s)}/exports", json={"kind": "xlsx", "operationId": "early"}).status_code == 409
    assert s["teacher"].post(f"{base(s)}/rounds").status_code == 409

    assert publish(s).status_code == 200
    shown = student.get(f"/api/activities/{s['id']}/results")
    assert shown.status_code == 200 and shown.json()["published"] is True
    assert "awaitingPublication" not in student.get(f"/api/activities/{s['id']}/self").json()
    assert s["teacher"].get(f"{base(s)}/projection").json()["awaitingPublication"] is False
    assert s["teacher"].post(f"{base(s)}/rounds").status_code == 201


# ---- 009d per-question review: the ⑦ examples ----


def test_example7_five_submitted_two_judged_shows_counts_but_no_rate(clients):
    s = correctness(clients, groups=5, workbook=workbook_bytes(2))
    members = [s["a1"], s["b1"]] + [member_of(clients, s, f"g{i}", i) for i in range(2, 5)]
    q = s["questions"][0]
    for index, member in enumerate(members):
        assert submit(member, s, q, f"答{index}").status_code == 201
    end(s)
    judge(s, q, 0, 0, "CORRECT")
    judge(s, q, 1, 0, "WRONG")
    review = s["teacher"].get(f"{base(s)}/review").json()
    row = review["questions"][0]
    assert (row["submittedGroups"], row["notSubmittedGroups"]) == (5, 0)
    part = row["parts"][0]
    assert (part["correct"], part["wrong"], part["undetermined"]) == (1, 1, 3)
    assert part["accuracy"] is None
    assert review["questions"][1]["submittedGroups"] == 0 and review["questions"][1]["parts"][0]["accuracy"] is None


def test_example7_rate_only_for_a_fully_judged_part(clients):
    s = _grouped_a_then_b(clients)
    q = s["questions"][0]
    judge(s, q, 0, 0, "CORRECT")
    judge(s, q, 1, 0, "WRONG")  # part (1) fully judged
    judge(s, q, 0, 1, "WRONG")  # part (2): B still undecided
    parts = s["teacher"].get(f"{base(s)}/review").json()["questions"][0]["parts"]
    assert parts[0]["accuracy"] == 0.5
    assert parts[1]["accuracy"] is None and parts[1]["undetermined"] == 1


def test_speed_mode_review_has_no_rates(clients):
    s = scenario(clients)
    submit(s["a1"], s, s["questions"][0], "x")
    end(s)
    review = s["teacher"].get(f"{base(s)}/review").json()
    assert review["mode"] == "SPEED"
    assert (review["questions"][0]["submittedGroups"], review["questions"][0]["notSubmittedGroups"]) == (1, 1)
    assert "accuracy" not in json.dumps(review) and "correct" not in json.dumps(review)


def test_monitor_does_not_call_rank_one_the_winner_in_correctness_mode(clients):
    s = _grouped_a_then_b(clients)
    rows = s["teacher"].get(f"{base(s)}/snapshot").json()["questions"][0]["submissions"]
    assert [r["rank"] for r in rows] == [1, 2]
    assert not any(r["winner"] for r in rows)


# ---- 2026-11-17 handbook QF-B05 gaps (T170) ----


def test_three_groups_later_rank_may_stay_undecided_and_corrections_recompute(clients):
    """A first, B second, C third. A(1) wrong, B(1) right -> B wins (1) while C stays undecided.
    A(2) right -> A wins (2). Before publishing, flipping B(1) to wrong makes (1) undecided again
    (C not judged); judging C(1) right makes C the winner."""
    s = correctness(clients, groups=3)
    c1 = member_of(clients, s, "c1", 2)
    q = s["questions"][0]
    assert submit_parts(s["a1"], s, q, ["ANS-A1", "ANS-A2"]).status_code == 201
    assert submit_parts(s["b1"], s, q, ["ANS-B1", "ANS-B2"]).status_code == 201
    assert submit_parts(c1, s, q, ["ANS-C1", "ANS-C2"]).status_code == 201
    assert end(s).status_code == 200
    judge(s, q, 0, 0, "WRONG")
    judge(s, q, 1, 0, "CORRECT")
    judge(s, q, 0, 1, "CORRECT")
    parts = results(s)["questions"][0]["parts"]
    assert [(p["status"], (p["winner"] or {}).get("groupName")) for p in parts] == [("WINNER", "第 2 組"), ("WINNER", "第 1 組")]
    ranks = [r["rank"] for r in results(s)["questions"][0]["submissions"]]
    assert ranks == [1, 2, 3]  # judging never rewrites the original order

    judge(s, q, 1, 0, "WRONG")
    assert results(s)["questions"][0]["parts"][0]["status"] == "UNDETERMINED"
    assert publish(s).status_code == 409
    judge(s, q, 2, 0, "CORRECT")
    parts = results(s)["questions"][0]["parts"]
    assert parts[0]["winner"]["groupName"] == "第 3 組"
    assert publish(s).status_code == 200
    assert sorted(written_cells(s, "abc").values()) == ["ANS-A2", "ANS-C1"]
    wins = {row["groupName"]: row["wins"] for row in results(s)["summary"]}
    assert wins == {"第 1 組": 1, "第 2 組": 0, "第 3 組": 1}


def test_same_grouped_answers_in_speed_mode_keep_the_old_rule(clients):
    """The same A/B/C submissions in speed mode: A supplies every part, groups are never mixed."""
    s = scenario(clients, groups=3, workbook=fixture_workbook(GROUP).read_bytes())
    c1 = member_of(clients, s, "c1", 2)
    q = s["questions"][0]
    for client, prefix in ((s["a1"], "ANS-A"), (s["b1"], "ANS-B"), (c1, "ANS-C")):
        assert submit_parts(client, s, q, [prefix + "1", prefix + "2"]).status_code == 201
    end(s)
    assert results(s)["questions"][0]["winner"]["groupName"] == "第 1 組"
    assert sorted(written_cells(s, "speed-abc").values()) == ["ANS-A1", "ANS-A2"]


# ---- 2026-11-17 handbook QF-B07 / QF-B05 publish gaps (T171) ----


def test_review_is_teacher_only_per_round_and_shows_a_rate_once_fully_judged(clients):
    s = _grouped_a_then_b(clients)
    q = s["questions"][0]
    assert s["b1"].get(f"{base(s)}/review").status_code == 401
    for args in ((0, 0, "CORRECT"), (1, 0, "CORRECT"), (0, 1, "WRONG"), (1, 1, "WRONG")):
        judge(s, q, *args)
    parts = s["teacher"].get(f"{base(s)}/review").json()["questions"][0]["parts"]
    assert [p["accuracy"] for p in parts] == [1.0, 0.0]
    assert publish(s).status_code == 200
    assert s["teacher"].post(f"{base(s)}/rounds").status_code == 201
    uploaded = s["teacher"].post(f"{base(s)}/workbooks", files={"file": ("r2.xlsx", workbook_bytes(2), "application/octet-stream")})
    confirmed = s["teacher"].post(f"{base(s)}/mapping/confirm", json={"expectedRevision": uploaded.json()["revision"]})
    assert s["teacher"].post(f"{base(s)}/start", json={"mappingVersionId": confirmed.json()["mappingVersionId"]}).status_code == 200
    one = s["teacher"].get(f"{base(s)}/review", params={"round": 1}).json()
    two = s["teacher"].get(f"{base(s)}/review", params={"round": 2}).json()
    assert [p["accuracy"] for p in one["questions"][0]["parts"]] == [1.0, 0.0]
    assert len(two["questions"]) == 2 and all(q2["submittedGroups"] == 0 for q2 in two["questions"])


def test_judging_and_publishing_at_the_same_time_are_serialized(clients):
    """Either the correction lands before the publish (and is in the published result) or it is refused."""
    from concurrent.futures import ThreadPoolExecutor

    s = _grouped_a_then_b(clients)
    q = s["questions"][0]
    for args in ((0, 0, "CORRECT"), (0, 1, "WRONG"), (1, 0, "CORRECT"), (1, 1, "CORRECT")):
        judge(s, q, *args)
    other = clients("teacher-second-tab")
    other.cookies.update(s["teacher"].cookies)
    with ThreadPoolExecutor(max_workers=2) as pool:
        published = pool.submit(publish, s)
        corrected = pool.submit(judge, {**s, "teacher": other}, q, 0, 1, "CORRECT")
        publish_code, judge_code = published.result().status_code, corrected.result().status_code
    assert publish_code == 200
    winner = results(s)["questions"][0]["parts"][1]["winner"]["groupName"]
    if judge_code == 200:
        assert winner == "第 1 組"
    else:
        assert judge_code == 409 and winner == "第 2 組"
    assert judge(s, q, 0, 1, "WRONG").status_code == 409
