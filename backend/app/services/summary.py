"""Participation summary (FR-M07-06, shared P1): per group, how many questions it has a
valid submission for and how many of those it was the fastest on.

Counted from the same per-question rows the results page shows, so the two cannot
disagree. This is not an accuracy rate: QuizFlow never judges whether an answer is right.
"""
from __future__ import annotations

from typing import Any


def summarize(groups: list[tuple[str, str]], questions: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """`groups` is (id, name) in display order; every group appears, with 0 when it never submitted."""
    counts = {group_id: {"groupId": group_id, "groupName": name, "submitted": 0, "fastest": 0} for group_id, name in groups}
    for question in questions:
        for row in question["submissions"]:
            entry = counts.get(row["groupId"])
            if entry is None:
                continue
            entry["submitted"] += 1
            if row["winner"]:
                entry["fastest"] += 1
    return list(counts.values())
