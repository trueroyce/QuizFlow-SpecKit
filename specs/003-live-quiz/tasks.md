# 003-live-quiz｜任務

所有任務尚未完成。保留全專案唯一 T 編號，不因拆資料夾重編；這裡只有本 feature 的任務正文。

讀 [spec](spec.md) → 三圖與 [plan](plan.md) → 本清單。`Fxxx_*` 是 [feature-map.json](../feature-map.json) 的前置 task 集合，不是另一次人工核准或已通過的測試。每項完成須對應 QF 實證；[共享任務](../_shared/tasks.md) 的基礎與交付檢查只執行一次。

- [x] T031 先在 `backend/tests/integration/test_submission.py` 寫本節全部QF-M03-xx對應測試與失敗訊號，依 `common/ACCEPTANCE.md` 逐項覆蓋；P1明列未啟用狀態。依賴：T006,T007,T010。

- [x] T032 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M03-01（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/submission.py; backend/app/models.py`。依賴：T031,F001_P0,F002_P0。完成證據：QF-M03-01及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T033 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M03-02（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/submission.py; backend/app/models.py`。依賴：T031,F001_P0,F002_P0。完成證據：QF-M03-02及必要回歸，結果記`docs/evidence/results.csv`。

- [ ] T034 [P1] 實現 v1.3/FR-M03-03（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/submission.py; backend/app/models.py`。依賴：T031,F001_P0,F002_P0。完成證據：QF-M03-03及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T035 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M03-04（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/submission.py; backend/app/models.py`。依賴：T031,F001_P0,F002_P0。完成證據：QF-M03-04及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T036 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M03-05（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/submission.py; backend/app/models.py`。依賴：T031,F001_P0,F002_P0。完成證據：QF-M03-05及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T037 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M03-06（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/submission.py; backend/app/models.py`。依賴：T031,F001_P0,F002_P0。完成證據：QF-M03-06及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T038 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M03-07（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/submission.py; backend/app/models.py`。依賴：T031,F001_P0,F002_P0。完成證據：QF-M03-07及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T039 先在 `backend/tests/integration/test_sync.py` 寫本節全部QF-M04-xx對應測試與失敗訊號，依 `common/ACCEPTANCE.md` 逐項覆蓋；P1明列未啟用狀態。依賴：T006,T007,T010。

- [x] T040 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M04-01（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/projection.py; frontend/src/state/sync.ts`。依賴：T039,F001_P0,F002_P0,F003_CORE。完成證據：QF-M04-01及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T041 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M04-02（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/projection.py; frontend/src/state/sync.ts`。依賴：T039,F001_P0,F002_P0,F003_CORE。完成證據：QF-M04-02及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T042 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M04-03（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/projection.py; frontend/src/state/sync.ts`。依賴：T039,F001_P0,F002_P0,F003_CORE。完成證據：QF-M04-03及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T043 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M04-04（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/projection.py; frontend/src/state/sync.ts`。依賴：T039,F001_P0,F002_P0,F003_CORE。完成證據：QF-M04-04及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T044 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M04-05（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/projection.py; frontend/src/state/sync.ts`。依賴：T039,F001_P0,F002_P0,F003_CORE。完成證據：QF-M04-05及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T045 先在 `tests/e2e/teacher.spec.ts` 寫全部 QF-M05-xx 測試 scaffold 與失敗訊號（QF-M05-04 由 004 的 T049 完成實作驗收），依 `common/ACCEPTANCE.md` 逐項覆蓋；P1明列未啟用狀態。依賴：T006,T007,T010。

- [x] T046 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M05-01（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx`。依賴：T045,F001_P0,F002_P0,F003_CORE。完成證據：QF-M05-01及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T047 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M05-02（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx`。依賴：T045,F001_P0,F002_P0,F003_CORE。完成證據：QF-M05-02及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T048 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M05-03（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx`。依賴：T045,F001_P0,F002_P0,F003_CORE。完成證據：QF-M05-03及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T050 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M05-05（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx`。依賴：T045,F001_P0,F002_P0,F003_CORE。完成證據：QF-M05-05及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T051 先在 `tests/e2e/student.spec.ts` 寫全部 QF-M06-xx 測試 scaffold 與失敗訊號（QF-M06-05 由 004 的 T056 完成實作驗收），依 `common/ACCEPTANCE.md` 逐項覆蓋；P1明列未啟用狀態。依賴：T006,T007,T010。

- [x] T052 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M06-01（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`frontend/src/pages/StudentPage.tsx; frontend/src/components/AnswerForm.tsx; backend/app/services/projection.py`。依賴：T051,F001_P0,F002_P0,F003_CORE。完成證據：QF-M06-01及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T053 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M06-02（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`frontend/src/pages/StudentPage.tsx; frontend/src/components/AnswerForm.tsx; backend/app/services/projection.py`。依賴：T051,F001_P0,F002_P0,F003_CORE。完成證據：QF-M06-02及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T054 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M06-03（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`frontend/src/pages/StudentPage.tsx; frontend/src/components/AnswerForm.tsx; backend/app/services/projection.py`。依賴：T051,F001_P0,F002_P0,F003_CORE。完成證據：QF-M06-03及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T055 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M06-04（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`frontend/src/pages/StudentPage.tsx; frontend/src/components/AnswerForm.tsx; backend/app/services/projection.py`。依賴：T051,F001_P0,F002_P0,F003_CORE。完成證據：QF-M06-04及必要回歸，結果記`docs/evidence/results.csv`。

## 本輪補充（依 plan，2026-11-06）

T 編號、標籤與依賴都未變；未核定的數值以 [SHARED-LIMITS](../../common/SHARED-LIMITS.md) 與 QF-S10 為準。

- 本輪不做：T034（P1 題組）。（2026-11-12 更新：使用者決定對齊 OpenSpec 組，T034 的程式與測試已加入，見 `docs/OPERATIONS-LOG.md` 2026-11-12 01:41、02:05；QF-M03-03 尚未在使用者本機執行並記入 `docs/evidence/results.csv`，所以 T034 仍未勾選。）
- T033：答案 1～2000 code points（待核定）。
- T040、T053：WAITING 只回階段與本組，不回傳題目；ACTIVE 才回題號，同號跨工作表時加工作表名稱（待核定）。
- T041：組員先送出時該題轉唯讀，提示「組員已送出」，未送出草稿可複製但不能送出（待核定）。
- T047：FR-M05-02 的同步狀態為活動階段、連線狀態、最後更新時間。
- T054：按一次就送出，送出中停用按鈕並顯示傳送狀態，Enter 只換行（待核定）。
- T055：直接呼叫 API 驗證 WAITING 無題目。
- T070（共用）記錄本機 p95 目標 ≤2 秒的實測值（待核定）。
