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
