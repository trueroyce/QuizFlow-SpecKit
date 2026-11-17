# Implementation Plan: 007-mapping-draft（BF-09）

**Branch**: `work/claude-bonus-20261117` | **Date**: 2026-11-17 | **Spec**: [spec.md](spec.md)

## Summary

只補兩個缺口：伺服器記錄最後儲存時間 `saved_at`，預覽回應加 `savedAt`；前端在沒有本機修改時顯示「已儲存（時間）」。另以自動測試守住既有的「重開續做」。

## Technical Context

- migration `0008_mapping_saved_at`：`mapping_versions.saved_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp()`；既有資料以 `created_at` 回填。
- `mapping.import_workbook`／`update_mapping`／`confirm_mapping` 與原生來源匯入在成功寫入時更新 `saved_at`（使用 `clock_timestamp()` 由資料庫決定）。
- `preview()` 回傳 `savedAt`（ISO 8601）。
- 前端 `MappingPreview` 新增 `role="status"` 的儲存狀態列。

## Constitution Check

| 原則 | 結果 |
|---|---|
| II／IV：不改映射規則、凍結與提交 | PASS |
| V 測試先行 | 先寫「重開續做」與 `savedAt`、「已儲存」狀態測試 | PASS |
| VII Diagram First | **不改圖**：class.puml 已有 MappingVersion 的 DRAFT 狀態與草稿概念；`saved_at` 是稽核用時間戳，不改關係、交易或流程 | 記錄理由後繼續 |

## Project Structure

```text
backend/migrations/versions/0008_mapping_saved_at.py   新增
backend/app/models.py                                   saved_at
backend/app/services/mapping.py, native_sheets.py       更新 saved_at、preview.savedAt
backend/tests/integration/test_mapping_draft.py         新增
frontend/src/components/MappingPreview.tsx              儲存狀態列
frontend/tests/mapping-draft.test.tsx                   新增
```
