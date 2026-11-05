# 002-guided-notes｜任務

所有任務尚未完成。保留全專案唯一 T 編號，不因拆資料夾重編；這裡只有本 feature 的任務正文。

讀 [spec](spec.md) → 三圖與 [plan](plan.md) → 本清單。`Fxxx_*` 是 [feature-map.json](../feature-map.json) 的前置 task 集合，不是另一次人工核准或已通過的測試。每項完成須對應 QF 實證；[共享任務](../_shared/tasks.md) 的基礎與交付檢查只執行一次。

- [ ] T020 先在 `backend/tests/integration/test_mapping.py` 寫本節全部QF-M02-xx對應測試與失敗訊號，並建立架構測試 `backend/tests/unit/test_xlsx_isolation.py`（`backend/app/services/xlsx_adapter.py` 以外不得 import openpyxl），依 `common/ACCEPTANCE.md` 逐項覆蓋；P1明列未啟用狀態。依賴：T006,T007,T010,F001_P0。

- [ ] T021 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M02-01（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/mapping.py; backend/app/storage/workbooks.py; frontend/src/components/MappingPreview.tsx`。依賴：T020,T009。完成證據：QF-M02-01及必要回歸，結果記`docs/evidence/results.csv`。

- [ ] T022 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M02-02（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/mapping.py; backend/app/storage/workbooks.py; frontend/src/components/MappingPreview.tsx`。依賴：T020,T009。完成證據：QF-M02-02及必要回歸，結果記`docs/evidence/results.csv`。

- [ ] T023 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M02-03（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/mapping.py; backend/app/storage/workbooks.py; frontend/src/components/MappingPreview.tsx`。依賴：T020,T009。完成證據：QF-M02-03及必要回歸，結果記`docs/evidence/results.csv`。

- [ ] T024 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M02-04（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/mapping.py; backend/app/storage/workbooks.py; frontend/src/components/MappingPreview.tsx`。依賴：T020,T009。完成證據：QF-M02-04及必要回歸，結果記`docs/evidence/results.csv`。

- [ ] T025 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M02-05（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/mapping.py; backend/app/storage/workbooks.py; frontend/src/components/MappingPreview.tsx`。依賴：T020,T009。完成證據：QF-M02-05及必要回歸，結果記`docs/evidence/results.csv`。

- [ ] T026 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M02-06（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/mapping.py; backend/app/storage/workbooks.py; frontend/src/components/MappingPreview.tsx`。依賴：T020,T009。完成證據：QF-M02-06及必要回歸，結果記`docs/evidence/results.csv`。

- [ ] T027 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M02-07（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/mapping.py; backend/app/storage/workbooks.py; frontend/src/components/MappingPreview.tsx`。依賴：T020,T009。完成證據：QF-M02-07及必要回歸，結果記`docs/evidence/results.csv`。

- [ ] T028 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M02-08（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/mapping.py; backend/app/storage/workbooks.py; frontend/src/components/MappingPreview.tsx`。依賴：T020,T009。完成證據：QF-M02-08及必要回歸，結果記`docs/evidence/results.csv`。

- [ ] T029 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M02-09（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/mapping.py; backend/app/storage/workbooks.py; frontend/src/components/MappingPreview.tsx`。依賴：T020,T009。完成證據：QF-M02-09及必要回歸，結果記`docs/evidence/results.csv`。

- [ ] T030 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M02-10（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/mapping.py; backend/app/storage/workbooks.py; frontend/src/components/MappingPreview.tsx`。依賴：T020,T009。完成證據：QF-M02-10及必要回歸，結果記`docs/evidence/results.csv`。

- [ ] T065 在backend/tests/integration/test_sheets_url.py寫合法來源、權限不足、host/redirect/SSRF測試，再建backend/app/services/sheets_import.py接回MappingService；須採T077驗證的原生snapshot／completed copy契約，URL UI仍為P1；新增OAuth、服務帳號、token保存或持續存取須當次明確授權，現階段不建立。 依賴：F002_P0,T077。

## 本輪補充（依 plan，2026-11-06）

T 編號、標籤與依賴都未變；未核定的數值以 [SHARED-LIMITS](../../common/SHARED-LIMITS.md) 與 QF-S10 為準。

- 本輪只做 xlsx；T065（P1，依賴 T077）延後。
- T021～T030：xlsx 讀寫都放在 `backend/app/services/xlsx_adapter.py`，跨邊界只交換工作表識別、錨點格、合併範圍、儲存格預覽文字與答案文字。
- T021：P0 遇同一題多個答案格時標歧義並阻擋確認，提示「題組尚未支援」，不拆題；題數來自解析。官方範本人工 oracle 為單題 6 題／6 格、題組 4 題／6 格，不可寫進解析程式。
- T023：`（1）` 這類文字同列旁邊有空白格時判定為小題標記，沒有時標歧義；不寫死座標。
- T025：校正可改答案格、增刪題目，用下拉工作表加 A1 位址並預覽（待核定）。
- T026：公式、題目文字、小題標記拒絕；其他有文字格須確認「將被覆寫」（待核定）。
- T029：不支援物件匯入時列出並由教師確認；必要內容核對失敗不產出（待核定）。
- T030：檔案 ≤10 MiB、解壓 ≤50 MiB、≤50 題、≤100 格（待核定）；辨識不到題號時匯入失敗。
