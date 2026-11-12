"""Sample guided-notes workbooks for demos and TA acceptance.

Copies of the two official templates kept in tests/fixtures/workbooks/ (same bytes;
tests/integration/test_samples.py checks the hashes). Product code reads them from
here, never from the test folder. They go through the same import path as an upload.
"""
from __future__ import annotations

from pathlib import Path

from app.errors import ApiError

FOLDER = Path(__file__).resolve().parent
SAMPLES = {
    "single": "軟工期末專案_單題_範例.xlsx",
    "grouped": "軟工期末專案_題組_範例.xlsx",
}


def sample(kind: str) -> tuple[str, bytes]:
    name = SAMPLES.get(kind)
    if name is None:
        raise ApiError(422, "INVALID_REQUEST", "範例只有 single（單題）與 grouped（題組）兩種。")
    try:
        return name, (FOLDER / name).read_bytes()
    except OSError as error:
        raise ApiError(503, "TEMPORARILY_UNAVAILABLE", "範例學習單檔案不存在，請確認安裝是否完整。", retryable=False) from error
