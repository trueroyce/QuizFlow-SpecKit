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

## 教師端 v2 呈現增量任務（2026-11-15，T111～T122）

狀態：全部 NOT_RUN，尚未開始。

**產生方式：** 由 `/speckit-tasks` 產生（args 見外部證據 `teacher-implementation-14/14c-tasks-args.txt`）。在同一條原生 PowerShell 命令內設 `SPECIFY_FEATURE_DIRECTORY=specs/003-live-quiz` 與 `SPECIFY_FEATURE_NO_PERSIST=1` 後執行 `setup-tasks.ps1 -Json`：FEATURE_DIR 為 003，AVAILABLE_DOCS 為空，沒有寫入 `.specify/feature.json`。範本的 Setup 與 Foundational 兩個階段，在本增量對應到 before 基準與失敗測試。

**依據：** [spec](spec.md) 檔尾 TV2-01～13、SC-TV2-01～08；[plan](plan.md) 檔尾「教師端 v2 規劃」（硬限制 1～8、D1～D9、前端狀態模型）。

**任務歸屬：** 全部任務都放在 003（plan D1）。依 validator 的 feature 順序規則，003 任務不得依賴 004 任務，所以 T111 只依賴 T103。004 的 T104～T110 已在 Stage 12 完成，`Monitor.tsx` 目前的狀態就是它們的成果；T111 的 before 基準以 HEAD `a77046d` 為準，已經包含這些成果。

**標籤：** `[TV2]` 表示本增量；`[TV2-1]`～`[TV2-4]` 對應 spec 的故事 TV2-1～4。

**所有任務共通的不可弱化條件：**
- 既有測試檔的既有斷言不刪、不改期待；只允許新增案例，以及在截圖遮罩清單新增定位器。
- 零變更路徑同 SC-TV2-08。
- 不碰真 Google，不停使用者的 server，不殺行程。
- 既有證據限制照記，不改判：
  - 106/106 與 37/37 屬上一版；
  - 004 T096 仍是 PARTIAL；
  - validator 55/56；
  - T072 與 sequence 缺口未驗收，T072 不簽。

### 階段一：before 基準（必須在改任何產品程式之前完成）

- [X] T111 [TV2]（依賴：T103。）在目前版本（HEAD `a77046d`，產品程式未改）用真 Chrome 建立 before 基準。新增 `tests/e2e/teacher-v2.fixture.ts` 與 `tests/e2e/teacher-v2-shots.spec.ts`。

  **fixture：**
  - 只用 `page.route` 合成教師端資料：活動、join-info、mapping、snapshot、Google status 一律回「未設定」，不碰真 Google。
  - 假密碼只放在這個檔案裡。
  - 合成的映射要有 6 題單題，加 1 題題組（(1) 空白格、(2) 已有文字的格子），工作表名稱要夠長。

  **情境（1440×900 與 1280×800 各一張）：**
  1. 登入；
  2. 活動入口（未選活動）；
  3. 尚未匯入；
  4. 映射草稿，有待處理；
  5. dirty：改了答案格但還沒儲存；
  6. saved：已儲存，含已確認覆寫的格子；
  7. 已確認，可開始；
  8. 作答中，有提交；
  9. 結束確認框；
  10. 已結束。

  **截圖輸出與遮罩：**
  - 輸出到 repo 根的 `test-results/teacher-v2/<phase>/`：`before/` 不存在時寫入 `before`，否則寫入 `after`。`before/` 一旦存在就永不覆寫。
  - 遮罩 `strong.code`、`td.code`、`.band-code`、`.tv2-current`、活動清單按鈕、`input`、`textarea`。舊版沒有 `.tv2-current` 也不會因此失敗。

  **Results 基準：** 在「已結束」情境寫出 `test-results/teacher-v2/before/results-style.json`，內容是逐題結果標題、最快總覽第一個 li、結果表第一個 td、「產生完成版」按鈕這幾個元素 `getComputedStyle` 的 font-family、color、background-color、font-size，以及 `getBoundingClientRect().width`。

  **學生端與結果頁 before（analyze C2 補上）：** 同一個 spec 另外用 `page.route` 合成同一份學生資料，在 360×740 截學生頁的等待中、作答中（含已提交題）各一張，輸出 `student-360-*.png`，並寫出學生頁主要元素的 computed style（`student-style.json`）。after 用同一份資料再截一次，看圖並比對 JSON，確認教師端 CSS 沒有外洩。結果頁的 `results-style.json` 就是 Results 的基準。

  **限制：** 本 spec 只做截圖與「頁面已載入」的最小斷言，所以在舊版上也能跑完。

  **執行：**
  - 先用 `Get-NetTCPConnection -LocalPort 8765 -State Listen` 確認 8765 沒有人在用；被占用就停下並回報。
  - 再跑 `npm.cmd --prefix frontend run e2e`。
  - 用 Read 逐張看圖，觀察寫入紀錄。
  - 記錄 E2E 暫存 PostgreSQL 的資料夾與 PID，不要關閉。

  **完成證據：** `before/` 裡的 20 張圖與 `results-style.json` 都已實際看過；由操作方複製到外部 `teacher-implementation-14/before-teacher-v2/`。

### 階段二：先寫會失敗的測試（實跑紅燈並記錄失敗數，之後才可以改產品程式）

- [X] T112 [P] [TV2-2]（依賴：T111。）新增 `frontend/tests/teacher-v2-mapping.test.tsx`（vitest，用 mock fetch），涵蓋 TV2-05～09 與 SC-TV2-02、SC-TV2-03：

  **dirty 與守門：**
  - 改答案格但沒儲存時，該列出現「已修改，待儲存」；「確認映射」、工作表勾選、「確認同時使用這些工作表」都是 disabled，而且頁面上有「先儲存校正，查看更新後預覽，再確認」；摘要仍標「第 1 版」並出現「有未儲存的校正」。
  - 把值改回原值後，dirty 消失。
  - 刪除第 2 列後，第 3～N 列**不會**被標成已修改，但出現待儲存的刪除提示。

  **儲存的結果：**
  - 儲存成功（mock 回 revision 2）後，摘要變「第 2 版」，dirty 消失。
  - 422（帶 problems）或 409 時，本機的值保留、dirty 保留、摘要版次不變，既有的錯誤 alert 文字照舊（含題號與格位）。

  **逐子題風險（題組 fixture）：**
  - (1) 指向空白格時顯示「空白，可寫入」，旁邊沒有覆寫勾選。
  - (2) 指向有文字的格子時，顯示它**自己的**文字與覆寫勾選。
  - 兩個文字不出現在同一個格位旁。
  - 本機改了格位的子題，不顯示舊格位的文字，改顯示「儲存後由伺服器檢查」，而且有覆寫勾選。
  - 無法歸屬時：題目層級有 `NEEDS_OVERWRITE_CONFIRMATION`，但每個 part 的 `previewText` 都是空的。這時訊息顯示在題目層級，而且每個 part 都有覆寫勾選。

  **摘要：** 以 saved 計算工作表全名、題數、答案格數、合併格數、needs 與 will 清單。

  **確認後：**
  - 映射已確認時，表格仍可編輯，提示「若再修改並儲存，映射會回到草稿」。
  - 「開始活動」只出現一次，只在已確認時出現。

  **題幹：** 長題幹的全文只命中一個元素（`getAllByText` 長度為 1），而且這個元素在該列的 `tr` 內（既有 `mapping.test.tsx` 以 `closest("tr")` 找列）。

  **payload 不變：** PATCH 與 confirm 的路徑和 body 與改版前逐字相同（`key` 不會出現在 payload）。

  先在舊版實跑，記錄失敗數。

- [X] T113 [P] [TV2-1]（依賴：T111。）新增 `frontend/tests/teacher-v2-shell.test.tsx`（vitest），涵蓋 TV2-02～04、TV2-10、TV2-13：

  **登入：** 未登入時只有一個 form；只有一個主要按鈕「登入」；「教師密碼」欄位聚焦；錯誤是 alert；沒有任何「示範」「模擬」字樣。

  **入口頁：**
  - 未選活動時有「活動入口」頁首與唯一一份「建立活動」表單；
  - 活動清單按鈕名稱逐字不變（沿用 `activity-archive.test.tsx` 的名稱）；
  - 建立活動後進入工作區，`aria-current` 在第 2 步。

  **工作區：**
  - 頂欄 `.tv2-current` 是單一元素，文字含名稱、活動碼與狀態，而且沒有任何元素的文字恰好等於活動碼（加入資訊的 `strong.code` 除外）；
  - `strong.code` 只有一個；
  - 「建立活動」表單只有一份。

  **DOM 順序：**
  - `.signal-band` 在建立表單之前；
  - Google region 在建立表單與「學習單與答案格」之後；
  - 側欄在主區之後。

  **教學步驟：** 項目文字仍是「N 標籤」，數字與標籤之間有空格。

  **監看：**
  - 作答中的 `.tv2-mon` 內，狀態大字、「活動階段：進行中」、「結束活動」與統計都在；
  - 「第 1 題：2 組已提交」仍在同一個元素內；
  - 已結束時 `onResults()` 的內容在 `.tv2-legacy` 內，而且 `.tv2-legacy` 不在 `.tv2-console` 之內；
  - 結束確認框、取消後仍是作答中，與既有行為相同。

  **請求不變：** 所有請求的路徑與 payload 與改版前相同。

  先在舊版實跑，記錄失敗數。

- [X] T114 [P] [TV2-4]（依賴：T111。）新增 `tests/e2e/teacher-v2-layout.spec.ts`，沿用 T111 的 fixture，只量 DOM，涵蓋 SC-TV2-04 與 SC-TV2-06：

  **1440×900 與 1280×800：**
  - 捲到映射表底部後，`.tv2-actionbar` 的矩形 top ≥ 第 6 列的 bottom，而且兩者不重疊；
  - `document.querySelectorAll('*')` 中，凡是 computed `position` 為 fixed 或 sticky 的教師元素，數量為 0；
  - Google region 矩形中心點的 `elementFromPoint` 命中它自己或它的子孫；
  - 作答中時：
    - 狀態大字與每一項統計的高度 ≤ 1.5 倍 computed line-height；
    - 「結束活動」與狀態大字的垂直範圍重疊；
    - 統計列的 top ≥ 狀態大字的 bottom；
  - `scrollWidth - innerWidth` ≤ 0。

  **360×740：**
  - 教師主要按鈕（建立活動、匯入、確認映射、開始活動、結束活動）在各自的情境中 `toBeInViewport` 可捲動到，而且沒有水平捲動。

  **Results 不滲色：** 已結束情境量到的 computed style 與寬度，要等於 `test-results/teacher-v2/before/results-style.json`。學生頁的 computed style 要等於 `student-style.json`（analyze C2）。

  **鍵盤與減少動態（analyze C1 補上）：**
  - 1440×900 下，從頁首開始用真 Tab 走過入口頁、映射草稿與作答中三個情境。每一個焦點元素的 `outline-style` 都不是 none，焦點矩形完整在視窗內，而且矩形中心點用 `elementFromPoint` 命中的是它自己或它的子孫（沒有被遮住）。
  - 焦點順序依序是：主區的主要按鈕 → 側欄 → Google。順序寫入紀錄，讓人可以理解；不使用正數 tabindex。
  - `page.emulateMedia({ reducedMotion: "reduce" })` 時，作答中記號的 computed `animation-name` 是 none；`no-preference` 時才有脈動。

  **窄寬不直排：** 1024×768 與 360×740 下，監看狀態大字與每一項統計的高度都 ≤ 1.5 倍行高。

  只用 `npm.cmd --prefix frontend run e2e` 執行；先在舊版實跑並記錄失敗；不改 `playwright.config.ts`。

- [X] T115 [TV2]（依賴：T111。）在既有截圖 helper 的遮罩清單**新增** `.tv2-current`，不刪除、不改任何既有遮罩或斷言：
  - `tests/e2e/signal.fixture.ts` 的 `sensitive()`；
  - `tests/e2e/ui-polish-workbooks.spec.ts` 的 `masked()`；
  - `tests/e2e/ui-polish-results.spec.ts` 第 43 行的 mask 陣列。

  **完成證據：** 這三個檔的 diff 只有新增定位器（plan D9）。

### 階段三：共用樣式

- [X] T116 [TV2]（依賴：T112,T113,T114,T115。）新增 `frontend/src/teacher-v2.css`，並由 `TeacherPage.tsx` 匯入。`styles.css` 只允許加一行註解，不改任何既有規則。

  **作用範圍（analyze I1 補上）：** Vite 會把這個 CSS 打包並全站載入，所以作用範圍完全靠選擇器。每一條規則的選擇器都必須以教師專屬根 `.tv2` 開頭（教師頁的每一個 `main`，包括登入、入口、工作區，都帶有 `.tv2`）。不得有裸元素選擇器、`:root`，也不得出現只寫 `.signal-band`、`.result-*`、`.student*`、`.answer-*` 的規則。結果承載區 `.tv2 .tv2-legacy` 內不得套任何教師樣式，只能重設回原值。T122 以 Grep 檢查每一條規則的開頭。

  **變數與字型：**
  - 只定義 `--tv-*` 變數，掛在教師外框 class 上；**不覆寫** `:root`、全域的 `button`、`main`、`table`、`.card`；
  - 字型堆疊與等寬堆疊照 plan；不載入外部字型。

  **版面：**
  - `.tv2-shell` 的 grid areas 為 `"rail main" "google main"`；斷點 ≥1200px 才是兩欄，以下是單欄；
  - `.tv2-login`、`.tv2-entry`、`.tv2-rail`、`.tv2-btn` 系列；
  - `.signal-band.tv2-mon` 標頭為兩排（`"mark stat end" "facts facts facts"`），統計每項 nowrap；
  - `.tv2-safety` 摘要格；`.tv2-map` 映射表：座標、chip、覆寫勾選、刪除 nowrap，題幹單一元素在收合與展開間切換；
  - `.tv2-actionbar` 為 `position: static`；
  - `.tv2-console` 暗色主控台。

  **結果區：** `.tv2-legacy` 重新宣告原字型堆疊、`color: var(--text)`、`background: var(--page)`、`max-width: 928px`。

  **對比：** 每一組前景與背景都用 WCAG 相對亮度公式實算。`--tv-mute` 不得用原型的 `#7c8190`。未達本文 4.5:1、大字與圖形 3:1 的就調整，並記錄和原型的差異。

  **動態：** 脈動只在 `prefers-reduced-motion: no-preference` 下套用。

  **完成證據：** 對比表寫入 `docs/OPERATIONS-LOG.md`。

### 階段四：故事 TV2-1（登入、入口、工作區外框，P1）

- [X] T117 [TV2-1]（依賴：T116。）修改 `frontend/src/pages/TeacherPage.tsx`：

  **登入與入口：**
  - `LoginForm` 改成 `section.tv2-login` 卡片，欄位加 `autoFocus` 與 `autoComplete="current-password"`，請求不變；
  - `Dashboard` 在未選活動時呈現入口頁（`.tv2-entry`）：建立卡 + 清單卡。清單按鈕用 span 排成欄位，但文字串接後逐字不變。

  **工作區（選定活動後）：**
  - 頂欄加 `span.tv2-current`（名稱・活動碼（狀態），單一元素）；
  - DOM 順序：主區（ActivityPanel）→ 側欄 `aside.tv2-rail`（`ol.steps`，項目為 `<span class="n">N</span> 標籤`；活動清單 `nav`；封存或還原；次要樣式的建立表單）→ `GoogleAccountPanel`。
  - `ActivityPanel` 把加入資訊 section 傳給 Monitor 的新 prop，作為側欄內容；等待中時加入資訊仍在設定區最後。

  **不變：** 步驟推導、archive、create、signOut、Google 的邏輯與請求都不變。

  **獨立測試：** T113 的登入、入口、外框、DOM 順序案例轉綠；`activity-archive`、`activity-name`、`join`、`ui-polish`、`signal-003`、`google-config` 的既有測試都通過。

### 階段五：故事 TV2-2（匯入、安全摘要、映射、守門，P1）

- [X] T118 [P] [TV2-2]（依賴：T117。）修改 `frontend/src/components/MappingPreview.tsx`，依 plan「前端狀態模型」實作：

  **狀態：**
  - 本機列帶 `key`、`deletedCount`；
  - 衍生值 `rowDirty`、`partTargetChanged`、`dirty`、`partRisk`、`unattributed`、`summary`；
  - 正規化方式與 `saveCorrections` 完全相同；
  - 送出時剝掉 `key`；
  - `show()` 會重設本機列與 `deletedCount`；失敗時不動本機列。

  **畫面：**
  - 等待狀態列沿用；
  - 未匯入時是匯入卡，已匯入時是來源列，既有按鈕全部保留，原生來源與分享提醒照舊；
  - 安全摘要（`section aria-label="確認前安全摘要"`，不用 table）；
  - 工作表標題，名稱完整顯示；
  - 映射表：欄位為題號、工作表、答案格、目前內容／覆寫、題目、狀態、動作；可存取名稱逐字不變；覆寫勾選依 plan 的顯示條件；
  - `.tv2-actionbar`：新增題目、儲存校正、四種提示、確認映射；
  - `MappingPart` 型別只增加前端衍生欄位，不加 API 欄位。

  **守門：**
  - `canConfirm` 加上 `!dirty`；
  - 工作表勾選與「確認同時使用這些工作表」在 dirty 時 disabled，並加 `aria-describedby`。

  **不做：** 不鎖表，不顯示檔案 hash，不在前端推測儲存格內容。

  **獨立測試：** T112 全部轉綠；`mapping.test.tsx`、`native-sheets.test.tsx`、`samples.test.tsx`、`signal-003.test.tsx` 的既有斷言都通過。

### 階段六：故事 TV2-3（監看，P1）

- [X] T119 [P] [TV2-3]（依賴：T117。）修改 `frontend/src/components/Monitor.tsx`：

  **標頭：** `.signal-band` 加上 `.tv2-mon`，第一排是記號、狀態區（「活動監控」h2、大字、「活動階段：…」）與「結束活動」，第二排是統計。統計的字樣逐字不變：「提交進度：X／Y 題」「已加入：N 人」「連線：…」「最後更新：…」，活動碼放在 `p.band-code`。

  **確認框與結果：**
  - 結束確認框在文件流中，文字、`alertdialog` 名稱與按鈕都不變；
  - 已結束時，`onResults()` 包在 `div.tv2-legacy` 內，位於 `.tv2-console` 之外；ExportPanel 與 Results 本身不改。

  **主控台：** `div.tv2-console` 分兩部分：
  - 側欄：各組加入人數，保留 `p.monitor-joined` 的既有文字；加入資訊，由新的 prop 傳入；
  - 逐題卡片：h3「第 N 題：M 組已提交」單一元素不變；答案表沿用 `result-table answers`，順位、組別、答案資料不變；最快有效提交仍用既有的 `winner` class，不只靠顏色。

  **既有保證：** 1920×1080 的 SIG-004 首屏保證不得退步，標頭高度 ≤240px。

  **獨立測試：** T113 的監看案例轉綠；`live.test.tsx`、`signal-004.test.tsx`、`ui-polish-results.test.tsx`、`results.test.tsx`、`reveal.test.tsx`、`summary.test.tsx` 都通過。

### 階段七：故事 TV2-4 與整體驗收（P2 版面，加完整真流程）

- [X] T120 [TV2-4]（依賴：T118,T119。）只用以下命令，每次一條：
  - `npm.cmd --prefix frontend test`
  - `npm.cmd --prefix frontend run build`
  - `npm.cmd --prefix frontend run e2e`（跑前先重查 8765）

  **要求：**
  - 全部 vitest 通過（既有測試加上 T112、T113）；build 成功；T114 轉綠；既有 E2E 全部通過。
  - 若有既有測試失敗，只能修改產品程式，不得修改既有斷言。
  - 看了 after 截圖後的修正，必須再完整重跑一次。

  **完成證據：** 實際的通過數與失敗數、bundle 名稱、每次失敗的原因，都寫入紀錄。新的通過數另外記錄，不沿用 106/106 與 37/37。

- [X] T121 [TV2]（依賴：T120。）新增 `tests/e2e/teacher-v2-workbooks.spec.ts`，執行真流程（SC-TV2-01）：

  **前置：**
  - 用 `playwright.config.ts` 每次執行產生的隨機教師密碼，真登入，不寫入任何紀錄；
  - 在入口頁建立活動；
  - 使用 `tests/fixtures/workbooks/variants/single_shifted.xlsx`（sha256 `89e547ae6fb8354d6e80ad95d5227bc4db886e5d1028400d5161a57d9a0bd343`）與題組範例（sha256 `e7e3435064d05f129fca9c30e2faaf8b318a47c27ab2e80e2af7be4bb7f66f7f`），測試前後都要核對 hash 不變。

  **每份檔案依序執行：**
  1. 匯入。
  2. 校正：把一個答案格改到已有文字、而且可以安全測試的格子（以伺服器實際回應判定：若回傳 `QUESTION_TEXT` 或 `LABEL` 拒絕，就換另一個由伺服器判定為需要覆寫確認的格子，並記錄實際用了哪一格）。
  3. 看 dirty 守門。
  4. 儲存，得到 422。
  5. 勾選覆寫後儲存，得到 saved。
  6. 改回原本的空白格並儲存。
  7. 確認、開始。
  8. 兩組學生提交（題組缺一個子題被拒，submitCount 為 0）。
  9. 教師監看。
  10. 結束、匯出。

  **比對與截圖：**
  - 每題 rank 1／2 與改版前相同；
  - 用 `tests/e2e/ui_polish_compare.py` 對下載檔逐格比對（題組改 H5、H6、G11，shifted 改 I8、I10，其他格不變）；
  - 截 after 圖（含真流程中的 dirty 與 saved），全部遮罩。

  **執行：**
  - 跑完整個 `npm.cmd --prefix frontend run e2e`（包含 T111 的 shots，這一次的 `after/` 才採用），用 Read 逐張看圖，檢查文字基線、遮擋、裁切、狀態資訊；
  - 記錄暫存 PostgreSQL 的資料夾與 PID，不關閉。

  **原檔沒有可覆寫格時（analyze U1 補上）：**
  1. 先用 repo 自己的 `backend/app/services/xlsx_adapter.py` 唯讀檢查。若原檔沒有任何格子被伺服器判為「需要覆寫確認」（標題與表頭會被判成 `QUESTION_TEXT`，小題標記會被判成 `LABEL`），原檔一律不動，前後 hash 核對。
  2. 另外在系統暫存資料夾製作一份檔名含「合成風險測試專用」的暫存副本：只在一個由伺服器實際解析確定的答案目標格，寫入普通的假字串（例如「合成既有文字」）。這份副本不放進 `tests/fixtures`，也不當成共享 fixture。
  3. 用真 UI 匯入這份副本，驗證：未勾覆寫時無法確認 → 勾選並儲存 → 摘要顯示「將覆寫」這一格自己的文字。
  4. 副本的路徑與 sha256 寫入紀錄。這個驗證和原檔的完整流程（rank、缺子題、逐格比對）分開，不互相取代。

  **既有限制：** 004 T096 的題組 6 格 `shrinkToFit` 差異維持 PARTIAL，不放寬比對、不改判。

- [X] T122 [TV2]（依賴：T121。）守門與收尾：
  - 對 SC-TV2-08 的每一條路徑執行 `git diff --name-only a77046d -- <路徑>` 與 `git status --porcelain -- <路徑>`，結果必須為空；
  - 對既有測試檔執行 `git diff a77046d -- frontend/tests tests/e2e`，確認只有新增，沒有刪改既有斷言；
  - 執行 `$env:PYTHONUTF8='1'; python tools/validate_documents.py`，預期 55/56，唯一 FAIL 仍是既有的 common hash；
  - 執行 `git diff --name-only a77046d -- diagrams`，結果必須為空。

  **文件：**
  - 在 `docs/OPERATIONS-LOG.md` 第 7 節追加一列，記錄命令、結果、限制、偏離（Tab 順序、覆寫勾選的顯示條件、配色偏離 SIG-003-07、不鎖表）；
  - 勾選已完成的任務；
  - T072 不簽，三張圖不重畫。

  **交接：** 由操作方把 `test-results/teacher-v2/after/` 與報告複製到外部 `teacher-implementation-14/`。依使用者指示，不 commit、不 push。

### 依賴與平行

- **順序：** T111 → T112、T113、T114、T115（可平行，各自是不同的新檔或既有檔的新增）→ T116 → T117 → T118、T119（不同檔，可平行）→ T120 → T121 → T122。
- **MVP：** T111～T118（登入、入口、映射安全守門）。監看（T119）與完整驗收（T120～T122）是同一輪必做，不能只交 MVP 就宣稱完成。
- **各故事的獨立測試：**
  - TV2-1：T113 的登入、入口、外框案例；
  - TV2-2：T112；
  - TV2-3：T113 的監看案例，加上 1920 的 SIG-004；
  - TV2-4：T114。

### 實作進度（2026-11-15，Stage 15 `/speckit-implement`）

T111～T122 已完成並勾選。細節見 `docs/OPERATIONS-LOG.md` 第 7 節，以及外部證據 `teacher-implementation-14/stage-15-implementation-record.md`。

**T111：before 基準**
- 在改產品程式之前，用真 Chrome 截 before 圖：教師 20 張、學生 2 張，另存 Results 與學生頁的 computed style JSON。
- 第一次截圖遮掉了所有 input，連合成座標也看不到，無法檢查 glyph。這一份改名保留為 `test-results/teacher-v2/before-allinputs-masked/`，然後在產品程式仍未改動時重截正式的 `before/`。
- 限制：E2E 使用的是既有的 `frontend/dist`。從畫面判斷是 a77046d 的舊 UI，但 dist 的建置來源沒有另外驗證。

**T112～T114：紅燈**
- vitest 18 案中 17 案失敗；layout E2E 調整後 14 案中 11 案失敗。
- 第一次鍵盤走查在舊版也會通過（舊版沒有 rail 可區分），已加強為完整一輪的順序斷言，並重新確認它在舊版會失敗。
- 1280 Results 樣式比對的失敗，是測試在結果載入前就量測，屬於測試的 race，已改為先等標題出現。

**T116～T119：實作中依實測修正**
1. 既有 signal-004 斷言要求確認框在狀態帶內，所以確認框改回狀態帶內，佔一整列。
2. Vite 把 teacher CSS 打包在 styles.css 之前，同權重的全域規則會贏，導致確認框文字低對比。根選擇器改為 `.tv2.teacher`。
3. 360 寬出現 488px 水平捲動，原因是表頭的螢幕閱讀器文字是 absolute 定位、沒有定位容器。已讓表格外框成為定位容器。
4. 360 單欄時，從清單選活動後畫面停在頁尾。比照原型，選擇或建立活動後捲回頂端。
5. 監看側欄重複出現「已加入人數」，移除新加的標題。
6. 1280 時題目欄過窄，收窄其他欄。
7. 題組合併範圍 B2:H2 的晶片溢出蓋到下一欄。改成晶片可換行；風險說明前加上小題標籤；T121 新增「每格內容不得溢出所在儲存格」的斷言。這條斷言是發現問題之後才加的，沒有紅燈紀錄。

**T121：真流程**
- 兩份原檔的可覆寫格，由 repo 的 adapter 唯讀判定：題組範例是 B2、shifted 是 D5（都是標題）。所以不需要合成暫存副本。
- 用真 UI 走完 dirty → 422 → 勾選覆寫 → 第 2 版 → 改回 → 確認 → 開始 → 結束 → 匯出。下載檔中的標題格不變，原檔 hash 前後相同。
- rank、缺子題、逐格比對，由同一次執行的既有 `ui-polish-workbooks.spec.ts` 驗證並通過。

**最終結果**
- vitest：19 檔 124 案全部通過，即既有 106 案加上新增 18 案。
- build 成功（`index-dhCir6RE.js`）。
- 全部 E2E 75/75 通過，即既有 37 案加上新增 38 案（layout 14、shots 22、workbooks 2）。
- 守門路徑的 diff 與 status 都是空的；既有測試檔只有新增內容。
- validator 55/56。

### 安全補修（2026-11-15，Stage 16 `/speckit-implement`，延續 T118、T121）

args 見外部證據 `teacher-implementation-14/16-args.txt`；細節見外部 `stage-16-consent-fix-record.md`。

**問題（獨立審查發現）：** `editPart` 只把修改合併進去，`editQuestion` 換工作表時也保留原值，所以對舊目標格的覆寫同意會被帶到新目標格。另外，`partChanged` 沒有比較工作表，換工作表後畫面仍顯示舊格的預覽。

**規則：**
- 目標身分 = 工作表 identity + 正規化 anchor。正規化方式與送出的 payload 相同：去前後空白、轉大寫、空字串視為沒有格位。
- 換成不同的正規化 anchor，或換工作表時，受影響小題的覆寫同意一律重設為未同意。
- 大小寫或前後空白不同、但正規化後相同的位址，視為同一目標，保留同意。
- 只改題號等非目標資料，保留同意。
- 逐字重新輸入時，中間經過的其他位址都算換了目標，所以同意會被清除。
- 不依 previewText 推定同意。勾選框在目標「待伺服器檢查」時一律顯示，所以「422 → 明確勾選 → 再儲存」的恢復路徑仍然可用。

**驗證：**
- 新增 4 個 vitest 案例：
  - 已同意的舊格改到另一格；
  - 同一 anchor 換工作表；
  - 只改題號；
  - 等價寫法的 anchor。
- 紅燈時 2 案失敗，正是「換格」與「換工作表」兩個缺陷；另外 2 案是保留同意的情況，在舊程式本來就會通過。
- 修正後：vitest 19 檔 128 案全部通過，build 成功（`index-DJQUUTC6.js`）。
- T121 真流程，兩份檔都通過：
  1. 已同意並儲存標題格；
  2. 改回原格，勾選框已清除；
  3. 再用標題格，伺服器回 422；
  4. 明確重新勾選後，變成第 4 版；
  5. 再改回原格，變成第 5 版；
  6. 確認、開始、結束、匯出。
- 最後完整 E2E 75/75 通過。

**限制：** E2E 沒有對修正前的 dist 跑紅燈；紅燈只在 vitest 層驗證。

**仍保留的限制**
- 004 T096 仍是 PARTIAL。
- T072 沒有簽核。
- 實體 Windows 字型渲染與人的觀感，沒有列為通過條件。

## 九項增量（QF-B08（輪次核心）、QF-B05（選模式、判定、逐小題勝出）；2026-11-17 由早期 005～010 拆分併入）

任務 ID 與正文沿用早期拆分（歷史紀錄見 [docs/history/bonus-split-005-010](../../docs/history/bonus-split-005-010/README.md)），只把依賴改為符合四 feature 相依順序。標籤 [BF-0n] 即手冊 QF-B0n。規格見本 feature [spec.md](spec.md)「九項增量」一節。


**來自 008-rounds：**

- [X] T139 [BF-08]（依賴：T138,F003_P0。）更新 `diagrams/class.puml`（Round、current_round、round_number）與 `diagrams/sequence.puml`（準備／開始下一輪、舊頁拒絕），重新產生 PNG 並記入 `diagram-render-log.md`。依使用者 2026-11-17 指示，人工看圖延到隔天。
- [X] T140 [BF-08]（依賴：T139。）新增 `backend/tests/integration/test_rounds.py` 的遷移與約束案例並確認紅燈：升級後既有活動有第 1 輪且 current_round=1；提交的輪次與其映射版本輪次不符時資料庫拒絕。
- [X] T141 [BF-08]（依賴：T140。）實作 migration `0009_rounds`、`models.Round` 與輪次欄位、`rounds.ensure_round` 與建立活動時建立第 1 輪，使 T140 轉綠且既有後端測試全過。
- [X] T142 [BF-08]（依賴：T141。）在 `test_rounds.py` 新增流程案例並確認紅燈：未結束不可準備；準備後學生快照與結果仍是第 1 輪（逐欄位相同）、新學生不可加入；準備中的輪可匯入／確認、第 1 輪映射不變；開始下一輪後學生原工作階段讀到第 2 輪並可提交；舊頁（第 1 輪映射版本）的新請求被拒且無新提交、無序號；舊請求編號重送回覆第 1 輪原收據；同時只能一個準備中的輪。
- [X] T143 [BF-08]（依賴：T142。）實作 `rounds.py`（editable_round、prepare_next、round_info）、`mapping` 可編輯輪與開始下一輪、`submission` 寫入輪次、`POST /rounds`、教師／學生／投影快照的 `round`，使 T142 轉綠。
- [X] T146 [BF-08]（依賴：T143。）在 `test_rounds.py` 新增案例並確認紅燈：新輪的 mode 沿用上一輪；（模式設定 API 由 009 提供）。實作 `prepare_next` 沿用規則使其轉綠。（本案例與 T142 同時寫成並同時確認紅燈。）

**來自 009-correctness-mode：**

- [X] T149 [BF-05] [BF-07]（依賴：T146。）更新 `diagrams/class.puml`（AnswerJudgment、SubmissionAnswer 附註）與 `diagrams/sequence.puml`（判定／遞補／公布段、匯出附註改為「速度模式不混組；正確性模式逐小題」），重新產生 PNG 並記入 `diagram-render-log.md`。
- [X] T150 [BF-05] [009a]（依賴：T149。）新增 `backend/tests/integration/test_correctness.py` 的選模式案例並確認紅燈：預設 SPEED；等待中可改；開賽後 409；準備中的下一輪可改；未知模式 422。
- [X] T151 [BF-05] [009a]（依賴：T150。）實作 migration `0010_answer_judgments`、`PUT /mode`、`mapping.preview.mode`，使 T150 轉綠。
- [X] T152 [BF-05] [009b]（依賴：T151。）在 `test_correctness.py` 寫 ⑤ 原例並確認紅燈：A 第 1 (1)對(2)錯、B 第 2 兩題對 → (1) A、(2) B 且完成版分別回填；A(2) 未判定 → (2) 未定；全錯 → 無勝出不回填；A、B 各 1 次勝出、無題組勝出；單題勝出 1 次；速度模式不可判定。
- [X] T153 [BF-05] [009b]（依賴：T152。）實作 `correctness.py`、`AnswerJudgment`、`PUT /judgments`、結果與摘要的正確性欄位、`_winner_writes` 逐小題寫入，使 T152 轉綠且既有測試全過。

### 2026-11-17 續作手冊補缺（QF-B 測試缺口與修正；依 analyze 2026-11-17 報告）

- [X] T167 [BF-01] [BF-08]（依賴：T146,T134。）QF-B01／BF01-R08 失敗測試：`test_question_text.py::test_next_round_inherits_the_question_text_setting_and_can_change_before_start`（第 2 輪匯入沿用第 1 輪的題目文字設定、開賽前可改、開始後 409）與 `test_a_round_one_reimport_still_defaults_to_off`；確認紅燈（第 2 輪原為 false）。放在 003 是因為需要輪次（002 不能依賴 003）。
- [X] T168 [BF-01] [BF-08]（依賴：T167。）實作 `mapping._inherited_question_text`：第 2 輪起的 .xlsx 匯入以上一輪凍結映射的 `show_question_text` 為預設，第 1 輪維持關閉，使 T167 轉綠。原生來源仍不可開啟。
- [X] T169 [BF-09] [BF-08]（依賴：T143,T138。）QF-B09 補測：`test_mapping_draft.py::test_save_targets_only_the_editable_round_and_a_stale_save_changes_nothing`（作答中不可儲存；準備第 2 輪時儲存只改第 2 輪；舊 revision 的儲存 409 且 savedAt 不變；第 1 輪映射 revision／saved_at 不變）。首次執行即綠（既有行為）。
- [X] T170 [BF-08]（依賴：T146。）QF-B08 補測（`test_rounds.py`）：兩輪相同題號各自排名與勝出；新連線與重建的 app（同一資料庫，模擬服務重啟）仍是同一組、目前輪，第 1 輪結果不變；兩個分頁同時按開始下一輪只切換一次（第二個請求因既有的重送安全回 200，current_round=2、rounds 只有 2 列）。首次執行即綠；並發案例原先假設第二個請求回 409，依既有的開始重送安全語意更正斷言。
- [X] T171 [BF-05]（依賴：T153。）QF-B05 補測（`test_correctness.py`）：A／B／C 三組 — A(1) 錯、B(1) 對時 C 可保持未判定，(2) 由 A 勝出；原始順位不因判定改寫；公布前把 B(1) 改錯使 (1) 回到未定、無法公布，判 C(1) 對後由 C 勝出並各自回填；同樣的題組在速度模式仍整份由 A 回填。首次執行即綠（既有行為）。

## 收尾驗證增量（2026-11-20）
- QF-B05／QF-B08：新增第2輪目前／歷史切換和多輪教師判定、學生等待公布、沿用登入的回歸。
