# QuizFlow Spec Kit｜操作紀錄與技術手冊（Claude 實作線）

> 本檔是 Spec Kit 組使用 **Claude Code** 實作 QuizFlow 的唯一操作紀錄。
> 每一步（安裝、指令、Spec Kit 階段、AI prompt、測試、commit、遇到的問題）都必須寫進本檔下方的「操作日誌」。
> 本檔不取代 common/ 的需求正文，也不代表任何測試已通過；未實際執行的項目一律標 NOT_RUN。

## 0. 基本資訊

| 項目 | 內容 |
|---|---|
| Repo | https://github.com/trueroyce/QuizFlow-SpecKit （owner：trueroyce） |
| 工作分支 | `feature/claude-p0`（由 `main` @ `02c8013` 分出） |
| 本機路徑 | `D:\BA\Competition\finalproject\QuizFlow-SpecKit` |
| 作業系統／Shell | Windows／PowerShell（Spec Kit `--script ps`） |
| AI 代理 | Claude Code（Spec Kit integration：`claude`）；另一位組員使用 GPT／Codex（integration：`codex`） |
| 需求基線 | CURRENT-FRD v1.3、DEC-001～010、QF-STARTER-2026-11-05-v1、結構 QF-FEATURES-v2 |
| 技術棧（不簡化，依 specs/_shared/plan.md） | 前端 TypeScript + React + Vite；後端 Python + FastAPI + Pydantic；資料庫 PostgreSQL + SQLAlchemy + Alembic |
| 本輪目標 | **只完成核心功能（P0）**；P1（題組、CSV、摘要、動畫、URL 匯入）延後 |
| 截止 | 2026-11-30 00:00（時區待 EXT-03 確認） |

## 1. 必守規則（每一步都要遵守）

1. **需求唯一正文**是 `common/CURRENT-FRD.md`，驗收是 `common/ACCEPTANCE.md`。不得自行刪改 47 條 FR、DEC-001～010。
2. **與 OpenSpec 組功能一致**：任何會影響使用者可見行為、需求、限制或 P0/P1 範圍的改動，先記在本檔「需同步 OpenSpec 的變更」表，並與 OpenSpec 組討論，同步更新兩邊 `common/` 後才實作。
3. **Spec Kit 流程不可跳**：constitution → specify＋三圖 → PlantUML PNG → plan → tasks → analyze → implement → converge → 圖碼一致性檢查。
4. **不虛構**：沒跑的指令、測試、PNG、review 不得寫成完成。失敗紀錄保留，不刪除。
5. **不洩漏機敏資料**：密碼、金鑰、token、`.env`、真實學生資料不進 repo、不進本檔、不進 AI 紀錄截圖。
6. **不靜態座標**：Guided Notes 匯入／回填必須動態解析，不可寫死儲存格（助教會換另一份 Guided Notes 測試）。
7. **Git 協作**：所有工作在 `feature/claude-p0`（或其子分支）進行，完成後開 PR 給 trueroyce review；不直接推 `main`。
8. **AI 用量**：小任務先用一般等級模型，複雜的競態／交易問題才升級，並在日誌記錄所用模型。

## 1.1 助教對 SpecKit 組的三項重點要求（每個階段都要對照）

| 助教要求 | 本線怎麼落實 | 檢查點 |
|---|---|---|
| **導入 Diagram First Development** | constitution 原則 VII；specify 階段產出 component／class／sequence 三張 `.puml` 存在 `./diagrams/`；用 PlantUML CLI 轉成同目錄 PNG；plan 以圖為主要藍圖；implement 後做圖碼一致性驗證 | A2 PNG 產出並人工看圖；B 的 plan 引用圖；H 的 T072 圖碼核對；**圖沒過不得寫 plan 定稿、不得開始 implement** |
| **檢驗 constitution、spec、plan、tasks、圖表** | 五類文件皆由官方 Spec Kit 流程處理並留在 repo；每次修改都在本檔日誌記錄；程式、文件、Demo 三者一致 | B 階段 analyze 無衝突；每個 feature 完成後 converge；交付前逐檔核對 |
| **子功能拆分（加分）** | 依 `specs/feature-map.json` 拆成 001 活動加入／002 學習單／003 即時搶答／004 結算，每個 feature 各有 spec.md、plan.md、tasks.md，依序獨立實作與驗收 | 每個 feature 各自跑 analyze → implement → converge → 驗收 → commit；`.specify/feature.json` 每次切換都要確認 |

> 擬定或修改任何 prompt、文件、程式時，都先確認不違反上表三項。

## 2. 評分對照（課堂 PDF → 本線要交的東西）

| 評分項目 | 比重 | 本線必須產出 | 對應步驟 |
|---|---|---|---|
| 文件：constitution / spec / plan / tasks / 圖表 | 30% | 官方 Spec Kit 初始化後的文件、三張 `.puml` + CLI 產生的 PNG | 階段 A、B |
| 程式碼（符合實作規定、上 GitHub、與文件一致） | 25% | 核心功能 P0、動態匯入回填、自動測試＋人工驗證 | 階段 C～G |
| Demo 影片 ≤5 分鐘（老師＋至少 2 組） | 20% | 完整活動流程錄影 | 階段 H |
| 組別評量表（說明完整、組員貢獻） | 15% | 本檔日誌、AI 對話紀錄、分工 | 全程 |
| 加分：GitHub branch / PR 協作 | 加分 | 真實 branch、PR、review | 全程 |
| 加分：Spec Kit 子功能拆分 | 加分 | 001～004 四個 feature 各自 spec/plan/tasks | 階段 C～F |

## 3. 執行步驟總覽

> 「狀態」欄只能填 NOT_RUN / IN_PROGRESS / PASS / FAIL / BLOCKED。

| 階段 | 內容 | 對應任務 | 狀態 |
|---|---|---|---|
| A0 | 開分支、安裝前置工具 | — | PASS（quizflow DB 使用者待建立） |
| A1 | Spec Kit 正式初始化（claude + codex），保護既有文件 | T003 | NOT_RUN |
| A2 | 安裝 Java＋Graphviz＋PlantUML，三圖產 PNG 並人工看圖 | T002 | NOT_RUN |
| A3 | 核對共同基線、共同限制、文件檢查 | T001, T008 | NOT_RUN |
| B | constitution 審查 → clarify → plan 由 provisional 轉正 → analyze | T010 | NOT_RUN |
| C | 基礎建設：後端／前端骨架、DB models＋migration、fixtures、測試環境、檔案儲存 | T004～T007, T009 | NOT_RUN |
| D | Feature 001 活動、建組與安全加入（P0） | T011～T019 | NOT_RUN |
| E | Feature 002 Guided Notes 動態匯入、校正、回填（P0，不含 URL） | T020～T030 | NOT_RUN |
| F | Feature 003 即時搶答、同步、教師監控、學生作答（P0） | T031～T055 中 P0 | NOT_RUN |
| G | Feature 004 結束、結果、完成版回填（P0，不含 CSV 等 P1） | T049, T056～T061 中 P0 | NOT_RUN |
| H | 整合驗證：權限、競態、復原、人工驗收、圖碼一致、雙組對照、Demo | T067～T069, T071～T074 | NOT_RUN |
| I | push、開 PR、review、合併 | — | NOT_RUN |

## 4. 各階段詳細操作

### A0｜開分支與前置工具（PowerShell）

```powershell
cd D:\BA\Competition\finalproject\QuizFlow-SpecKit
git checkout main
git pull
git checkout -b feature/claude-p0

# 版本確認（結果貼到操作日誌）
python --version      # 需 3.11+
node --version        # 需 LTS
npm --version
git --version
uv --version
java -version         # 沒有就裝：winget install -e --id EclipseAdoptium.Temurin.21.JDK   (無 winget：https://adoptium.net/ 下載 Temurin 21 JDK .msi)
dot -V                # Graphviz；沒有就裝：winget install -e --id Graphviz.Graphviz   (無 winget：https://graphviz.org/download/ 下載 Windows 安裝檔)
psql --version        # PostgreSQL；沒有就用 winget search PostgreSQL 找官方套件安裝
```

PlantUML：從官方下載 `plantuml.jar`，放在 repo **外面**（例如 `D:\tools\plantuml.jar`），不要 commit 進 repo。

### A1｜Spec Kit 正式初始化（保護既有文件）

```powershell
uv tool upgrade specify-cli
specify version

# 初始化前先備份，避免既有 constitution 被範本覆蓋
Copy-Item .specify\memory\constitution.md $env:TEMP\constitution.backup.md

specify init --here --integration claude --script ps
specify integration install codex --script ps     # 讓 GPT 組員也能用
specify integration list

git status
git diff
```

- 如果 `constitution.md` 被換成空白範本：`git checkout -- .specify/memory/constitution.md` 還原。
- 確認 `.specify\scripts\`、`.specify\templates\`、`.claude\skills\`、`.agents\skills\` 都已產生。
- 把 `specify version` 與 integration 清單寫進 `docs/evidence/toolchain.txt`（README／quickstart 要求的位置）與本檔日誌。
- commit：`chore: initialize spec kit with claude and codex integrations`

### A2｜Diagram First：產生 PNG

```powershell
java -jar D:\tools\plantuml.jar -version
java -jar D:\tools\plantuml.jar "./diagrams/*.puml"
echo $LASTEXITCODE
Get-FileHash diagrams\*.puml, diagrams\*.png -Algorithm SHA256
```

- 預期產生 `diagrams/component.png`、`class.png`、`sequence.png`。
- **人工打開每張圖**，確認沒有錯誤圖、裁切、重疊。
- 將命令、版本、exit code、hash、看圖結果更新到 `diagram-render-log.md` 與本檔日誌。
- commit：`docs: render plantuml diagrams to png (T002)`

### A3｜基線與文件檢查

```powershell
python tools/validate_documents.py
```

結果（PASS/FAIL 與訊息）貼進日誌。文件檢查 PASS ≠ 產品 PASS。

### B｜Spec Kit 審查階段（在 Claude Code 中執行）

先在 Claude Code 開啟此 repo 資料夾，**每次對話開頭貼「通用前言」**：

```text
你是 QuizFlow Spec Kit 組的 Claude 實作代理，工作分支 feature/claude-p0。
先讀 README.md、AGENTS.md、.specify/memory/constitution.md、common/DECISIONS.md、
common/CURRENT-FRD.md、common/ACCEPTANCE.md、specs/feature-map.json。
規則：
1. 本輪只做 P0 核心功能；P1 任務保留但不實作，狀態維持 NOT_RUN 並註明原因。
2. 技術棧依 specs/_shared/plan.md（React+Vite+TS / FastAPI+Pydantic / PostgreSQL+SQLAlchemy+Alembic），不得自行更換。
3. 不得修改 common/ 的需求或 DEC；若發現需要改，停下來列出建議，等我確認並同步 OpenSpec 組。
4. 不得虛構任何指令輸出、測試結果或 PNG。
5. 每完成一個步驟，在 docs/OPERATIONS-LOG.md 的「操作日誌」表末尾新增一列：
   日期時間(+08:00)｜階段｜做了什麼（指令或 Spec Kit 指令）｜使用模型｜結果（PASS/FAIL/BLOCKED/NOT_RUN 與關鍵輸出）｜commit｜備註。
6. 會影響使用者可見行為的改動，另外記到「需同步 OpenSpec 的變更」表。
```

依序執行（指令名稱以 `.claude\skills` 實際名稱為準，可能是 `/speckit-xxx` 或 `/speckit.xxx`）：

1. `/speckit-constitution`：「審查現有 constitution，保留原則 I～VII 與品質門檻，只修正與官方範本結構不符之處，不改原則語意。」
2. `/speckit-clarify`：逐一處理 feature 001～004，只釐清 OPEN-GAPS 與技術選擇，不重開 DEC。
3. `/speckit-plan`：以三張 PNG 圖為主要藍圖，把各 feature plan 由 provisional 轉為正式；共享內容只維護於 `specs/_shared/`。
4. `/speckit-tasks`：保留 T001～T075 編號，不重編、不覆寫其他 feature。
5. `/speckit-analyze`：唯讀檢查 spec/plan/tasks 一致性，問題修正後再跑一次直到無衝突。

### C～G｜實作（每個 feature 重複同一套流程）

每個 feature 的操作循環：

```text
1. 確認 .specify/feature.json（或實際 active feature 設定）指向本次 feature
2. /speckit-analyze                      → 修正後重跑
3. /speckit-implement 只做 Phase N        → 先寫會失敗的測試，再寫程式
4. 跑自動測試，結果記入日誌與 docs/evidence/results.csv
5. 手動操作驗證（老師＋A、B 兩組瀏覽器分頁）
6. /speckit-converge                     → 有遺漏就補任務、再 implement
7. git commit（訊息引用 FR/T/QF 編號）
```

實作 prompt 範例（以 001 為例）：

```text
/speckit-implement
處理 feature 001-activity-access，只做 tasks.md 中 P0 任務 T011～T019。
依賴的基礎任務 T004～T007 必須已完成，否則先停下來告訴我。
先寫 T011 的失敗測試並執行給我看，再逐一實作 T012～T019，每完成一項就跑測試。
完成後更新 tasks.md 勾選狀態、docs/evidence/results.csv，以及 docs/OPERATIONS-LOG.md 日誌。
```

順序（依 feature-map.json 依賴）：

| 階段 | Feature | 本輪做 | 本輪不做（P1） |
|---|---|---|---|
| C | 基礎 T004～T007, T009 | 全部 | — |
| D | 001-activity-access | T011～T019 | — |
| E | 002-guided-notes | T020～T030 | T065（Sheets URL） |
| F | 003-live-quiz | tasks.md 中標 P0 的任務 | 題組、動畫等 P1 |
| G | 004-results-export | tasks.md 中標 P0 的任務 | CSV、摘要等 P1（T062～T064 依標籤確認） |

> 每個任務是否為 P1，以該 feature `tasks.md` 中的標籤為準；不確定時先問，不要自行刪除。

### H｜整合驗證與交付

- T067 權限矩陣、T068 競態、T069 復原測試（P0 範圍）
- T071 人工驗收：由**非該模組作者**依 `docs/manual-acceptance.md` 跑老師＋A1/A2＋B1 完整流程，使用官方兩範本與移位變體
- T072 圖碼一致性：完成 `docs/diagram-code-review.md`，必要時改圖並重新產 PNG
- T073 與 OpenSpec 組比對 `docs/handoff/parity-and-rubric.md`
- T074 錄 Demo（≤5 分鐘，老師＋至少 2 組），整理 AI 對話紀錄（去敏）

### I｜Push 與 PR

```powershell
git push -u origin feature/claude-p0
```

在 GitHub 開 PR → base `main`，描述列出：完成的 FR/T/QF、圖表影響、測試結果、未完成項目。請 trueroyce review 後合併。

## 5. 需同步 OpenSpec 的變更

| 日期 | 變更內容 | 影響 FR/QF | 原因 | OpenSpec 組確認人 | 狀態 |
|---|---|---|---|---|---|
| — | （目前無） | — | — | — | — |

## 6. 問題與阻擋紀錄

| 日期 | 問題 | 影響階段 | 處理方式 | 狀態 |
|---|---|---|---|---|
| 2026-11-05 | repo 為私人；Claude 雲端 GitHub App 無權限讀取，改由本機 clone 後讀檔 | 準備 | 本機 clone，透過桌面 app 讀取資料夾 | 已處理 |
| 2026-11-05 | Graphviz 未安裝（`dot` 找不到），PlantUML 的 component／class 圖需要它 | A2 | `winget install -e --id Graphviz.Graphviz`，重開 PowerShell 後 `dot -V` | 已處理：官方安裝檔，Graphviz 16.1.0 |
| 2026-11-05 | PostgreSQL 未安裝（`psql` 找不到），plan 指定的資料庫 | C | 安裝 PostgreSQL 並把 bin 加入 PATH，重開 PowerShell 後 `psql --version` | 已處理：PostgreSQL 18.6，Stack Builder 未安裝任何套件 |
| 2026-11-05 | Java 為 1.8.0_45（2015 年版），過舊 | A2 | 安裝 Temurin 21 JDK，確認 `java -version` 顯示 21 | 已處理：改裝 Temurin 25.0.5 LTS（高於 21，可用） |
| 2026-11-05 | 電腦沒有 `winget`，無法用指令安裝 | A0 | 改用官方網站安裝檔手動安裝（Temurin 21、Graphviz、PostgreSQL）；或從 Microsoft Store 安裝「應用程式安裝程式」取得 winget | 已處理：全部改用官方安裝檔 |

## 7. 操作日誌（依時間追加，不刪除舊紀錄）

| 日期時間 (+08:00) | 階段 | 做了什麼 | 使用模型／工具 | 結果 | commit | 備註 |
|---|---|---|---|---|---|---|
| 2026-11-05 13:11 | 準備 | `git clone https://github.com/trueroyce/QuizFlow-SpecKit.git` 至 `D:\BA\Competition\finalproject\` | Git | PASS：取得 main @ 02c8013，共 5 個 commit | — | 原本 `D:\BA\Competition\software` 為先前測試用資料夾，不使用 |
| 2026-11-05 13:20 | 準備 | 審閱 README、STATUS、AGENTS、constitution、DECISIONS、shared plan/tasks/quickstart、feature-map、prompts | Claude（claude.ai） | 結論：目前只有文件、無程式碼；Spec Kit scripts/templates 未初始化；PNG 未產生；47 FR／75 T／10 DEC | — | 決定：不簡化技術棧、先做 P0、新增本操作紀錄檔 |
| 2026-11-05 13:25 | 準備 | 建立 `docs/OPERATIONS-LOG.md`（本檔） | Claude（claude.ai） | 檔案已寫入本機工作目錄，尚未 commit | 待 commit | 下一步：A0 開分支 |
| 2026-11-05 13:30 | 準備 | 本檔新增「1.1 助教對 SpecKit 組的三項重點要求」：Diagram First、五類文件檢驗、子功能拆分 | Claude（claude.ai） | 已寫入 | 待 commit | 依使用者提供的助教要求 |
| 2026-11-05 13:30 | A0 | `python --version; node --version; java -version; dot -V; psql --version` | PowerShell | Python 3.11.5 PASS；Node v24.14.1 PASS；Java 1.8.0_45 過舊；`dot` 找不到 FAIL；`psql` 找不到 FAIL | — | 缺件見「問題與阻擋紀錄」；分支 `feature/claude-p0` 是否已建立待確認 |
| 2026-11-05 13:24 | A0 | `winget install -e --id EclipseAdoptium.Temurin.21.JDK` | PowerShell | FAIL：無法辨識 `winget` | — | 改用官方安裝檔手動安裝 |
| 2026-11-05 13:49 | A0 | `git branch --show-current; java -version; dot -V; psql --version` | PowerShell | PASS：分支 feature/claude-p0；Temurin 25.0.5 LTS；Graphviz 16.1.0；PostgreSQL 18.6 | — | 三項工具以官方安裝檔安裝；PostgreSQL 的 postgres 密碼由使用者自行保管，不記錄 |
