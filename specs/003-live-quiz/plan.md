# 003-live-quiz｜實作計畫

狀態：G1／G2 由使用者以 SpecKit 組代表身分先行核准（2026-11-06），組長於 PR review 複核。根目錄三張 .puml 已有，CLI PNG 與人工看圖已完成（commit 9c80230、80fb068）。

## 由圖到責任

先讀 [component](../../diagrams/component.puml)、[class](../../diagrams/class.puml)、[sequence](../../diagrams/sequence.puml) 對應部分。三圖為全系統共享藍圖，更新由一位整合者合併，不能各 feature 複製一份。

- 元件：SubmissionService、ProjectionService、ActivityService start/end、TeacherUI、StudentUI。
- 資料：Activity、Submission、SubmissionAnswer、scoped snapshot。實體、欄位與唯一約束只維護於 [共享資料模型](../_shared/data-model.md)。
- 共用契約只維護於 [API 契約](../_shared/contracts/api-contract.md)，不在這裡重新定義 payload。
- 技術細節：只需擴讀 [共享設計](../_shared/plan.md) 的「提交與結束的線性化契約、Snapshot與重連」；工具與選型風險查 [research](../_shared/research.md)。
- 預定程式：backend/app/services/submission.py；projection.py；activity.py；frontend/src/state/sync.ts；TeacherPage.tsx；StudentPage.tsx；AnswerForm.tsx。以上路徑尚無產品程式。
- 預定測試：backend/tests/integration/test_submission.py；test_sync.py；tests/e2e/teacher.spec.ts；student.spec.ts。先寫失敗測試，再依 [tasks](tasks.md) 實作。

## Clarify 決定落實

完整問答在 [spec](spec.md)；標「待核定」者是本線立場，待兩組代表核定並告知 OpenSpec 組。對照總表在 [共享設計](../_shared/plan.md) 的「Clarify決定落實」。

- SubmissionService：答案 1～2000 code points（待核定）。
- ProjectionService：WAITING 只回階段與本組，不回傳題目（待核定）；ACTIVE 才回題號，同號跨工作表時加工作表名稱（待核定）；API 契約已更新。
- AnswerForm：按一次就送出，送出中停用按鈕並顯示傳送狀態，Enter 只換行（待核定）；組員先送出時轉唯讀，提示「組員已送出」，未送出草稿可複製但不能送出（待核定）。
- TeacherPage：FR-M05-02 的同步狀態為活動階段、連線狀態、最後更新時間。
- 測試：直接呼叫 API 驗證 WAITING 無題目；`test_sync.py` 記錄本機 p95 目標 ≤2 秒的實測值（待核定）。

## 驗證與整合

Given 已授權 A1/A2/B1 與確認映射，When 同組、跨組及 submit/end 競態、遺失回覆和重連發生，Then 每組每題最多一筆、順位唯一、結束後無新增，學生在 WAITING/ACTIVE 永遠看不到他組資訊。

風險優先：同組競態、跨組續答、非法答案占位、requestId 衝突、ENDED replay、慢回應覆蓋、global counter/ETag 洩漏、題組非原子。

任務依賴 gate 的展開見 [feature map](../feature-map.json)；它是待達成的前置清單，不是完成證明。跨 feature 以共享契約和 fixture 起步；同檔案不平行改，API／模型／三圖由指定整合者 review。全系統測試、人工驗收與交付任務只在 [共享 tasks](../_shared/tasks.md)。

## UI 增量規劃（2026-11-15，美工改版）

狀態：Draft；尚未實作，所有檢查 NOT_RUN。依 [spec](spec.md) 檔尾「UI 增量」的 UI-003-01～10 與 SC-UI-003-01～07 規劃。

**修正紀錄（2026-11-15，Stage 02，`/speckit-plan` 增量修正）：** 依 01d analyze 缺口與使用者授權修正下列各點；本段其餘內容沿用 01d。`setup-plan.ps1 -Json` 再次實際執行，同樣回報 plan 已存在、略過範本複製。
- C1（HIGH）：刪除「送出列 `position: sticky`」方案；改為手機題號清單 CSS 限高＋清單內捲動（第 5 點）。
- E1：刪除「初次使用 10 秒內辨識」門檻；改為狀態推導一致的客觀檢查，人類理解標「未驗證」（spec SC-UI-003-02）。
- E2：新增零變更 diff 守門（驗證方式第 1 點）。
- E3：新增獨立合成 50 題 fixture 與窄 Playwright 回歸測試（技術背景、驗證方式第 3 點）。
- F1：步驟統一為五步（第 2 點）。
- D1：新增本輪三圖↔碼↔測試核對（驗證方式第 6 點）；不簽 T072。
- F2：題組／shifted 四 context＋下載比對為 003＋004 共同本輪驗收（驗證方式第 5 點）。
- F3：003 不改 `Monitor.tsx`。U1：既有 `tests/e2e` 檔不改，只新增檔。B1：原創性檢查方式見 Constitution Check I。

**產生方式：** 由 `/speckit-plan` 產生。`& ./.specify/scripts/powershell/setup-plan.ps1 -Json` 實際執行，回報「Plan already exists ... skipping template copy」，並回傳 FEATURE_SPEC、IMPL_PLAN、FEATURE_DIR（`specs/003-live-quiz`）、BRANCH（`003-live-quiz`）；上方既有內容未被改動。依使用者要求，本段直接追加在檔尾，並依 plan 範本的章節（摘要、技術背景、Constitution Check、結構、複雜度）撰寫。**保護性偏離：** 本輪沒有資料模型或 API 變更，因此不產生 feature 層 `research.md`、`data-model.md`、`contracts/`、`quickstart.md`；研究結論與驗證步驟寫在本段的「設計選項與決定」「驗證方式」，共享模型與契約仍只在 `specs/_shared`。

### 摘要

把教師頁與學生頁做一次「美工改版」：統一字級、間距、配色；教師頁以編號步驟排列既有區塊並標示目前步驟；Google 設定預設收合並標「選用」；學生頁加強題號狀態、小題對應、送出回饋與手機版面；補齊鍵盤 focus、對比與減少動態。只動前端呈現，後端、API、授權、規則不動。

### 技術背景

- **語言／框架：** 沿用既有前端 TypeScript＋React＋Vite（`specs/_shared/plan.md`），不新增依賴、不引入外部字型或 UI 套件。
- **修改範圍（預定）：** `frontend/src/styles.css`；`frontend/src/pages/TeacherPage.tsx`；`frontend/src/pages/StudentPage.tsx`；`frontend/src/components/MappingPreview.tsx`、`AnswerForm.tsx`（只改 className、標題層級、結構順序、ARIA 屬性與一個向上回報映射狀態的 callback）。`Monitor.tsx` 主責留 004，本增量不改該檔，監控區只吃 `styles.css` 的通用樣式，避免兩個增量並行改同檔。`Results.tsx`、匯出與揭曉屬 004，本輪不動。
- **不得變更（守門）：** `backend/`、`frontend/src/api/`、`frontend/src/state/`、`specs/_shared/`、`common/`、`diagrams/`、`tools/`、`tests/fixtures/`、既有 `tests/e2e/fixtures.ts`、`student.spec.ts`、`teacher.spec.ts`。
- **儲存：** 無變更。
- **測試：** 沿用 vitest（`frontend/tests/`）與 Playwright（`tests/e2e/`）；新增的呈現測試放 `frontend/tests/ui-polish.test.tsx`（新檔）。版面高度無法在 jsdom 量測，因此另新增一支窄 Playwright 回歸測試 `tests/e2e/ui-polish-mobile.spec.ts` 與獨立合成 fixture `tests/e2e/ui-polish-50q.fixture.ts`（兩個新檔；50 道非題組題加 1 道題組題，內容為合成文字，不從官方 xlsx 導出）。該測試以 `page.route` 回應學生端 API，不依賴真教師流程；既有 Playwright 設定與既有測試檔不改，既有測試案例與斷言全部保留。
- **目標平台：** 手機瀏覽器 360×740 CSS px 起；教室筆電 1280×800；Chrome 為主要驗收瀏覽器。
- **效能／限制：** 無新網路請求；p95 ≤2 秒的同步目標不受影響。
- **規模：** 2 個頁面、4 個元件、1 份樣式檔。

### Constitution Check（設計前後各檢查一次，皆通過）

| 原則 | 本增量的判定 |
|---|---|
| I 同一產品、兩種流程 | 不改 47 FR、P0／P1、共同限制；只改呈現，使用者可操作的功能集合不變，不需同步 OpenSpec 需求。外觀為本線原創，不複製 OpenSpec 組；檢查方式：所有色值、字級、間距只來自 `styles.css` `:root` 的本線變數（由本線既有色值整理），實作期間不開啟、不參考 OpenSpec 組畫面或樣式檔。 |
| II 有效提交的唯一權威 | 不碰提交、順位、狀態轉移；步驟標示是顯示用推導，不是新狀態，也不寫回伺服器。 |
| III 資料最小暴露 | 學生頁不新增任何資料來源；WAITING 仍不顯示題號；不顯示他組資訊。 |
| IV 動態映射 | 不改匯入、映射、回填邏輯；只調整 MappingPreview 的版面與標題。 |
| V 先測試 | 先寫 `ui-polish.test.tsx` 失敗測試，再改元件；既有測試的期待行為不變。 |
| VI 簡單架構 | 無新服務、無新依賴；所有改動限於既有前端檔。 |
| VII Diagram First | 見下方「圖影響評估」：三圖不需改。 |

### 圖影響評估（Diagram First）

**實測（本工作階段，原生 PowerShell 逐檔 `Get-FileHash -LiteralPath diagrams/<檔> -Algorithm SHA256`）與 [diagram-render-log.md](../../diagram-render-log.md) 第 22～31 行（2026-11-05 有效版本）比較：**

| 檔案 | 紀錄 SHA-256 | 本次實測 SHA-256 | 判定 |
|---|---|---|---|
| component.png | `47637ff5…9ac73` | `47637FF5…9AC73` | 一致 |
| class.png | `0ba16053…8beb5` | `0BA16053…8BEB5` | 一致 |
| sequence.png | `9f53c1cb…21def` | `9F53C1CB…21DEF` | 一致 |
| component.puml | `e3503cf7…9f6bc` | `6096C9DA…BA87F` | 位元組不同 |
| class.puml | `3517ba69…6fdad` | `8BB6CA64…F95513` | 位元組不同 |
| sequence.puml | `15392dab…4f624` | `19C84759…21A09B` | 位元組不同 |

- 三份 `.puml` 在工作樹中每一行都以 CRLF 結尾（Grep 計數：component 102 行、class 212 行、sequence 232 行全是 CRLF），repo 沒有 `.gitattributes`。**推測**差異來自 Windows checkout 的換行轉換而非內容修改；本工作階段未獲准執行 `git diff`／`git hash-object`，**未驗證**，因此不寫成「hash 一致」。本輪沒有編輯任何 `diagrams/` 檔。
- **Stage 02 補驗：** 原生 PowerShell 單獨執行 `git diff --name-only 86033dc -- diagrams`，輸出為空：工作樹圖源與基線沒有 git 可見的內容差異。CRLF 工作樹檔與 Git blob 的位元組 hash 不同屬換行轉換，不以 byte hash 推定圖有變更。PNG 沿用 01d 實測 hash（與 render log 一致），本輪不重算、不重渲染、未看圖、無簽核。
- **圖源內容：** `component.puml` 第 11～12 行只有 `TeacherUI`、`StudentUI` 兩個整體元件，第 29～38 行是它們對 AuthService／ActivityService／MappingService／SubmissionService／ProjectionService／ExportService 的呼叫；`sequence.puml` 只畫 StudentUI 對 Auth／Submit／Projection 的訊息；`class.puml` 沒有任何 UI／Page 類別（Grep 0 筆）。畫面內部的版面、步驟標示、收合、字體、配色、focus、reduced motion 都不在三圖的粒度內。
- **設計比對：** 本增量不新增元件、服務、呼叫、領域狀態或介面。步驟標示是 TeacherUI 內部的顯示推導；Google 收合只是同一 TeacherUI 內既有區塊的呈現；MappingPreview 向上回報映射狀態是 TeacherUI 內部元件之間的資料傳遞，不是新的服務呼叫。
- **結論：** 三圖不需修改，不需重新產 PNG。2026-11-05 的 CLI PNG 與人工看圖紀錄是否仍適用，取決於上面 `.puml` 位元組差異的確認，但不受本輪設計影響。**本輪沒有渲染 PNG、沒有人工看圖、沒有任何簽核。** 實作中若發現需要新元件、狀態或介面，停下回報，不自行跳過 gate。

### 設計選項與決定

**選項 A：最小層級／間距整理。** 保留現有配色與字型；只做標題層級、區塊順序、間距節奏、步驟編號、Google 收合，以及修掉對比與 focus 的硬傷。
- 好處：改動面小，一次能完成，既有測試幾乎不受影響。
- 壞處：觀感變化有限，學生頁紫橘漸層與教師頁藍色仍是兩套風格。

**選項 B：較完整的配色／字體主題。** 建立完整設計基準（字級階梯、間距階梯、色票含深淺層、圓角、陰影），重做教師與學生兩頁的配色、卡片樣式、按鈕家族與狀態徽章。
- 好處：一致、有完成感。
- 壞處：改動面大，牽動每個元件與 12 個前端測試、3 個 E2E 的版面假設；對比要逐色重驗，一次不易做完。

**最強失敗反例：** 手機 360 px 寬、題目 50 題時，學生的題號清單把作答區與「送出」按鈕推到好幾個螢幕之下；學生以為沒有送出按鈕或沒選到題。教師端對應的反例是 Google 區塊（未設定時攤開五個欄位）壓在「建立活動」之上，第一次使用的老師先去填 OAuth。兩個選項都必須擋住這兩件事。（01d 原用「送出列 sticky 黏在作答卡片底部」對付學生端反例，但 sticky 只在作答卡片本身已進入畫面時才有效；50 題清單會把整張卡片推出畫面，所以無效，已改為清單限高。）

**決定：採選項 A，加上一組小型色彩與間距變數（從 B 只取「統一基準」，不重做主題）。** 理由：使用者要的是「完成一版美工」而非擴充；A 有明確邊界、一次做得完，且能直接解決上面的失敗反例。具體設計：
1. **設計基準：** 在 `styles.css` 的 `:root` 定義 CSS 變數：字級 `0.9 / 1 / 1.15 / 1.5rem`、間距 `4 / 8 / 12 / 16 / 24px`、主色（教師沿用 `#1f5f8b`、學生沿用 `#5b2a9d`）、成功／警示／錯誤三組底色與字色、focus 色。既有色值保留，只集中管理與修正不達標者。
2. **教師步驟標示：** `TeacherPage.tsx` 加一個純顯示的有序清單（`<ol>`，目前步驟以 `aria-current="step"` 與粗體＋底線標示，不只用顏色）。顯示五步：1 建立活動、2 匯入 xlsx、3 預覽、校正並確認映射、4 開始、5 監控（與 spec UI-1／UI-003-01 一致；預覽與確認同屬 `DRAFT`，無法區分，故合為一步）。推導規則（只用畫面已有資料）：未選活動→1；已選活動、尚無映射→2；映射 `DRAFT`→3；映射 `CONFIRMED` 且活動 `WAITING`→4；活動非 `WAITING`→5。映射狀態由 `MappingPreview` 以新增的 `onStatus` callback 向上回報（仿既有 `onSource`），不新增 API 呼叫。資料載入中不標示任何步驟。結束與匯出步驟留給 004 增量。
3. **區塊順序與主要按鈕：** 建立活動 → 活動清單 → 加入資訊 → 學習單與答案格／監控 → Google（選用，移到最後）。每區只有一個實心主按鈕，其餘維持 `secondary`。
4. **Google 收合：** 以原生 `<details>`／`<summary>` 包住既有 `GoogleAccountPanel` 內容；`summary` 文字為「Google Sheets 連結（選用）」加一行狀態（未設定／已設定未連結／已連結 email）。`notice` 與 `error` 移到 `<details>` 外，收合時仍可見；OAuth 回呼為 `error`、或設定無法解密時預設展開。內部表單、欄位、按鈕文字與請求完全不改。
5. **學生頁：** 題號按鈕最小 44×44 px，`minmax` 由 88px 調為 72px；已提交狀態沿用既有按鈕文字「（已提交）」（`StudentPage.tsx` 第 168 行已有，不重複加），只調整色組；目前題除外框外加粗；組別橫幅的漸層端改深色以達 4.5:1。**題號清單限高（修正 C1）：** `.question-list` 加 `max-height: 40vh; overflow-y: auto; overscroll-behavior: contain`，清單在內部捲動，作答區維持緊接在清單下方，不需捲過整份清單；不加排序、跳轉、自動捲動或任何 JS。鍵盤 Tab 進入清單時由瀏覽器原生把焦點按鈕捲入清單可視範圍。作答區：小題標籤放大並以 `<label>` 綁定輸入框；送出中／成功／失敗／組員已送出四種回饋各用一種底色加文字前綴。等待、連線中斷、已結束提示固定在組別橫幅下方。
6. **focus 與減少動態：** 保留 `:focus-visible` 3px 外框並確認對所有背景 ≥3:1；本增量不新增動畫；既有 `prefers-reduced-motion` 全域規則保留。

### 已知、推測、未知

- **已知（本輪讀檔核對）：** 教師頁目前順序為建立→Google→活動清單→加入資訊→MappingPreview／Monitor（`TeacherPage.tsx` 第 126～173 行）；Google 未設定時表單直接攤開（第 285～298 行）；映射狀態只有 `DRAFT`／`CONFIRMED` 且只在 `MappingPreview` 內（第 203、357、360 行）；`ActivityPanel` 已知活動是否開始（第 322、327 行）；學生題號已提交有 `.submitted` 底色（`styles.css` 第 44 行），且按鈕文字已含「（已提交）」（`StudentPage.tsx` 第 168 行；01d 寫「只靠底色」有誤，Stage 02 更正）；題號清單 `.question-list` 目前沒有高度限制，作答區排在清單之後（`StudentPage.tsx` 第 165～188 行）；`git diff --name-only 86033dc -- diagrams` 為空（Stage 02 實測）；既有已有 `:focus-visible` 與 `prefers-reduced-motion` 規則（第 19、58～60 行）；`google-config.test.tsx` 以標籤直接找 Google 欄位；E2E 以 `getByRole`／`getByText` 定位共 43 處。
- **推測（需實作時量測）：** 組別橫幅白字在 `#d9480f` 端的對比約 4.3:1，低於 AA 4.5:1；`.muted`（`#52606d` 對白底）約 6:1，達標；focus 橘框對 `#f5f7fa` 底約 3.2:1，勉強達 3:1。jsdom 對關閉的 `<details>` 內容可能仍可查到，若否，`google-config.test.tsx`、`native-sheets.test.tsx` 需在找欄位前先點開 summary（只改定位步驟，不改期待結果）。360×740 下清單限 40vh（約 296px）時，標題＋橫幅約 130px，作答卡片頂端約落在 440px，非題組題的送出按鈕應在 740px 內——以 Playwright 實測為準。
- **未知：** 004 增量會如何呈現結束／匯出步驟（下一輪決定，本輪步驟標示保留延伸位置）；學生端 API 的確切路徑與回應形狀需在寫 `page.route` 前讀 `frontend/src/api/client.ts` 確認（只讀，不改）；題組題小題很多時送出按鈕是否仍在第一個畫面（不列為通過條件，只要求不需捲過整份清單）；人類是否看得懂步驟標示（未驗證，不作通過條件）。
- **已解除：** `tests/e2e/` 作者問題——使用者已授權新增窄 E2E 測試；既有三檔不改，故不需再確認作者。

### 結構

```text
specs/003-live-quiz/
├── spec.md               # 檔尾追加 UI 增量（本輪）
├── plan.md               # 本段（本輪）
├── tasks.md              # 檔尾追加 T078～T087（/speckit-tasks）
└── checklists/requirements.md   # specify 品質清單（本輪新建）

frontend/src/styles.css
frontend/src/pages/TeacherPage.tsx, StudentPage.tsx
frontend/src/components/MappingPreview.tsx, AnswerForm.tsx   # Monitor.tsx 不改（004 主責）
frontend/tests/ui-polish.test.tsx    # 新增
tests/e2e/ui-polish-mobile.spec.ts   # 新增（窄 Playwright 回歸）
tests/e2e/ui-polish-50q.fixture.ts   # 新增（獨立合成 50 題）
```

### 驗證方式（下一階段執行，本輪未執行）

1. **零變更守門：** 實作後單條執行 `git diff --name-only 86033dc -- backend frontend/src/api frontend/src/state specs/_shared common diagrams tools tests/fixtures tests/e2e/fixtures.ts tests/e2e/student.spec.ts tests/e2e/teacher.spec.ts` 與 `git status --porcelain -- <同一組路徑>`，兩者皆須為空；非空即停並回報，不得還原他人檔案來湊空。
2. `frontend`：`npm ci` 後跑 `npm test` 與 `npm run build`；`ui-polish.test.tsx` 先失敗後通過；既有測試案例與斷言數量不減。對比：以實際 CSS 色值計算主要色組並記錄數值。
3. **窄響應式回歸：** 只跑新檔 `npx playwright test ui-polish-mobile.spec.ts`（既有 `frontend/playwright.config.ts` 不改，仍會啟動後端 webServer；學生 API 由 `page.route` 攔截）。360×740 與 1280×800 各一次：載入合成 50 題 ACTIVE 快照；斷言 `.question-list` 高度 ≤ 視窗高 0.4（容差 1px）且 `scrollHeight > clientHeight`；點清單最後一題（先在清單內捲動）後，頁面 `scrollY` 不需變動即可讓該題送出按鈕 `toBeInViewport()`；題組題只斷言作答卡片頂端在第一個視窗內。先在改版前跑一次記錄失敗，改版後通過。
4. 真 Chrome：Teacher／A1／A2／B1 四個隔離瀏覽器設定檔；以官方題組範例（使用者指定的預期 sha256，執行前先實測核對：`e7e3435064d05f129fca9c30e2faaf8b318a47c27ab2e80e2af7be4bb7f66f7f`）與 `tests/fixtures/workbooks/variants/single_shifted.xlsx`（sha256 `89e547ae6fb8354d6e80ad95d5227bc4db886e5d1028400d5161a57d9a0bd343`）走完整 UI：匯入、映射、開始、作答、同題順位 1 與 2、題組缺一小題被拒、監控。
5. **003＋004 共同本輪驗收：** 題組與 shifted 兩份檔案的完整四 context（Teacher／A1／A2／B1）流程，加上 004 的確認結束、下載完成版、openpyxl 逐格比對只有預期答案格變更、shifted 的 I8／I10 正確、舊 G5 與原檔不變，是 003 與 004 增量的共同驗收，在 004 任務補入後一起執行。只記本輪實測結果；既有歷史條目（含 QF-M03-03）不因本輪而標為全 PASS。
6. 桌面 1280×800 與手機 360×740 截圖，並逐張實際看圖記錄觀察。
7. **本輪三圖↔碼↔測試核對：** 實作後，對本輪改動的檔案逐一確認未新增元件、服務、呼叫、狀態或介面（對照 component／class／sequence 三圖），並把每條 UI-003 對應到通過的測試或人工檢查，結果記入 `docs/OPERATIONS-LOG.md`。此核對只涵蓋本輪範圍，**不**完成 T072、不填 `docs/diagram-code-review.md` 的簽核，也不解決 sequence 圖未畫 xlsx 匯入的既有缺口（仍待組長決定）。

### 複雜度追蹤

無違反 constitution 的項目，不需填寫。

## 號誌視覺增量規劃（2026-11-15，003 範圍；主文件在 004）

狀態：Draft；尚未實作，所有檢查 NOT_RUN。

**產生方式與保護性偏離：** 本輪 `/speckit-plan` 實際執行的 `setup-plan.ps1 -Json` 只回傳 active feature 004 的路徑，這個工具沒有對 003 做任何事。本段是依「003＋004 同一個視覺改造」的分工手動協調追加的，不代表另外跑過一次命令，也不覆寫上方內容。共同的 Diagram First 核對、Constitution Check、配色、P1～P8 決策、既有測試限制與驗證方式，都以 [004 plan](../004-results-export/plan.md) 檔尾「號誌視覺增量規劃」為準，這裡不重複。

**003 範圍的預定修改：**

- **`TeacherPage.tsx`：**
  - 選定活動後，`ActivityPanel` 排在建立活動表單與活動清單之前（P1）；未選活動時，建立活動仍在最前（UI-1 不變）。
  - `ActivityPanel` 內的順序改成：監控或映射（含指令區）→ 加入資訊。
  - 活動碼以 props 傳給 MappingPreview 與 Monitor 的指令區（P5，`span.band-code`；`strong.code` 只保留加入資訊裡那一個）。
- **`MappingPreview.tsx`：**
  - 映射已確認時，「映射已確認，共 N 題。」與「開始活動」從映射表底部移到元件頂端的等待中指令區（□ 加大字「等待中」）；按鈕只出現一次。
  - 映射未確認時，指令區只有一行提示，沒有開始按鈕。
- **`StudentPage.tsx`：**
  - 組名改成頂欄小字。
  - 等待、連線未知、作答中的狀態列採三態樣式，既有字樣保留（P3）。
  - 題號按鈕視覺兩行（第 N 題，加上已提交時的「■ 已提交」），`aria-label` 和現有可存取名稱逐字相同。
  - 目前題用暗底。
- **`AnswerForm.tsx`：**
  - 可作答時頂端是「▶ 作答中・本題尚未提交」暗底狀態列。
  - 送出按鈕放進 sticky 操作列（P4）。
  - 已提交時改成 ■ 左側暗塊，並保留「已成功提交／組員已送出／本組已提交」三種字樣與既有 class；操作列不渲染。
- **`styles.css`：** 與 004 共用同一套變數，分段編輯。

**與本檔上方 UI 增量的關係：**

- UI-003-01 的區塊順序「建立活動 → 活動清單 → 加入資訊 → 學習單／監控 → Google」，在選定活動後改成「指令區與監控或映射 → 加入資訊 → 建立活動 → 活動清單 → Google」（SIG-003-02 優先）。`ui-polish.test.tsx` 中「Google 區塊排在最後」的斷言不受影響。
- 01d analyze C1 否決的是「靠 sticky 解決 50 題清單把作答區推出畫面」。本輪的 sticky 只用在作答卡內的操作列，清單限高 40vh 的做法不變；而且要通過 SC-SIG-003-04 的「不遮焦點」逐格檢查，做不到就退回一般文件流。
- 五或六步的步驟條保留，視覺上縮成一行細條，`aria-current` 規則不變。

**003 的最強反例（對應 P1、P4）：**

- **教師端：** 1920×1080、25 個活動、20 組時，舊版首屏只有建立表單、活動清單與密碼表。新順序要讓指令區（含結束按鈕與摘要）落在首屏內，而且指令區高度 ≤240px。
- **學生端：** 320×640、題組 3 小題、每格長答案時，sticky 操作列可能蓋住第 3 格的焦點；以逐格聚焦後的矩形不重疊來驗證。

## 教師端 v2 規劃（2026-11-15，主文件；對應 spec 檔尾「教師端 v2 呈現增量」）

狀態：Draft；尚未實作，所有檢查 NOT_RUN。分支 `work/teacher-v2-20261115`，基底 `a77046d`。

**產生方式與保護性偏離：** 本段由 `/speckit-plan` 產生（args 見外部證據 `teacher-implementation-14/14b-plan-args.txt`）。執行方式：在同一條原生 PowerShell 命令內設 `SPECIFY_FEATURE_DIRECTORY=specs/003-live-quiz` 與 `SPECIFY_FEATURE_NO_PERSIST=1`，再跑 `setup-plan.ps1 -Json`。回傳的 FEATURE_DIR 為 003、BRANCH 為 `003-live-quiz`；plan 已存在，所以略過範本複製；`.specify/feature.json` 沒有被寫入。

範本要求的 Phase 0 `research.md` 與 Phase 1 `data-model.md`、`contracts/`、`quickstart.md` **沒有另建檔案**，理由與先前各輪一致：
- 資料模型與 API 契約的唯一來源是 `specs/_shared`，本輪不得修改，在 003 另寫一份會造成重複權威；
- 本增量沒有新實體、沒有新介面。

對應內容改收在本段：決策與理由就是 research；「前端狀態模型」取代 data-model；「畫面契約」取代 contracts；「驗證方式」取代 quickstart。001、002 的 plan 只追加對齊說明，004 plan 不動。

### 技術背景

- **技術棧：** TypeScript、React 19、Vite、vitest、Playwright（channel chrome），沿用既有設定，不新增套件，lockfile 不動。
- **允許修改：**
  - `frontend/src/pages/TeacherPage.tsx`（LoginForm、Dashboard、ActivityPanel、GoogleAccountPanel 的外框位置）；
  - `frontend/src/components/MappingPreview.tsx`；
  - `frontend/src/components/Monitor.tsx`；
  - 新檔 `frontend/src/teacher-v2.css`，由 TeacherPage 匯入，內容只用教師區域的 class 選擇器；
  - `styles.css` 只允許加一條註解指向新檔，不改任何既有規則；
  - 新測試檔；
  - 既有截圖 helper 的遮罩清單只允許**新增**定位器。
- **零變更：** `backend/`、`frontend/src/api/`、`frontend/src/state/`、`AnswerForm.tsx`、`Results.tsx`、`StudentPage.tsx`、`specs/_shared`、`common`、`diagrams`、`tools`、`tests/fixtures`、`frontend/package*.json`。
- **效能與規模：** 不新增請求；dirty 比對只在本機題目陣列上計算，最多 50 題、100 格，成本可以忽略。

### Diagram First（藍圖對照；核對細節見外部 `stage-14a-specify-and-diagrams-record.md`）

- **component：** 只動 `TeacherUI` 內部；它對 Auth、Activity、Mapping、Projection、Export 的呼叫與 payload 都不變。
- **class：** 畫面上會顯示 MappingVersion 的「第 N 版」，但 `revision` 是既有欄位（圖上原本就沒畫），不是新資料。
- **sequence：**
  - 守門只發生在前端：「有未儲存修改就不送 confirm」，不新增或改變任何訊息。
  - 圖上「preview／correct／confirm」的語意不變。
- **結論：** 三圖不改、不重新 render。既有缺口（class 缺 revision、draft_document、created_at；sequence 缺 xlsx 匯入與 PATCH 衝突路徑）留到 T072，T072 不簽。

### Constitution Check

| 原則 | 結果 |
|---|---|
| I 同一產品 | 通過。只改呈現與純前端守門，不改 FR、DEC、P0／P1、共同限制。教師配色偏離 SIG-003-07，屬本線呈現決定，不影響產品結果，不需要同步 OpenSpec |
| II 有效提交權威 | 通過。提交、排名、結束交易都不動 |
| III 最小暴露 | 通過。顯示權限不變（教師原本就看得到密碼與答案）；新截圖遮罩活動碼、密碼與輸入（TV2-13） |
| IV 動態映射 | 通過。前端不推測儲存格內容；改過的格位一律等伺服器檢查；確認仍由伺服器判定 |
| V 先寫失敗測試 | 依任務順序：before 截圖 → 失敗測試 → 實作；未跑的項目一律 NOT_RUN |
| VI 簡單、可恢復 | 通過。不新增服務或依賴；422／409 時保留本機修改，不宣稱已儲存 |
| VII Diagram First | 通過。已核對三圖，不需改圖；實作後由 T072 做圖碼一致核對（仍是既有缺口，不簽） |

無違反，不需例外。

### 既有測試的硬限制（讀檔確認，實作必須同時滿足）

1. **可存取名稱逐字不變：**
   - 按鈕：「登入」「建立活動」「匯入」「載入單題範例」「載入題組範例」「儲存校正」「確認映射」「新增題目」「刪除」「開始活動」「結束活動」「確認結束」「取消」「封存這個活動」「還原這個活動」「連結 Google 帳號」「儲存 Google 設定」「取消連結」「重新查證 Google 來源」；
   - 標籤：「教師密碼」「組數」「學習單檔案（.xlsx）」「第 N 列的題號」「第 N 列的工作表」「第 X 題 Y 的答案格」「我了解這些物件不會保留」；
   - 活動清單按鈕名稱，例如「舊的・AAA111（ENDED）」「BBB222（ENDED）（已封存）」；
   - 區域：`navigation「活動清單」`、`list「教學步驟」`、`region「Google Sheets 連結（選用）」`、`alertdialog「確認結束活動」`、`heading「學習單與答案格」「活動監控」「加入資訊」`。
2. **逐字字樣，而且要在同一個元素內：**
   - 「第 N 題：M 組已提交」（h3）；
   - 「提交進度：X／Y 題」「已加入：N 人」「連線：正常」「最後更新：」「活動階段：進行中／已結束」；
   - 「已有提交的題目 X 題／共 Y 題」「不可復原」；
   - 步驟項目「6 結束並下載完成版」（數字與文字之間有空格）；
   - 「沒有未封存的活動。」「未設定」；
   - 「映射尚未確認」；「等待中」與 □（同元素各自存在）。
3. **元素唯一性：**
   - `strong.code` 全頁只有一個，就是加入資訊的活動碼；
   - 頁面上不能有其他「文字恰好等於活動碼」的元素；頂欄目前活動要把名稱、活動碼、狀態放在同一個元素；
   - 「開始活動」「結束活動」各只出現一次；
   - 「建立活動」表單同時只能有一份（入口頁或側欄二擇一）。
4. **表格順序：** 匯入前，頁面第一個 `table tbody tr` 必須是加入資訊（`td.code` 為密碼），也就是在加入資訊之前不能出現其他 table。
5. **題幹唯一：** `getByText("電腦系統中負責執行程式指令")`、`getByText("題目一")` 只能命中一個元素。所以題幹只放在一個元素裡：收合時以 CSS 單行省略，展開時同一元素改成換行，不另外複製一份全文。
6. **DOM 順序：**
   - 選定活動後，狀態列（`.signal-band`）在「建立活動」表單之前；
   - Google 區在「建立活動」表單之後，也在「學習單與答案格」標題之後。
7. **既有版面保證：**
   - 1920×1080 下 `.signal-band` 高度 ≤240px 且 ≤324px，「開始活動」「結束活動」、提交進度、連線、最後更新都在視窗內（SIG-003、SIG-004）；
   - 已結束時 `.signal-band.signal-done` 在首屏；
   - 360×740 不得出現水平捲動。
8. **請求不變：** mapping、signal 測試會比對請求路徑與 payload，例如 PATCH 的 `expectedRevision`、`questions[].parts[].anchor` 大寫，以及 confirm body `{expectedRevision, acknowledgedWarnings}`。

### 版面：DOM 順序與視覺位置分開處理

- **工作區（選定活動）DOM 順序：**
  1. 頂欄（品牌、目前活動、登出）；
  2. 主區：狀態列 → 設定區或監看區 → 加入資訊；
  3. 側欄：教學步驟 → 活動清單 → 建立活動（次要）；
  4. Google 區。
- **視覺：** 外框用 CSS grid `grid-template-columns: 260px minmax(0,1fr)`，`grid-template-areas: "rail main" "google main"`。主區跨兩列，側欄在左上，Google 緊接在側欄下方，也就是原型的「側欄底部」。這樣同時滿足限制 6，也符合原型的視覺位置。
- **入口頁（未選活動）DOM 順序：** 頂欄 → 主區（入口標題、建立活動卡、活動清單卡）→ 側欄（教學步驟，第 1 步）→ Google 區。視覺排法同上。
- **Tab 順序：** 跟著 DOM 走：先登出，再主區，再側欄，最後 Google。這屬於「主內容優先」的閱讀順序，等於讓教師不必每次 Tab 過整個側欄。視覺順序（側欄在左）和 Tab 順序不同，是刻意的取捨，寫入 OPERATIONS-LOG；鍵盤走查要確認每個焦點都看得到（SC-TV2-04、UI-003-07）。不用 `tabindex` 正數改順序。
- **窄寬度：** 斷點 1200px（含）以上才是兩欄；以下改成單欄，依 DOM 順序堆疊。360×740 的既有保證，以既有測試與新增的 360 檢查守住。
- **不浮動：** 教師區域內沒有 `position: fixed／sticky`；結束確認框、動作列都在文件流中。

### 畫面契約（取代 contracts/）

- **LoginForm**（`section.tv2-login`）：
  - 一張卡片，含 kicker「QuizFlow 教師端」與標題「教師登入」；
  - 「教師密碼」`input[type=password]`，加 `autoComplete="current-password"`，開頁時自動聚焦；
  - 「登入」；
  - 錯誤用 `role="alert"`。
  - 請求與現狀相同。
- **入口頁**（`Dashboard` 在 `selected === null` 時）：
  - 頁首「活動入口／建立活動，或開啟既有活動」；
  - 建立卡（唯一主要按鈕）；
  - 清單卡（`nav aria-label="活動清單"`）：每列按鈕的文字節點依序是「名稱・」「活動碼」「（狀態）」「（已封存）」，用 span 排成欄位，但文字串接後與現狀逐字相同；
  - 「顯示已封存的活動（N）」。
- **工作區側欄：**
  - 教學步驟：`ol.steps aria-label="教學步驟"`；項目寫成 `<span class="n">N</span> 標籤`，中間保留空格；已完成的步驟用實心記號，目前步驟加 `aria-current="step"` 並以框線標示；步驟推導函式不變。
  - 活動清單（同一個 nav，精簡樣式）、封存或還原按鈕與說明；
  - 次要樣式的建立活動表單。
- **頂欄：** `span.tv2-current` 顯示「名稱・活動碼（狀態）」，單一元素；未選活動時不顯示。
- **設定區（MappingPreview，WAITING）：**
  - 等待狀態列：沿用 `.signal-band.signal-wait`，加教師 class；□、等待中、提示句；活動碼 `p.band-code`；確認後才有「開始活動」。
  - 尚未匯入：匯入卡，含檔案輸入、匯入、兩個範例、Google 按鈕（已設定時）。
  - 已匯入：
    - 來源列：檔案輸入、匯入（次要）、範例、Google；原生來源與資料夾分享的提醒照舊。
    - 安全摘要 `section aria-label="確認前安全摘要"`，用 div 排版，不用 table（限制 4）。
    - 工作表標題：選用工作表的完整名稱，以及「N 題・題幹預設收合」。
    - 映射表：欄位依原型順序為題號、工作表、答案格、目前內容／覆寫、題目、狀態、動作。表頭文字是「目前內容／覆寫」與「題目」；除了限制 1、5 以外，沒有任何既有測試依賴欄位順序（已確認既有測試沒有用欄位順序定位）。
    - 動作列 `div.tv2-actionbar`：新增題目、儲存校正、提示、確認映射。
    - 加入資訊。
- **監看區（Monitor，ACTIVE／ENDED）：**
  - 標頭：沿用 `.signal-band.signal-live／.signal-done`，加 `.tv2-mon`，grid areas 為 `"mark stat end" "facts facts facts"`；
  - 結束確認框（文件流）；
  - ENDED 時是結果承載區 `div.tv2-legacy`，放 `onResults()`；
  - 主控台格：側欄放各組加入人數（保留 `p.monitor-joined` 的既有文字）與加入資訊（由 ActivityPanel 以 prop 傳入同一個 section，維持唯一的 `strong.code`）；右側是逐題卡片，h3 文字不變，答案表沿用 `result-table answers`。

### 前端狀態模型（取代 data-model；沒有新的伺服器資料）

- **`saved`：** 最後一次伺服器回應的 `MappingView`，也就是現有的 `mapping` state。
- **`rows`：** 本機編輯中的題目。每列多一個本機欄位 `key`：載入時等於伺服器陣列的索引，新增的列為 `new-N`。送出 PATCH 時剝掉 `key`，所以 payload 不變。
- **`deletedCount`：** 本機刪除、尚未儲存的列數。
- **衍生值（每次 render 時計算，不存 state）：**
  - `rowDirty(r)`：`r.key` 是新列，或 r 的投影（displayNumber、worksheetIdentity、每個 part 的 label、正規化後的 anchor、overwriteConfirmed）和 `saved.questions[r.key]` 不同。正規化方式與 `saveCorrections` 完全相同：trim、轉大寫、空字串變 null。
  - `partTargetChanged(r, j)`：正規化後的 anchor 不等於 saved 中同一列同一 part 的 anchor，或該列是新列。
  - `dirty`：任一列 dirty，或 `deletedCount > 0`。
  - 每次伺服器回應成功（`show()`），`rows` 重設、`deletedCount` 歸零。
  - 失敗時（422／409／網路錯誤）`rows` 保持不動，沿用現有 `run()` 的行為。
- **逐子題風險 `partRisk`**：
  - 只讀 saved 中同一列同一 part；
  - `partTargetChanged` 時回傳 `pending`（儲存後由伺服器檢查）；
  - 否則依序判斷：`anchor == null` → `missing`；`previewText` 非空且未勾 → `needs`；`previewText` 非空且已勾 → `will`；其他 → `blank`。
- **無法歸屬：** saved 列有 `NEEDS_OVERWRITE_CONFIRMATION` issue，但沒有任何 part 是 `needs`，就標為 `unattributed`。此時該列每個 part 的覆寫勾選都顯示，訊息放在題目層級。
- **覆寫勾選的顯示條件：** `partRisk` 為 `needs`、`will` 或 `pending`，或該列 `unattributed`，或本機已勾選。`blank`、`missing` 不顯示勾選。這是唯一「看不到」既有控制項的情形，但對空白格勾選覆寫，伺服器不採用，所以沒有刪掉任何有效操作。
- **摘要 `summary`**（只讀 saved）：
  - 工作表：選用工作表的名稱清單；
  - 題數；part 總數；`mergedRange` 非空的 part 數；
  - `needs` 清單、`will` 清單：格位、目前文字、題號、小題；
  - 有 issue 的題數；`saved.status`；`saved.revision`；不支援物件。
  - 另外帶 `dirty`、`dirtyRows`、`deletedCount` 作為「未儲存」提示，但**不**把它們算進摘要的數字。

### 守門（TV2-09）

- **條件：** `canConfirm = 既有條件 && !dirty`。
- **停用但保留的操作：** 工作表勾選與「確認同時使用這些工作表」在 `dirty` 時 `disabled`，並以 `aria-describedby` 指向提示文字。
- **為什麼要停用：** 這兩個操作送出的 PATCH 不帶題目，回應會被 `show()` 用來覆蓋本機草稿（已讀程式確認）。
- **其他照舊：** 匯入、範例、Google、刪除、新增、儲存的行為不變。
- **提示文字（動作列）依狀態四選一：**
  - dirty：「先儲存校正，查看更新後預覽，再確認。」
  - 草稿且有待處理題：「還有 N 題需要處理，處理並儲存後才能確認映射。」
  - 草稿且可確認：「全部答案格可用，確認後即可開始活動。」
  - 已確認：「映射已確認（第 N 版）。若再修改並儲存，映射會回到草稿，需要重新確認。」
- **與原型的差異：** 原型確認後鎖表；產品不鎖表，保留既有的再校正。

### 結果區不吃教師樣式（TV2-10、SC-TV2-06）

- **作用範圍（Stage 15 依 analyze I1 補上）：** CSS 會被全站載入，所以每一條規則都要以教師專屬根 `.tv2` 開頭，見 T116。
- **只用新 class：** 教師樣式全部寫在新的 `tv2-*` class 上，只作用在教師區域的元素。**不覆寫** `:root` 的任何變數，也**不改**全域的 `button`、`main`、`table`、`.card` 規則。
- **按鈕：** 教師按鈕改用 `.tv2-btn` 系列 class 明確指定，不靠祖先選擇器，所以 ExportPanel 與 Results 裡的按鈕維持全域樣式。
- **字型：** 教師字型堆疊只設在 `.tv2-shell`、`.tv2-login` 這類外框上。`div.tv2-legacy` 要重新宣告 `:root` 的原字型堆疊、`color: var(--text)`、`background: var(--page)`、`max-width: 928px`（等於原本 `main` 960px 扣掉左右 padding），讓結果區的字型、顏色與寬度都和改版前相同。
- **暗色主控台：** 只設在 `.tv2-console`（逐題卡片格）與 `.signal-live.tv2-mon`，`div.tv2-legacy` 在 `.tv2-console` 之外。
- **驗證：** SC-TV2-06 用 `getComputedStyle` 比對結果頁幾個元素的 font-family、color、background-color 和寬度，對照組是 before 截圖時同情境的值。逐題結果標題、最快總覽 li、結果表 td、「產生完成版」按鈕、「下載完成版」連結都要比對。

### 配色、字型、對比、動態

- **配色（教師限定，取自原型再校正）：**

  | 變數 | 色值 | 用途 |
  |---|---|---|
  | `--tv-paper` | `#f4efe5` | 頁底 |
  | `--tv-paper2` | `#faf7f1` | 次要底色 |
  | `--tv-card` | `#fff` | 卡片 |
  | `--tv-ink` | `#1c2333` | 主文字、深藍 |
  | `--tv-ink2` | `#465065` | 次要文字 |
  | `--tv-accent` | `#c4421a` | 朱紅 |
  | `--tv-ok` | `#2d6a4d` | 可用 |
  | `--tv-warn` | `#9a5a06` | 提醒 |
  | `--tv-danger` | `#b3261e` | 危險 |
  | `--tv-night` | `#0c1413` | 作答中主控台底色 |
  | `--tv-phos` | `#5fe3a6` | 作答中強調 |
  | `--tv-amber` | `#f3b63f` | 主控台提醒 |

  - 原型的 `--mute: #7c8190` 在 `#f4efe5` 上約 3.7:1，未達 4.5:1，**不採用**。改成 `--tv-mute` 取 ≤ `#5f6474` 一類的色值，實作時計算確認 ≥4.5:1。
  - 每一組前景與背景都以 WCAG 相對亮度公式實算，寫入 OPERATIONS-LOG；未達標就調暗或調亮，並記錄和原型的差異。
  - 原型的紫色導覽色 `--tour` 不採用（導覽不搬入）。
- **字型：**
  - 教師文字：`"Microsoft JhengHei UI","Microsoft JhengHei","Segoe UI","PingFang TC","Noto Sans TC",system-ui,sans-serif`；
  - ASCII 座標與活動碼：`"Cascadia Mono",Consolas,"Courier New",monospace`。中文 chip 不用等寬字（原型 13d 的修正）。
  - 不載入外部字型。
- **不換行：** 座標輸入、合併 chip、覆寫勾選、列內「刪除」、監看統計每一項、狀態大字、工作表名稱的標題都設 `white-space: nowrap`。工作表名稱在摘要格內允許整字換行、不截斷；題幹收合時是唯一允許省略號的地方。
- **動態：** 作答中記號的脈動只在 `prefers-reduced-motion: no-preference` 時套用；既有的全域 reduce 規則保留。

### 決策（取代 research.md）

| # | 決策 | 理由 | 考慮過的替代方案 |
|---|---|---|---|
| D1 | 主文件放在 003，tasks 全部放在 003 | 教師流程的既有呈現增量都在 003；003 依賴 001、002，DAG 不會反向；同檔案（TeacherPage）不跨 feature 平行修改 | 依 FR 拆到 001／002／003 三份 tasks：任務需要跨 feature 反向依賴（before 截圖必須在最前），而且三個 feature 會同時改同一個檔 |
| D2 | DOM 順序是主區 → 側欄 → Google，視覺上用 grid 放到左側 | 同時滿足 signal-003（狀態列在建立表單之前）與 ui-polish（Google 在最後）兩個既有斷言，不改測試 | 側欄放在 DOM 最前：會讓兩個既有斷言失敗 |
| D3 | dirty 用列 key 對照伺服器回應來衍生 | 不新增請求；刪除某列不會讓後面的列被誤判成已修改 | 位置比對（刪除後誤報）；在每個 onChange 設旗標（改回原值後仍標 dirty） |
| D4 | 前端不推測改過的格位內容 | 前端拿不到整份工作簿；原型的做法會造成「假安全」 | 在前端解析 xlsx：違反「只有 adapter 讀 xlsx」，也是新功能 |
| D5 | 確認後不鎖表 | 保留既有的再校正，伺服器已經處理退回草稿 | 原型鎖表：等於刪掉一個合法操作 |
| D6 | 教師樣式放在獨立檔、用 `tv2-*` class，不覆寫 `:root` | 結果頁會繼承 `:root` 變數與全域 button 規則 | 在 `.teacher` 上覆寫變數：會滲進 Results |
| D7 | 不顯示檔案 SHA-256 與檔名晶片 | 伺服器 preview 不回傳 hash 與檔名；在前端自算屬於新功能，且容易誤認成伺服器指紋 | 用 `crypto.subtle` 計算：新功能 |
| D8 | 原型的 toast、導覽、示範標籤都不搬入 | TV2-01 | 無 |
| D9 | 既有截圖 helper 的遮罩清單補上 `.tv2-current` | 頂欄新增了活動碼，既有截圖會外露；只新增遮罩，屬於強化，不弱化測試 | 頂欄不顯示活動碼：違背原型 |

### 已知／推測／未知

- **已知（讀檔確認）：**
  - API 行為（PATCH、confirm、確認後退回草稿）；
  - preview 的 part 欄位；
  - 8 條既有測試限制；
  - 結果頁會繼承 `:root` 與全域規則；
  - validator 55/56。
- **推測（待實測）：**
  - 1440×900 單題 6 題時，第 6 列與動作列約在 1.3 個螢幕高度內；
  - 監看標頭在 1280 寬時兩排高度約 150～190px，且 ≤240px；
  - 側欄 260px 在 1280 寬時可以放下 25 個活動按鈕（會換行，但不撐出水平捲動）。
- **未知：**
  - 實際對比值（實作時計算）；
  - Windows 上 Microsoft JhengHei UI 的實際基線與行高（看截圖判定）；
  - 人對新版面的觀感（不作通過條件）。

### 最強反例與對應檢查

- **假安全**（spec TV2-A）：測試先把第 1 題格位從 I8 改成 I7（表頭「作答」，可以安全測試的已有文字格），確認畫面沒有出現「I8」的空白提示、摘要仍標第 1 版且有「未儲存」提示、「確認映射」停用；儲存後收到 422，再勾選覆寫儲存，摘要變成第 2 版，並出現「將覆寫 I7「作答」」。
- **猜配**（spec TV2-B）：用題組合成 fixture，(1) 指向空白格、(2) 指向有文字的格，斷言 (1) 那格顯示「空白，可寫入」、(2) 那格顯示它自己的文字，而且兩個文字不會出現在同一個格位旁。
- **第 6 列被蓋住：** 1440×900、1280×800，捲到底後量矩形。
- **結果頁滲色：** 用 computed style 比對（如上）。
- **擠成一字一行：** 監看統計每一項的 `getBoundingClientRect().height` ≤ 1.5 倍行高。

### 驗證方式（取代 quickstart.md）

- **前置：**
  - Windows 原生 PowerShell；
  - 已安裝的 Google Chrome（Playwright `channel: chrome`）；
  - 8765 埠：每次跑 E2E 前用 `Get-NetTCPConnection -LocalPort 8765 -State Listen` 重新查。若被占用就停下並回報，不殺任何行程、不停使用者的 server。
- **E2E 伺服器：** 沿用既有 `playwright.config.ts` 的 `run_local.py --e2e`。它會建立獨立的暫存 PostgreSQL，以及每次執行隨機產生的教師密碼（只存在該行程中）。跑完後記錄暫存 cluster 的路徑與 PID。
- **命令（每次只執行一條）：**
  - `npm.cmd --prefix frontend test`
  - `npm.cmd --prefix frontend run build`
  - `npm.cmd --prefix frontend run e2e`
  - `python tools/validate_documents.py`（設 `PYTHONUTF8=1`）
  - 守門用的 `git diff --name-only a77046d -- <路徑>` 與 `git status --porcelain`
- **真流程：** 新 spec 用真教師密碼登入，以入口頁建立活動，上傳 `single_shifted.xlsx`，並載入題組範例（官方 hash）。依序做 dirty → 422 → 勾選後 saved → 改回 → 確認 → 開始。兩組學生提交（含題組缺一個子題被拒），教師監看、結束、匯出，再以既有 `ui_polish_compare.py` 逐格比對。
- **截圖：**
  - 輸出到 repo 根的 `test-results/teacher-v2/{before,after}/`。`before/` 一旦存在就不覆寫；只有完整驗收那一次的 `after/` 才採用。
  - 遮罩 `strong.code`、`td.code`、`.band-code`、`.tv2-current`、活動清單按鈕、`input`、`textarea`。
  - 每張圖用 Read 實際看過，觀察寫入紀錄。
  - 由操作方複製到外部證據 `teacher-implementation-14/`。
  - 不碰真 Google：Google 狀態用既有的 `page.route` 合成資料，或維持「未設定」。

### 既有證據限制（保留，不改判）

- 106/106（vitest）與 37/37（E2E）屬上一版；本增量完成後要以新的實跑數字另外記錄。
- 004 T096 的題組 6 格 `shrinkToFit` False→None 仍是 PARTIAL。
- validator 55/56 在 `86033dc` 基底就能重現。
- T072 與 sequence 缺 xlsx 匯入的缺口尚未驗收，本增量不簽。

## 九項增量規劃（QF-B08 輪次核心、QF-B05 選模式／判定／逐小題勝出；2026-11-17）

早期拆分的完整技術規劃見 [008-rounds](../../docs/history/bonus-split-005-010/008-rounds/plan.md)、[009-correctness-mode](../../docs/history/bonus-split-005-010/009-correctness-mode/plan.md)（歷史紀錄，已併入；檔案路徑、API 與 migration 以該處及 [共用契約](../_shared/contracts/api-contract.md)「加分功能」段為準）。本節只列本 feature 承接的部分。Diagram First：三張圖已依九項修改並以 CLI 重新產生 PNG，**新版人工看圖尚未完成，本節規劃維持 provisional**；圖↔設計↔程式↔測試追溯見 [diagram-code-review.md](../../docs/diagram-code-review.md) 表 A、表 B。

| 項目 | 內容 |
|---|---|
| 資料 | migration `0009_rounds`（`rounds`、`activities.current_round`、`round_number` 與複合外鍵 `(activity_id, round_number, mapping_version_id)`）、`0010_answer_judgments` |
| 交易 | 活動列仍是目前輪的唯一序列化鎖；開始下一輪在同一 FOR UPDATE 內 current_round+1、ACTIVE、凍結新映射；舊頁（舊映射版本）新請求 409 MAPPING_FROZEN，同請求編號重送回原收據；`event_seq` 跨輪全域遞增、順位只在同輪同題 |
| 後端 | `backend/app/services/rounds.py`；`correctness.py` 是逐小題勝出的唯一計算處（結果、回填、計次、回顧、匯出預估都呼叫它）；`PUT /mode`、`PUT /judgments`、`POST /rounds` |
| 圖 | class.puml：Round、current_round、round_number、AnswerJudgment；sequence.puml：準備／開始下一輪、舊頁拒絕、判定段，匯出附註分為 SPEED 不混組／CORRECTNESS 逐小題 |
| 測試 | `test_rounds.py`、`test_correctness.py`（選模式、⑤ 原例、A／B／C、改判重算）、`frontend/tests/correctness.test.tsx` |
| 相依 | T139 依 T138（002）與 F003_P0；T149 依 T146 |

## 收尾驗證增量（2026-11-20）
保留既有判定／公布服務與活動鎖，教師請求附所見輪次，伺服器在既有鎖內防止過時頁面變更其他輪。本輪／歷史的結果讀取仍按指定輪取用。
