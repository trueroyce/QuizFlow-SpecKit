# QuizFlow｜Spec Kit

助教請先看：[Spec Kit 五類文件總覽](docs/SPECKIT-DELIVERABLES.md)（constitution、spec、plan、tasks、圖表的位置與狀態）。

兩組共同查看：[功能對照與證據](docs/FEATURE-COMPARISON.md)、[變更時如何一併更新](docs/FEATURE-COMPARISON-GUIDE.md)。對照表由既有追溯／ledger 產生並版控，不手改第二份狀態。

教師匯入 Guided Notes，學生分組搶答，結束後將最快有效答案回填完成版。

**P0 核心功能已在本分支實作（xlsx 路線，操作日誌 2026-11-06），自動測試通過，但人工驗收（T071）尚未進行。** 本機啟動方式見 [quickstart](specs/_shared/quickstart.md)。 47 條 FR、10 個 DEC 及原 T001～T077 都保留；之後陸續追加任務（UI 增量 T078～T122、九項增量 T123～T175、Google Sheets 寫回原件 T176～T184，目前最大 T184，實際數量以 `specs/feature-map.json` 為準）；原交接文件中的「全為NOT_RUN」是當時快照；目前僅可依個別測試證據判定，不代表全面驗收。三張 PlantUML 原始圖已有，PNG 已用 CLI 產生並完成人工看圖（commit 9c80230、80fb068；操作日誌 2026-11-05 23:56、23:59）；2026-11-17 九項增量改了三張圖並重新產生 PNG；同日晚間「Google Sheets 寫回原件」改圖後由使用者人工看圖通過，converge 的文字修正版也已於 2026-11-18 由使用者最後看圖通過（之後 class 一行附註小修只有 AI 看圖）。

**九項增量（2026-11-17）：** QF-B01～B09 依 [Coco 續作手冊](docs/coco-nine-items-handbook.md) 實作在既有 001～004 四個 feature 中（早期拆成 005～010 的設計紀錄移到 [docs/history/bonus-split-005-010](docs/history/bonus-split-005-010/README.md)）；取代關係見 constitution「九項增量決議與取代紀錄」。`common/` 未修改，共同文字提案見 [docs/proposals](docs/proposals/frd-v1.4-nine-items-proposal.md)。

## 本機啟動(先操作產品，不需重新初始化Spec Kit)

需要Python3.11、uv、Node.js24(含npm)、PostgreSQL18的`initdb`與`pg_ctl`。啟動器會建立**專用cluster**，不是連入系統PostgreSQL服務，也不需要輸入系統資料庫密碼。前置工具請使用[Python](https://www.python.org/downloads/)、[uv](https://docs.astral.sh/uv/getting-started/installation/)、[Node.js](https://nodejs.org/en/download)、[PostgreSQL](https://www.postgresql.org/download/)官方來源。

### Windows x64(PowerShell)

此次可用組合為Node24.20.0、uv0.13.1、Python3.11.17、PostgreSQL18.7。PostgreSQL採官方Windows下載頁連到的[EDB二進位zip](https://www.enterprisedb.com/download-postgresql-binaries)，解壓到自己的工具目錄，不需安裝系統服務。以下路徑只是範例，必須改成實際存在的bin：

```powershell
$pgBin = "C:\Tools\PostgreSQL18\pgsql\bin"
Test-Path "$pgBin\initdb.exe"
Test-Path "$pgBin\pg_ctl.exe"
# 兩者都要True才繼續；PATH只改目前終端機
$env:Path = "$pgBin;" + $env:Path
$env:PYTHONUTF8 = "1"
node --version
uv --version
initdb --version
pg_ctl --version
cd "<你的clone位置>\QuizFlow-SpecKit\backend"
uv sync
uv run python --version
uv run python scripts/run_local.py --build
```

`uv sync`依專案設定準備Python環境。最後一行是正常持久化啟動路線。2026-11-15使用者提供的Windows操作截圖與「可以用」回覆，已確認正常啟動及登入教師儀表板；**尚未取得重啟後資料保存及使用者手動.xlsx全流程的逐項結果**。這項使用者操作證據與先前的隔離E2E測試分開記錄。

### macOS(Terminal，文件路線、本次未實測)

準備Python3.11、uv、Node24與官方PostgreSQL18。安裝位置依所選發行方式而異，不要照抄不存在的路徑。若已可找到兩個工具，直接檢查版本；若找不到，先從安裝位置查出bin，再暫時加入PATH。

```sh
command -v initdb
command -v pg_ctl
# 只有確認此安裝目錄確實存在時才使用；其他安裝方式請替換
test -x /Library/PostgreSQL/18/bin/initdb &&
  export PATH="/Library/PostgreSQL/18/bin:$PATH"
initdb --version
pg_ctl --version
node --version
uv --version
export PYTHONUTF8=1
cd "<你的clone位置>/QuizFlow-SpecKit/backend"
uv sync
uv run python --version
uv run python scripts/run_local.py --build
```

macOS Intel/ARM64均未在本次重跑。不要搬用Windows的虛擬環境、node_modules或PostgreSQL資料檔。

### 開啟、登入與保存資料

- 教師：**http://127.0.0.1:8000/teacher**；學生：**http://127.0.0.1:8000/**。
- 第一次初始化會在終端機顯示一次教師密碼，請私下保存，不貼Git或公開截圖。已有資料時不一定再顯示，不要因忘記密碼就刪資料。
- 忘記教師密碼時：在原啟動終端機按Ctrl+C，等待服務停止；保留同一個終端機的PATH與UTF-8設定，確認仍在同一份repo的backend目錄，再執行下列命令。它會更換教師密碼並重新啟動，終端機顯示新密碼；沿用原資料目錄，不刪既有活動。這是依啟動器提供的重設操作說明，**不代表使用者已實際執行或本次另外測過重設**。

  ```sh
  uv run python scripts/run_local.py --reset-teacher-password
  ```

- 第一次測試可用內建範例或本機.xlsx，**不需要設定或連結Google帳號**；Google設定僅供另外的Google Sheets流程使用，可先略過。
- 教師建立活動/組別→選內建範例或上傳.xlsx→確認映射→讓各組加入→開始→作答→確認結束→下載完成版。最快代表首次有效提交，不等於答案正確。
- 同機測教師、A1/A2/B1時，使用不同瀏覽器設定檔或真正隔離的context；多個Chrome無痕視窗可能共用cookie，不算隔離。
- 預設只監聽loopback，另一台電腦不能用你的127.0.0.1連入。
- 正常資料放在repo**上一層**的`quizflow-local`，完整保留config.json、pgdata及workbooks。**同一父目錄的兩份SpecKit clone會共用此位置**，若要獨立實驗請使用不同父目錄；也不得與OpenSpec共用資料目錄。
- `--e2e`是可丟棄測試資料模式，不能拿來保留正式示範活動。.xlsx不需Google帳號；Google選用設定另見[指南](docs/GOOGLE-SHEETS-SETUP.md)，本次未測。

### 排錯與安全停止

- `找不到initdb`：npm build成功只代表前端編譯通過。確認安裝的是含工具的PostgreSQL18，並在**同一個終端機**加入其bin到PATH；也檢查pg_ctl。不要重裝前端來修資料庫PATH。
- Windows編碼錯誤：在啟動前設定`$env:PYTHONUTF8 = "1"`，保留完整錯誤訊息。
- 畫面仍是舊版：每次更新後用`--build`；啟動器看到既有dist會跳過預設建置。若前端鎖檔也更新，先在frontend執行`npm ci`，再回backend啟動。
- 正常停止：在啟動終端機按Ctrl+C並等待。此次Windows隔離E2E曾留下暫存PostgreSQL程序，已核對特定資料目錄後停止；不要假定關視窗就一定停乾淨。
- 若資料庫仍在：先確認`pg_ctl -D "<本次資料目錄>/pgdata" status`及程序所屬，再對**同一個已確認目錄**執行`pg_ctl -D "<本次資料目錄>/pgdata" -m fast -w stop`。不要全域kill所有PostgreSQL，也不要刪資料目錄排錯。
- WSL選用路線未驗證：在Linux家目錄獨立clone、準備Linux版Python/uv/Node/PostgreSQL18並依上述shell流程；不要共用Windows虛擬環境、node_modules或資料庫。

### 2026-11-15驗證範圍(區分獨立測試與使用者操作)

程式版本[`8da46ae`](https://github.com/trueroyce/QuizFlow-SpecKit/commit/8da46aea196e7a8fa89fe8a0e24c4372268ab634)，未修改產品程式。Windows11 25H2 x64、Chrome157。

| 項目 | 結果與限制 |
|---|---|
| 前端build | 通過 |
| 原生Windows瀏覽器E2E | 8/8；教師＋A1/A2＋B1隔離工作階段，單題匯入/映射/開始/提交/結束取消與確認/下載；賽中保密、已答唯讀、鍵盤及窄畫面檢查 |
| 選定後端測試 | 188/188(submission、mapping、results_export、identity)，不是全套後端 |
| 前端測試 | 70/70，13個檔案 |
| 工作簿獨立讀回 | 單題僅G5/G7改動，其他值、樣式、合併格、頁籤及來源保留 |
| 移位工作表 | 僅adapter層驗證I8、原G5未改；不是完整移位UI流程 |
| Windows正常啟動與教師登入 | 使用者2026-11-15操作截圖及「可以用」回覆確認可進教師儀表板；不是隔離E2E結果 |
| 使用者後續測試回覆 | 2026-11-15使用者表示已測試完SpecKit，但未提供逐項案例結果；不推定重啟後資料保存或手動.xlsx完整流程均通過 |
| macOS、WSL、Google | 本次未驗證 |

合成資料的獨立測試不等於人工驗收T071或全數課程要求通過；既有操作日誌中的作者自述與本次獨立結果應分開閱讀。

## 新手只走這三步(開發流程)

1. 讀 [共同需求](common/CURRENT-FRD.md) 和 [已確認決策](common/DECISIONS.md)，了解做什麼。
2. 選下方一個 feature，只讀它的 spec → 根目錄三圖相關部分 → plan → tasks。plan 會連到必要共享契約，不必一次讀整個 repo。
3. 把 [起始提示詞](prompts/STARTER-PROMPT.md) 貼給 AI，填上選定 feature。先審查，等工具與圖表門檻完成及明確實作指示，再寫產品程式。

## 四個 feature

| 順序 | 使用者可驗收的成果 | FR / 任務數 | 入口 |
|---|---|---|---|
| 001 | 活動、建組與安全加入 | 8 / 9 | [spec → plan → tasks](specs/001-activity-access/spec.md) |
| 002 | Guided Notes 動態匯入、校正與回填 adapter，含 P1 URL | 10 / 12 | [spec → plan → tasks](specs/002-guided-notes/spec.md) |
| 003 | 首次有效提交、同步、教師監控與學生作答 | 20 / 24 | [spec → plan → tasks](specs/003-live-quiz/spec.md) |
| 004 | 結束確認、結果、完成版串接與報表 | 9 / 10 | [spec → plan → tasks](specs/004-results-export/spec.md) |

另外 22 項[共用任務](specs/_shared/tasks.md)處理基礎、跨功能測試與交付。所有 T 編號全專案唯一且未重編；[FR/T/QF 對照](docs/traceability.md)可查每條需求歸誰負責。002可用指定勝出fixture隔離回填，004接真實結果；GS-F08仍須教師＋兩組真實產品E2E，不可被fixture取代，也不形成循環依賴。

## 對照課堂 p22–28

```text
.specify/memory/constitution.md    全域憲章
specs/
  001-activity-access/             spec.md / plan.md / tasks.md
  002-guided-notes/                spec.md / plan.md / tasks.md
  003-live-quiz/                   spec.md / plan.md / tasks.md
  004-results-export/              spec.md / plan.md / tasks.md
  _shared/                        唯一共享設計、模型、契約與共用任務
  feature-map.json                 可驗證的所有權與依賴
common/                           兩組相同的需求、驗收與決策正文
diagrams/                         component / class / sequence .puml
```

`.specify/scripts/`、`.specify/templates/` 已由官方工具初始化（specify 1.3.0；integration：claude、codex；commit 62494e1；操作日誌 2026-11-05 14:02）。初始化前的手寫文件仍不能當工具已跑過。初始化與切換 feature 見 [quickstart](specs/_shared/quickstart.md)。不擅自安裝或用 force 蓋掉文件。

圖表先行順序：constitution → specify 與根目錄三圖 → PlantUML CLI 產同目錄 PNG 並看圖 → plan → tasks／analyze → 獲准 implement → 圖碼一致性檢查。PNG 產生與看圖紀錄見 [渲染紀錄](diagram-render-log.md)（commit 9c80230、80fb068）。

程式放在backend/與frontend/，與specs/平行；不是所有專案都必須叫src/。「只有T004骨架」屬早期交接狀態，現況請依程式、操作日誌與下列驗證範圍判讀。

## 要查細節時

- [驗收](common/ACCEPTANCE.md)、[未決事項](common/OPEN-GAPS.md)、[共同限制](common/SHARED-LIMITS.md)
- [共享架構](specs/_shared/plan.md)、[資料模型](specs/_shared/data-model.md)、[API 契約](specs/_shared/contracts/api-contract.md)
- [目前狀態](docs/STATUS.md)、[結構遷移決策](docs/FEATURE-MIGRATION.md)、[文件檢查](VALIDATION.md)
- [人工驗收](docs/manual-acceptance.md)、[圖碼審查](docs/diagram-code-review.md)、[交付清單](docs/handoff/demo-and-submission.md)

執行 `python3 tools/validate_documents.py` 檢查文件；`--initial` 只適用最初未實作的 77 任務快照，已開發的本分支不要加；比較另一組加 `--peer ../quizflow-openspec`。這不是官方 CLI、PNG 或產品驗收。

共同需求版本仍為 CURRENT-FRD v1.3，來源基線為 QF-STARTER-2026-11-05-v1；四feature結構仍為 QF-FEATURES-v2，本次追加Sheets工程文件修訂，不代表 Git tag。課程截止為 2026-11-30 00:00（當日開始），時區／提交入口仍未確認；.xlsx 回填副本曾依續作手冊由 Royce 確認可交（不是助教回覆）；2026-11-17 助教公告要求直接串接雲端 Google Sheets 讀寫，本線改以「寫回原本的 Google 試算表」為主要路線，.xlsx 只作備用（見 constitution「原生 Google Sheets 寫回原件決議與取代紀錄」與 docs/sources/）。

## 先驗證Sheets工程風險

[共同Sheets可行性計畫](common/SHEETS-FEASIBILITY.md)：T076只整理文件、唯讀來源與現有權限盤點；T077實際fixture spike仍要T010/T009/T076、三張CLI PNG／人工看圖與G2，不能搶跑。T065仍屬002並依F002_P0＋T077；Sheets URL教師UI保持P1。

原生完整workbook需原件→frozen snapshot→完成副本，三ID分離、動態mapping、只寫安全文字並讀回全部tabs。GS-F01～08全NOT_RUN，三圖修改後PNG已重新產生並人工看圖（commit 9c80230、80fb068；操作日誌 2026-11-05 23:56、23:59）、plan仍provisional；沒有建立OAuth、服務帳號、token保存或持續存取，.xlsx保留，EXT-01/02仍OPEN。本修訂標記SHEETS-FEASIBILITY-r1，不是產品完成、正式核准或Git tag。
