# Implementation Plan: 009-correctness-mode（BF-05、BF-07）

**Branch**: `work/claude-bonus-20261117` | **Date**: 2026-11-17 | **Spec**: [spec.md](spec.md)

## Summary

模式與公布時間放在 008 已建立的 `rounds`；新增 `answer_judgments`（提交×小題→對／錯）。新模組 `correctness.py` 是逐小題勝出的唯一計算處，結果頁、完成版、勝出次數、回顧表與 010 的匯出預估都呼叫它。速度模式的所有路徑不呼叫它，所以輸出不變。

## Technical Context

- migration `0010_answer_judgments`：`answer_judgments(submission_id, question_part_id, verdict CHECK IN ('CORRECT','WRONG'), judged_at)`，PK 兩欄，FK → `submission_answers(submission_id, question_part_id)`。
- `correctness.part_outcomes(db, activity_id, questions, ranked)` → 每題每小題 `{status: WINNER|NO_WINNER|UNDETERMINED|NO_SUBMISSION, winner}` 與每列每小題的 `verdict`。判定以 (question_id, group_id) 對回提交（同一題同組唯一）。
- API（教師、擁有者、活動列加鎖以和公布序列化）：
  - `PUT /teacher/activities/{id}/mode {mode}`：只在有可編輯的輪時。
  - `PUT /teacher/activities/{id}/judgments {questionId, groupId, partId, verdict: CORRECT|WRONG|null}`：目前輪、ENDED、CORRECTNESS、未公布。
  - `POST /teacher/activities/{id}/publish`：全部確定才成功，設 `published_at`。
  - `GET /teacher/activities/{id}/review?round=`：009d。
- 結果（正確性模式才加的鍵）：`mode`、`published`、每題 `parts[{partId,label,status,winner}]`、每列 `verdicts{partId: CORRECT|WRONG|null}`；摘要列加 `wins`。單題的 `winner` 取該小題勝出者；題組 `winner` 為 null（看小題）。
- 學生：正確性模式未公布時 `results` 回 403 `RESULTS_NOT_PUBLIC`（訊息「等待教師公布結果」），快照加 `awaitingPublication: true`；投影 `awaitingPublication`。
- 完成版：正確性模式需已公布（409 `NOT_PUBLISHED`）；寫入各小題勝出者答案。
- `mapping.preview` 加 `mode`（目前可編輯輪或顯示輪），讓設定區不必多一個請求。
- 前端：`MappingPreview` 模式選擇；`Results` 判定按鈕、小題狀態、公布；`Review`（`<details>` 開啟才讀取，避免既有載入請求集合改變）；學生頁等待公布。

## Constitution Check

| 原則 | 結果 |
|---|---|
| II 有效提交唯一權威：原始順位不變；判定是另一層、不改提交 | PASS |
| III 最小暴露：公布前學生拿不到任何勝出或判定 | PASS（測試） |
| V 測試先行：⑤⑦ 原例先寫成失敗測試 | PASS |
| VII Diagram First：class 新增 AnswerJudgment 並修改 SubmissionAnswer 附註；sequence 新增判定／公布段並修正「never mix groups」附註 | 改圖；依使用者指示先略過人工看圖 |

## 與 `common/` 差異

見 spec 開頭；記入 OPERATIONS-LOG 第 5 節。

## Project Structure

```text
backend/migrations/versions/0010_answer_judgments.py
backend/app/models.py                     AnswerJudgment
backend/app/services/correctness.py       新增（唯一勝出計算）
backend/app/services/{export,summary,projection,mapping,rounds}.py
backend/app/api/{teacher,member}.py
backend/tests/integration/test_correctness.py   009a～009d
frontend/src/components/{MappingPreview,Results,Review}.tsx, pages/StudentPage.tsx
frontend/tests/correctness.test.tsx
```
