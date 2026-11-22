# 001-activity-access｜任務

所有任務尚未完成。保留全專案唯一 T 編號，不因拆資料夾重編；這裡只有本 feature 的任務正文。

讀 [spec](spec.md) → 三圖與 [plan](plan.md) → 本清單。`Fxxx_*` 是 [feature-map.json](../feature-map.json) 的前置 task 集合，不是另一次人工核准或已通過的測試。每項完成須對應 QF 實證；[共享任務](../_shared/tasks.md) 的基礎與交付檢查只執行一次。

- [x] T011 先在 `backend/tests/integration/test_identity.py` 寫本節全部QF-M01-xx對應測試與失敗訊號，依 `common/ACCEPTANCE.md` 逐項覆蓋；P1明列未啟用狀態。依賴：T006,T007,T010。

- [x] T012 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M01-01（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/auth.py; backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx; frontend/src/pages/StudentPage.tsx`。依賴：T011。完成證據：QF-M01-01及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T013 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M01-02（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/auth.py; backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx; frontend/src/pages/StudentPage.tsx`。依賴：T011。完成證據：QF-M01-02及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T014 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M01-03（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/auth.py; backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx; frontend/src/pages/StudentPage.tsx`。依賴：T011。完成證據：QF-M01-03及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T015 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M01-04（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/auth.py; backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx; frontend/src/pages/StudentPage.tsx`。依賴：T011。完成證據：QF-M01-04及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T016 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M01-05（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/auth.py; backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx; frontend/src/pages/StudentPage.tsx`。依賴：T011。完成證據：QF-M01-05及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T017 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M01-06（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/auth.py; backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx; frontend/src/pages/StudentPage.tsx`。依賴：T011。完成證據：QF-M01-06及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T018 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M01-07（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/auth.py; backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx; frontend/src/pages/StudentPage.tsx`。依賴：T011。完成證據：QF-M01-07及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T019 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M01-08（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/auth.py; backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx; frontend/src/pages/StudentPage.tsx`。依賴：T011。完成證據：QF-M01-08及必要回歸，結果記`docs/evidence/results.csv`。

## 本輪補充（依 plan，2026-11-06）

2026-11-22：T011／T015 增補 `test_permission_edges.py` 的教師增量端點角色、擁有者、登出重播與逾時測試；實測記於 [證據](../../docs/permission-edge-tests.md)，不新增或重編全域 T ID。

T 編號、標籤與依賴都未變；未核定的數值以 [SHARED-LIMITS](../../common/SHARED-LIMITS.md) 與 QF-S10 為準。

- T012：組數只接受 2～20 的整數（待核定）；活動碼 6 碼、隨機不重複（待核定）；組別名稱「第 N 組」。
- T013：組別密碼 12 碼，字集為大寫英文與數字並排除 `0 O 1 I L`，輸入轉大寫並去前後空白（待核定）；以 `GET /api/join-options` 查清單選組。
- T015：單一教師身分；「其他教師的活動」用測試資料驗證被拒。
- T016：加入失敗 60 秒 10 次，測第 9／10／11 次與退避邊界（待核定）。
- T017：工作階段閒置 8 小時、最長 24 小時（待核定）。

## 九項增量（QF-B03；2026-11-17 由早期 005～010 拆分併入）

任務 ID 與正文沿用早期拆分（歷史紀錄見 [docs/history/bonus-split-005-010](../../docs/history/bonus-split-005-010/README.md)），只把依賴改為符合四 feature 相依順序。標籤 [BF-0n] 即手冊 QF-B0n。規格見本 feature [spec.md](spec.md)「九項增量」一節。


**來自 005-join-and-projection：**

- [X] T123 [BF-03] [BF-04]（依賴：F001_P0。）更新 `diagrams/component.puml`：新增 ProjectorUI、join link 與 redacted projection；以 `java -DPLANTUML_LIMIT_SIZE=16384 -jar ..\plantuml.jar "./diagrams/*.puml"` 重新產生 PNG，結果記入 `diagram-render-log.md`。
- [X] T124 [BF-03]（依賴：T123。）新增 `backend/tests/integration/test_join_projection.py` 的加入連結案例並確認紅燈：預設只有相對路徑、`url` 為 null；設定 `join_base_url` 後 `url` 為完整網址；教師以非 loopback Host 請求時用該 Host；連結不含組別與密碼；不存在的活動 404（本產品只有單一教師身分，沒有「其他教師」）；以連結活動碼加入時錯誤密碼被拒、正確才加入；允許來源含區網來源時 POST 通過。
- [X] T125 [BF-03]（依賴：T124。）實作 `backend/app/services/netinfo.py`、`Settings.join_base_url`、`GET /api/teacher/activities/{id}/join-link`、`run_local.py --lan`（綁 0.0.0.0、偵測私有 IPv4、加入允許來源），使 T124 轉綠。

## 收尾驗證增量（2026-11-20）
- QF-B03：以瀏覽器剪貼簿拒絕測試手動複製提示；實體手機掃碼另做實機核對。
