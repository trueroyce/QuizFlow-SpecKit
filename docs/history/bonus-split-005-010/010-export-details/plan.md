# Implementation Plan: 010-export-details（BF-02、BF-06）

**Branch**: `work/claude-bonus-20261117` | **Date**: 2026-11-17 | **Spec**: [spec.md](spec.md)

## Summary

- ② 只補正確性模式欄位：`csv_export.rows_of` 在 `results["mode"] == "CORRECTNESS"` 時改用表頭 `題號, 工作表, 小題, 組別, 原始順位, 判定, 本小題勝出, 答案`；速度模式表頭與內容不動。
- ⑥ 新增 `export.preview(db, activity, round)`：呼叫產生完成版的 `_winner_writes(db, activity, version_id)` 得到寫入集合，再用同一份 `_final_results` 計算題數／小題狀態，CSV 筆數用 `csv_export.rows_of`。API `GET /teacher/activities/{id}/export-preview?round=`。
- 前端 `ExportPanel` 在下載鍵旁顯示預估（元件掛載時讀取一次）。為了不改變既有測試鎖定的載入請求集合，預估放在 `<details>`「匯出前統計」，打開才讀取。

## Constitution Check

| 原則 | 結果 |
|---|---|
| II：預估與完成版同一函式，不另寫一套勝出邏輯 | PASS（測試核對三者相等） |
| V：先寫失敗測試 | PASS |
| VII Diagram First：component.puml 的 ExportService 註記 CSV 正確性欄位與 export preview（同一 write set） | 改圖；依使用者指示先略過人工看圖 |

## Project Structure

```text
backend/app/services/csv_export.py, export.py
backend/app/api/teacher.py
backend/tests/integration/test_export_details.py
frontend/src/components/Results.tsx（ExportPanel 預估）
frontend/tests/export-details.test.tsx
```
