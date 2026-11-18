# Tasks: 006-question-text（BF-01）

**Input**: [spec.md](spec.md)、[plan.md](plan.md)。
**Tests**: 先寫失敗測試再實作。

## Phase 1：Diagram First

- [X] T130 [BF-01]（依賴：F004_P0。）更新 `diagrams/class.puml`（MappingVersion.show_question_text、Question.question_text、QuestionPart.prompt_text 與附註），重新產生 PNG 並記入 `diagram-render-log.md`。

## Phase 2：User Story 1（BF-01）

- [X] T131 [BF-01]（依賴：T130。）新增 `backend/tests/integration/test_question_text.py` 並確認紅燈：新匯入預設關閉；關閉時學生題目回應鍵集合與既有相同；開啟後單題有 `text`、題組無共同 `text` 但各小題有 `prompt`；空題幹退回題號；移位檔文字正確；切換不使 CONFIRMED 回到草稿；開賽後切換 409；原生來源不可開啟；開與關的完成版寫入集合相同；預覽 `studentView` 與學生端相同。
- [X] T132 [BF-01]（依賴：T131。）實作 migration `0007_question_text`、`xlsx_adapter` 小題提示、`mapping` 文件／預覽／更新／確認、`projection.question_views` 與 `MappingUpdate.showQuestionText`，使 T131 轉綠且既有後端測試全過。
- [X] T133 [BF-01]（依賴：T132。）新增 `frontend/tests/question-text.test.tsx` 並確認紅燈：映射預覽有「學生端顯示題目文字」開關、預設未勾、勾選送出 `showQuestionText`、開啟時顯示學生端預覽；已凍結時開關停用；學生作答卡顯示題幹與小題提示，沒有文字時只顯示題號。
- [X] T134 [BF-01]（依賴：T133。）實作 `MappingPreview.tsx` 開關與預覽、`AnswerForm.tsx` 顯示，使 T133 轉綠且前端全部測試通過。

## Dependencies

T130 → T131 → T132 → T133 → T134。
