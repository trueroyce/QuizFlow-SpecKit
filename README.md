# QuizFlow｜課堂分組搶答

QuizFlow讓教師從Guided Notes建立搶答活動，學生用活動碼與組別密碼加入。每組每題只計第一筆有效提交，題組需一次填完小題。可選速度模式，也可在收件後逐小題判定並公布結果。

## Windows快速啟動

### 第一次使用前

1. 準備[Python 3.11](https://www.python.org/downloads/)、[uv](https://docs.astral.sh/uv/getting-started/installation/)和[Node.js 24](https://nodejs.org/en/download)（含npm），並取得完整的QuizFlow專案資料夾。若剛安裝工具，請關掉原有的終端機，再開新的PowerShell。
2. 準備[PostgreSQL 18的Windows工具](https://www.postgresql.org/download/windows/)。啟動器會先找已加入PATH的工具，再找標準安裝位置 `C:\Program Files\PostgreSQL\18\bin`。若使用下載的ZIP或裝在其他地方，找到同時含有 `initdb.exe` 和 `pg_ctl.exe` 的 `bin` 資料夾，不需要另外啟用PostgreSQL系統服務。
3. 使用ZIP或自訂安裝路徑時，在Windows搜尋「編輯您帳戶的環境變數」，新增**使用者變數** `QUIZFLOW_PG_BIN`，值填上一步的 `bin` 完整路徑，不加引號。若檔案總管仍看不到新設定，請登出Windows再登入。只在PowerShell用 `$env:` 設定不會套用到檔案總管。

### 開啟與登入

1. 在專案資料夾雙擊 `start-quizflow.cmd`（只在本機使用），或雙擊 `start-quizflow-lan.cmd`（讓同一個Wi-Fi的學生掃碼加入）。第一次啟動要準備Python環境與建置前端，需要網路，請保留黑色視窗。
2. 等黑色視窗出現「**QuizFlow：教師端**」並顯示網址。新資料第一次成功啟動會同時顯示「**教師密碼（只顯示這一次，請記下）**」。先私下保存，以後啟動沿用同一組。
3. 開啟[教師頁](http://127.0.0.1:8000/teacher)，輸入教師密碼。本機的[學生入口](http://127.0.0.1:8000/)不需要教師密碼；學生依活動碼與組別密碼加入。使用區網模式時，教師仍開同一個教師頁，手機掃活動頁的QR Code。
4. 要關閉，在啟動視窗按Ctrl+C並等它停止。

### 手動啟動或重建

從專案根目錄開PowerShell。若PostgreSQL工具已在PATH，不用另外設定`$pgBin`；這裡的路徑僅為例子：

```powershell
$pgBin = 'C:\Tools\PostgreSQL18\pgsql\bin'
Test-Path "$pgBin\initdb.exe"
Test-Path "$pgBin\pg_ctl.exe"
$env:Path = "$pgBin;" + $env:Path
$env:PYTHONUTF8 = '1'
Set-Location backend
uv sync --locked
uv run --locked python scripts/run_local.py --build
```

兩個`Test-Path`都應為`True`。也可從根目錄執行`.\start-quizflow.cmd --build`；如果只有PostgreSQL工具未加PATH，可先在同一個PowerShell設定`$env:QUIZFLOW_PG_BIN = '你的PostgreSQL bin路徑'`。macOS可用同一個Python啟動腳本，先準備上述工具的macOS版本，將PostgreSQL 18的bin加到PATH，再執行`cd backend`、`uv sync --locked`、`uv run --locked python scripts/run_local.py --build`。不要跨作業系統複製虛擬環境、前端依賴或資料庫目錄。

## 一堂課怎麼操作

1. **備課**：教師登入、建活動與組別。匯入學習單，核對題號與答案格；改動後先「儲存校正」，再「確認映射」。可在開賽前選模式，並設定是否顯示題目文字；辨識不到題文時仍可依題號作答。
2. **入場**：學生使用活動碼與各自組別密碼加入。教師可開啟獨立投影頁顯示活動階段、入場指引和提交進度；不投影教師控制、組別密碼或答案。要分享已公布結果時，由教師自行切到結果頁。
3. **作答**：教師開始活動。學生選題並提交；題組全部小題都要填。後到組別仍可提交，系統保留原始順位。
4. **結束**：速度模式看首次有效提交；正確性模式按原序逐小題判定，較早者錯了才往後找勝出者。未公布時學生只看到等待。教師可看匯出前統計與按題回顧、下載有效提交CSV，或回填學習單。
5. **換單**：選「準備下一輪」，匯入新學習單並開始。學生不用重登；已結束的歷史輪可個別查看、下載或寫回，不更改判定。

## Google Sheets：課程作業使用的主流程

初次請依[Google Sheets設定與操作](docs/GOOGLE-SHEETS-SETUP.md)建立自己的Google Cloud設定。回到教師頁「Google Sheets連結」填入設定並授權；請勿把密鑰、驗證碼、帳號畫面或活動密碼貼進Repo或公開截圖。不要用他人原始學習單試寫：先準備有編輯權的測試表，和可用的備份資料夾。

1. 教師選取**線上的Google試算表**與備份資料夾。匯入時會建立快照；確認題號與答案格後才開賽。
2. 結束後在結果頁按「寫回原本的 Google 試算表」。正確性模式必須先公布。系統只寫入勝出的答案格，寫前發現目標格被改過時停止，完成後再讀回核對。
3. 開啟原本的試算表，檢查預期答案格；必要時可還原仍保有系統寫入值的格子。快照不會被寫入。

沒有Google設定時可先上傳本機.xlsx練習，匯出會下載另一份完成版，不改原始檔。**.xlsx不能替代課程要求的線上Google Sheets讀寫。** 線上Google Sheets和.xlsx都可在開賽前開啟題目文字。若學習單未提供可辨識的題文，學生仍可用題號或小題標記作答。

## 區網與排錯

- **手機掃碼**：預設只在本機啟動，不提供手機用QR。要在可信的同一個區網使用，請在專案資料夾雙擊 `start-quizflow-lan.cmd`，也可從PowerShell執行 `.\start-quizflow.cmd --lan`。教師本機仍用`127.0.0.1`；手機掃教師頁的區網QR，不使用`127.0.0.1`。同網路其他裝置可連到登入頁，僅在需要且網路允許時啟用。區網隔離或防火牆可能阻擋連線；啟動器不修改防火牆。
- **找不到initdb或pg_ctl**：核對PostgreSQL的bin路徑，加入啟動終端機的PATH，或設定`QUIZFLOW_PG_BIN`，再重啟。
- **畫面仍是舊版**：以`--build`重建。前端鎖檔有變更時，先在`frontend`執行`npm.cmd ci`。同機用不同瀏覽器或不同設定檔測教師及兩組；同一瀏覽器的兩個無痕視窗可能共用登入。
- **埠占用**：服務已經在跑時，直接使用原視窗印出的網址，不用再雙擊。如果啟動顯示「無法使用埠 8000」，請確認是否有原啟動視窗或其他程式，不要強制關掉不明程序。手動啟動可改`--port 8010`，教師／學生網址跟著改，Google登記的來源及回呼網址也要一致。
- **忘記教師密碼**：先正常停止服務，進到同一份專案的`backend`，執行`uv run --locked python scripts/run_local.py --reset-teacher-password`。這會啟動服務並在終端機顯示新密碼，舊密碼失效但活動和學習單會保留。要改回雙擊啟動，請先按Ctrl+C停止這次執行。日常資料在**專案資料夾上一層**的`quizflow-local`；要隔離兩份Spec Kit，請放在不同父目錄，也不要和OpenSpec共用其資料。
