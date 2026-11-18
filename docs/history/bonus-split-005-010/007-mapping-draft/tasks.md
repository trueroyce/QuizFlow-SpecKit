# Tasks: 007-mapping-draft（BF-09）

**Input**: [spec.md](spec.md)、[plan.md](plan.md)。不改圖（理由見 plan）。

## Phase 1：User Story 1（BF-09）

- [X] T135 [BF-09]（依賴：F004_P0。）新增 `backend/tests/integration/test_mapping_draft.py` 並確認紅燈：匯入後 `savedAt` 存在；儲存校正後 `savedAt` 前進且新教師工作階段重開讀到修改後的答案格；未儲存的內容不會出現；版本衝突的儲存不改 `savedAt`。
- [X] T136 [BF-09]（依賴：T135。）實作 migration `0008_mapping_saved_at`、`MappingVersion.saved_at`、各儲存路徑更新時間、`preview().savedAt`，使 T135 轉綠且既有後端測試全過。
- [X] T137 [BF-09]（依賴：T136。）新增 `frontend/tests/mapping-draft.test.tsx` 並確認紅燈：無本機修改時 status 顯示「已儲存」與時間；修改一格後顯示「有未儲存變更」且沒有「已儲存」；儲存成功後回到「已儲存」。
- [X] T138 [BF-09]（依賴：T137。）在 `MappingPreview.tsx` 加入儲存狀態列，使 T137 轉綠且前端全部測試通過。

## Dependencies

T135 → T136 → T137 → T138。⑨ 的「下一輪草稿與上一輪結果隔離」驗收在 008。
