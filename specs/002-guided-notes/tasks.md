# 002-guided-notes｜任務

所有任務尚未完成。保留全專案唯一 T 編號，不因拆資料夾重編；這裡只有本 feature 的任務正文。

讀 [spec](spec.md) → 三圖與 [plan](plan.md) → 本清單。`Fxxx_*` 是 [feature-map.json](../feature-map.json) 的前置 task 集合，不是另一次人工核准或已通過的測試。每項完成須對應 QF 實證；[共享任務](../_shared/tasks.md) 的基礎與交付檢查只執行一次。

- [ ] T020 先在 `backend/tests/integration/test_mapping.py` 寫本節全部QF-M02-xx對應測試與失敗訊號，依 `common/ACCEPTANCE.md` 逐項覆蓋；P1明列未啟用狀態。依賴：T006,T007,T010,F001_P0。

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
