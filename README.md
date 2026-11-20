# QuizFlow｜課堂分組搶答

QuizFlow讓教師從Guided Notes建立搶答活動，學生用活動碼與組別密碼加入。每組每題只計第一筆有效提交，題組需一次填完小題。可選速度模式，也可在收件後逐小題判定並公布結果。

## Windows快速啟動

第一次請準備：

- [Python 3.11](https://www.python.org/downloads/)與[uv](https://docs.astral.sh/uv/getting-started/installation/)。uv能找到的Python 3.11即可。
- [Node.js 24](https://nodejs.org/en/download)，包含npm。
- [PostgreSQL 18 Windows工具](https://www.postgresql.org/download/windows/)，需有`initdb.exe`及`pg_ctl.exe`。可用官方下載頁連結的Windows二進位ZIP，將解壓後的`bin`加到PATH，無須安裝為系統服務。

若要用檔案總管雙擊，請在Windows「編輯您帳戶的環境變數」把PostgreSQL的`bin`加入使用者Path，或新增使用者變數`QUIZFLOW_PG_BIN`，值填同一個`bin`的完整路徑。只在PowerShell設定`$env:QUIZFLOW_PG_BIN`只影響該視窗；如果檔案總管仍使用舊值，登出Windows再登入。無須改系統Path。

取得完整專案後，**雙擊根目錄的`start-quizflow.cmd`**。第一次會準備Python環境並建置前端，請保持終端機開啟。等服務啟動後：

- 教師：[http://127.0.0.1:8000/teacher](http://127.0.0.1:8000/teacher)
- 學生：[http://127.0.0.1:8000/](http://127.0.0.1:8000/)

首次啟動時，終端機只會顯示一次教師密碼，請私下保存。關閉服務請在啟動的視窗按Ctrl+C並等它停止。若只有PowerShell執行原則擋住`npm.ps1`，改用`npm.cmd`即可，不需要修改全機執行原則。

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

1. **備課**：教師登入、建活動與組別。匯入學習單，核對題號與答案格；改動後先「儲存校正」，再「確認映射」。可在開賽前選模式以及是否顯示支援的.xlsx題文；缺題文仍可依題號作答。
2. **入場**：學生使用活動碼與各自組別密碼加入。教師可開啟獨立投影頁顯示活動階段、入場指引和提交進度；不投影教師控制、組別密碼或答案。要分享已公布結果時，由教師自行切到結果頁。
3. **作答**：教師開始活動。學生選題並提交；題組全部小題都要填。後到組別仍可提交，系統保留原始順位。
4. **結束**：速度模式看首次有效提交；正確性模式按原序逐小題判定，較早者錯了才往後找勝出者。未公布時學生只看到等待。教師可看匯出前統計與按題回顧、下載有效提交CSV，或回填學習單。
5. **換單**：選「準備下一輪」，匯入新學習單並開始。學生不用重登；已結束的歷史輪可個別查看、下載或寫回，不更改判定。

## Google Sheets：課程作業使用的主流程

初次請依[Google Sheets設定與操作](docs/GOOGLE-SHEETS-SETUP.md)建立自己的Google Cloud設定。回到教師頁「Google Sheets連結」填入設定並授權；請勿把密鑰、驗證碼、帳號畫面或活動密碼貼進Repo或公開截圖。不要用他人原始學習單試寫：先準備有編輯權的測試表，和可用的備份資料夾。

1. 教師選取**線上的Google試算表**與備份資料夾。匯入時會建立快照；確認題號與答案格後才開賽。
2. 結束後在結果頁按「寫回原本的 Google 試算表」。正確性模式必須先公布。系統只寫入勝出的答案格，寫前發現目標格被改過時停止，完成後再讀回核對。
3. 開啟原本的試算表，檢查預期答案格；必要時可還原仍保有系統寫入值的格子。快照不會被寫入。

沒有Google設定時可先上傳本機.xlsx練習，匯出會下載另一份完成版，不改原始檔。**.xlsx不能替代課程要求的線上Google Sheets讀寫。** 原生來源不支援題文顯示；請用有清楚題號、題目及作答欄的.xlsx。辨識不到題幹時，學生只看題號或小題標記。

## 區網與排錯

- **手機掃碼**：預設只在本機啟動，不提供手機用QR。要在可信的同一個區網使用，請從專案根目錄執行`.\start-quizflow.cmd --lan`，或手動啟動命令加`--lan`。教師本機仍用`127.0.0.1`；手機掃教師頁的區網QR，不使用`127.0.0.1`。同網路其他裝置可連到登入頁，僅在需要且網路允許時啟用。區網隔離或防火牆可能阻擋連線；啟動器不修改防火牆。
- **找不到initdb或pg_ctl**：核對PostgreSQL的bin路徑，加入啟動終端機的PATH，或設定`QUIZFLOW_PG_BIN`，再重啟。
- **畫面仍是舊版**：以`--build`重建。前端鎖檔有變更時，先在`frontend`執行`npm.cmd ci`。同機用不同瀏覽器或不同設定檔測教師及兩組；同一瀏覽器的兩個無痕視窗可能共用登入。
- **埠占用**：服務已經在跑時，直接使用原視窗印出的網址，不用再雙擊。如果啟動顯示「無法使用埠 8000」，請確認是否有原啟動視窗或其他程式，不要強制關掉不明程序。手動啟動可改`--port 8010`，教師／學生網址跟著改，Google登記的來源及回呼網址也要一致。
- **忘記教師密碼**：先正常停止服務，進到同一份專案的`backend`，執行`uv run --locked python scripts/run_local.py --reset-teacher-password`。這會在終端機顯示新密碼，不需要刪除資料。日常資料在**專案資料夾上一層**的`quizflow-local`；要隔離兩份Spec Kit，請放在不同父目錄，也不要和OpenSpec共用其資料。
