# 002-guided-notes｜任務

所有任務尚未完成。保留全專案唯一 T 編號，不因拆資料夾重編；這裡只有本 feature 的任務正文。

讀 [spec](spec.md) → 三圖與 [plan](plan.md) → 本清單。`Fxxx_*` 是 [feature-map.json](../feature-map.json) 的前置 task 集合，不是另一次人工核准或已通過的測試。每項完成須對應 QF 實證；[共享任務](../_shared/tasks.md) 的基礎與交付檢查只執行一次。

- [x] T020 先在 `backend/tests/integration/test_mapping.py` 寫本節全部QF-M02-xx對應測試與失敗訊號，並建立架構測試 `backend/tests/unit/test_xlsx_isolation.py`（`backend/app/services/xlsx_adapter.py` 以外不得 import openpyxl），依 `common/ACCEPTANCE.md` 逐項覆蓋；P1明列未啟用狀態。依賴：T006,T007,T010,F001_P0。

- [x] T021 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M02-01（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/mapping.py; backend/app/storage/workbooks.py; frontend/src/components/MappingPreview.tsx`。依賴：T020,T009。完成證據：QF-M02-01及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T022 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M02-02（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/mapping.py; backend/app/storage/workbooks.py; frontend/src/components/MappingPreview.tsx`。依賴：T020,T009。完成證據：QF-M02-02及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T023 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M02-03（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/mapping.py; backend/app/storage/workbooks.py; frontend/src/components/MappingPreview.tsx`。依賴：T020,T009。完成證據：QF-M02-03及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T024 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M02-04（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/mapping.py; backend/app/storage/workbooks.py; frontend/src/components/MappingPreview.tsx`。依賴：T020,T009。完成證據：QF-M02-04及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T025 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M02-05（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/mapping.py; backend/app/storage/workbooks.py; frontend/src/components/MappingPreview.tsx`。依賴：T020,T009。完成證據：QF-M02-05及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T026 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M02-06（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/mapping.py; backend/app/storage/workbooks.py; frontend/src/components/MappingPreview.tsx`。依賴：T020,T009。完成證據：QF-M02-06及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T027 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M02-07（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/mapping.py; backend/app/storage/workbooks.py; frontend/src/components/MappingPreview.tsx`。依賴：T020,T009。完成證據：QF-M02-07及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T028 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M02-08（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/mapping.py; backend/app/storage/workbooks.py; frontend/src/components/MappingPreview.tsx`。依賴：T020,T009。完成證據：QF-M02-08及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T029 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M02-09（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/mapping.py; backend/app/storage/workbooks.py; frontend/src/components/MappingPreview.tsx`。依賴：T020,T009。完成證據：QF-M02-09及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T030 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M02-10（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/mapping.py; backend/app/storage/workbooks.py; frontend/src/components/MappingPreview.tsx`。依賴：T020,T009。完成證據：QF-M02-10及必要回歸，結果記`docs/evidence/results.csv`。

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

## 九項增量（QF-B01、QF-B09；2026-11-17 由早期 005～010 拆分併入）

任務 ID 與正文沿用早期拆分（歷史紀錄見 [docs/history/bonus-split-005-010](../../docs/history/bonus-split-005-010/README.md)），只把依賴改為符合四 feature 相依順序。標籤 [BF-0n] 即手冊 QF-B0n。規格見本 feature [spec.md](spec.md)「九項增量」一節。


**來自 006-question-text：**

- [X] T130 [BF-01]（依賴：F002_P0。）更新 `diagrams/class.puml`（MappingVersion.show_question_text、Question.question_text、QuestionPart.prompt_text 與附註），重新產生 PNG 並記入 `diagram-render-log.md`。
- [X] T131 [BF-01]（依賴：T130。）新增 `backend/tests/integration/test_question_text.py` 並確認紅燈：新匯入預設關閉；關閉時學生題目回應鍵集合與既有相同；開啟後單題有 `text`、題組無共同 `text` 但各小題有 `prompt`；空題幹退回題號；移位檔文字正確；切換不使 CONFIRMED 回到草稿；開賽後切換 409；原生來源不可開啟；開與關的完成版寫入集合相同；預覽 `studentView` 與學生端相同。
- [X] T132 [BF-01]（依賴：T131。）實作 migration `0007_question_text`、`xlsx_adapter` 小題提示、`mapping` 文件／預覽／更新／確認、`projection.question_views` 與 `MappingUpdate.showQuestionText`，使 T131 轉綠且既有後端測試全過。
- [X] T133 [BF-01]（依賴：T132。）新增 `frontend/tests/question-text.test.tsx` 並確認紅燈：映射預覽有「學生端顯示題目文字」開關、預設未勾、勾選送出 `showQuestionText`、開啟時顯示學生端預覽；已凍結時開關停用；學生作答卡顯示題幹與小題提示，沒有文字時只顯示題號。
- [X] T134 [BF-01]（依賴：T133。）實作 `MappingPreview.tsx` 開關與預覽、`AnswerForm.tsx` 顯示，使 T133 轉綠且前端全部測試通過。

**來自 007-mapping-draft：**

- [X] T135 [BF-09]（依賴：F002_P0。）新增 `backend/tests/integration/test_mapping_draft.py` 並確認紅燈：匯入後 `savedAt` 存在；儲存校正後 `savedAt` 前進且新教師工作階段重開讀到修改後的答案格；未儲存的內容不會出現；版本衝突的儲存不改 `savedAt`。
- [X] T136 [BF-09]（依賴：T135。）實作 migration `0008_mapping_saved_at`、`MappingVersion.saved_at`、各儲存路徑更新時間、`preview().savedAt`，使 T135 轉綠且既有後端測試全過。
- [X] T137 [BF-09]（依賴：T136。）新增 `frontend/tests/mapping-draft.test.tsx` 並確認紅燈：無本機修改時 status 顯示「已儲存」與時間；修改一格後顯示「有未儲存變更」且沒有「已儲存」；儲存成功後回到「已儲存」。
- [X] T138 [BF-09]（依賴：T137。）在 `MappingPreview.tsx` 加入儲存狀態列，使 T137 轉綠且前端全部測試通過。

### 2026-11-17 續作手冊補缺（QF-B 測試缺口與修正；依 analyze 2026-11-17 報告）

- [X] T166 [BF-09]（依賴：T138。）QF-B09 補測：`frontend/tests/mapping-draft.test.tsx`「a failed save never shows as saved」— 儲存失敗（503）時狀態維持「有未儲存變更」、不顯示「已儲存」、本機修改保留，再按儲存成功；`backend/tests/integration/test_mapping_draft.py::test_student_cannot_save_a_mapping`（學生 401）。兩者首次執行即綠（既有行為，本任務把它固定成測試，不改程式）。

### 2026-11-17 晚 Google Sheets 為主要來源（匯入端；寫回在 004）

- [X] T176 [GSW]（依賴：T138。）失敗測試（`test_native_sheets.py`）：帳號授權範圍不含寫入所需範圍時匯入回 403 `GOOGLE_SCOPE_INSUFFICIENT`、老師對原件沒有編輯權時回 403 `GOOGLE_NO_EDIT_PERMISSION`，兩者 Drive 複製請求數為 0、沒有 Workbook 列；確認紅燈。
- [X] T177 [GSW]（依賴：T176。）實作 `google_oauth.require_write_access`、`sheets_adapter.file_info` 取 `capabilities.canEdit`、`native_sheets.import_source` 在複製前檢查，使 T176 轉綠。
- [X] T178 [GSW]（依賴：T177。）前端：先寫失敗測試（`native-sheets.test.tsx`：Google 就緒時主要按鈕為「從 Google 試算表選取」、.xlsx 標「備用」、尚未連結帳號時提示先連結並保留 .xlsx 入口；`question-text.test.tsx`：原生來源顯示「Google Sheets 來源暫不支援顯示題目文字」），再改 `MappingPreview.tsx` 與 `TeacherPage.tsx` 步驟列文字。

### 2026-11-23 Google 來源題目文字（QF-B01）

- [X] T185 [BF-01]（依賴：T178。）後端：先寫失敗測試 `backend/tests/integration/test_native_question_text.py`（同一範本 .xlsx 與假 Google 抽出相同學生端題目文字、預設關閉且學生 API 不回傳、可開啟且不使映射回草稿、開賽後 409、空題幹退回題號、第 2 輪沿用），並把 `test_question_text.py` 的原生拒絕案例改為允許；確認紅燈（5 failed）後移除 `QUESTION_TEXT_UNSUPPORTED`、`import_source` 沿用上一輪設定，轉綠。
- [X] T186 [BF-01]（依賴：T185。）前端：先改 `frontend/tests/question-text.test.tsx`（原生來源開關可用、送出 PATCH、無「暫不支援」字樣；開賽後鎖定）確認紅燈，再改 `MappingPreview.QuestionTextSetting`，轉綠。

## 收尾驗證增量（2026-11-20）
- QF-B01／QF-B09：重現空題幹消失、答案誤取題文；驗證空題幹作答／回填、答案區與頁尾排除、官方題組與移位、草稿既有回歸。
