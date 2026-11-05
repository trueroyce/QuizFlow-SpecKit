# 001-activity-access｜任務

所有任務尚未完成。保留全專案唯一 T 編號，不因拆資料夾重編；這裡只有本 feature 的任務正文。

讀 [spec](spec.md) → 三圖與 [plan](plan.md) → 本清單。`Fxxx_*` 是 [feature-map.json](../feature-map.json) 的前置 task 集合，不是另一次人工核准或已通過的測試。每項完成須對應 QF 實證；[共享任務](../_shared/tasks.md) 的基礎與交付檢查只執行一次。

- [ ] T011 先在 `backend/tests/integration/test_identity.py` 寫本節全部QF-M01-xx對應測試與失敗訊號，依 `common/ACCEPTANCE.md` 逐項覆蓋；P1明列未啟用狀態。依賴：T006,T007,T010。

- [ ] T012 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M01-01（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/auth.py; backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx; frontend/src/pages/StudentPage.tsx`。依賴：T011。完成證據：QF-M01-01及必要回歸，結果記`docs/evidence/results.csv`。

- [ ] T013 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M01-02（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/auth.py; backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx; frontend/src/pages/StudentPage.tsx`。依賴：T011。完成證據：QF-M01-02及必要回歸，結果記`docs/evidence/results.csv`。

- [ ] T014 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M01-03（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/auth.py; backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx; frontend/src/pages/StudentPage.tsx`。依賴：T011。完成證據：QF-M01-03及必要回歸，結果記`docs/evidence/results.csv`。

- [ ] T015 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M01-04（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/auth.py; backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx; frontend/src/pages/StudentPage.tsx`。依賴：T011。完成證據：QF-M01-04及必要回歸，結果記`docs/evidence/results.csv`。

- [ ] T016 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M01-05（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/auth.py; backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx; frontend/src/pages/StudentPage.tsx`。依賴：T011。完成證據：QF-M01-05及必要回歸，結果記`docs/evidence/results.csv`。

- [ ] T017 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M01-06（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/auth.py; backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx; frontend/src/pages/StudentPage.tsx`。依賴：T011。完成證據：QF-M01-06及必要回歸，結果記`docs/evidence/results.csv`。

- [ ] T018 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M01-07（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/auth.py; backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx; frontend/src/pages/StudentPage.tsx`。依賴：T011。完成證據：QF-M01-07及必要回歸，結果記`docs/evidence/results.csv`。

- [ ] T019 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M01-08（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/auth.py; backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx; frontend/src/pages/StudentPage.tsx`。依賴：T011。完成證據：QF-M01-08及必要回歸，結果記`docs/evidence/results.csv`。
