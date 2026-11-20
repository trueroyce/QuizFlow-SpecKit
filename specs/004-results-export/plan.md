# 004-results-export｜實作計畫

狀態：G1／G2 由使用者以 SpecKit 組代表身分先行核准（2026-11-06），組長於 PR review 複核。根目錄三張 .puml 已有，CLI PNG 與人工看圖已完成（commit 9c80230、80fb068）。

## 由圖到責任

先讀 [component](../../diagrams/component.puml)、[class](../../diagrams/class.puml)、[sequence](../../diagrams/sequence.puml) 對應部分。三圖為全系統共享藍圖，更新由一位整合者合併，不能各 feature 複製一份。

- 元件：ExportService、ProjectionService final results、Results、TeacherUI end confirmation。
- 資料：final results projection、completed workbook、CSV rows、participation summary。實體、欄位與唯一約束只維護於 [共享資料模型](../_shared/data-model.md)。
- 共用契約只維護於 [API 契約](../_shared/contracts/api-contract.md)，不在這裡重新定義 payload。
- 技術細節：只需擴讀 [共享設計](../_shared/plan.md) 的「回填、CSV、摘要、Snapshot與重連」；工具與選型風險查 [research](../_shared/research.md)。
- 預定程式：backend/app/services/export.py；projection.py；frontend/src/components/Results.tsx；教師結束與學生結果區塊。以上路徑尚無產品程式。
- 預定測試：backend/tests/integration/test_results_export.py；tests/e2e/teacher.spec.ts；student.spec.ts。先寫失敗測試，再依 [tasks](tasks.md) 實作。

## Clarify 決定落實

完整問答在 [spec](spec.md)；標「待核定」者是本線立場，待兩組代表核定並告知 OpenSpec 組。對照總表在 [共享設計](../_shared/plan.md) 的「Clarify決定落實」。

- 本輪只做 xlsx 完成版；CSV、組別摘要、揭曉動畫（P1）與原生 Sheets 匯出延後。
- ExportService：透過 xlsx adapter 寫入，不直接使用 openpyxl；不調整列高、欄寬或換行（待核定）。
- 已知遺失物件：必要內容核對通過才可下載，並標示「以下物件未保留」和清單；核對失敗不提供檔案（待核定）。
- 全無有效提交：可匯出，提示「本次沒有勝出答案，內容與原學習單相同」（待核定）。
- 學生端：偵測到 ENDED 自動切結果頁並提示「活動已結束」；未送出草稿可複製，並標明未送出、不計入（待核定）。
- 教師端：結束確認框顯示已提交題數與總題數並提示不可復原；下載檔名「原檔名_完成版.xlsx」；結果頁用「最快有效提交」，不用「正確」。

## 驗證與整合

Given A 第一、B 第二且另一題未答的活動，When 取消／確認結束、查結果與重複匯出，Then 取消不改 phase，確認後 winner 及順位同源、未答無假答案、原件不變；學生只在 ENDED 取得他組結果。

風險優先：只取 winner 的全部小題、未答維持原樣、賽前洩漏、CSV 公式注入、把速度當正確率、手機與 reduced motion。

任務依賴 gate 的展開見 [feature map](../feature-map.json)；它是待達成的前置清單，不是完成證明。跨 feature 以共享契約和 fixture 起步；同檔案不平行改，API／模型／三圖由指定整合者 review。全系統測試、人工驗收與交付任務只在 [共享 tasks](../_shared/tasks.md)。

## UI 增量規劃（2026-11-15，美工改版）

狀態：Draft；尚未實作，所有檢查 NOT_RUN。依 [spec](spec.md) 檔尾「UI 增量」的 UI-004-01～09 與 SC-UI-004-01～07 規劃，並沿用 [003 plan](../003-live-quiz/plan.md) 檔尾「UI 增量規劃」的設計基準。

**產生方式與保護性偏離：** 由 `/speckit-plan` 產生。`& ./.specify/scripts/powershell/setup-plan.ps1 -Json` 實際執行，回報「Plan already exists ... skipping template copy」，回傳 FEATURE_DIR `specs/004-results-export`、BRANCH `004-results-export`；上方既有內容未改。本段追加在檔尾，依 plan 範本章節撰寫。本輪沒有資料模型或 API 變更，因此不產生 feature 層 `research.md`、`data-model.md`、`contracts/`、`quickstart.md`；研究結論寫在「設計選項與決定」，驗證步驟寫在「驗證方式」，共享模型與契約仍只在 `specs/_shared`，不新增副本。

### 摘要

把結束確認、完成版匯出、逐題結果（含摘要、CSV 連結、揭曉）與學生結束畫面套用 003 的同一組 CSS 變數；結果表讓答案欄占大部分寬度；本組列加「本組」文字；以測試守住「完成版區塊在結果與監控逐題表之前」；教師步驟標示延伸第 6 步。後端、API、授權、匯出內容、揭曉行為不動。

### 技術背景

- **語言／框架：** 沿用 TypeScript＋React＋Vite，不新增依賴、外部字型或 UI 套件；色值、字級、間距只用 003 T079 在 `frontend/src/styles.css` `:root` 建立的變數。
- **修改範圍（預定）：**
  - `frontend/src/components/Results.tsx`：`Results` 的逐題表與摘要表加 className 與 `<colgroup>`（順位、組別窄欄，答案欄其餘寬度），答案欄的 inline `whiteSpace` 改為 class；本組列的組別格加 `<span className="own-tag">本組</span>`（組別名稱另包一個 span，讓既有以組名找元素的方式仍可用）；`ExportPanel` 的按鈕、提示、下載連結只加 className。揭曉的 JS、`REVEAL_STEP_MS`／`REVEAL_TOTAL_MS`、sessionStorage 規則、略過按鈕文字一律不改。
  - `frontend/src/components/Monitor.tsx`（004 主責；003 不改此檔）：確認框按鈕維持「確認結束」danger、「取消」secondary，只加 className；`ENDED` 時 `onResults()` 已在逐題監控表之前呈現，保留此順序；新增 `onPhase?(state)` callback，把已取得的 `snapshot.state` 回報給 `TeacherPage`。不改輪詢、`end()` 請求或題數計算。
  - `frontend/src/pages/TeacherPage.tsx`：003 T080 的步驟清單加第 6 步「結束並下載完成版」；推導改為 `ACTIVE`→5、`ENDED`→6（由 `Monitor` 的 `onPhase` 得知）。**必須在 003 T080／T081 完成後才改，同檔不可並行。**
  - `frontend/src/styles.css`：結果表、摘要表、`own-tag`、揭曉列、完成版區塊的樣式改用變數；與 003 分段編輯（本增量只動結果／揭曉／匯出相關規則），由同一人合併。
  - `StudentPage.tsx` 不需改（本組標記在共用的 `Results.tsx`；「活動已結束」位置屬 003 UI-003-06）。
- **不得變更（守門，同 003）：** `backend/`、`frontend/src/api/`、`frontend/src/state/`、`specs/_shared/`、`common/`、`diagrams/`、`tools/`、`tests/fixtures/`、既有 `tests/e2e/fixtures.ts`、`student.spec.ts`、`teacher.spec.ts`、`frontend/playwright.config.ts`。
- **測試：**
  - 新增 `frontend/tests/ui-polish-results.test.tsx`（vitest）。
  - 新增窄 Playwright `tests/e2e/ui-polish-results.spec.ts` 與合成 fixture `tests/e2e/ui-polish-results.fixture.ts`（50 題已結束結果、1 筆 2000 字答案、1 道題組多小題、1 道無人提交；合成文字，不從官方 xlsx 導出）；以 `page.route` 回應教師 snapshot、results、exports 與學生 snapshot、results。既有 config 仍會啟動後端 webServer（與 003 T085 同樣的 MEDIUM 限制；後端起不來時記 NOT_RUN，不改 config）。
  - **跨增量測試修改：** 003 T078 新建的 `frontend/tests/ui-polish.test.tsx` 中「非 `WAITING`→5」的 `ENDED` 案例，在本增量改為期待 6；`ACTIVE`→5 不變。該檔是本輪新檔，不是組長既有測試；其他斷言不動。
- **目標平台／效能：** 同 003（360×740、1280×800，Chrome）；無新網路請求。
- **規模：** 3 個元件／頁面檔、1 份樣式檔、3 個新測試檔、1 個本輪新測試檔的一個期待值。

### Constitution Check（設計前後各檢查一次，皆通過）

| 原則 | 本增量的判定 |
|---|---|
| I 同一產品、兩種流程 | 不改 47 FR、P0／P1、共同限制；功能集合不變。外觀只用本線變數，實作時不開啟、不參考 OpenSpec 組畫面或樣式檔。 |
| II 有效提交的唯一權威 | 不碰提交、順位、結束交易；步驟 6 是顯示推導，不寫回伺服器。 |
| III 資料最小暴露 | 學生結果仍只在 `ENDED` 取得；「本組」標記只用已有的 `highlightGroupId`，不新增資料。 |
| IV 動態映射、原件不可變 | 不改匯出、回填、檔名；完成版內容只由共同驗收的 openpyxl 比對確認。 |
| V 先測試 | 先寫 `ui-polish-results.test.tsx` 與 `ui-polish-results.spec.ts` 並記錄失敗，再改元件；既有測試期待不變。 |
| VI 簡單架構 | 無新服務、依賴；只加 className、colgroup、一個 span、一個 callback。 |
| VII Diagram First | 見下方：三圖不需改。 |

### 圖影響評估（Diagram First，plan 前核對）

- **實測：** 原生 PowerShell 單獨執行 `git diff --name-only 86033dc -- diagrams`，輸出為空：工作樹圖源與基線沒有 git 可見的內容差異。PNG 三檔：使用者告知與歷史 hash（[diagram-render-log.md](../../diagram-render-log.md)）相同；本輪**未重算**。工作樹 `.puml` 與紀錄的位元組 hash 不同一事（01d 實測），原因**未證明**，本輪不推定。
- **component.puml：** 只有 `TeacherUI`、`StudentUI` 兩個整體元件（第 11～12 行）；`TeacherUI --> ActivityService : create / start / confirmed end`（第 33 行）、`TeacherUI --> ProjectionService`（第 36 行）、`TeacherUI --> ExportService : export after ENDED`（第 38 行）、`StudentUI --> ProjectionService`（第 37 行）已涵蓋本段所有呼叫。
- **sequence.puml：** 「Concurrent teacher end」（第 145～165 行）與「Export only after ENDED」（第 179～217 行）已畫出確認結束與匯出；學生 `ENDED` 才取得公開結果（第 171 行）。本段不改任何訊息或順序。
- **class.puml：** 無 UI／Page 類別（Grep 0 筆）；`ExportArtifact` 等實體不受影響。
- **設計比對：** 不新增元件、服務、呼叫、領域狀態或介面。`Monitor` 以 `onPhase` 回報已取得的活動階段給 `TeacherPage`，是 TeacherUI 內部元件間資料傳遞，不是新的服務呼叫；表格欄寬、本組文字、色組都在三圖粒度之外。
- **結論：** 沿用三圖，不修改、不重新渲染 PNG。**本輪沒有渲染、沒有人工看圖、沒有任何簽核。** sequence 圖未畫 xlsx 匯入、T072 未完成等既有缺口不因本輪解決。實作中若發現需要新元件、狀態或介面，停下回報。

### 設計選項與決定

**選項 A：小幅層級整理。** 沿用 003 的 CSS 變數；只調結果表欄寬（colgroup＋`table-layout: fixed`）、以測試守住完成版區塊順序、本組文字標記、色組對比與按鈕主次。
- 好處：只動 className 與少量標記；揭曉與匯出行為、既有測試幾乎不受影響；與 003 同一套基準。
- 壞處：結果頁仍是表格外觀，手機上長答案仍很長（只是寬度夠、可讀）。

**選項 B：較大主題調整。** 結果改為每組一張卡片、重做揭曉與匯出版面、建立自訂徽章家族（順位徽章、勝出徽章、本組徽章）。
- 好處：手機上視覺更整齊。
- 壞處：改掉 table 語意，`reveal.test.tsx`、`results.test.tsx`、`summary.test.tsx` 以 `article`／表格定位的方式全要調整；揭曉的動畫目標隨結構改變，容易碰到「不變略過揭曉行為」的界線；一輪做不完。

**最強失敗例：** (a) 手機 360 px、50 題已結束時，「產生完成版」或「下載完成版（.xlsx）」被逐題結果或監控逐題表推到很遠，教師以為沒有下載；(b) 2000 字答案在三欄自動版面的表格中被擠成窄欄，或因長字串撐出水平捲動。A 以「完成版區塊固定在監控標題之後、結果之前」（既有順序，用測試守住）擋住 (a)，以固定欄寬讓答案欄 ≥50% 並 `overflow-wrap: anywhere` 擋住 (b)。B 也能擋住，但代價過大。

**決定：採 A。** 具體：
1. **表格：** `.result-table { table-layout: fixed; }`；`<col class="col-rank">` 約 3.5em、`<col class="col-group">` 約 24%、答案欄其餘（Stage 03 analyze U1 修正：原 28% 在 360 px 下答案欄只約 53%，太接近 50% 門檻）；答案格 `.answer-text { white-space: pre-wrap; overflow-wrap: anywhere; }`。摘要表用同一表格樣式（不用 fixed 欄寬）。
2. **本組：** 本組列保留 `tr.own` 底色，組別格加「本組」文字標籤（以邊框＋文字呈現，不只顏色）。
3. **完成版區塊：** `ExportPanel` 為 `card`，「產生完成版」是唯一實心主按鈕；`notice`／`warning`／`error` 用 003 的狀態色組；下載與 Google 開啟連結用同一連結樣式（加大觸控高度 ≥44px），文字不變。
4. **確認框：** 警示色組；按鈕主次不變；不加焦點移動（spec 假設：列候選）。
5. **揭曉：** `.reveal-bar` 與 `quizflow-pop` 的顏色改用變數並達對比；keyframes 時長、延遲計算、略過按鈕位置不變；既有 `prefers-reduced-motion` 規則保留。
6. **步驟 6：** `TeacherPage` 的步驟清單加第 6 步；`ACTIVE`→5、`ENDED`→6；載入中不標示（同 003）。

### 已知、推測、未知

- **已知（本輪讀檔核對）：** `Monitor.tsx` 在 `ENDED` 時 `onResults()`（第 73 行）位於逐題監控表（第 74～92 行）之前，`TeacherPage.tsx` 第 359～363 行傳入 `ExportPanel` 再 `Results`，所以完成版已在結果之前；確認框已有題數與不可復原文字（第 66～72 行）；`Results.tsx` 答案格用 inline `whiteSpace: pre-wrap`（第 136 行），本組列只有 `tr.own` 底色（第 133 行、`styles.css` 第 48 行）；揭曉常數在第 36～37 行；`styles.css` 第 21 行 `th, td` 已有 `overflow-wrap: anywhere`；既有 E2E `teacher.spec.ts` 以「結束活動」「確認結束」「產生完成版」「下載完成版（.xlsx）」定位（第 45～60 行），本增量不改這些名稱；`reveal.test.tsx` 以 `article` 角色與 `animationDelay` 斷言；`git diff --name-only 86033dc -- diagrams` 為空（本輪實測）。
- **推測（需實作時量測）：** 360 px 下 `main`＋`card` 內距後表格約 294px；順位 3.5em（約 56px）＋組別 24%（約 70px）後，答案欄約 168px、約 57%（Stage 03 更正原「約 60%」的估算）；2000 字答案高度會很高但不水平捲動；`own-tag` 加在組別格後，以 `getByText("第 1 組")` 找組名的既有測試若依賴整格文字可能需改定位（只改定位，不改期待）。`TeacherPage` 目前是否已能從活動清單知道 `ENDED` 不確定，因此用 `onPhase` 取已輪詢到的狀態。
- **未知：** 003 T079 最終的變數名稱（本增量依其結果套用）；後端 webServer 在 Playwright 窄回歸中能否啟動（同 003 M1）；人是否覺得結果好讀、步驟是否看得懂（未驗證，不作通過條件）；確認框開啟時鍵盤焦點落點是否需要改善（候選，不實作）。

### 結構

```text
specs/004-results-export/
├── spec.md               # 檔尾追加 UI 增量（本輪）
├── plan.md               # 本段（本輪）
├── tasks.md              # 檔尾追加 UI 增量任務（/speckit-tasks）
└── checklists/requirements.md   # specify 品質清單（本輪新建）

frontend/src/components/Results.tsx, Monitor.tsx
frontend/src/pages/TeacherPage.tsx     # 003 T080/T081 之後
frontend/src/styles.css                # 與 003 分段
frontend/tests/ui-polish-results.test.tsx   # 新增
frontend/tests/ui-polish.test.tsx           # 003 本輪新檔；只改 ENDED 期待為 6
tests/e2e/ui-polish-results.spec.ts         # 新增
tests/e2e/ui-polish-results.fixture.ts      # 新增
```

### 驗證方式（下一階段執行，本輪未執行）

1. **零變更守門：** 與 003 T086 同一組路徑與命令，兩者皆須為空；非空即停並回報。
2. `frontend`：`npm test`、`npm run build`；`ui-polish-results.test.tsx` 先失敗後通過；`reveal.test.tsx`、`results.test.tsx`、`results-csv.test.tsx`、`summary.test.tsx` 斷言數不減、期待不改。色組以實際色值計算對比並記錄。
3. **窄回歸：** 只跑 `npx playwright test ui-polish-results.spec.ts`；360×740 與 1280×800 各一次：教師 `ENDED` 頁把「活動監控」標題捲到頂端後「產生完成版」`toBeInViewport()`；模擬匯出完成後下載連結同樣可見；完成版區塊 DOM 順序在逐題結果與監控逐題表之前；`document.documentElement.scrollWidth <= clientWidth`；2000 字答案格寬 ≥ 表格寬 0.5 且 `textContent` 與原文相同；學生結果本組列含「本組」。先在改版前跑一次記錄失敗。
4. **003＋004 共同本輪驗收（人工，原生 Windows Chrome）：** Teacher／A1／A2／B1 四個隔離 context；先實測核對官方題組範例 sha256 `e7e3435064d05f129fca9c30e2faaf8b318a47c27ab2e80e2af7be4bb7f66f7f`、`tests/fixtures/workbooks/variants/single_shifted.xlsx` sha256 `89e547ae6fb8354d6e80ad95d5227bc4db886e5d1028400d5161a57d9a0bd343`，不符即停；兩份檔案各走完整 UI：匯入、確認映射、作答、同題第一與第二名、題組少一格被拒、確認結束、下載完成版；以 openpyxl 逐格比對下載檔與原檔：只有預期勝出答案格改變，shifted 的 I8／I10 正確，舊 G5、未答格不變，原檔 sha256 不變。桌面 1280×800、手機 360×740 去敏截圖（不含組別密碼、工作階段），逐張看圖記錄。未執行者標 NOT_RUN。
5. **本輪三圖↔碼↔測試核對：** 實作後逐檔對照三圖確認未新增元件、服務、呼叫、狀態或介面，UI-004 與 SC-UI-004 各自對應到通過的測試或人工檢查；**不**完成 T072、不簽 `docs/diagram-code-review.md`、不處理 sequence 未畫 xlsx 匯入的既有缺口。

### 複雜度追蹤

無違反 constitution 的項目，不需填寫。

## 號誌視覺增量規劃（2026-11-15，003＋004 共同；本段為主文件）

狀態：Draft；尚未實作，所有檢查 NOT_RUN。依 [spec](spec.md) 與 [003 spec](../003-live-quiz/spec.md) 檔尾「號誌視覺增量」規劃。

**產生方式與保護性偏離：** 由 `/speckit-plan` 產生（args 原文存於外部證據 `11-plan-args.txt`）。`& ./.specify/scripts/powershell/setup-plan.ps1 -Json` 實際執行後，回報「Plan already exists ... skipping template copy」，只回傳 active feature 004 的路徑（FEATURE_DIR `specs/004-results-export`、BRANCH `004-results-export`）。這個工具沒有對 003 做任何事；[003 plan](../003-live-quiz/plan.md) 檔尾的同名段落，是依分工手動協調追加的，不代表另外執行過一次命令。本段只追加在檔尾，不覆寫上方內容。沒有資料模型或 API 變更，所以不產生 feature 層的 research／data-model／contracts／quickstart；研究結論寫在「決策」，驗證步驟寫在「驗證方式」。

### 摘要

用同一套「號誌」語言，把教師活動頁、學生作答頁、結果頁三個畫面重新排版。目標是一眼看得出和上一版不同，而且不是只換顏色：

- **構圖：** 每個畫面頂端都有一條狀態指令區，結果頁先放總覽。
- **形狀與明暗：** □ 等待（亮底）、▶ 作答中（整塊暗）、■ 已定案（左側暗塊）。
- **配色：** 深海藍、暖白，加少量琥珀裝飾，三個畫面共用。

搶答、排名、回填、API、資料結構與權限都不變。

### 技術背景

- **語言與框架：** 沿用 TypeScript、React、Vite；不新增依賴、字型或 UI 套件。
- **預定修改：**
  - `frontend/src/styles.css`：配色變數、三態類別、指令區、總覽、sticky 操作列。
  - 003 範圍：`frontend/src/pages/TeacherPage.tsx`、`frontend/src/components/MappingPreview.tsx`、`frontend/src/pages/StudentPage.tsx`、`frontend/src/components/AnswerForm.tsx`。
  - 004 範圍：`frontend/src/components/Monitor.tsx`、`frontend/src/components/Results.tsx`。
  - 只新增 className、DOM 順序調整、顯示用的 props（活動碼、狀態），以及純展示的 React state。沒有新請求。
- **不得變更（守門）：** `backend/`、`frontend/src/api/`、`frontend/src/state/`、`specs/_shared/`、`common/`、`diagrams/`、`tools/`、`tests/fixtures/`、既有三個 E2E 檔（`tests/e2e/fixtures.ts`、`student.spec.ts`、`teacher.spec.ts`）、`frontend/playwright.config.ts`、原 70 案前端測試檔。
- **既有測試對版面的硬性限制（本輪讀檔確認）：**
  1. `teacher.spec.ts` 用 `locator("strong.code").innerText()` 讀活動碼，所以頁面上的 `strong.code` 只能有一個。指令區的活動碼必須用不同的元素和 class（例如 `span.band-code`）。
  2. `live.test.tsx` 與 `teacher.spec.ts` 用完整名稱找題號按鈕，例如「第 1 題（已提交）」。所以視覺上可以改成兩行加上 ■，但按鈕的可存取名稱（`aria-label`）必須和現在的字串逐字相同。
  3. `teacher.spec.ts` 的「開始活動」「結束活動」「確認結束」「取消」都用 getByRole 嚴格比對。這些按鈕只能移動位置，不能重複出現。
  4. `results.test.tsx` 用 `findByText("無人有效提交")` 和 `getByText("2")`，`summary.test.tsx` 用 `getByText(/第 1 題/)`，三者都要求畫面上只有一個符合的元素。所以總覽的文字不能和詳細區重複：題號寫「題號 N」，無人提交寫「本題無人有效提交」，也不能出現單獨的數字節點。
  5. `summary.test.tsx` 斷言參與摘要排在第一題詳細標題之前（「above the per-question results」）。P6 要求「參與摘要最後」與這個不得修改的既有測試衝突，所以實際順序是：**總覽 → 參與摘要 → 逐題詳細**。摘要仍在總覽之後，符合 spec SIG-004-02 的字面。這是受限於既有測試的偏離，已記錄。
  6. `reveal.test.tsx` 以 `article` 數量判斷揭曉，所以總覽格不能用 `article`，改用 `ol`／`li`。
  7. 既有 E2E 比對「活動階段：進行中／已結束」「等待教師開始活動」「已成功提交」「最快有效提交 第 1 組」「連線中斷，狀態未知」。這些字樣都要保留（P3、P8）。
- **測試工具：** vitest（`frontend/tests/`）與 Playwright（`tests/e2e/`，本機 Chrome）。灰階截圖用 `page.addStyleTag` 對 `html` 加 `filter: grayscale(1)` 後再截，是真實瀏覽器的 render。
- **目標平台：** 教師端 1920×1080、1280×800；學生端 320×640、360×740。

### Constitution Check（設計前後各一次）

| 原則 | 判定 |
|---|---|
| I 同一產品 | 功能集合不變；摘要、揭曉、CSV、匯出都保留，摘要只是換位置。不需同步 OpenSpec 的需求。 |
| II 有效提交權威 | 不碰提交、順位、結束交易。「最快」只用粗體，不用勾號、獎盃或綠色，明寫不代表正確。 |
| III 最小暴露 | 學生端不新增資料來源，也不新增他組計數。教師端顯示權限不變。截圖遮罩活動碼、組別密碼與輸入內容。 |
| IV 原件不可變 | 不改匯入、映射、回填；T096 的 6 格 raw alignment 差異維持 PARTIAL。 |
| V 先測試 | 先截 before-signal，再寫會失敗的 vitest 與 E2E，最後才實作；未跑一律 NOT_RUN。 |
| VI 簡單架構 | 不新增服務與依賴；只動既有前端檔。 |
| VII Diagram First | 見下方：三圖不需改；本輪未重畫、未簽核。 |

### Diagram First（plan 前實際核對）

- `git diff --name-only 86033dc -- diagrams`：原生 PowerShell 實跑，**輸出為空**。
- **component**：讀了 `component.puml` 全文與 `component.png`。圖上只有 `TeacherUI`、`StudentUI` 兩個整體元件。它們對 Auth、Activity（create／start／confirmed end）、Mapping、Submission、Projection（poll snapshot）、Export（after ENDED）的呼叫都已畫出。本增量的指令區、總覽、sticky 操作列都只是 UI 內部的排版。
- **class**：讀了 `class.puml` 全文與 `class.png`。`Activity.state: WAITING | ACTIVE | ENDED` 已經是領域狀態；號誌三態只是它和 Submission 存在與否的顯示對應，不是新的領域狀態。「純展示 state」不是領域 state。
- **sequence**：`sequence.png` 原圖 2085×12085，Read 縮圖後文字讀不出來，所以內容以 `sequence.puml` 為準（confirm end 在第 145～165 行，Export only after ENDED 在第 179～217 行，member snapshot 的 ENDED 規則在第 171 行）。本增量不新增任何訊息。
- **結論：** 沒有新增領域服務、資料、API 或呼叫，三圖保持不變，不重新 render。**本輪沒有重畫，也沒有任何簽核**；T072 與 sequence 未畫 xlsx 匯入的歷史缺口照舊保留。

### 決策（使用者授權自主決定；每項附理由與最強反例）

| # | 決策 | 理由 | 最強反例與對策 |
|---|---|---|---|
| P1 | 教師指令區：桌面高度 ≤240px，且 ≤ 視窗高度 30%（1920×1080 下就是 240px）。作答中，指令區內含大字狀態、「結束活動」、已提交題數／總題數、連線與最後更新。選定活動後，DOM 順序改成 ActivityPanel（指令區 → 監控或映射 → 加入資訊）在前，建立活動與活動清單在後。 | 狀態帶占滿首屏會把監控擠走（09 提案已被否決）；目前建立表單、長清單、密碼表都排在監控前面。 | 25 個活動、20 組時，舊版首屏看不到監控。新順序把它們都排到指令區和監控之後。展開確認框時指令區會暫時超過 240px，這只限確認框開啟期間；量測一律在確認框關閉時進行。 |
| P2 | 摘要只放：已提交題數／總題數（由 snapshot 的 `submitCount` 算，計算方式和確認框相同）、已加入人數、連線狀態、最後更新。 | 都是既有資料。 | 等待中不會輪詢 snapshot，所以等待時不顯示加入人數，不發明即時資訊。 |
| P3 | 大字視覺標題「等待中／作答中／已定案」加上 □▶■；原有的「活動階段：進行中」「等待教師開始活動…」等字樣留作輔助文字。 | 既有 E2E 不能修改。 | 只改大字、刪掉原句，既有 E2E 就會失敗；所以兩者並存。 |
| P4 | 學生端的「送出答案」放在 AnswerForm 底部的 sticky 操作列（`position: sticky; bottom: 0`，保留在文件流中的占位），並在 `html` 加上 `scroll-padding-bottom`，數值等於操作列高度。提交後整列不渲染。 | 題組長答案時，送出按鈕常在畫面外。 | sticky 會蓋住捲動到它下方的輸入框和焦點。`scroll-padding` 讓聚焦捲動時預留空間；E2E 在 320×640 逐一聚焦每個輸入框，確認和操作列不重疊。如果還是重疊，就退回一般文件流（不 sticky），不放寬測試。實體鍵盤彈出這件事 headless 量不到，記 NOT_RUN。 |
| P5 | 活動碼用 ActivityPanel 已取得的 `info.activityCode`，以 props 傳進指令區，顯示成 `span.band-code`。 | 投影時要能看到加入資訊。 | 會和 `strong.code` 的嚴格定位衝突（限制 1），所以用不同元素。截圖遮罩要加入 `.band-code`。權限不變。 |
| P6 | 總覽是 `ol.result-overview`：桌面最多 4 欄，≤480px 時 2 欄，≤340px 時 1 欄。每格只有「題號 N」（加工作表名稱）和最快組別名或「本題無人有效提交」。詳細區沿用原本的完整表。順序是總覽 → 摘要 → 詳細（見限制 5）。 | 先回答「每題誰最快」。 | 第 1 題有 2000 字長答案時，會把後面題目推遠；總覽排在最前面就能避開。不縮字，不加側欄或錨點互動。 |
| P7 | 總覽不參與揭曉動畫：一開始就完整顯示，不新增控制或時序。詳細區照舊揭曉；略過、只播一次、8 秒上限、reduced motion 都不變。 | 不新增時序最安全。 | 如果總覽也做淡入，可能違反「所有結果從一開始就在頁面上」的精神。 |
| P8 | 配色見下表。「最快有效提交 X組」用深中性色（`--ink`）粗體，字樣不變，去掉綠色。三態靠暗區位置、記號和文字區分。 | 綠色容易被讀成答對。 | 換成藍色仍可能被讀成「選中」；所以三態辨識只看暗區位置，灰階截圖驗證。不使用印章或票根。 |

**配色（實作時以實際色值計算 WCAG 對比並記錄）：**

| 變數 | 色值 | 用途 |
|---|---|---|
| `--sea-950` | `#0b2536` | 作答中的暗塊、教師主色 |
| `--sea-700` | `#1d4f6f` | 主要按鈕 |
| `--sea-100` | `#e3edf3` | 次要按鈕 |
| `--paper` | `#fbf7ef` | 暖白頁底 |
| `--surface` | `#ffffff` | 卡片 |
| `--amber-600` | `#b8730f` | 裝飾細邊與焦點（只做裝飾，不承擔辨識） |
| `--ink` | `#16212b` | 文字 |
| `--ink-muted` | `#4c5a66` | 次要文字 |

學生端原本的紫色改為同一套配色，讓三個畫面一致。對比在實作時量測；**本輪未計算**。

### 版面

- **教師指令區（`section.signal-band`，三態共用）：**
  - 左側是記號塊（□／▶／■，佔寬約 1/4，等待時是亮底虛線框，作答中整條暗底，已定案只有左塊暗）。
  - 中間是大字狀態（≥40px 粗體）加輔助句。
  - 右側是活動碼（等寬字體）和摘要，以及唯一的主要按鈕（開始活動、結束活動，或結束後在下方的完成版區塊）。
- **等待中（映射已確認）：** 「開始活動」和「映射已確認，共 N 題。」從 MappingPreview 底部移到它頂端的指令區（同一元件內移動，按鈕只出現一次）。映射未確認時，指令區只有一行提示。
- **作答中、已結束：** 指令區畫在 Monitor 的頂端，確認框在指令區裡展開。
- **學生端：**
  - 組名改成頂欄小字，不再是漸層大橫幅。
  - 狀態列：□ 等待中（保留「等待教師開始活動…」）、▶ 作答中・本題尚未提交（暗底）、■ 已定案（左側暗塊，保留「已成功提交／組員已送出／本組已提交」）。連線未知另外用虛線框、「?」記號和原句。
  - 題號按鈕的視覺是兩行：「第 N 題」加「■ 已提交」；可存取名稱維持不變（限制 2）。目前題用暗底。
- **結果頁：** 頂部 ■ 已定案標題 → 總覽格 → 參與摘要 → 逐題詳細表（照舊）。

### 已知／推測／未知

- **已知：**
  - 本輪讀檔確認了上面 7 條測試限制。
  - `Monitor.tsx` 已有 `answered`，以及 `PHASES` 的字樣。
  - `MappingPreview.tsx` 的「開始活動」原本在映射表最下面。
  - `ActivityPanel` 的 `info` 有活動碼。
  - diagrams 的 diff 為空。
- **推測：**
  - 1920×1080 下，頁首加步驟條約 140px，指令區 ≤240px，所以監控摘要會在約 380px 以內。
  - 320×640 下，sticky 操作列約 60px。
  - 以上都要以 E2E 實測為準。
- **未知：**
  - 實體手機鍵盤彈出時 sticky 的行為。
  - 配色的實際對比數值。
  - 人對新構圖的觀感；這不作通過條件，但會在紀錄中寫出 before／after 看圖的觀察。

### 驗證方式（下一階段執行，本輪全部 NOT_RUN）

1. **before-signal（實作前、改任何產品程式之前）：** 新增 `tests/e2e/signal-shots.spec.ts` 與合成 fixture，用 page.route 回應合成資料（25 個活動、20 組、8 題含題組、長答案）。在目前版本截圖：
   - 教師 1920×1080：等待中與作答中
   - 結果 1280×800
   - 學生 320×640：可作答與已提交
   - 每張另截一張 CSS 灰階版本

   輸出寫到 repo 根的 `test-results/signal/before/`（被 .gitignore 涵蓋，也不會被 Playwright 的 outputDir 清掉），再由操作方複製到外部證據的 `before-signal/`。既有的 `final-test-results/` 不覆蓋。
2. **紅燈：** 新增 vitest（003 與 004 各一檔）和窄版 E2E（`signal-layout-*.spec.ts`），先跑並記錄失敗。
3. **實作後：** `npm.cmd --prefix frontend test`、`npm.cmd --prefix frontend run build`、`npm.cmd --prefix frontend run e2e`（既有 8 案、本輪先前新增的 E2E，以及兩份同 hash 檔案的真 UI 流程與逐格比對）。
4. **after-signal：** 用同一支 spec 再截一次，寫到 `test-results/signal/after/`。用 Read 實際看圖，比較構圖差異；灰階版核對三態是否靠明暗可辨。
5. **守門與核對：** 守門路徑的 diff 必須為空；三圖↔碼↔測試的本輪核對不簽 T072；本輪新測試若因呈現改變而期待過時，逐條記錄原因，核心斷言不放寬。

### 複雜度追蹤

無違反 constitution 的項目。「摘要放最後」改成「摘要放在總覽之後、詳細之前」，原因是既有測試的限制，不是 constitution 違反。

## 九項增量規劃（QF-B04、QF-B08 各輪結果、QF-B05 公布、QF-B07、QF-B02、QF-B06；2026-11-17）

早期拆分的完整技術規劃見 [005-join-and-projection](../../docs/history/bonus-split-005-010/005-join-and-projection/plan.md)、[008-rounds](../../docs/history/bonus-split-005-010/008-rounds/plan.md)、[009-correctness-mode](../../docs/history/bonus-split-005-010/009-correctness-mode/plan.md)、[010-export-details](../../docs/history/bonus-split-005-010/010-export-details/plan.md)（歷史紀錄，已併入；檔案路徑、API 與 migration 以該處及 [共用契約](../_shared/contracts/api-contract.md)「加分功能」段為準）。本節只列本 feature 承接的部分。Diagram First：三張圖已依九項修改並以 CLI 重新產生 PNG，**新版人工看圖尚未完成，本節規劃維持 provisional**；圖↔設計↔程式↔測試追溯見 [diagram-code-review.md](../../docs/diagram-code-review.md) 表 A、表 B。

| 項目 | 內容 |
|---|---|
| 投影 | `projection.projector_view()` 白名單欄位、`GET /projection`、`ProjectorPage`、`JoinLink`（QR 由瀏覽器內 `qrcode@1.5.4` 產生） |
| 各輪結果 | `export` 的 `teacher_results(..., round)`、`results.csv?round=`、`POST exports {round}`；`RoundHistory`、`Results`／`ExportPanel` 的 `round` |
| 公布 | `POST /publish`（全部確定才可）、學生 403 `RESULTS_NOT_PUBLIC`、快照與投影 `awaitingPublication`；完成版與準備下一輪需公布後 |
| 回顧 | `GET /review?round=`、`Review.tsx`（開啟才讀取） |
| CSV／預估 | `csv_export` 正確性模式表頭；`export.preview` 用產生完成版的同一 write set；未公布時未定小題另計 `pendingParts`，不算無勝出（BF06-R04） |
| 圖 | component.puml：ProjectorUI、redacted projection、ExportService 的 CSV 正確性欄位與 export preview |
| 測試 | `test_join_projection.py`、`test_rounds.py`、`test_correctness.py`、`test_export_details.py`、`test_csv_export.py` 與對應前端測試 |
| 相依 | T126 依 T123（001）與 F004_P0；T144 依 T143、T154 依 T153（003） |

## Google Sheets 寫回原件規劃（2026-11-17 晚；需求見 spec「Google Sheets 寫回原件」）

Diagram First：三張圖已依寫回原件修改並以 CLI 重新產生 PNG，使用者 2026-11-17 晚人工看圖通過（claude.ai 協助判讀；紀錄見 diagram-render-log.md）。本規劃依該版圖面。

### 摘要

原生來源的匯出不再複製完成版，改為把勝出答案寫回 `Workbook.original_id`。匯入時的整份快照（`snapshot_id`）是備份與比對基準。`sheets_adapter` 仍是唯一和 Google 溝通的模組；`native_sheets` 負責規則（寫入前三態比對、讀回、冪等、還原）；`export._winner_writes` 仍是唯一勝出來源。

### 決策（每項附理由）

| # | 決策 | 理由 |
|---|---|---|
| D1 | 寫入前讀快照與原件，對每個目標格比較：快照值 S、預期答案 A、目前值 C。任何 C ∉ {S, A} → `TARGET_CHANGED`，一格不寫。全部 C = A → 已完成、不再寫。否則只寫 C = S 的格 | 同一規則同時處理「被別人改過」與「上次寫到一半／回覆遺失」，不需要另外的狀態機 |
| D2 | 目標格以外與快照不同的格數記為 `other_changes`，不阻擋；讀回時目標格以外必須與寫入前讀到的原件完全相同 | 使用者決定；老師改標題不應擋匯出，但本系統不能動到它們 |
| D3 | 比較值時只比 `userEnteredValue`（目標格）；格式、註解、驗證不在目標格比較範圍，但讀回時目標格的非值屬性必須與寫入前相同 | 寫入只用 `userEnteredValue` 遮罩，格式不該變 |
| D4 | 授權檢查：`google_oauth.require_write_access(db, teacher_id)` 讀 `GoogleAccount.scope`，需含 `drive.file`、`drive` 或 `spreadsheets` 其一；編輯權用 Drive `capabilities.canEdit`（`file_info` 多要這個欄位）。匯入（建立快照前）與寫回（寫入前）都檢查 | 不足時在呼叫 Google 前就明確失敗（`GOOGLE_SCOPE_INSUFFICIENT` 403、`GOOGLE_NO_EDIT_PERMISSION` 403） |
| D5 | 還原是另一種匯出紀錄 `kind = NATIVE_RESTORE`，有自己的操作編號；只把 C = A 的格改回 S，C = S 的格已是還原狀態，其他值列出不動 | 冪等規則與寫回對稱，重送安全 |
| D6 | `ExportArtifact` 新增 `target_id`（被寫入的原件 ID）、`snapshot_values`（目標格的快照值，JSON）、`other_changes`（整數）；`kind` 允許 `NATIVE_RESTORE`。舊欄位 `completed_id` 保留給 2026-11-17 前產生的紀錄，新流程不再寫入 | migration 0011；不刪舊資料 |
| D7 | 原生匯出改用 `rounds.resolve_round`、`require_ended`、`awaiting_publication` 與 `rounds.frozen_version_id`，和 xlsx 路線相同；每輪的 Workbook 決定寫入哪份原件 | 修正既有兩個缺口（只能匯出目前輪、正確性模式未檢查公布） |
| D8 | `rounds.round_info` 每輪多回 `sourceKind`；前端 `RoundHistory` 依各輪來源決定寫回或 xlsx | 各輪可用不同來源 |
| D9 | 前端：寫回按鈕「寫回原本的 Google 試算表」、成功後顯示寫入格數、原件其他修改提示、原件連結與「還原為匯入時的內容」（需確認）；`TARGET_CHANGED` 列出格子 | GSW-1～4 |

### 結構

| 檔案 | 變更 |
|---|---|
| `backend/migrations/versions/0011_native_write_back.py` | ExportArtifact 三欄、kind 檢查加 `NATIVE_RESTORE` |
| `backend/app/models.py` | 對應欄位 |
| `backend/app/services/google_oauth.py` | `require_write_access` |
| `backend/app/services/sheets_adapter.py` | `file_info` 加 `canEdit`；`target_values`、`other_changes` 等純函式 |
| `backend/app/services/native_sheets.py` | `create_export` 改寫回原件；`restore`；`import_source` 加授權與編輯權檢查 |
| `backend/app/services/rounds.py` | `round_info` 加 `sourceKind` |
| `backend/app/api/teacher.py` | 匯出帶 round；`POST /exports/{id}/restore` |
| `frontend/src/components/Results.tsx`、`RoundHistory.tsx`、`pages/TeacherPage.tsx` | 寫回、還原、各輪來源 |
| `backend/tests/fake_google.py` | `canEdit` 與他人編輯的模擬 |
| `backend/tests/integration/test_native_sheets.py` | 改寫完成版副本案例為寫回原件；新增安全要求案例 |
| `frontend/tests/native-sheets.test.tsx` | 寫回與還原 |

### 驗證方式

自動：pytest（假 Google adapter）、vitest、typecheck、build、e2e（e2e 不連 Google）。人工：真 Google 帳號步驟見 `docs/bonus-manual-test.md`「Google Sheets 寫回原件」，結果記 results.csv 的 QF-GSW 與 GS-F 列，未做為 NOT_RUN。

### 複雜度追蹤

無新服務、無新元件；Google 呼叫仍集中在 `sheets_adapter`。

## 收尾驗證增量（2026-11-20）
從既有教師結果元件傳遞成功更新訊號，兩個展開區既有GET按目前顯示輪重新讀取；過時回應丟棄。無新增服務、資料關聯或跨輪統計。
