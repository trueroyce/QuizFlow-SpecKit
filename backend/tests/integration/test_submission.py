"""T031: QF-M03 submission rules, including real races against PostgreSQL."""
from __future__ import annotations

import threading
import uuid

import pytest
from sqlalchemy import select

from app.models import Activity, Submission, SubmissionAnswer
from tests.builders import answer_body, end, member_of, scenario, submit, submit_parts, table_count
from tests.harness import Gate, ResponseLost, drop_next_response, fixture_workbook, race

qf = pytest.mark.qf


def rows_for(session, question_id):
    session.expire_all()
    return session.execute(select(Submission).where(Submission.question_id == uuid.UUID(question_id))).scalars().all()


# QF-M03-01 ---------------------------------------------------------------

@qf("QF-M03-01")
def test_all_questions_are_open_and_rank_independently(clients, session):
    s = scenario(clients)
    q1, q2 = s["questions"][:2]
    assert submit(s["a1"], s, q1, "A 答第 1 題").status_code == 201
    assert submit(s["b1"], s, q2, "B 答第 2 題").status_code == 201
    teacher_view = s["teacher"].get(f"/api/teacher/activities/{s['id']}/snapshot").json()
    by_id = {q["id"]: q for q in teacher_view["questions"]}
    assert by_id[q1["id"]]["submissions"][0]["rank"] == 1
    assert by_id[q2["id"]]["submissions"][0]["rank"] == 1


# QF-M03-02 ---------------------------------------------------------------

@qf("QF-M03-02")
def test_submission_before_start_is_rejected_for_any_question(clients, session):
    s = scenario(clients, start=False)
    response = s["a1"].post(
        f"/api/activities/{s['id']}/questions/{uuid.uuid4()}/submissions",
        json={"requestId": "r1", "mappingVersionId": str(uuid.uuid4()), "answers": [{"partId": str(uuid.uuid4()), "text": "x"}]},
    )
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "NOT_STARTED"
    assert table_count(session, "submissions") == 0


@qf("QF-M03-02")
def test_submission_without_a_member_session_is_rejected(clients, session):
    s = scenario(clients)
    assert submit(clients("stranger"), s, s["questions"][0], "x").status_code == 401
    assert submit(s["teacher"], s, s["questions"][0], "x").status_code == 401
    assert table_count(session, "submissions") == 0


@qf("QF-M03-02")
def test_member_cannot_submit_to_another_activity(clients, session):
    s = scenario(clients)
    other = scenario(clients, teacher_name="teacher", a1="x1", a2="x2", b1="x3")
    response = s["a1"].post(
        f"/api/activities/{other['id']}/questions/{other['questions'][0]['id']}/submissions",
        json=answer_body(other, other["questions"][0], "x"),
    )
    assert response.status_code == 404
    assert table_count(session, "submissions") == 0


@qf("QF-M03-02")
@pytest.mark.parametrize("text", ["", " ", "\n\t", "　 ﻿", "   "])
def test_blank_answers_are_rejected_and_take_no_place(clients, session, text):
    s = scenario(clients)
    response = submit(s["a1"], s, s["questions"][0], text)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "INCOMPLETE_ANSWER"
    assert table_count(session, "submissions") == 0
    session.expire_all()
    assert session.execute(select(Activity.event_seq)).scalar() == 0


@qf("QF-M03-02")
def test_zero_width_space_is_not_blank(clients):
    s = scenario(clients)
    assert submit(s["a1"], s, s["questions"][0], "​").status_code == 201


@qf("QF-M03-02")
def test_group_cannot_be_chosen_in_the_body(clients, session):
    s = scenario(clients)
    question = s["questions"][0]
    body = {**answer_body(s, question, "x"), "groupId": s["groups"][1]["id"]}
    response = s["a1"].post(f"/api/activities/{s['id']}/questions/{question['id']}/submissions", json=body)
    assert response.status_code == 422
    assert table_count(session, "submissions") == 0


@qf("QF-M03-02")
@pytest.mark.parametrize("length, status", [(2000, 201), (2001, 422)])
def test_answer_length_boundary_counts_code_points(clients, length, status):
    s = scenario(clients)
    assert submit(s["a1"], s, s["questions"][0], "😀" * length).status_code == status


@qf("QF-M03-02")
@pytest.mark.parametrize("text", ["a\x00b", "a\x01b", "a\x0bb"])
def test_control_characters_the_workbook_cannot_hold_are_rejected(clients, session, text):
    s = scenario(clients)
    assert submit(s["a1"], s, s["questions"][0], text).status_code == 422
    assert table_count(session, "submissions") == 0


@qf("QF-M03-02")
def test_part_set_must_be_exact(clients, session):
    s = scenario(clients)
    question = s["questions"][0]
    path = f"/api/activities/{s['id']}/questions/{question['id']}/submissions"
    base = {"requestId": "r", "mappingVersionId": s["mappingVersionId"]}
    assert s["a1"].post(path, json={**base, "answers": []}).status_code == 422
    other_part = s["questions"][1]["parts"][0]["id"]
    assert s["a1"].post(path, json={**base, "requestId": "r2", "answers": [{"partId": other_part, "text": "x"}]}).status_code == 422
    assert table_count(session, "submissions") == 0


@qf("QF-M03-02")
def test_wrong_mapping_version_is_rejected(clients, session):
    s = scenario(clients)
    question = s["questions"][0]
    body = {**answer_body(s, question, "x"), "mappingVersionId": str(uuid.uuid4())}
    response = s["a1"].post(f"/api/activities/{s['id']}/questions/{question['id']}/submissions", json=body)
    assert response.status_code == 409
    assert table_count(session, "submissions") == 0


# QF-M03-04 ---------------------------------------------------------------

@qf("QF-M03-04")
def test_same_group_racing_on_one_question_gets_exactly_one_submission(clients, session):
    s = scenario(clients, questions=10)
    for question in s["questions"]:
        results = race(
            lambda q=question: submit(s["a1"], s, q, "A1 的答案"),
            lambda q=question: submit(s["a2"], s, q, "A2 的答案"),
        )
        codes = sorted(r.status_code for r in results)
        assert codes == [201, 409]
        rows = rows_for(session, question["id"])
        assert len(rows) == 1
        answers = session.execute(select(SubmissionAnswer).where(SubmissionAnswer.submission_id == rows[0].id)).scalars().all()
        assert len(answers) == 1
        winner = next(r for r in results if r.status_code == 201).json()["answers"][0]["text"]
        assert answers[0].answer_text == winner


# QF-M03-05 ---------------------------------------------------------------

@qf("QF-M03-05")
def test_different_groups_get_unique_ranks_and_late_groups_can_still_answer(clients):
    s = scenario(clients, groups=3)
    question = s["questions"][0]
    c1 = member_of(clients, s, "c1", 2)
    results = race(lambda: submit(s["a1"], s, question, "A"), lambda: submit(s["b1"], s, question, "B"))
    assert [r.status_code for r in results] == [201, 201]
    assert submit(c1, s, question, "C").status_code == 201
    view = s["teacher"].get(f"/api/teacher/activities/{s['id']}/snapshot").json()
    submissions = next(q for q in view["questions"] if q["id"] == question["id"])["submissions"]
    assert [x["rank"] for x in submissions] == [1, 2, 3]
    assert [x["winner"] for x in submissions] == [True, False, False]
    assert submissions[2]["groupName"] == "第 3 組"
    assert len({x["acceptedEventSeq"] for x in submissions}) == 3


@qf("QF-M03-05")
def test_ranks_ignore_sequence_gaps_from_other_questions(clients):
    s = scenario(clients)
    q1, q2 = s["questions"][:2]
    submit(s["a1"], s, q1, "A")
    submit(s["a1"], s, q2, "A")
    submit(s["b1"], s, q2, "B")
    submit(s["b1"], s, q1, "B")
    view = s["teacher"].get(f"/api/teacher/activities/{s['id']}/snapshot").json()
    by_id = {q["id"]: q for q in view["questions"]}
    assert [x["rank"] for x in by_id[q1["id"]]["submissions"]] == [1, 2]
    assert [x["rank"] for x in by_id[q2["id"]]["submissions"]] == [1, 2]


# QF-M03-06 ---------------------------------------------------------------

@qf("QF-M03-06")
@qf("QF-S01")
def test_blank_then_valid_then_change_keeps_the_first_valid_answer(clients, session):
    s = scenario(clients)
    question = s["questions"][0]
    assert submit(s["a1"], s, question, "   ", request_id="r1").status_code == 422
    first = submit(s["a1"], s, question, "  第一次\n", request_id="r2")
    assert first.status_code == 201
    second = submit(s["a1"], s, question, "改答案", request_id="r3")
    assert second.status_code == 409
    assert second.json()["error"]["code"] == "ALREADY_SUBMITTED"
    assert second.json()["error"]["details"]["receiptId"] == first.json()["receiptId"]
    session.expire_all()
    assert session.execute(select(SubmissionAnswer.answer_text)).scalars().all() == ["  第一次\n"]


@qf("QF-S02")
def test_invalid_request_can_be_fixed_and_a_new_identity_cannot_overwrite(clients, session):
    s = scenario(clients)
    question = s["questions"][0]
    assert submit(s["a1"], s, question, " ").status_code == 422
    assert submit(s["a1"], s, question, "修正後").status_code == 201
    late = member_of(clients, s, "a3", 0)
    assert submit(late, s, question, "換裝置改答案").status_code == 409
    session.expire_all()
    assert session.execute(select(SubmissionAnswer.answer_text)).scalars().all() == ["修正後"]


@qf("SK-IDEM01")
def test_same_request_id_replays_the_original_receipt(clients, session):
    s = scenario(clients)
    question = s["questions"][0]
    first = submit(s["a1"], s, question, "答案", request_id="same")
    replay = submit(s["a2"], s, question, "答案", request_id="same")
    assert first.status_code == 201 and replay.status_code == 200
    assert replay.json()["receiptId"] == first.json()["receiptId"]
    assert table_count(session, "submissions") == 1


@qf("SK-IDEM01")
def test_same_request_id_with_different_content_is_a_conflict(clients, session):
    s = scenario(clients)
    q1, q2 = s["questions"][:2]
    submit(s["a1"], s, q1, "答案", request_id="same")
    changed = submit(s["a1"], s, q1, "另一個答案", request_id="same")
    assert changed.status_code == 409 and changed.json()["error"]["code"] == "REQUEST_ID_CONFLICT"
    other_question = submit(s["a1"], s, q2, "答案", request_id="same")
    assert other_question.status_code == 409 and other_question.json()["error"]["code"] == "REQUEST_ID_CONFLICT"
    assert table_count(session, "submissions") == 1


@qf("SK-IDEM01")
def test_replay_after_end_confirms_without_accepting_again(clients, session):
    s = scenario(clients)
    question = s["questions"][0]
    first = submit(s["a1"], s, question, "答案", request_id="same")
    end(s)
    replay = submit(s["a1"], s, question, "答案", request_id="same")
    assert replay.status_code == 200 and replay.json()["receiptId"] == first.json()["receiptId"]
    new = submit(s["a1"], s, s["questions"][1], "新答案", request_id="other")
    assert new.status_code == 409 and new.json()["error"]["code"] == "ACTIVITY_ENDED"
    assert table_count(session, "submissions") == 1


@qf("SK-IDEM01")
def test_request_ids_are_scoped_to_the_group(clients):
    s = scenario(clients)
    question = s["questions"][0]
    assert submit(s["a1"], s, question, "A", request_id="same").status_code == 201
    assert submit(s["b1"], s, question, "B", request_id="same").status_code == 201


def test_receipt_reveals_no_rank_or_global_sequence(clients):
    s = scenario(clients)
    body = submit(s["a1"], s, s["questions"][0], "答案").json()
    assert set(body) == {"status", "receiptId", "requestId", "questionId", "answers"}
    assert body["status"] == "accepted"


# QF-M03-07 ---------------------------------------------------------------

@qf("QF-M03-07")
def test_submission_racing_with_end_has_one_clear_order(clients, session):
    s = scenario(clients, questions=10)
    results = race(
        *[lambda q=q: submit(s["a1"], s, q, "答案") for q in s["questions"]],
        lambda: end(s),
    )
    responses, ended = results[:-1], results[-1]
    assert ended.status_code == 200
    session.expire_all()
    activity = session.execute(select(Activity)).scalars().one()
    accepted = session.execute(select(Submission)).scalars().all()
    assert activity.state == "ENDED"
    assert all(row.accepted_event_seq < activity.ended_event_seq for row in accepted)
    assert sum(r.status_code == 201 for r in responses) == len(accepted)
    assert all(r.status_code in (201, 409) for r in responses)


@qf("QF-M03-07")
def test_end_first_blocks_a_submission_waiting_on_the_lock(app, clients, session):
    s = scenario(clients)
    gate = Gate()
    app.state.hooks["before_submission_lock"] = gate.pause
    outcome = {}

    def submitter():
        outcome["response"] = submit(s["a1"], s, s["questions"][0], "答案")

    thread = threading.Thread(target=submitter)
    thread.start()
    gate.wait_until_paused()
    app.state.hooks.clear()
    assert end(s).status_code == 200
    gate.release()
    thread.join(30)
    assert outcome["response"].status_code == 409
    assert outcome["response"].json()["error"]["code"] == "ACTIVITY_ENDED"
    assert table_count(session, "submissions") == 0


@qf("QF-M03-07")
def test_submission_committed_before_end_is_included(clients, session):
    s = scenario(clients)
    assert submit(s["a1"], s, s["questions"][0], "答案").status_code == 201
    assert end(s).status_code == 200
    session.expire_all()
    activity = session.execute(select(Activity)).scalars().one()
    assert session.execute(select(Submission.accepted_event_seq)).scalar() < activity.ended_event_seq


# Reconnect and late joining (feature 001 cases that needed submissions) ---

@qf("QF-M01-06")
def test_rejoining_does_not_give_back_the_first_submission(clients):
    s = scenario(clients)
    question = s["questions"][0]
    assert submit(s["a1"], s, question, "原答案").status_code == 201
    again = member_of(clients, s, "a1", 0)
    snapshot = again.get(f"/api/activities/{s['id']}/self").json()
    assert snapshot["ownSubmissions"][0]["answers"][0]["text"] == "原答案"
    assert submit(again, s, question, "新答案").status_code == 409


@qf("QF-M01-07")
def test_late_member_inherits_the_group_submission_state(clients):
    s = scenario(clients)
    question = s["questions"][0]
    submit(s["a1"], s, question, "組員的答案")
    late = member_of(clients, s, "late", 0)
    snapshot = late.get(f"/api/activities/{s['id']}/self").json()
    assert [x["questionId"] for x in snapshot["ownSubmissions"]] == [question["id"]]
    assert submit(late, s, question, "我的答案").status_code == 409


@qf("QF-M04-04")
def test_lost_response_leaves_one_submission_and_can_be_found_again(clients, session):
    s = scenario(clients)
    question = s["questions"][0]
    drop_next_response(s["a1"])
    with pytest.raises(ResponseLost):
        submit(s["a1"], s, question, "答案", request_id="lost")
    snapshot = s["a1"].get(f"/api/activities/{s['id']}/self").json()
    assert snapshot["ownSubmissions"][0]["requestId"] == "lost"
    assert submit(s["a1"], s, question, "答案", request_id="lost").status_code == 200
    assert table_count(session, "submissions") == 1


# QF-M03-03: group questions (P1) --------------------------------------------

GROUP = "軟工期末專案_題組_範例.xlsx"


def group_scenario(clients) -> dict:
    return scenario(clients, workbook=fixture_workbook(GROUP).read_bytes())


@qf("QF-M03-03")
def test_group_template_gives_students_four_questions_with_their_parts(clients):
    s = group_scenario(clients)
    assert [(q["displayNumber"], [p["label"] for p in q["parts"]]) for q in s["questions"]] == [
        ("1", ["（1）", "（2）"]), ("2", ["（1）", "（2）"]), ("3", ["3"]), ("4", ["4"]),
    ]


@qf("QF-M03-03")
def test_group_missing_a_part_takes_no_place_and_the_complete_one_is_accepted_whole(clients, session):
    s = group_scenario(clients)
    question = s["questions"][0]
    partial = submit_parts(s["a1"], s, question, ["只有第一小題"])
    assert partial.status_code == 422
    assert partial.json()["error"]["code"] == "INVALID_PART_SET"
    assert table_count(session, "submissions") == 0 and table_count(session, "submission_answers") == 0
    session.expire_all()
    assert session.execute(select(Activity.event_seq)).scalar() == 0

    complete = submit_parts(s["b1"], s, question, ["B 一", "B 二"])
    assert complete.status_code == 201
    assert [a["text"] for a in complete.json()["answers"]] == ["B 一", "B 二"]
    late = submit_parts(s["a1"], s, question, ["A 一", "A 二"])
    assert late.status_code == 201
    view = s["teacher"].get(f"/api/teacher/activities/{s['id']}/snapshot").json()["questions"][0]
    assert [(x["groupName"], x["rank"]) for x in view["submissions"]] == [("第 2 組", 1), ("第 1 組", 2)]
    rows = rows_for(session, question["id"])
    assert len(rows) == 2
    assert table_count(session, "submission_answers") == 4


@qf("QF-M03-03")
@pytest.mark.parametrize("texts", [["有填", "  "], ["", "有填"]])
def test_group_with_a_blank_part_is_rejected_whole(clients, session, texts):
    s = group_scenario(clients)
    response = submit_parts(s["a1"], s, s["questions"][1], texts)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "INCOMPLETE_ANSWER"
    assert table_count(session, "submissions") == 0 and table_count(session, "submission_answers") == 0


@qf("QF-M03-03")
def test_group_parts_cannot_be_repeated_or_borrowed_from_another_question(clients, session):
    s = group_scenario(clients)
    q1, q2 = s["questions"][:2]
    base = {"requestId": str(uuid.uuid4()), "mappingVersionId": s["mappingVersionId"]}
    path = f"/api/activities/{s['id']}/questions/{q1['id']}/submissions"
    twice = [{"partId": q1["parts"][0]["id"], "text": "x"}, {"partId": q1["parts"][0]["id"], "text": "y"}]
    mixed = [{"partId": q1["parts"][0]["id"], "text": "x"}, {"partId": q2["parts"][1]["id"], "text": "y"}]
    for answers in (twice, mixed):
        response = s["a1"].post(path, json={**base, "answers": answers})
        assert response.status_code == 422
        assert response.json()["error"]["code"] == "INVALID_PART_SET"
    assert table_count(session, "submissions") == 0
