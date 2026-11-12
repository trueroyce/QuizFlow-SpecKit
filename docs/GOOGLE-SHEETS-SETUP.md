# Google Sheets 原生路徑｜OAuth 一次性設定

本文件只涵蓋 T077 最小 spike 的第一步：**讓教師帳號能連上 Google**。不涵蓋複製、凍結快照、映射或完成版寫入——那些仍是 common/SHEETS-FEASIBILITY.md 的 GS-F02～F08，全部 NOT_RUN。

這一步需要你自己在 Google Cloud 建立憑證；本機程式不會、也不能代替你建立 Google 帳號或雲端專案。完成前，`/api/teacher/google/*` 端點會回應 `GOOGLE_NOT_CONFIGURED`。憑證可以用環境變數（第 2、5 節）或直接在教師頁填寫（第 1.5 節）。

## 1. 在 Google Cloud Console 建立 OAuth 用戶端

1. 建立或選用一個**專用**的 Google Cloud 專案（不要共用正式帳號的專案）。
2. 啟用「Google Sheets API」。
3. 到「Google Auth Platform」設定應用資訊，使用者類型選「外部」，發布狀態保持「測試中」，把你自己的 Google 帳號加入測試使用者清單。
4. 建立憑證 → OAuth 用戶端 ID → 應用程式類型選「網頁應用程式」。
   - 已授權的 JavaScript 來源：`http://127.0.0.1:8000`
   - 已授權的重新導向 URI：`http://127.0.0.1:8000/api/teacher/google/callback`

     （本線用 `run_local.py` 啟動時，頁面與 API 都在 8000，與 OpenSpec 的 3000/5173 不同，照這裡的值填。）
5. 建立後會拿到 Client ID 與 Client secret。**不要貼進聊天、commit 或任何文件**。

## 1.5 改用網頁填寫（不必設環境變數）

2026-11-12 起，也可以不設任何 `QUIZFLOW_GOOGLE_*` 環境變數，直接在教師頁填：

1. 用 `run_local.py --build` 啟動，開 `http://127.0.0.1:8000/teacher` 登入。
2. 「原生 Google Sheets 連結」卡片會顯示表單：用戶端 ID、用戶端密鑰、重新導向網址（選填）、Picker API 金鑰（選填）、專案編號（選填）。卡片上會寫出要登記到 Google Cloud 的重新導向 URI（預設 `http://127.0.0.1:8000/api/teacher/google/callback`）。
3. 按「儲存 Google 設定」。欄位會立刻清空，之後頁面只顯示「設定來源：網頁設定」與重新導向網址，**不會再顯示密鑰或 API 金鑰**。
4. 再按「連結 Google 帳號」，流程同第 4 節。

存放位置與注意事項：

- 用戶端密鑰與 Picker API 金鑰用伺服器金鑰（`quizflow-local\config.json` 裡 `run_local.py` 產生的 secret key）**加密後**存在本機資料庫（`D:\BA\Competition\finalproject\quizflow-local`）；用戶端 ID、重新導向網址、專案編號不是機密，以明文存放。這些資料都不在 git 專案裡。
- 若伺服器金鑰變了（例如刪掉 `quizflow-local\config.json`），舊設定會無法解密，卡片會提示「請清除後重新填寫」。
- 「清除設定」會刪除網頁設定，並一併取消 Google 帳號連結（舊的授權屬於舊的用戶端）。更換成不同的用戶端 ID 時也會取消連結。
- 選檔器需要 API 金鑰與專案編號**一起**填，只填一個會被拒絕。
- **環境變數優先**：只要第 2 節的三個變數都設了，就整組使用環境變數（包含第 5 節的兩個 Picker 變數），網頁設定會被忽略，表單也不會出現；此時要改用網頁設定，請關掉 PowerShell 視窗（或移除那些變數）後重新啟動。
- 用網頁填的憑證實際登入 Google 這件事，2026-11-12 夜間只做了模擬測試，尚未由使用者實測。

## 2. 啟動前在 PowerShell 設定三個變數

不寫進任何檔案，只存在這個 PowerShell 視窗；關掉視窗就消失，下次啟動前要再設一次：

```powershell
$env:QUIZFLOW_GOOGLE_CLIENT_ID = "<你的 client id>"
$env:QUIZFLOW_GOOGLE_CLIENT_SECRET = "<你的 client secret>"
$env:QUIZFLOW_GOOGLE_REDIRECT_URI = "http://127.0.0.1:8000/api/teacher/google/callback"
```

三個都沒設時，連結功能保持停用（`configured: false`），不影響其他既有功能。

## 3. 啟動

```powershell
cd backend
uv run python scripts/run_local.py --build
```

`run_local.py` 會自己套用資料庫 migration（含新的 `google_accounts` 表），不需要另外跑 alembic。`--build` 是因為前端有新增連結卡片。

## 4. 本機測試登入

1. 開 `http://127.0.0.1:8000/teacher`，登入教師密碼。
2. 在「原生 Google Sheets 連結」卡片按「連結 Google 帳號」，會跳到 Google 同意畫面；選你自己的（測試使用者清單裡的）帳號並同意 `drive.file` 權限。
3. 導回後應看到「已連結：<你的 email>」。這就是 GS-F01 的前半段完成——真實 OAuth 登入可用。
4. `POST /api/teacher/google/check` 是讀取試算表標題的最小測試，但**目前不能拿來驗證任意試算表**：我們只要求 `drive.file` 這個最小權限，Google 只讓應用程式存取「它自己建立」或「使用者透過官方 Picker 選取」的檔案。手動貼一份你自己的試算表 ID，預期會得到「找不到這份試算表，或目前帳號沒有存取權限」，這不是程式壞掉。這個端點要等 Picker 選檔器接上之後才有意義；在那之前，GS-F01 只證明到「OAuth 登入與 token 儲存」這一段。

## 5. 選檔器（Picker）一次性設定

連結帳號之後，要能「選一份 Google 試算表當學習單」，還需要同一個 Google Cloud 專案裡的三樣東西：

1. 「API 和服務」→「程式庫」，啟用 **Google Drive API**、**Google Sheets API**、**Google Picker API**。
2. 「API 和服務」→「憑證」→「建立憑證」→「API 金鑰」。建立後編輯它：
   - 應用程式限制選「網站」，加入 `http://127.0.0.1:8000/*` 和 `https://docs.google.com/*`（選檔器在 docs.google.com 的框架內執行，少了這個會出現 developer key invalid）。
   - API 限制選「限制金鑰」，只勾 Google Picker API。
3. 專案編號：Cloud Console 首頁（資訊主頁）的「專案編號」，是一串數字，不是專案 ID。

啟動前多設兩個變數（和前面三個一起）：

```powershell
$env:QUIZFLOW_GOOGLE_PICKER_API_KEY = "<API 金鑰>"
$env:QUIZFLOW_GOOGLE_PROJECT_NUMBER = "<專案編號>"
```

## 6. 原生試算表的操作流程

1. 教師頁建立活動，在「學習單與答案格」按「改用原生 Google 試算表」。
2. 選檔器會出現兩次：先選學習單（必須是原生 Google 試算表，不是上傳到雲端的 .xlsx），再選一個**未公開**的資料夾放快照與完成版。
3. 系統把整本複製成「來源快照」，讀回確認與原件一致才啟用；之後照原本流程校正答案格、確認、開始。原件之後的修改不影響活動。
4. 活動結束後按「建立／驗證 Google 完成版」。系統從快照另外複製一本，只把各題最快有效答案以文字寫進答案格，整本讀回驗證通過才顯示連結。原件與快照都不會被寫入。
5. 如果出現「結果未知」，**再按同一個按鈕**：系統會先查證上一次是否已完成，不會重複建立副本。不要改建新活動。

限制（如實列出）：

- 題組（一題多個小題）可以使用：同一題的所有小題要一起送出，完成版逐小題寫入各自的答案格。只用模擬的 Google 測過，尚未用真實帳號測題組。
- 原生來源的活動不提供 .xlsx 下載；請用 Google 完成版。
- 快照被人從外部修改、或完成版副本被改過，系統會停止並回報，不會覆蓋。
- 試算表含圖表、篩選器控制項、表格、樞紐分析表、智慧型方塊、外部資料來源或開發人員中繼資料時，選取後會直接拒絕並列出是哪幾種，不會建立任何副本。原因是系統無法驗證這些內容在完成版中保持不變。
- 工作表超過 20 張、或 Google 回傳超過 20 萬個儲存格時也會拒絕。這兩個數字跟隨 OpenSpec 組的程式，尚未列入共同限制。
- 2026-11-12 使用者用真實帳號走通過一次單題流程（選檔、快照、作答、完成版讀回驗證）；之後加入的物件偵測、大小上限與題組還沒對真實 Google 測過。逐項結果仍要記到 GS-F01～08。

## 7. 還沒做的事

- 輸出資料夾公開檢查：2026-11-12 起，選完資料夾後會另外向 Google 查這個資料夾的分享設定；任何知道連結的人或整個網域可開啟時，對應預覽會顯示提醒，但**不會擋下**。查不到（Google 拒絕、沒有回傳這個欄位、連線失敗）時只顯示「無法確認」。這個查詢**尚未對真實 Google 測過**，不知道 `drive.file` 權限下是否讀得到；OpenSpec 組是直接擋下，本線只提醒。
- 上面三項新功能的真實 Google 測試。
- GS-F01～GS-F08 的實際證據：需要你用真實帳號和兩份官方範本各跑一次，並人工開表覆核。

登入可用、模擬測試通過，都不等於 GS 案例通過。
