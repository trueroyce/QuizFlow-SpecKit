# 004-results-export｜任務

所有任務尚未完成。保留全專案唯一 T 編號，不因拆資料夾重編；這裡只有本 feature 的任務正文。

讀 [spec](spec.md) → 三圖與 [plan](plan.md) → 本清單。`Fxxx_*` 是 [feature-map.json](../feature-map.json) 的前置 task 集合，不是另一次人工核准或已通過的測試。每項完成須對應 QF 實證；[共享任務](../_shared/tasks.md) 的基礎與交付檢查只執行一次。

執行順序依依賴，不依編號排序：先 T057，再 T058–061，然後 T049／T056；T062–064 是 P1。T045／T051 的紅測試 scaffold 可先存在，不表示結果功能已通過。

- [ ] T049 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M05-04（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx`。依賴：T045,F003_P0,F004_RESULTS_CORE。完成證據：QF-M05-04及必要回歸，結果記`docs/evidence/results.csv`。

- [ ] T056 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M06-05（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`frontend/src/pages/StudentPage.tsx; frontend/src/components/AnswerForm.tsx; backend/app/services/projection.py`。依賴：T051,F003_P0,F004_RESULTS_CORE。完成證據：QF-M06-05及必要回歸，結果記`docs/evidence/results.csv`。

- [ ] T057 先在 `backend/tests/integration/test_results_export.py` 寫本節全部QF-M07-xx對應測試與失敗訊號，依 `common/ACCEPTANCE.md` 逐項覆蓋；P1明列未啟用狀態。依賴：T006,T007,T010。

- [ ] T058 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M07-01（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/export.py; backend/app/services/projection.py; frontend/src/components/Results.tsx`。依賴：T057,F001_P0,F002_P0,F003_CORE。完成證據：QF-M07-01及必要回歸，結果記`docs/evidence/results.csv`。

- [ ] T059 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M07-02（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/export.py; backend/app/services/projection.py; frontend/src/components/Results.tsx`。依賴：T057,F001_P0,F002_P0,F003_CORE。完成證據：QF-M07-02及必要回歸，結果記`docs/evidence/results.csv`。

- [ ] T060 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M07-03（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/export.py; backend/app/services/projection.py; frontend/src/components/Results.tsx`。依賴：T057,F001_P0,F002_P0,F003_CORE。完成證據：QF-M07-03及必要回歸，結果記`docs/evidence/results.csv`。

- [ ] T061 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M07-04（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/export.py; backend/app/services/projection.py; frontend/src/components/Results.tsx`。依賴：T057,F001_P0,F002_P0,F003_CORE。完成證據：QF-M07-04及必要回歸，結果記`docs/evidence/results.csv`。

- [ ] T062 [P1] 實現 v1.3/FR-M07-05（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/export.py; backend/app/services/projection.py; frontend/src/components/Results.tsx`。依賴：T057,F001_P0,F002_P0,F003_CORE。完成證據：QF-M07-05及必要回歸，結果記`docs/evidence/results.csv`。

- [ ] T063 [P1] 實現 v1.3/FR-M07-06（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/export.py; backend/app/services/projection.py; frontend/src/components/Results.tsx`。依賴：T057,F001_P0,F002_P0,F003_CORE。完成證據：QF-M07-06及必要回歸，結果記`docs/evidence/results.csv`。

- [ ] T064 [P1] 實現 v1.3/FR-M07-07（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/export.py; backend/app/services/projection.py; frontend/src/components/Results.tsx`。依賴：T057,F001_P0,F002_P0,F003_CORE。完成證據：QF-M07-07及必要回歸，結果記`docs/evidence/results.csv`。
