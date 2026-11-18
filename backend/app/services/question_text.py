"""Bonus BF-01: the one rule for what question text a student sees. Used by the teacher's
preview and by the student snapshot, so the two cannot differ.

- Off (the default): nothing; students see numbers and part labels only, as before.
- Single question: its stem.
- Grouped question: each part's own source prompt; no invented common stem.
- Empty text is left out, so the student sees the number (or label) only.
"""
from __future__ import annotations

from typing import Any


def _clean(value: str | None) -> str | None:
    text = (value or "").strip()
    return text or None


def student_view(stem: str | None, prompts: list[str | None], show: bool) -> dict[str, Any]:
    grouped = len(prompts) > 1
    view: dict[str, Any] = {"text": None, "prompts": [None] * len(prompts), "sourcePrompts": [_clean(p) for p in prompts]}
    if not show:
        return view
    if grouped:
        view["prompts"] = [_clean(p) for p in prompts]
    else:
        view["text"] = _clean(stem)
    return view
