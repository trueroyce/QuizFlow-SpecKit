# Quickstart：開始開發前與實作後驗證

**不是「現在可使用app」的說明。目前只有基礎骨架與lockfiles（T004起），還沒有產品功能。** 以下區分現在可做的檢查與之後要落實的runbook。

## 現在可做

- 閱讀README指定順序，檢查47FR與P1同OpenSpec，確認shared limits。
- 用已安裝Python執行 `python tools/validate_documents.py`：僅文件ID/存在性/狀態檢查，不跑app，不證明PlantUML語法或功能。
- Windows執行回歸測試 `tools/test_validate_documents.py` 前須先設 `$env:PYTHONUTF8=1`（PowerShell）：測試啟動的子程序不繼承 `-X utf8`，cp950下會讀檔當機，其exit 1也會讓預期拒絕的案例誤判通過（操作日誌 2026-11-06 00:27、00:28）。
- 開啟diagrams三份來源、閱讀diagram-render-log。缺PlantUML時先處理工具許可與環境，不下載或安裝繞過限制。

## 本機啟動（人工測試）

需要已安裝的 Python 3.11、uv、Node 24、PostgreSQL 18（`initdb`、`pg_ctl` 在 PATH）。系統的 PostgreSQL 服務不會被使用，也不需要它的密碼。

```powershell
cd backend
uv sync
uv run python scripts/run_local.py
```

- 第一次啟動會建置前端、在 repo 旁的 `quizflow-local` 資料夾建立專用資料庫，並**只顯示一次**教師密碼，請記下。忘記時加 `--reset-teacher-password`。
- 教師端：http://127.0.0.1:8000/teacher；學生端：http://127.0.0.1:8000/ 。同一台電腦模擬多組時，每個學生用不同的瀏覽器設定檔或無痕視窗，才不會共用登入狀態。
- 按 Ctrl+C 停止，資料保留在 `quizflow-local`；前端有修改時加 `--build`。

## 自動測試命令

```powershell
cd backend; uv sync; $env:PYTHONUTF8=1; uv run pytest
cd ..\frontend; npm ci; npm test; npm run build
npx playwright test   # 使用本機已安裝的 Chrome，不下載瀏覽器
```

後端設定只讀環境變數，名稱見 `backend/.env.example`，實際值放在 repo 外；缺少就拒絕啟動。

## Spec Kit正式初始化（團隊操作）

本分支已執行：specify 1.3.0，integration 為 claude、codex；先備份 constitution，再於 repo 內執行 `specify init --here`，未用 `--force`（commit 62494e1；操作日誌 2026-11-05 14:01～14:04；版本見 docs/evidence/toolchain.txt）。其他工作副本的作法如下：

先選定與課程相容的官方版本及代理integration，安裝行為需當前環境許可；本包不替你安裝。官方提供版本固定的來源/套件路線，安裝後用`specify version`確認實際版本，並記在docs/evidence/toolchain.txt。[官方安裝說明](https://github.github.io/spec-kit/installation.html)

在新且備份過的工作目錄初始化，避免直接`--force`覆蓋這份草案。以實際integration生成其命令/skills後，將本包文件帶入、讓constitution/specify/clarify按來源審核。命令拼法見 prompts/speckit-workflow.md。若工具使用feature state，確認active feature實際指到本次選定的 001-activity-access、002-guided-notes、003-live-quiz 或 004-results-export，不靠git branch名稱猜測。

## Diagram First命令（有已授權可用jar之後）

```bash
java -DPLANTUML_LIMIT_SIZE=16384 -jar /path/to/plantuml.jar "./diagrams/*.puml"
```

執行工作目錄為專案root，預期同目錄得到component.png、class.png、sequence.png。記版本、命令、exitcode、source/image hashes；人工開圖確認不含錯誤圖/裁切/重疊。未成功前G1仍BLOCKED，plan只能provisional。本分支已依 `827f7bd` 圖源實際執行並完成人工看圖（commit 9c80230、80fb068；操作日誌 2026-11-05 23:56、23:59；紀錄見 diagram-render-log.md）；這不代表G1／G2已核准。sequence圖高度超過PlantUML預設上限4096px，不加參數時exit 0但圖會被截斷，所以命令須加 `-DPLANTUML_LIMIT_SIZE=16384`（操作日誌 2026-11-05 14:03）。

## 未來app runbook必須由實作補齊

T003–T009應產出真實且在乾淨環境驗證的下列資料，不得把猜測命令當完成：
1. 語言/套件/DB版本、install lockfile指令、環境變數名稱與安全設定方法。
2. 持久化DB與source volumes、migration指令、teacher verifier與加密key的repo外配置。
3. 後端/前端啟動與同origin proxy、health/readiness URL、停機/重啟/backup/restore。
4. Unit、integration（真PostgreSQL）、contract、E2E、lint/typecheck與workbook comparison命令。
5. 四個隔離browser contexts建立T/A1/A2/B1，匯入fixture並完整人工驗收。
6. 失敗時如何找去敏logs/correlationId、保留證據、不誤刪資料或重開ENDED。

把實際成功命令加入README並再次從乾淨狀態走過，才可宣稱可重現啟動。本包不虛構port、測試exitcode、綠燈或部署網址。

## p22 工具產物現況

本分支的 `.specify/scripts/` 與 `.specify/templates/` 已由官方工具初始化（commit 62494e1；操作日誌 2026-11-05 14:02）。不要建空資料夾或自製模板冒充官方初始化。其他工作副本選定版本與整合後，在備份／乾淨副本初始化，再人工 diff 合併；保留四個 feature 資料夾與既有全域 T 編號。多 feature 的 active context／branch 切換方式以實際安裝版本為準，逐次讀回目標路徑，不能假設 slash command 自動選對。`specs/_shared/` 是本專案共享文件，不是官方生成 feature。

## 工具要求 feature-local 模型／契約時

可以建立純指標，不複製規範正文。格式僅允許一行 `# 標題`、空行及一個完整相對 Markdown 連結。例：feature 根的 data-model.md 使用 「連結文字：共用模型；相對目標：../_shared/data-model.md」；feature 的 contracts/api-contract.md 使用 「連結文字：共用契約；相對目標：../../_shared/contracts/api-contract.md」。這兩個是格式範例，連結相對於各自的新檔案，不是相對於本頁。除此之外不要加入欄位／payload／需求正文，也不能指向另一個 feature。validator 會解析實際目標，確保只回到本 repo 唯一共享正文。

## 本修訂的未實作快照

`python3 tools/validate_documents.py --initial`適用SHEETS-FEASIBILITY-r1的77任務與90例NOT_RUN，並非只限原75任務。本分支已初始化 `.specify`，所以 `--initial` 的「scripts templates remain uninitialized」檢查必定FAIL，屬預期（操作日誌 2026-11-06 00:05）；日常請用不加參數的模式。T076可做文件／唯讀來源盤點；T077真Sheets spike仍須T010/T009/T076與真PNG／人工看圖／G2及操作授權，現在不要執行。細節見[共同Sheets計畫](../../common/SHEETS-FEASIBILITY.md)。
