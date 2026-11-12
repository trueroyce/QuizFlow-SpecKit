"""Limits proposed in common/SHARED-LIMITS.md. This team's position until both teams approve them."""

MAX_WORKBOOK_BYTES = 10 * 1024 * 1024
MAX_EXPANDED_BYTES = 50 * 1024 * 1024
MAX_QUESTIONS = 50
MAX_ANSWER_CELLS = 100
MAX_ANSWER_CODE_POINTS = 2000
MAX_JSON_BODY_BYTES = 1024 * 1024
# Native Google Sheets only. Not in SHARED-LIMITS.md: these follow the values the OpenSpec
# team's code uses (20 tabs, 200,000 returned cells) so both products refuse the same files.
MAX_NATIVE_SHEETS = 20
MAX_NATIVE_CELLS = 200_000
