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

## UI 增量任務（2026-11-15，美工改版）

由 `/speckit-tasks` 產生：`& ./.specify/scripts/powershell/setup-tasks.ps1 -Json` 實際執行，回傳 FEATURE_DIR 與 tasks 範本（AVAILABLE_DOCS 為空，因本增量依 [plan](plan.md) 決定不產生 feature 層 research／data-model／contracts／quickstart）。依使用者要求保留上方全部任務正文與勾選狀態，只在此追加；範本的階段結構（基礎→各故事→收尾）對應如下，故事代號 US1～US4 即 [spec](spec.md)「UI 增量」的故事 UI-1～UI-4。新任務沿用全域唯一 T 編號，已同步 [feature-map.json](../feature-map.json)；依賴經 `F003_P0` 追溯到 T010，不依賴 004 任務。所有新任務尚未開始，結果一律 NOT_RUN。

範圍提醒：只改前端呈現；不得改後端、API、授權、答案與排名規則、47 FR、DEC、共享限制、P0／P1。若實作中發現需要新的元件、服務、狀態或介面（三圖範圍），停止並回報。

### 基礎（先寫失敗測試，再立設計基準）

- [X] T078 [UI-POLISH] 先在 `frontend/tests/ui-polish.test.tsx`（新檔）寫會失敗的呈現測試，涵蓋 UI-003-01～08：教師步驟標示依既有狀態推導，顯示五步（未選活動→1、無映射→2、`DRAFT`→3、`CONFIRMED` 且 `WAITING`→4、非 `WAITING`→5，載入中不標示，切換活動會重算）；每個狀態組合下目前步驟有 `aria-current="step"`，且該區主要按鈕標示一致（SC-UI-003-02；人是否看得懂記「未驗證」，不寫成斷言）；Google 區塊預設收合、標示「選用」、`notice`／`error` 在收合時可見、OAuth 回呼 `error` 時預設展開、展開後五個欄位與「儲存 Google 設定」按鈕存在；學生題號已提交時既有文字「（已提交）」仍在（不只顏色）；WAITING 不出現題號；題組小題標籤以 label 綁定輸入框；送出中／成功／失敗／組員已送出四種回饋有各自 className 與 status／alert 語意；同時斷言 API 請求網址與 payload 和改版前相同（UI-003-10）。依賴：F003_P0。
- [X] T085 [P] [UI-POLISH] 新增獨立合成 fixture `tests/e2e/ui-polish-50q.fixture.ts`（50 道非題組題＋1 道題組題，合成文字，不從官方 xlsx 導出，不改 `tests/fixtures/` 或既有 `tests/e2e/fixtures.ts`）與窄 Playwright 回歸 `tests/e2e/ui-polish-mobile.spec.ts`（新檔）：先唯讀 `frontend/src/api/client.ts` 確認學生端 API 路徑與回應形狀，以 `page.route` 回應 ACTIVE 快照；在 360×740 與 1280×800 各斷言 `.question-list` 高度 ≤ 視窗高 0.4（容差 1px）且 `scrollHeight > clientHeight`；在清單內捲到並點最後一題後，不捲動頁面即可讓該題送出按鈕 `toBeInViewport()`；題組題只斷言作答卡片頂端在第一個視窗內（SC-UI-003-07）。只用 `npx playwright test ui-polish-mobile.spec.ts` 執行，改版前先跑並記錄失敗。不改 `frontend/playwright.config.ts`、既有 E2E 檔與其斷言。依賴：F003_P0。
- [X] T079 [UI-POLISH] 在 `frontend/src/styles.css` 建立 plan「設計選項與決定」第 1 點的 CSS 變數（字級、間距、教師與學生主色、成功／警示／錯誤色組、focus 色），既有規則改用變數；修正對比不達 WCAG 2.1 AA 者（至少：組別橫幅漸層深色端、題號已提交底色與字色），每組色值以計算結果記入 `docs/OPERATIONS-LOG.md`；保留既有 `prefers-reduced-motion` 全域規則，本增量不新增動畫。依賴：T078。

### 故事 UI-1：教師步驟標示（P1，MVP）

- [X] T080 [UI-POLISH] [US1] 在 `frontend/src/pages/TeacherPage.tsx` 以有序清單呈現「1 建立活動、2 匯入 xlsx、3 預覽、校正並確認映射、4 開始、5 監控」並依 T078 規則標示目前步驟；`frontend/src/components/MappingPreview.tsx` 新增 `onStatus` callback（仿既有 `onSource`）回報 `null`／`DRAFT`／`CONFIRMED`，不新增 API 呼叫；區塊順序改為建立活動→活動清單→加入資訊→學習單與答案格／監控→Google；各區只留一個實心主按鈕，其餘既有按鈕用 `secondary`；不改 `frontend/src/components/Monitor.tsx`（004 主責，避免並行改同檔），監控區只吃 `styles.css` 通用樣式。按鈕文字與行為不變。獨立測試：只用教師帳號從建立活動走到開始，步驟標示正確移動。依賴：T078,T079。

### 故事 UI-2：Google 選用區塊收合（P1）

- [X] T081 [UI-POLISH] [US2] 在 `frontend/src/pages/TeacherPage.tsx` 的 `GoogleAccountPanel` 以原生 `<details>`／`<summary>` 包住既有內容；summary 為「Google Sheets 連結（選用）」加一行既有狀態文字；`notice` 與 `error` 移到 `<details>` 外；OAuth 回呼為 `error` 或 `unreadable` 時預設展開；內部表單、欄位、按鈕、請求、`onReady` 行為完全不改。獨立測試：未設定 Google 時第一個畫面看得到「建立活動」，鍵盤可展開並看到原表單。與 T080 同檔，不可平行。依賴：T080。

### 故事 UI-3：學生手機可讀性（P1）

- [ ] T082 [UI-POLISH] [US3] 在 `frontend/src/pages/StudentPage.tsx`、`frontend/src/components/AnswerForm.tsx` 與 `frontend/src/styles.css`：題號按鈕至少 44×44 px、格線最小寬 72px、已提交題沿用既有「（已提交）」文字只調色組（不重複加字）、目前題加粗並保留外框；`.question-list` 加 `max-height: 40vh; overflow-y: auto; overscroll-behavior: contain`，作答區緊接清單下方（純 CSS，不加排序、跳轉、自動捲動或 JS；不使用 sticky 送出列）；等待／連線中斷／已結束提示放在組別橫幅下方；小題標籤放大並以 `<label>` 綁定輸入框；四種送出回饋各用一種色組加文字前綴；長題號、長工作表名稱、長組名與 2000 字答案自動換行不撐破版面。送出、Enter 換行、唯讀與草稿行為不變；WAITING 仍不顯示題號。獨立測試：360×740 視窗完成選題、作答、送出；T085 由失敗轉通過。依賴：T078,T079,T085。

### 收尾：鍵盤、對比、減少動態與既有測試

- [ ] T083 [UI-POLISH] [US4] 只用鍵盤走過教師頁與學生頁，確認每個焦點可見、順序與閱讀順序一致，focus 外框對所有背景 ≥3:1；確認本增量無新動畫。更新 `frontend/tests/google-config.test.tsx`、`frontend/tests/native-sheets.test.tsx` 等受收合或順序影響的前端測試的**定位步驟**（例如先展開 summary），不得改期待結果、不得刪減既有測試案例或斷言；既有 `tests/e2e/` 三檔不修改。跑 `frontend` 的 `npm test` 與 `npm run build`，T078 由失敗轉通過；再跑 `npx playwright test ui-polish-mobile.spec.ts`，T085 通過；結果與命令記入 `docs/OPERATIONS-LOG.md`。依賴：T080,T081,T082。
- [X] T086 [UI-POLISH] 零變更守門：單條執行 `git diff --name-only 86033dc -- backend frontend/src/api frontend/src/state specs/_shared common diagrams tools tests/fixtures tests/e2e/fixtures.ts tests/e2e/student.spec.ts tests/e2e/teacher.spec.ts`，再單條執行 `git status --porcelain --` 加同一組路徑；兩者輸出皆須為空（SC-UI-003-06）。非空即停並回報，不得以還原他人檔案、修改 `tools/` 或 validator 湊空。命令與輸出記入 `docs/OPERATIONS-LOG.md`。依賴：T083。
- [X] T084 [UI-POLISH] 真 Chrome 人工驗收（003 部分；只記本輪實測，既有歷史條目含 QF-M03-03 不因本任務標為全 PASS）：先以實測核對官方題組範例 `tests/fixtures/workbooks/軟工期末專案_題組_範例.xlsx` 的 sha256 為 `e7e3435064d05f129fca9c30e2faaf8b318a47c27ab2e80e2af7be4bb7f66f7f`、`tests/fixtures/workbooks/variants/single_shifted.xlsx` 為 `89e547ae6fb8354d6e80ad95d5227bc4db886e5d1028400d5161a57d9a0bd343`，不符即停；以 Teacher／A1／A2／B1 四個隔離 Chrome 設定檔，分別用兩份檔案走完整 UI：匯入、預覽／校正、確認映射、開始、A 組與 B 組對同一題依序送出得到順位 1 與 2、題組缺一小題被拒且不占順位、組員已送出轉唯讀、教師監控；桌面 1280×800 與手機 360×740 截圖（不含組別密碼與工作階段資訊），逐張實際看圖並記錄觀察，結果記 `docs/OPERATIONS-LOG.md`，未執行者標 NOT_RUN。**003＋004 共同本輪驗收（004 任務補入後一起執行，本任務單獨完成不代表此項完成）：** 題組與 shifted 完整四 context 流程接續確認結束、下載完成版、以 openpyxl 逐格比對只有預期答案格變更、shifted 的 I8／I10 正確、舊 G5 與原檔不變。依賴：T086。
- [X] T087 [UI-POLISH] 本輪三圖↔碼↔測試核對：對本輪改動的前端檔逐一對照 `diagrams/component.puml`、`class.puml`、`sequence.puml`，確認未新增元件、服務、呼叫、狀態或介面；把 UI-003-01～10 與 SC-UI-003-01～07 各自對應到通過的測試（T078、T085）或人工檢查（T083、T084），未覆蓋者標 NOT_RUN；結果記入 `docs/OPERATIONS-LOG.md`。**不**完成 T072、不在 `docs/diagram-code-review.md` 簽核、不解決 sequence 圖未畫 xlsx 匯入的既有缺口（仍待組長決定）；若發現需改圖，停下回報。依賴：T084。

### 依賴與執行順序

- T078 → T079 → T080 → T081；T079、T085 → T082；T080、T081、T082 → T083 → T086 → T084 → T087。
- 可平行：T078 與 T085（不同新檔）；T080 與 T082（不同檔案；但兩者都可能改 `styles.css`，若同時進行須分段落編輯並由同一人合併）。`Monitor.tsx` 不在 003 範圍，不與 004 並行改。
- MVP：T078～T081（教師步驟標示與 Google 收合）即可獨立展示教師流程改善；T082 完成學生端。
- 跨 feature：結束／匯出／揭曉／結果的 UI 增量由 004 下一輪追加；題組／shifted 四 context＋下載比對是 003＋004 共同本輪驗收，T084 不宣稱單獨涵蓋。
- Stage 02 修正（`/speckit-tasks`，`setup-tasks.ps1 -Json` 再次實際執行成功）：依 01d analyze 修正 T078、T080、T082、T083、T084 正文，新增 T085～T087，並同步 [feature-map.json](../feature-map.json)。全部仍未開始，結果 NOT_RUN。
- 與 004 UI 增量的交叉說明（2026-11-15，Stage 03 追加；上方任務正文不改）：上方 T078／T080 的「非 `WAITING`→5」由 004 [T091](../004-results-export/tasks.md) 細分為 `ACTIVE`→5、`ENDED`→6（第 6 步「結束並下載完成版」），T091 會把 `frontend/tests/ui-polish.test.tsx` 的 `ENDED` 期待改為 6；實作 T080 時不必為 `ENDED` 另寫特例。T084 所述「003＋004 共同本輪驗收」由 004 [T096](../004-results-export/tasks.md) 執行；本輪三圖↔碼↔測試核對的 004 部分是 T097，和 T087 一起記錄。
- 實作進度（2026-11-15，Stage 04 `/speckit-implement`；細節見 `docs/OPERATIONS-LOG.md`）：T078～T080 已完成並勾選（`npm test` 14 檔 89 案通過、`npm run build` 成功）。T081、T082 的程式已改，但驗收條件裡的真瀏覽器鍵盤展開，以及 T085 由失敗轉為通過，都還沒有實際執行，所以不勾。T085 的兩個新檔已寫，未實跑（NOT_RUN）。T083 的鍵盤走查與人工檢查未做。T086 的正式守門依賴 T083，未執行；本輪只做了同一組路徑的 `git diff --name-only 86033dc`，輸出為空。T084、T087 等 004 完成後一起做。
- 驗收結果（2026-11-15，Stage 06；細節見 `docs/OPERATIONS-LOG.md` 與外部證據 `stage-06-acceptance-record.md`）：在 Playwright 驅動的本機 Google Chrome（headless）中執行 `npm.cmd --prefix frontend run e2e`，最終一輪 25/25 通過，其中包含既有 8 案。本輪勾選 T081～T087。
  - **T085 的流程偏差：** T085 寫在改版之後，所以「改版前先跑並記錄失敗」沒有做；本輪只能證明改版後通過。
  - **驗收中修了兩個真實缺陷：** 「目前題」的常駐外框蓋過鍵盤焦點色；監控狀態列的三段文字黏在一起。另外補上截圖遮罩：活動清單按鈕上的活動碼原本沒有遮。
  - **仍未自動驗證：** 教師端 360 寬從登入到「開始活動」各步的主要按鈕（SC-UI-003-01 只驗了 1280 寬）、題號按鈕至少 44×44（只看截圖）、reduced motion 下的實際動畫。
- **Stage 07 誠實收尾（同日，依外部獨立核對修正勾選；不改程式、不重跑）：**
  - **最終勾選：** T078～T081、T084～T087。
  - **改回未完成：** T082、T083。
  - **T082：** 已通過：
    - 50 題清單限高、內部捲動，送出鈕在第一個畫面（T085，360 與 1280）。
    - 360 寬可以選題、作答、送出（真流程 A1）。
    - 回饋樣式與小題標籤（vitest 與截圖）。
    - 未完成：題號按鈕「至少 44×44 px」沒有量測。
  - **T083：** 已通過：
    - 真 Chrome 用 Tab 走過教師首頁、映射預覽、結束畫面，以及學生作答頁與結束畫面，焦點色與順序都正確。
    - 「目前題」的焦點缺陷已修正。
    - Google details 可用鍵盤開合。
    - `npm test` 與 build 通過，T085 通過。
    - 未完成：進行中的監控（結束活動與確認框）沒有用鍵盤走過；focus 外框對所有背景的對比只有手算；reduced motion 下沒有動畫只靠 CSS 規則，沒有在瀏覽器驗證。
  - **T086：** 守門命令已實跑，輸出為空；它依賴的 T083 尚未完成。
  - **T084：** 003 這部分已完成；與 004 的共同驗收見 004 T096（PARTIAL）。
  - **T087：** 對照表中未覆蓋的項目已標 NOT_RUN：SC-UI-003-01 的 360 寬、44 px、reduced motion。

## 號誌視覺增量任務（2026-11-15，003 範圍；與 004 同一個改造）

由 `/speckit-tasks` 產生（args 存於外部證據 `11-tasks-args.txt`）。`setup-tasks.ps1 -Json` 實際只回傳 active 004 的 FEATURE_DIR，本段是依分工協調追加，不代表另外跑過一次命令。上方任務的正文與勾選都不改。

- **依據：** [spec](spec.md) 與 [plan](plan.md) 檔尾的「號誌視覺增量」，以及 [004 plan](../004-results-export/plan.md) 的主規劃。
- **故事代號：** US8 是故事 SIG-1（教師），US9 是故事 SIG-2（學生）。
- **編號：** 從全域 T098 接續，已同步 [feature-map.json](../feature-map.json)。
- **狀態：** 全部未開始，結果 NOT_RUN。

**範圍提醒：**
- 只改呈現，不改搶答、排名、回填、API、資料結構與權限。
- 原 70 案前端測試、既有三個 E2E 檔、`frontend/playwright.config.ts` 都不動。
- 守門路徑同 T086。
- 若實作中發現需要新元件、服務、狀態或介面，停下回報。

### 基礎（實作前先留下 before，並先寫失敗測試）

- [X] T098 [SIGNAL]（依賴：T087。）**在修改任何產品程式之前**，新增合成 fixture `tests/e2e/signal.fixture.ts`（25 個活動、20 組、8 題含 1 道 3 小題的題組、長答案、1 題無人提交；只用合成文字，不從官方 xlsx 導出）與截圖 spec `tests/e2e/signal-shots.spec.ts`。截圖 spec 以 `page.route` 回應合成資料，每種情境截一般版與灰階版（`page.addStyleTag` 對 `html` 加 `filter: grayscale(1)`）：
  - 教師 1920×1080：等待中（映射已確認）、作答中。
  - 結果頁 1280×800：已結束，按略過後把「逐題結果」捲到頂端。
  - 學生 320×640：題組可作答、題組已提交。

  其他要求：
  - 遮罩 `strong.code`、`td.code`、`.band-code`、活動清單按鈕、`input`、`textarea`。
  - 輸出寫到 repo 根的 `test-results/signal/<phase>/`（已被 .gitignore 涵蓋，也不在 Playwright 的 outputDir 之內）。`<phase>` 在 `before/` 不存在時取 `before`，否則取 `after`；已存在的 `before/` 永不覆寫。
  - spec 只做截圖與最基本的「頁面已載入」斷言，所以在舊版上也能跑完。
  - `after/` 每次執行都會覆寫。T100、T105 為了記錄紅燈而在舊版上執行 e2e 時，也會產生一份 `after/`，那一份不採用；只有 004 T109 那一次執行產生的 `after/` 才算 after-signal（Stage 11 analyze U1 補上）。

  執行步驟：
  - 用 `npm.cmd --prefix frontend run e2e` 在**目前版本**實跑一次，用 Read 逐張看圖，把觀察寫進紀錄。
  - 由操作方把 `test-results/signal/before/` 複製到外部證據的 `before-signal/`；外部既有的 `final-test-results/` 不覆蓋。

- [X] T099 [SIGNAL]（依賴：T098。）新增會失敗的呈現測試 `frontend/tests/signal-003.test.tsx`，涵蓋 SIG-003-01～06、08：
  - **教師等待中：** 選定活動後，指令區（`section.signal-band`，等待狀態有 □ 與大字「等待中」）位於建立活動表單與活動清單之前；映射已確認時「開始活動」只出現一次且在指令區內；映射未確認時指令區沒有開始按鈕；活動碼在 `.band-code` 內，`strong.code` 仍只有一個。
  - **學生端：**
    - 可作答時有 ▶ 加「作答中」暗底狀態列與 sticky 操作列 `.answer-actions`，內含「送出答案」。
    - 已提交時有 ■ 與既有的「已成功提交」，沒有輸入框、沒有 `.answer-actions`。
    - 組員先送出顯示「組員已送出」；本組先前已提交（不是本機送出）顯示「本組已提交」。這三種字樣（已成功提交、組員已送出、本組已提交）彼此不同（Stage 11 analyze C1 補上）。
    - 等待字樣「等待教師開始活動…」與「連線中斷，狀態未知」都保留，彼此的狀態 class 不同。
    - 題號按鈕的 `aria-label`（可存取名稱）和現在完全相同（例如「第 1 題（已提交）」），視覺上有 ■ 與「已提交」。
  - **請求不變：** 同時斷言請求路徑與 payload 和改版前相同。

- [X] T100 [P] [SIGNAL]（依賴：T098。）新增會失敗的窄版 E2E `tests/e2e/signal-layout-003.spec.ts`（`page.route` 合成資料，沿用 T098 的 fixture）：
  - **教師 1920×1080 等待中：** 25 個活動、20 組、映射已確認時，`.signal-band` 的高度 ≤240px 且 ≤ 視窗高度 0.3；「開始活動」`toBeInViewport()`；沒有水平捲動。
  - **學生 320×640 題組可作答：** 三個小題都輸入長答案後，用鍵盤依序聚焦每個 textarea。每次聚焦後，焦點元素的矩形和 `.answer-actions` 的矩形都不重疊，並且完整落在視窗內；送出後 `.answer-actions` 消失。
  - 只用 `npm.cmd --prefix frontend run e2e` 執行；先在改版前跑一次並記錄失敗。不改 playwright config。

### 共用樣式

- [X] T101 [SIGNAL]（依賴：T099,T100。）在 `frontend/src/styles.css` 建立號誌配色與三態樣式（見 004 plan 的配色表與「版面」）：
  - 變數 `--sea-950`、`--sea-700`、`--sea-100`、`--paper`、`--amber-600`、`--ink`、`--ink-muted`。
  - 三態類別 `.signal-wait`（亮底虛線，□）、`.signal-live`（整塊暗底，▶）、`.signal-done`（亮底加左側實心暗塊，■）。
  - 指令區 `.signal-band` 的版面：桌面高度上限 240px，內容換行，不撐出水平捲動。
  - 學生端改用同一套配色，取消紫色漸層。
  - 學生 sticky 操作列 `.answer-actions`（`position: sticky; bottom: 0`，留在文件流中佔位），以及 `html { scroll-padding-bottom }` 等於操作列高度。
  - 既有的 `:focus-visible`、減少動態規則、`.question-list` 限高都保留。
  - 每組色值以實際色值計算 WCAG 對比，記入 `docs/OPERATIONS-LOG.md`。
  - 與 004 的 T106、T107 分段編輯，由同一人合併。

### 故事 SIG-1：教師狀態與下一步（P1）

- [X] T102 [SIGNAL] [US8]（依賴：T101。）修改 `frontend/src/pages/TeacherPage.tsx` 與 `frontend/src/components/MappingPreview.tsx`：
  - 選定活動後，`ActivityPanel` 排在建立活動表單與活動清單之前；`ActivityPanel` 內的順序是監控或映射（含指令區）→ 加入資訊。
  - 活動碼以 props 傳入（`span.band-code`）。
  - 映射已確認時，「映射已確認，共 N 題。」與「開始活動」從 MappingPreview 底部**移到**頂端的 `.signal-band.signal-wait`（□ 加大字「等待中」）；映射未確認時，指令區只有一行提示。
  - 步驟條縮成一行細條，`aria-current` 規則不變。
  - 不新增請求、狀態欄位或可操作元件；按鈕文字與行為不變。

  獨立測試：T099 教師部分由失敗轉為通過。

### 故事 SIG-2：學生分得清可作答與已提交（P1）

- [X] T103 [P] [SIGNAL] [US9]（依賴：T101。）修改 `frontend/src/pages/StudentPage.tsx` 與 `frontend/src/components/AnswerForm.tsx`：
  - 組名改成頂欄小字。
  - 等待（□，保留「等待教師開始活動…」）與連線未知（虛線框加「?」，保留「連線中斷，狀態未知，正在重新連線…」）使用各自的狀態 class。
  - 題號按鈕加上 `aria-label`，值等於現在的可存取名稱；視覺上兩行（第 N 題，已提交時再加「■ 已提交」）；目前題暗底。
  - AnswerForm 可作答時：頂端「▶ 作答中・本題尚未提交」暗底；送出按鈕包在 `.answer-actions` 內。
  - AnswerForm 已提交時：■ 左側暗塊，保留「已成功提交／組員已送出／本組已提交」三種字樣與既有 class、`role="status"`；`.answer-actions` 不渲染。
  - 送出、Enter 換行、題組全部填完才送、唯讀與草稿行為都不變。

  獨立測試：T099 學生部分與 T100 學生部分由失敗轉為通過。

### 003 依賴與執行順序

- T098 → T099、T100（可平行）→ T101 → T102、T103（不同檔，可平行；兩者都需要 `styles.css`，但樣式已在 T101 集中處理）。
- 教師作答中與已結束的指令區、結果頁總覽、改版後的驗證與守門，都在 [004 tasks](../004-results-export/tasks.md) 的 T104～T110。003 任務不依賴 004。
- **實作進度（2026-11-15，Stage 12 `/speckit-implement`；細節見 `docs/OPERATIONS-LOG.md` 與外部證據 `stage-12-signal-implementation-record.md`）：T098～T103 已完成並勾選。**
  - **T098：** 在改產品程式之前，用真 Chrome 截了 10 張 before 圖（5 個情境，各有一般版與灰階版），存在 repo 根的 `test-results/signal/before/`，都已實際看過。由操作方複製到外部 `before-signal/` 這一步，本輪沒有權限執行。
  - **T099、T100：** 先實際紅燈（vitest 7 案失敗、E2E 2 案失敗），實作後轉為通過。
  - **本輪自己測試的修正：** T099 的「連線未知」案例原本用「請求永不回應」，那樣不會把狀態轉成未知，改成請求失敗。
  - **產品的修正：** 指令區的活動碼若放在單獨的 span，會讓既有 `join.test.tsx` 找到兩個活動碼，所以改成「活動碼 XXX」放在同一個元素裡；既有測試沒有修改。
  - **限制：** T100 的 sticky 操作列只在桌面 Chrome 的 320×640 viewport 驗證，實體手機的螢幕鍵盤沒有測過。
