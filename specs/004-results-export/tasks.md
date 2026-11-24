# 004-results-export｜任務

所有任務尚未完成。保留全專案唯一 T 編號，不因拆資料夾重編；這裡只有本 feature 的任務正文。

讀 [spec](spec.md) → 三圖與 [plan](plan.md) → 本清單。`Fxxx_*` 是 [feature-map.json](../feature-map.json) 的前置 task 集合，不是另一次人工核准或已通過的測試。每項完成須對應 QF 實證；[共享任務](../_shared/tasks.md) 的基礎與交付檢查只執行一次。

執行順序依依賴，不依編號排序：先 T057，再 T058–061，然後 T049／T056；T062–064 是 P1。T045／T051 的紅測試 scaffold 可先存在，不表示結果功能已通過。

- [x] T049 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M05-04（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx`。依賴：T045,F003_P0,F004_RESULTS_CORE。完成證據：QF-M05-04及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T056 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M06-05（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`frontend/src/pages/StudentPage.tsx; frontend/src/components/AnswerForm.tsx; backend/app/services/projection.py`。依賴：T051,F003_P0,F004_RESULTS_CORE。完成證據：QF-M06-05及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T057 先在 `backend/tests/integration/test_results_export.py` 寫本節全部QF-M07-xx對應測試與失敗訊號，依 `common/ACCEPTANCE.md` 逐項覆蓋；P1明列未啟用狀態。依賴：T006,T007,T010。

- [x] T058 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M07-01（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/export.py; backend/app/services/projection.py; frontend/src/components/Results.tsx`。依賴：T057,F001_P0,F002_P0,F003_CORE。完成證據：QF-M07-01及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T059 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M07-02（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/export.py; backend/app/services/projection.py; frontend/src/components/Results.tsx`。依賴：T057,F001_P0,F002_P0,F003_CORE。完成證據：QF-M07-02及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T060 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M07-03（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/export.py; backend/app/services/projection.py; frontend/src/components/Results.tsx`。依賴：T057,F001_P0,F002_P0,F003_CORE。完成證據：QF-M07-03及必要回歸，結果記`docs/evidence/results.csv`。

- [x] T061 [P0（含FR內明示P1條件時另測）] 實現 v1.3/FR-M07-04（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/export.py; backend/app/services/projection.py; frontend/src/components/Results.tsx`。依賴：T057,F001_P0,F002_P0,F003_CORE。完成證據：QF-M07-04及必要回歸，結果記`docs/evidence/results.csv`。

- [ ] T062 [P1] 實現 v1.3/FR-M07-05（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/export.py; backend/app/services/projection.py; frontend/src/components/Results.tsx`。依賴：T057,F001_P0,F002_P0,F003_CORE。完成證據：QF-M07-05及必要回歸，結果記`docs/evidence/results.csv`。

- [ ] T063 [P1] 實現 v1.3/FR-M07-06（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/export.py; backend/app/services/projection.py; frontend/src/components/Results.tsx`。依賴：T057,F001_P0,F002_P0,F003_CORE。完成證據：QF-M07-06及必要回歸，結果記`docs/evidence/results.csv`。

- [ ] T064 [P1] 實現 v1.3/FR-M07-07（需求原文見 common/CURRENT-FRD.md，驗收見 common/ACCEPTANCE.md）。位置：`backend/app/services/export.py; backend/app/services/projection.py; frontend/src/components/Results.tsx`。依賴：T057,F001_P0,F002_P0,F003_CORE。完成證據：QF-M07-07及必要回歸，結果記`docs/evidence/results.csv`。

## 本輪補充（依 plan，2026-11-06）

T 編號、標籤與依賴都未變；未核定的數值以 [SHARED-LIMITS](../../common/SHARED-LIMITS.md) 與 QF-S10 為準。

- 本輪不做：T062～T064（P1）。
- T049：結束確認框顯示已提交題數與總題數，並提示不可復原。
- T056：偵測到 ENDED 自動切結果頁並提示「活動已結束」；未送出草稿可複製，標明未送出、不計入（待核定）。結果頁用「最快有效提交」，不用「正確」。
- T060：全無有效提交可匯出，提示「本次沒有勝出答案，內容與原學習單相同」（待核定）。
- T061：透過 `backend/app/services/xlsx_adapter.py` 寫入；不調整列高、欄寬或換行；已知遺失物件時標示清單後可下載，必要內容核對失敗不提供檔案（待核定）；下載檔名「原檔名_完成版.xlsx」。

## UI 增量任務（2026-11-15，美工改版）

由 `/speckit-tasks` 產生：`& ./.specify/scripts/powershell/setup-tasks.ps1 -Json` 實際執行，回傳 FEATURE_DIR 與 tasks 範本（AVAILABLE_DOCS 為空，因本增量依 [plan](plan.md) 不產生 feature 層 research／data-model／contracts／quickstart）。上方 T049～T064 正文與勾選狀態不改；只在此追加。範本的階段結構（基礎→各故事→收尾）對應如下，故事代號 US5～US7 即 [spec](spec.md)「UI 增量」的故事 UI-5～UI-7（接續 003 的 US1～US4）。新任務從全域未占用的 T088 接續，已同步 [feature-map.json](../feature-map.json)。所有新任務尚未開始，結果一律 NOT_RUN。

範圍提醒：只改前端呈現；不得改後端、API、授權、匯出內容與檔名、揭曉行為、47 FR、DEC、共享限制、P0／P1。若實作中發現需要新的元件、服務、狀態或介面（三圖範圍），停止並回報。

### 基礎（先寫失敗測試）

- [X] T088 [UI-POLISH] 先在 `frontend/tests/ui-polish-results.test.tsx`（新檔）寫會失敗的呈現測試，涵蓋 UI-004-01～07、09：確認框「確認結束」有 danger 主要樣式、「取消」為 secondary，文字與題數不變；`ENDED` 時完成版區塊（`ExportPanel`）在 DOM 順序上位於逐題結果與監控逐題表之前；`ExportPanel` 的無勝出提示、未保留物件清單、錯誤與「下載完成版（.xlsx）」連結緊鄰「產生完成版」；逐題結果表有 `<colgroup>` 三欄且答案格使用 `answer-text` class、全文與原答案逐字相同；學生結果的逐題結果表與參與摘要表本組列都含「本組」文字；無人提交題顯示「無人有效提交」且無空表；摘要表與「下載結果 CSV」沿用同一表格／連結 class；揭曉播放中完成版與 CSV 連結仍可操作；同時斷言 API 請求網址與 payload 與改版前相同。依賴：F004_P0。
- [X] T089 [P] [UI-POLISH] 新增合成 fixture `tests/e2e/ui-polish-results.fixture.ts`（50 題已結束結果、1 筆 2000 字答案、1 道題組多小題、1 道無人提交；合成文字，不從官方 xlsx 導出，不改 `tests/fixtures/` 與既有 `tests/e2e/fixtures.ts`）與窄 Playwright 回歸 `tests/e2e/ui-polish-results.spec.ts`（新檔）：先唯讀 `frontend/src/api/client.ts` 確認路徑與回應形狀，以 `page.route` 回應教師 snapshot／results／exports 與學生 snapshot／results；在 360×740 與 1280×800 各斷言：把「活動監控」標題捲到頂端後「產生完成版」`toBeInViewport()`、匯出完成後「下載完成版（.xlsx）」同樣可見、完成版區塊在逐題結果與監控逐題表之前、`scrollWidth <= clientWidth`、2000 字答案格寬 ≥ 表格寬 0.5 且 `textContent` 與原文相同、學生本組列含「本組」（SC-UI-004-01、02、04）。只用 `npx playwright test ui-polish-results.spec.ts` 執行，改版前先跑並記錄失敗；不改 `frontend/playwright.config.ts`、既有 E2E 檔與其斷言；後端 webServer 無法啟動時記 NOT_RUN。依賴：F004_P0。

### 故事 UI-5：教師結束後馬上找到完成版（P1，MVP）

- [X] T090 [UI-POLISH] [US5] 在 `frontend/src/components/Monitor.tsx` 為確認框與按鈕加 className（「確認結束」danger、「取消」secondary，文字與 `end()` 請求不變），保留 `ENDED` 時 `onResults()` 在逐題監控表之前的順序，新增選用 `onPhase?(state)` callback 回報已輪詢到的 `snapshot.state`（不新增請求）；在 `frontend/src/components/Results.tsx` 的 `ExportPanel` 只加 className（主按鈕、狀態提示、下載／Google 開啟連結共用連結樣式，觸控高度 ≥44px，文字不變）；在 `frontend/src/styles.css` 只編輯結束確認與完成版相關規則，使用 003 T079 的變數。獨立測試：T088 中確認框與完成版相關斷言由失敗轉通過。依賴：T088,T079。
- [X] T091 [UI-POLISH] [US5] 在 `frontend/src/pages/TeacherPage.tsx` 的 003 步驟清單加第 6 步「結束並下載完成版」，由 `Monitor` 的 `onPhase` 推導：`ACTIVE`→5、`ENDED`→6，載入中不標示；不新增 API、狀態欄位或可操作元件。同步把 003 T078 新建的 `frontend/tests/ui-polish.test.tsx` 中 `ENDED` 案例的期待由 5 改為 6（`ACTIVE`→5 等其他斷言不動），並在 `ui-polish-results.test.tsx` 斷言取消結束後仍為 5（SC-UI-004-03；人是否看得懂記「未驗證」）。與 003 T080、T081 同檔，不可平行。依賴：T090,T080,T081。

### 故事 UI-6：結果在手機上讀得下去（P1）

- [X] T092 [UI-POLISH] [US6] 在 `frontend/src/components/Results.tsx` 的逐題結果表加 `<colgroup>`（順位約 3.5em、組別約 24%、答案其餘）與表格 class，答案格 inline `whiteSpace` 改為 `answer-text` class（保留換行、自動斷行、不截斷、不摺疊）；逐題結果表與參與摘要表的本組列，組別名稱都包一個 span，後接 `<span className="own-tag">本組</span>`（保留 `tr.own` 底色）；摘要表與「下載結果 CSV」沿用同一表格／連結 class，說明文字不變；在 `frontend/src/styles.css` 只編輯結果表相關規則（`.result-table { table-layout: fixed }` 等）。與 T090 同檔，不可平行。獨立測試：T088 結果相關斷言與 T089 由失敗轉通過。依賴：T090,T089。

### 故事 UI-7：揭曉只換外觀、不改行為（P2）

- [ ] T093 [UI-POLISH] [US7] 在 `frontend/src/styles.css` 把 `.reveal-bar`、略過按鈕、`quizflow-pop` 的色值改用 003 變數並達對比門檻；`Results.tsx` 的揭曉 JS、`REVEAL_STEP_MS`／`REVEAL_TOTAL_MS`、sessionStorage 規則、略過按鈕文字與位置、keyframes 時長一律不改；保留既有 `prefers-reduced-motion` 全域規則。獨立測試：`frontend/tests/reveal.test.tsx` 5 案不改斷言全部通過。依賴：T092。

### 收尾：鍵盤、對比、既有測試、守門與共同驗收

- [ ] T094 [UI-POLISH] 只用鍵盤走過結束確認、完成版、結果、揭曉略過與學生結果，確認焦點可見且順序與閱讀順序一致；以實際色值計算本增量色組對比（本文 ≥4.5:1、大字與圖形 ≥3:1）並把數值記入 `docs/OPERATIONS-LOG.md`（SC-UI-004-04）。若 `results.test.tsx`、`summary.test.tsx`、`results-csv.test.tsx`、`live.test.tsx` 因 span 或 class 改動找不到元素，只改**定位步驟**，不得改期待結果、刪減案例或斷言；既有 `tests/e2e/` 三檔不修改（SC-UI-004-05）。跑 `frontend` 的 `npm test` 與 `npm run build`，T088 由失敗轉通過；再跑 `npx playwright test ui-polish-results.spec.ts`，T089 通過；命令與結果記入 `docs/OPERATIONS-LOG.md`。依賴：T091,T092,T093,T083。
- [X] T095 [UI-POLISH] 零變更守門（004 部分，SC-UI-004-06）：與 003 T086 相同，單條執行 `git diff --name-only 86033dc -- backend frontend/src/api frontend/src/state specs/_shared common diagrams tools tests/fixtures tests/e2e/fixtures.ts tests/e2e/student.spec.ts tests/e2e/teacher.spec.ts`，再單條執行 `git status --porcelain --` 加同一組路徑；兩者皆須為空。非空即停並回報，不得以還原他人檔案、修改 `tools/` 或 validator 湊空。依賴：T094,T086。
- [ ] T096 [UI-POLISH] **003＋004 共同本輪驗收（人工，SC-UI-004-07；只記本輪實測，既有歷史條目不因本任務標為全 PASS）：** 在原生 Windows Chrome 以 Teacher／A1／A2／B1 四個隔離 context；先實測核對 `tests/fixtures/workbooks/軟工期末專案_題組_範例.xlsx` sha256 為 `e7e3435064d05f129fca9c30e2faaf8b318a47c27ab2e80e2af7be4bb7f66f7f`、`tests/fixtures/workbooks/variants/single_shifted.xlsx` 為 `89e547ae6fb8354d6e80ad95d5227bc4db886e5d1028400d5161a57d9a0bd343`，不符即停；兩份檔案各走完整 UI：匯入、預覽／校正、確認映射、開始、A 組與 B 組同題依序送出得到第一與第二名、題組少一格被拒且不占順位、確認結束（含先取消一次確認 phase 不變）、產生並下載完成版；以 openpyxl 逐格比對下載檔與原檔：只有預期勝出答案格改變，shifted 的 I8／I10 正確，舊 G5 不變、未答格不變，原檔 sha256 不變；桌面 1280×800 與手機 360×740 截圖（去敏：不含組別密碼與工作階段資訊），逐張實際看圖並記錄觀察（含完成版區塊與長答案）；跑 `frontend` 的 `npm test` 與 `npm run build` 作為驗收當次的自動回歸。結果記 `docs/OPERATIONS-LOG.md`，未執行者標 NOT_RUN。依賴：T095,T084。
- [ ] T097 [UI-POLISH] 本輪三圖↔碼↔測試核對（004 部分，與 003 T087 一起記錄）：對 `Results.tsx`、`Monitor.tsx`、`TeacherPage.tsx`、`styles.css` 的本輪改動逐一對照 `diagrams/component.puml`、`class.puml`、`sequence.puml`，確認未新增元件、服務、呼叫、狀態或介面（`onPhase` 為 TeacherUI 內部資料傳遞）；把 UI-004-01～09 與 SC-UI-004-01～07 各自對應到通過的測試（T088、T089）或人工檢查（T094、T096），未覆蓋者標 NOT_RUN；結果記入 `docs/OPERATIONS-LOG.md`。**不**完成 T072、不在 `docs/diagram-code-review.md` 簽核、不解決 sequence 圖未畫 xlsx 匯入的既有缺口；若發現需改圖，停下回報。依賴：T096,T087。

### 依賴與執行順序

- 004 內：T088 → T090 → T091；T089、T090 → T092 → T093；T091、T092、T093 → T094 → T095 → T096 → T097。
- 跨 003：T090 需 T079（變數）；T091 需 T080、T081（同檔 `TeacherPage.tsx` 依序改）；T094 需 T083；T095 需 T086；T096 需 T084；T097 需 T087。
- 可平行：T088 與 T089（不同新檔）。T090、T092、T093 都改 `Results.tsx` 或 `styles.css`，依序進行；`styles.css` 與 003 分段編輯並由同一人合併。
- MVP：T088～T091（完成版位置與步驟 6）；T092 完成長答案可讀性；T093 為揭曉外觀。
- 實作進度（2026-11-15，Stage 05 `/speckit-implement`；細節見 `docs/OPERATIONS-LOG.md`）：T088、T090、T091 已完成並勾選（`npm test` 15 檔 96 案通過、`npm run build` 成功）。T091 對 003 新測試的修改：該檔原本沒有 `ENDED` 案例，只把步驟清單期待由五步改為共同六步，`ACTIVE`→5 不變。T092 程式已改，但驗收要求 T089 由失敗轉為通過，T089 尚未實跑，所以不勾。T093 程式已改，`reveal.test.tsx` 5 案沒改斷言、全部通過；因依賴 T092，也不勾。T089 的兩個新檔已寫，未實跑（NOT_RUN）。T094～T097 需要鍵盤走查、真 Chrome、截圖或共同驗收，都未做；T096 留到下一階段。
- 驗收結果（2026-11-15，Stage 06；細節見 `docs/OPERATIONS-LOG.md` 與外部證據 `stage-06-acceptance-record.md`）：最終一輪 E2E 25/25 通過。
- **Stage 07 誠實收尾（同日，依外部獨立核對修正勾選；不改程式、不重跑）：**
  - **最終勾選：** T088～T092、T095。
  - **改回未完成：** T093、T094、T096、T097。
  - **T096：PARTIAL。**
    - **已通過：** 兩份來源 sha256 前後相同；Teacher／A1／A2／B1 完整 UI 流程；名次；題組少一格被拒；A2 轉唯讀；下載。逐格「值」只在預期勝出格改變（題組 H5、H6、G11；shifted I8、I10），G5、未答格、合併格、欄寬、列高都不變。
    - **未驗收：** 題組完成版 6 個題目格（C5、C6、C8、C9、C11、C13）的原始 alignment 欄位 `shrinkToFit` 由 False 變成 None，見外部 `independent-raw-alignment.json`。照字面看，「其他樣式原樣」沒有完全滿足。
    - **可確定的：** 既有 exporter 本輪沒有修改（`backend` 相對 `86033dc` 沒有 diff）。
    - **沒有驗證的：** 差異的成因，以及在 Excel 中的實際呈現。沒有用改版前的 UI 跑同一份 fixture 對照，所以不斷定是後端序列化。
    - **關於比對方法：** openpyxl 的一般物件相等會把這一項正規化掉，所以 `independent-workbook-diff-corrected.json` 的 `literal_style_diffs` 為空，不能取代原始欄位比較。
    - **關於測試：** E2E helper 只對這一種差異精確容許，這是測試範圍的選擇，不代表需求完整 PASS。
  - **T093：** 揭曉配色已改、`reveal.test.tsx` 5 案通過；reduced motion 下實際沒有動畫，沒有在瀏覽器驗證。
  - **T094：** 已用真 Chrome 鍵盤走過完成版、結果、揭曉略過、學生結果；進行中的「結束活動」與確認框沒有用鍵盤走過；對比是手算。
  - **T097：** 依賴 T096。三圖↔碼↔測試的對照已寫在外部證據，但 SC-UI-004-07 是 PARTIAL。
  - **T089 的流程偏差：** 測試寫在改版之後，「改版前先跑並記錄失敗」沒有做，也不事後補造。

## 號誌視覺增量任務（2026-11-15，004 範圍；主任務清單）

由 `/speckit-tasks` 產生（args 存於外部證據 `11-tasks-args.txt`）。`& ./.specify/scripts/powershell/setup-tasks.ps1 -Json` 實際執行後，回傳 FEATURE_DIR `specs/004-results-export`；AVAILABLE_DOCS 為空，因為 plan 決定不產生 feature 層的 research／data-model／contracts／quickstart。上方任務的正文與勾選都不改。

- **依據：** [spec](spec.md) 與 [plan](plan.md) 檔尾的「號誌視覺增量」。
- **與 003 的關係：** 003 範圍的 T098～T103 在 [003 tasks](../003-live-quiz/tasks.md)。
- **故事代號：** US10 是故事 SIG-3（結果頁）；教師作答中與已結束的指令區屬 US8（SIG-1）在 004 檔案中的部分。
- **編號與狀態：** 從 T104 接續，已同步 [feature-map.json](../feature-map.json)；全部未開始，結果 NOT_RUN。

**範圍提醒：**
- 不改排名、最快有效提交判定、回填、完成版內容與檔名、CSV、揭曉行為、API、資料結構。
- 原 70 案前端測試、既有三個 E2E 檔、playwright config 都不動。
- T096 的 6 格 raw alignment 差異維持 PARTIAL，不改後端，也不宣稱全樣式 PASS。

### 基礎（先寫失敗測試）

- [X] T104 [SIGNAL]（依賴：T098。）新增會失敗的呈現測試 `frontend/tests/signal-004.test.tsx`。
  - **Monitor 作答中：**
    - 頂端 `.signal-band.signal-live` 內有 ▶ 加大字「作答中」，保留輔助文字「活動階段：進行中」。
    - 「結束活動」在指令區內，而且只有一個。
    - 摘要依序有：已提交題數／總題數（由 `submitCount` 計算）、已加入人數、連線、最後更新。
    - 按「結束活動」後，既有確認框在指令區內展開，內容與按鈕不變。
  - **Monitor 已結束：** `.signal-band.signal-done` 有 ■ 加「已結束」字樣，完成版區塊緊接其後。
  - **Results：**
    - `ol.result-overview` 在 DOM 上位於參與摘要之前、第一題詳細之前。
    - 每格是「題號 N」（加工作表名稱）＋最快組別名，或「本題無人有效提交」；格子不用 `article`。
    - 參與摘要在總覽之後、詳細之前。
    - 「不代表答案正確」字樣在總覽附近。
    - 最快標示不再帶綠色的 `winner` 色彩 class，原字樣「最快有效提交 X」完整保留。
  - **請求不變：** 斷言請求路徑與 payload 和改版前相同。
- [X] T105 [P] [SIGNAL]（依賴：T098。）新增會失敗的窄版 E2E `tests/e2e/signal-layout-004.spec.ts`，用 `page.route` 回應合成資料，沿用 `tests/e2e/signal.fixture.ts`。
  - **教師 1920×1080 作答中（25 個活動、20 組）：** `.signal-band` 高度 ≤240px，且不超過視窗高 0.3；「結束活動」、已提交題數摘要與連線摘要都 `toBeInViewport()`。量測在確認框關閉時進行。
  - **教師 1920×1080 已結束：** `.signal-band.signal-done` 與「產生完成版」都 `toBeInViewport()`。
  - **結果頁：** 在 1280×800、360×740、320×640 下按略過，再把「逐題結果」捲到頂端。
    - 合成資料 8 題的總覽格全部 `toBeInViewport()`。
    - 總覽在參與摘要與詳細之前。
    - 沒有水平捲動。
    - 2000 字答案格的字級與其他答案格相同（以計算樣式判定）。
  - 只用 `npm.cmd --prefix frontend run e2e` 執行；改版前先跑一次並記錄失敗。

### 故事 SIG-1（004 部分）：教師作答中與已結束的指令區

- [X] T106 [SIGNAL] [US8]（依賴：T104,T105,T102。）修改 `frontend/src/components/Monitor.tsx`。
  - 頂端改為 `section.signal-band`：
    - 作答中用 `.signal-live`，內容是 ▶ 加大字「作答中」、既有「活動階段：進行中」輔助句、活動碼 `.band-code`（由 TeacherPage 經 props 傳入），以及 P2 摘要：已提交 x 題／共 y 題（不得與確認框文字重複成同一個嚴格比對字串）、已加入人數、連線、最後更新。
    - 已結束用 `.signal-done`，內容是 ■ 加大字「已定案」、既有「活動階段：已結束」。
  - 「結束活動」與確認框移入指令區。確認框內容、按鈕與 `end()` 請求都不變。
  - 結束後的 `onResults()`（完成版、結果）緊接在指令區之後；逐題監控表留在原位置（指令區之後）。
  - 輪詢、`onPhase`、請求都不變。
  - 「活動階段：進行中／已結束」「連線：…」「最後更新：…」在 DOM 中各只能出現一次，因為既有 `live.test.tsx` 與 `teacher.spec.ts` 用 getByText 找它們：原本的 `.monitor-status` 狀態列由指令區取代，不能同時保留兩份。
  - 本任務不改 `styles.css`；指令區需要的樣式回到 003 的 T101 處理（Stage 11 analyze I1、P1 補上）。

  獨立測試：T104 的 Monitor 部分與 T105 的教師部分由失敗轉為通過。

### 故事 SIG-3：先看到每題最快，再看細節（P1）

- [X] T107 [P] [SIGNAL] [US10]（依賴：T104,T105,T101。）修改 `frontend/src/components/Results.tsx`。
  - 在「逐題結果」標題與既有說明句之後，加入 `ol.result-overview`。
    - 每個 `li` 是「題號 N」（有工作表名稱時加上），再加最快組別名（只用粗體）或「本題無人有效提交」（虛線框，一般字重）。
    - 本組的格子加「本組」。
  - 順序：總覽 → 參與摘要（既有，位置在總覽之後、詳細之前）→ 既有逐題 `article` 與完整表。
  - h3 中的「最快有效提交 X」移除綠色 class，改用 `--ink` 粗體，字樣不變。
  - 總覽不參與揭曉動畫，從一開始就完整顯示。揭曉 JS、常數、略過、只播一次、減少動態都不改。
  - `ExportPanel` 不動。
  - CSS 加在 `styles.css` 的結果段：桌面最多 4 欄、≤480px 時 2 欄、≤340px 時 1 欄；字級不因欄數縮小。

  獨立測試：T104 的 Results 部分與 T105 的結果部分由失敗轉為通過。

### 收尾：更新本輪過時期待、完整回歸、after-signal、守門

- [X] T108 [SIGNAL]（依賴：T103,T106,T107。）跑 `npm.cmd --prefix frontend test` 與 `npm.cmd --prefix frontend run build`。
  - 若**本輪先前新增**的測試因呈現改變而期待過時，只更新那幾項並逐條記錄原因。可能涉及：`frontend/tests/ui-polish.test.tsx`、`frontend/tests/ui-polish-results.test.tsx`、`tests/e2e/ui-polish-mobile.spec.ts`、`tests/e2e/ui-polish-results.spec.ts`、`tests/e2e/ui-polish-workbooks.spec.ts`。例如：區塊順序改為指令區在前；`.monitor-status` 改由指令區取代；截圖遮罩要加入 `.band-code`。
  - 核心斷言不得放寬：請求不變、名次、唯讀、完成版位置、50 題送出鈕可見、焦點可見、長答案寬度。
  - 原 70 案與既有三個 E2E 檔不得修改，並且全部通過。
  - T099 與 T104 必須由失敗轉為通過。
- [X] T109 [SIGNAL]（依賴：T108,T100,T105。）跑 `npm.cmd --prefix frontend run e2e`（單工）。
  - **範圍：** 既有 8 案、本輪先前新增的 ui-polish 系列、T100、T105、T098 的截圖 spec（這次輸出寫到 `test-results/signal/after/`），以及 `ui-polish-workbooks.spec.ts` 的兩份同 hash 真 UI 流程。
    - 兩份檔案：題組範例 sha256 `e7e3435064d05f129fca9c30e2faaf8b318a47c27ab2e80e2af7be4bb7f66f7f`，`single_shifted.xlsx` sha256 `89e547ae6fb8354d6e80ad95d5227bc4db886e5d1028400d5161a57d9a0bd343`。
    - 流程要涵蓋：Teacher／A1／A2／B1、名次、題組缺小題被拒、A2 轉唯讀、先取消再確認結束、下載、openpyxl 逐格比對、原檔 sha 不變。
    - 為了 SC-SIG-003-01 與 SC-SIG-004-01，workbooks 流程要加截教師 1920×1080 的等待中、作答中、已結束首屏，以及學生 320 寬的可作答、已提交。
  - **看圖：** 用 Read 實際比較 after 和 before 各一般版與灰階版，逐張記錄：
    - 構圖差異（指令區、總覽、題號兩行、狀態列）。
    - 灰階下三態是否靠暗區位置可辨。
    - 是否只是換色。
  - **紀錄方式：** 失敗照實記錄，修正後重跑受影響的檢查。E2E 結束後若 PostgreSQL 有殘留，回報暫存資料夾與 PID，不自行關閉。
  - T096 的 6 格 raw alignment 差異維持 PARTIAL，不宣稱全樣式 PASS。
- [X] T110 [SIGNAL]（依賴：T109。）守門與本輪核對。
  - **守門：** 單條執行 `git diff --stat 86033dc -- backend frontend/src/api frontend/src/state specs/_shared common diagrams tools tests/fixtures tests/e2e/fixtures.ts tests/e2e/student.spec.ts tests/e2e/teacher.spec.ts frontend/playwright.config.ts`，再執行同一組路徑的 `git status --porcelain --`。兩者都必須是空的。
  - **本輪核對：**
    - 逐一對照 `diagrams/component.puml`、`class.puml`、`sequence.puml`，確認沒有新增領域服務、資料、API、呼叫或狀態；純展示的 props 與 state 不算領域狀態。
    - 把 SIG-003-01～08、SIG-004-01～08、SC-SIG-003-01～06、SC-SIG-004-01～05 各自對應到通過的測試或看圖紀錄，未覆蓋者標 NOT_RUN。
  - **不做：** 不簽 T072、不改圖、不處理 sequence 圖未畫 xlsx 匯入的缺口。
  - 結果記入 `docs/OPERATIONS-LOG.md` 與外部證據。

### 依賴與執行順序（號誌）

- 先 003 的 T098（before-signal）；任何產品程式都在 T098 之後才能修改。
- T098 → 003 的 T099、T100 與 004 的 T104、T105（四個可平行）→ T101 → T102、T103。
- 接著 T104、T105、T102 → T106；T104、T105、T101 → T107；T103、T106、T107 → T108 → T109 → T110。
- 跨 feature：004 依賴 003 的 T098、T101、T102、T103；003 不依賴 004。
- MVP：T098～T102 加 T106（教師三態指令區）；T103 是學生端；T107 是結果總覽。
- **實作進度（2026-11-15，Stage 12 `/speckit-implement`；細節見 `docs/OPERATIONS-LOG.md` 與外部證據 `stage-12-signal-implementation-record.md`）：T104～T110 已完成並勾選。**
  - **紅燈：** T104 的 vitest 3 案失敗、T105 的 E2E 5 案失敗；實作後全部轉為通過。
  - **最終結果：** vitest 17 檔 106 案通過（原 70 案沒有修改）；build（含 `tsc --noEmit`）成功；E2E 37 案通過，含既有 8 案、ui-polish 系列 17 案、兩份同 hash 的真 UI 流程與逐格比對、本輪新增的 7 案與 5 個截圖情境。
  - **看圖後修正：**
    - 監控表的順位、組別欄被長答案擠窄，改用結果表的固定欄寬。
    - 學生的「作答中・本題尚未提交」在 320px 寬會斷行，改成上下兩層。
    - 學生結束畫面的「活動已結束」原本沒有套用已定案樣式，已補上。
  - **本輪先前測試的更新：** `ui-polish-workbooks.spec.ts` 與 `ui-polish-results.spec.ts` 的截圖遮罩加入 `.band-code`，因為指令區新增了活動碼；核心斷言沒有放寬。
  - **T110 守門：** 用允許的 `git status --short`（相對 HEAD 86033dc，涵蓋 staged、unstaged 與 untracked）和 `git diff --stat` 檢查，守門路徑都沒有出現；`git diff --name-only 86033dc -- diagrams` 輸出為空。
  - **三圖：** 抽象層沒有變更，不簽 T072。
  - **T096：** 6 格 raw alignment 差異仍是 PARTIAL。

## 九項增量（QF-B04、QF-B08（各輪結果與匯出）、QF-B05（公布與鎖定）、QF-B07、QF-B02、QF-B06；2026-11-17 由早期 005～010 拆分併入）

任務 ID 與正文沿用早期拆分（歷史紀錄見 [docs/history/bonus-split-005-010](../../docs/history/bonus-split-005-010/README.md)），只把依賴改為符合四 feature 相依順序。標籤 [BF-0n] 即手冊 QF-B0n。規格見本 feature [spec.md](spec.md)「九項增量」一節。


**來自 005-join-and-projection：**

- [X] T126 [BF-04]（依賴：T123,F004_P0。）在 `test_join_projection.py` 新增投影案例並確認紅燈：WAITING／ACTIVE／ENDED 三階段的欄位隨階段變化；整份回應不含 password、answers、text、rank、winner、acceptedEventSeq 等鍵或答案文字；學生 cookie 不可讀、不存在的活動 404。
- [X] T127 [BF-04]（依賴：T126。）實作 `projection.projector_view()` 與 `GET /api/teacher/activities/{id}/projection`，使 T126 轉綠。
- [X] T128 [BF-03] [BF-04]（依賴：T125,T127。）新增 `frontend/tests/join-projection.test.tsx` 並確認紅燈：`url` 為 null 時不顯示 QR、只顯示可複製連結與說明；有 `url` 時顯示 QR 圖；學生頁以 `?code=` 預填活動碼且仍需密碼；投影頁三階段畫面、沒有任何按鈕、不顯示密碼。
- [X] T129 [BF-03] [BF-04]（依賴：T128。）實作 `JoinLink.tsx`、`ProjectorPage.tsx`、`StudentPage.tsx` 預填、`TeacherPage.tsx` 加入資訊區與「開啟投影頁」連結、`main.tsx` 路由；安裝 `qrcode@1.5.4` 與 `@types/qrcode@1.5.5`，使 T128 轉綠，前後端全部測試通過。

**來自 008-rounds：**

- [X] T144 [BF-08] [BF-09]（依賴：T143。）在 `test_rounds.py` 新增案例並確認紅燈：兩輪各自結果只含該輪提交；第 1 輪完成版在第 2 輪匯出前後的儲存格內容相同（xlsx 壓縮檔內含時間戳，不能比位元組）、兩輪匯出不互相覆蓋；`results.csv?round=1` 與 `?round=2` 各自內容；第 2 輪草稿編輯時第 1 輪映射與結果不變；不存在或尚未結束的輪不可匯出；沒有跨輪總榜欄位。
- [X] T145 [BF-08] [BF-09]（依賴：T144。）實作 `export` 依輪次的結果／CSV／完成版與 API `round` 參數，使 T144 轉綠且既有後端測試全過。
- [X] T147 [BF-08]（依賴：T145,T146。）新增 `frontend/tests/rounds.test.tsx` 並確認紅燈：結束後監看區有「準備下一輪」並送出 POST；快照回報準備中的輪（onRound）；過去的輪可選擇查看並以 `?round=` 讀取結果、以 `round` 匯出；學生頁顯示第 N 輪。**converge 缺口：**教師端「第 N 輪準備中」畫面與學生「未送出文字只列目前輪」沒有自動測試，列入手動驗收。
- [X] T148 [BF-08]（依賴：T147。）實作 `Monitor`、`TeacherPage.ActivityPanel`、`Results`／`ExportPanel` 的 `round`、`RoundHistory`、`StudentPage`，使 T147 轉綠且前端全部測試通過。

**來自 009-correctness-mode：**

- [X] T154 [BF-05] [009c]（依賴：T153。）在 `test_correctness.py` 新增案例並確認紅燈：有未定小題時公布 409 並列出；公布前學生結果 403、快照 `awaitingPublication`、投影「等待公布」、不含勝出或判定；公布前可改判；公布後改判 409；未公布不可匯出與準備下一輪。
- [X] T155 [BF-05] [009c]（依賴：T154。）實作 `POST /publish`、學生端與投影的等待公布、匯出與下一輪的公布前置條件，使 T154 轉綠。
- [X] T156 [BF-07] [009d]（依賴：T153。）在 `test_correctness.py` 寫 ⑦ 原例並確認紅燈：5 組交、判 2 組 → 只有分類數量、答對率 null；題組一小題全判完有答對率、另一小題 null；速度模式只有作答／未作答組數。
- [X] T157 [BF-07] [009d]（依賴：T156。）實作 `GET /review`，使 T156 轉綠。
- [X] T158 [BF-05] [BF-07]（依賴：T155,T157。）新增 `frontend/tests/correctness.test.tsx` 並確認紅燈：映射預覽有模式選擇並送出 PUT；教師結果頁在正確性模式顯示對／錯／未判按鈕與小題狀態、送出 PUT judgments、公布按鈕；學生在等待公布時看到「等待教師公布結果」；回顧表開啟後才讀取，速度模式不顯示答對率。
- [X] T159 [BF-05] [BF-07]（依賴：T158。）實作 `MappingPreview` 模式選擇、`Results` 判定與公布、`Review.tsx`、`StudentPage` 等待公布，使 T158 轉綠且前端全部測試通過。

**來自 010-export-details：**

- [X] T160 [BF-02] [BF-06]（依賴：T159。）更新 `diagrams/component.puml`（ExportService：正確性模式 CSV 欄位、export preview 與完成版同一 write set），重新產生 PNG 並記入 `diagram-render-log.md`。
- [X] T161 [BF-02]（依賴：T160。）新增 `backend/tests/integration/test_export_details.py` 並確認紅燈：速度模式 A 先 B 後 → 完成版只回填 A、CSV 有 A 第 1 與 B 第 2、表頭與加分前相同；正確性模式題組 ⑤ 例 → CSV 四列含 A 被判錯的 (2)、判定與本小題勝出欄正確。
- [X] T162 [BF-02]（依賴：T161。）實作 `csv_export` 正確性模式表頭與列，使 T161 轉綠且既有 CSV 測試全過。
- [X] T163 [BF-06]（依賴：T162。）在 `test_export_details.py` 新增案例並確認紅燈：題組兩小題一個有勝出 → 回填 1 格、1 小題無勝出、題組算有人提交；全錯算有人提交無勝出；無提交題數；速度與正確性模式都核對「預估回填格數 = 完成版 written_cells 數 = CSV 勝出列數」、CSV 筆數 = CSV 資料列數。
- [X] T164 [BF-06]（依賴：T163。）實作 `export.preview` 與 `GET /export-preview`，使 T163 轉綠。
- [X] T165 [BF-06]（依賴：T164。）新增 `frontend/tests/export-details.test.tsx` 並確認紅燈：匯出區有「匯出前統計」、打開才讀取、顯示來源範本、預計回填格數、題數與答案格數、無人提交與無勝出數、CSV 筆數；不出現確認視窗。實作 `ExportPanel` 預估使其轉綠且前端全部測試通過。

### 2026-11-17 續作手冊補缺（QF-B 測試缺口與修正；依 analyze 2026-11-17 報告）

- [X] T172 [BF-04] [BF-07] [BF-05]（依賴：T159,T148。）QF-B04／B07／B05 補測：`test_join_projection.py::test_projector_after_reload_follows_the_current_round_and_never_shows_the_prepared_one`；`test_correctness.py::test_review_is_teacher_only_per_round_and_shows_a_rate_once_fully_judged`（學生 401、全判完顯示答對率、各輪回顧）；`test_judging_and_publishing_at_the_same_time_are_serialized`（判定與公布同時送出：改判若成功就在公布結果內，否則 409）。首次執行即綠（既有行為）。
- [X] T173 [BF-06]（依賴：T165。）QF-B06／BF06-R04 失敗測試：`test_export_details.py` 的兩個 pending 案例（未公布時未定小題算 `pendingParts`，不算「有人提交但無勝出」）與 `frontend/tests/export-details.test.tsx`「shows the pending parts separately」；確認紅燈（`KeyError: 'pendingParts'`、畫面沒有「尚未判定」）。
- [X] T174 [BF-06]（依賴：T173。）修正 `export.preview`：UNDETERMINED 另計 `pendingParts`，「有人提交但無勝出」只算 NO_WINNER，題目層級需沒有勝出也沒有未定；`Results.tsx` 匯出前統計多一行「尚未判定到能確定結果：n 個小題（不算無勝出）」，使 T173 轉綠。
- [X] T175 [BF-02]（依賴：T165。）QF-B02 補測（`test_csv_export.py`）：文字型數字 007、1e3、3.10 原樣保留；同一請求編號重送不新增列、同組第二人不覆蓋。首次執行即綠（既有行為）。跨輪 CSV 只含指定輪已由 T144 的 `test_each_round_has_its_own_ranking_csv_and_export` 涵蓋。

### 2026-11-17 晚 Google Sheets 寫回原件（主責 004；匯入檢查在 002 的 T176～T178）

- [X] T179 [GSW]（依賴：T177,T175。）失敗測試（`test_native_sheets.py`）：寫回只改原件的勝出目標格、快照不變、不建任何副本；目標格被改則 409 `TARGET_CHANGED` 且寫入請求數為 0；目標格以外被改照常寫入並回報 `otherChanges`、那些格不變；讀回不一致不顯示成功；同一操作重送與「寫入成功但回覆遺失」後重送只寫一次；無勝出不寫；授權範圍不足或無編輯權時寫入請求數為 0；原件已刪除（404）明確回報；快照中的工作表在原件被改名或刪除時停止且不寫。同時把既有「完成版副本」案例改寫為寫回原件。確認紅燈。
- [X] T180 [GSW]（依賴：T179。）migration `0011_native_write_back`（ExportArtifact `target_id`、`snapshot_values`、`other_changes`，kind 加 `NATIVE_RESTORE`）與 model；改寫 `native_sheets.create_export` 為寫回原件（三態比對、只寫快照值的目標格、讀回、冪等），使 T179 轉綠。
- [X] T181 [GSW] [BF-05] [BF-08]（依賴：T180。）失敗測試再實作：原生寫回可指定輪次、各輪寫各自來源的原件；正確性模式未公布 409 `NOT_PUBLISHED`、公布後逐小題寫入；`round_info` 每輪回 `sourceKind`。
- [X] T182 [GSW]（依賴：T180。）失敗測試再實作：`POST /exports/{id}/restore` 只把仍等於本系統寫入值的目標格改回快照值，被他人改過的格列出不動，讀回核對，重送冪等，學生 401。
- [X] T183 [GSW]（依賴：T181,T182。）前端：先寫失敗測試（`native-sheets.test.tsx`：寫回按鈕、寫入格數、原件其他修改提示、`TARGET_CHANGED` 列出格子、還原需確認、匯出前統計在原生來源標示「將寫入原本的 Google 試算表」（GSW-R11）；`rounds.test.tsx`：各輪依 `sourceKind` 決定寫回或 xlsx），再改 `Results.tsx`、`RoundHistory.tsx`、`TeacherPage.tsx`。
- [X] T184 [GSW]（依賴：T183。）converge：三圖 BF-0n 改 QF-B0n、標題與圖例改為「設計先行引導，現已實作」、class 圖補活動封存／命名／草稿儲存與寫回欄位（以 migration 為準），重新產圖；更新 `docs/diagram-code-review.md` 追溯表、`docs/bonus-manual-test.md` 真 Google 帳號步驟、results.csv 的 QF-GSW 列，全套回歸。

### 2026-11-23 投影入口在每個階段都可開啟（QF-B04；BF04-R05）

- [X] T187 [BF-04]（依賴：T129。）新增 `frontend/tests/projector-entry.test.tsx` 並確認紅燈（6 案全紅：找不到「開啟投影幕」）：準備、作答中（監控頁頁首、在「結束活動」旁、不在主控台內）、已結束、等待公布（正確性模式）、準備下一輪都有「開啟投影幕」；連結以新分頁開啟 `/teacher/projector?activity=<同一活動>`，以該網址開投影頁只讀該活動的投影 API、不顯示組別密碼與按鈕。
- [X] T188 [BF-04]（依賴：T187。）新增 `frontend/src/components/ProjectorLink.tsx`，由 `Monitor.tsx` 頁首（ACTIVE、ENDED）、`TeacherPage.tsx` 加入資訊區（準備階段）與「準備下一輪」提示區共用；`teacher-v2.css` 加 `.tv2-actions` 排版。使 T187 轉綠並跑全套回歸。組別密碼顯示行為不變（收合方案只提案，見 docs/OPERATIONS-LOG.md 2026-11-23）。

## 收尾驗證增量（2026-11-20）
- QF-B05／QF-B06／QF-B07／QF-B08：測試本輪成功判定／公布刷新、歷史輪不被污染。QF-B02／QF-B04既有測試回歸、實體投影另外留待條件齊備。
