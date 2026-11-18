# Implementation Plan: 006-question-text（BF-01）

**Branch**: `work/claude-bonus-20261117` | **Date**: 2026-11-17 | **Spec**: [spec.md](spec.md)

## Summary

解析時多保存每個小題所在列的題目格文字；映射新增 `show_question_text`（預設 false）；確認映射時把題幹／小題提示複製到 questions／question_parts；學生快照只在設定開啟時附上非空文字。xlsx 讀取仍只在 `xlsx_adapter` 內（遵守 2026-11-06 的 adapter 隔離規則）。

## Technical Context

- 後端：migration `0007_question_text`：`mapping_versions.show_question_text BOOLEAN NOT NULL DEFAULT false`、`questions.question_text TEXT NULL`、`question_parts.prompt_text TEXT NULL`。
- `xlsx_adapter.ParsedPart.prompt_text`：同一題各列以 `_question_cell_in_row` 取文字。
- `mapping._document`：part 加 `promptText`；`preview()` 回傳 `showQuestionText`，每題加 `studentView`（學生會看到的內容，與學生端同一函式產生）。
- `PATCH mapping` 接受 `showQuestionText`：只改這個欄位時不重設 CONFIRMED、不改 revision 以外的資料；原生來源拒絕 true（422 `QUESTION_TEXT_UNSUPPORTED`）。
- `projection.question_views(..., show_text)`：開啟時單題加 `text`，題組各 part 加 `prompt`；空字串不加欄位。關閉時輸出與既有完全相同。
- 前端：`MappingPreview` 新增開關與預覽；`AnswerForm` 顯示 `text`／`prompt`。

## Constitution Check

| 原則 | 結果 |
|---|---|
| II 有效提交唯一權威：不碰提交、順位、匯出 | PASS（測試比對開關前後完成版相同） |
| III 最小暴露：只顯示來源題目文字，不顯示解答 | PASS |
| IV 動態映射：文字來自解析結果，不用固定座標；移位檔測試 | PASS |
| VII Diagram First：class.puml 加三個屬性 | 改圖；依使用者指示先略過人工看圖 |

## Diagram 影響

- `class.puml`：MappingVersion `show_question_text`、Question `question_text`、QuestionPart `prompt_text`，附註「預設關閉、隨映射凍結、不影響提交與匯出」。
- component／sequence：不變。

## Project Structure

```text
backend/migrations/versions/0007_question_text.py   新增
backend/app/models.py                                三個欄位
backend/app/services/xlsx_adapter.py                 prompt_text
backend/app/services/mapping.py                      document／preview／update／confirm
backend/app/services/projection.py                   question_views 顯示文字
backend/app/api/teacher.py                           MappingUpdate.showQuestionText
backend/tests/integration/test_question_text.py      新增
frontend/src/components/MappingPreview.tsx           開關與預覽
frontend/src/components/AnswerForm.tsx               顯示文字
frontend/tests/question-text.test.tsx                新增
```
