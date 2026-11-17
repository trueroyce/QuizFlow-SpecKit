# Implementation Plan: 008-rounds（BF-08，含 BF-09 跨輪隔離）

**Branch**: `work/claude-bonus-20261117` | **Date**: 2026-11-17 | **Spec**: [spec.md](spec.md)

## Summary

新增 `rounds` 表與 `activities.current_round`；`mapping_versions`、`submissions`、`export_artifacts` 加 `round_number`（預設 1），並以複合外鍵 `(activity_id, round_number, mapping_version_id)` 保證提交與匯出的輪次等於其映射版本的輪次。活動列仍是「目前輪」的即時狀態與唯一的序列化鎖，所以既有提交／結束／加入的交易與測試不變。準備下一輪時新建一個 WAITING 的輪，只有它的映射可編輯；「開始下一輪」在同一活動鎖內切換。

## Technical Context

- migration `0009_rounds`：
  - `rounds(activity_id FK, number, mode TEXT DEFAULT 'SPEED' CHECK IN ('SPEED','CORRECTNESS'), published_at TIMESTAMPTZ NULL, created_at)`，PK `(activity_id, number)`，`number >= 1`。
  - `activities.current_round INT NOT NULL DEFAULT 1`。
  - `mapping_versions.round_number INT NOT NULL DEFAULT 1`＋UNIQUE `(activity_id, round_number, id)`。
  - `submissions.round_number`、`export_artifacts.round_number`：`INT NOT NULL DEFAULT 1`＋FK `(activity_id, round_number, mapping_version_id)` → `mapping_versions(activity_id, round_number, id)`。
  - 回填：每個既有活動插入第 1 輪（SPEED）。
- 為何用預設 1 而非 NOT NULL 無預設：既有測試直接建立模型列（不經 API），預設值讓「只有單輪」的資料自動正確；應用程式新輪一律明確寫入輪次。`mapping_versions → rounds` 不加外鍵（同理），由 `rounds.ensure_round()` 在建立活動與準備下一輪時建立輪次列。
- 新模組 `app/services/rounds.py`：`editable_round`、`prepare_next`、`frozen_version_id`、`require_round_readable`、`round_info`、`ensure_round`、`round_settings`。
- 改動：
  - `mapping`：`_require_waiting(activity)` → `editable_round(db, activity)`；`latest_version(db, activity_id, round_number=None)` 預設看「可編輯的輪，否則目前輪」；`import_workbook`／原生匯入寫入輪次；`start_activity` 支援從 ENDED＋準備中輪開始下一輪（同一鎖內：current_round+1、ACTIVE、ended_event_seq=NULL、凍結新映射）。
  - `submission.submit`：寫入 `round_number = activity.current_round`；版本不符既有拒絕（舊頁）。
  - `export`：`teacher_results(engine, activity_id, round)`、`_winner_writes(db, activity, version_id)`、`create_export(..., round)`；過去的輪一律已結束、可匯出。
  - `projection`：教師快照加 `round: {current, preparing, rounds:[{number, state, mode}]}`；學生快照只在第 2 輪起加 `round`（單輪回應鍵集合不變）；投影加 `round`。
  - API：`POST /teacher/activities/{id}/rounds`（準備下一輪）、`GET results?round=`、`GET results.csv?round=`、`POST exports {round?}`。
- 前端：`Monitor` ENDED 時顯示「準備下一輪」；`ActivityPanel` 依快照 `round.preparing` 顯示準備中的 `MappingPreview` 與說明；`Results`／`ExportPanel` 接受 `round`；`RoundHistory` 讓教師切換查看過去的輪；學生頁顯示第 N 輪、未送出文字只列目前輪。

## Constitution Check

| 原則 | 檢查 | 結果 |
|---|---|---|
| II 有效提交唯一權威 | 仍由活動列鎖序列化；`event_seq` 跨輪全域遞增（UNIQUE(activity, accepted_event_seq) 不變）；順位只在同一輪的題目內計算 | PASS |
| III 最小暴露 | 學生只看目前輪；準備中的輪對學生不可見 | PASS |
| IV 原件不可變 | 每輪各自的 workbook／映射／凍結版本 | PASS |
| VI 可恢復 | 準備中的輪可留著不開，不影響任何資料 | PASS |
| VII Diagram First | class.puml 新增 Round 與輪次欄位；sequence.puml 新增「準備／開始下一輪、舊頁拒絕」段 | 改圖；依使用者指示先略過人工看圖 |

**與 `common/` 差異**：§1「不重新開啟已結束活動」——已結束的輪不重開；新一輪是新資料。記入 OPERATIONS-LOG 第 5 節。

## Diagram 影響

- class：`Round {activity_id, number, mode, published_at}`；Activity `current_round`；MappingVersion／Submission／ExportArtifact `round_number`；關聯 Activity 1—1..* Round、Round 1—0..* MappingVersion。
- sequence：新段「Next round（BF-08）」：ENDED → prepare → import/confirm（學生仍讀上一輪）→ start next（同一 FOR UPDATE）→ 舊頁提交 MAPPING_FROZEN、無序號。

## Project Structure

```text
backend/migrations/versions/0009_rounds.py      新增
backend/app/models.py                            Round、current_round、round_number
backend/app/services/rounds.py                   新增
backend/app/services/{mapping,submission,export,projection,native_sheets,activity}.py
backend/app/api/teacher.py, member.py
backend/tests/integration/test_rounds.py         新增
frontend/src/components/{Monitor,Results,RoundHistory}.tsx
frontend/src/pages/{TeacherPage,StudentPage}.tsx
frontend/tests/rounds.test.tsx                   新增
```
