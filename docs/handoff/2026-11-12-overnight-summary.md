# 夜間工作摘要（2026-11-12 02:25～）

時間：2026-11-12 02:25～03:25（UTC+8）。執行者：Claude Opus 5.5（claude-opus-5-5），Claude Code CLI 在你的 Windows 電腦上執行，過程中沒有人操作。依照 `prompts/2026-11-12-overnight-parity.md` 的順序做。

**全部只在本機 commit，沒有 push**，分支 `work/claude-p0`，比 `origin` 多 8 個 commit（7 項各一個，加上這份摘要）。沒有對真實 Google 發出任何請求。

## 完成了哪些

每一項都跑了固定步驟（後端 `uv run pytest`、前端 `npm test`、`npm run build`），三個都成功才 commit。

| 項目 | commit | 後端 | 前端 | 還沒驗證 |
|---|---|---|---|---|
| 0. 學生可離開活動（昨晚的修正） | `9a9db4e` | 322 passed | 49 passed | 瀏覽器實際操作 |
| 1. 教師頁填寫 Google 設定 | `ea053f3` | 332 passed | 53 passed | 用網頁填的憑證實際登入 Google |
| 2. 下載結果 CSV | `4fdddcd` | 347 passed | 55 passed | 用 Excel 開啟下載的檔案 |
| 3. 一鍵載入範例學習單 | `ade2f7e` | 353 passed | 57 passed | 瀏覽器按按鈕 |
| 4. 參與摘要 | `c732617` | 357 passed | 58 passed | 瀏覽器畫面 |
| 5a. 活動命名 | `b79d363` | 362 passed | 59 passed | 瀏覽器畫面 |
| 5b. 輸出資料夾公開提醒 | `507a8fe` | 369 passed | 63 passed | **對真實 Google 完全沒測過** |

每一項的細節（改了哪些檔、測試案數、自己決定的事）都寫在 `docs/OPERATIONS-LOG.md` 第 7 節。

## 沒做或沒做完

- **貼 Google 試算表網址匯入**：照交接文件的指示沒做。伺服器去抓使用者給的網址有 SSRF 風險，需要你決定。
- **揭曉動畫**：照指示沒做。
- 沒有更新的文件（依指示不能動）：`docs/traceability.json`、`docs/evidence/results.csv`、三張 `.puml` 與 PNG。今晚新增的端點、資料表（`google_client_configs`、`activities.name`）和測試都還沒進 traceability，類別圖也沒畫這兩個新欄位／表。
- `GS-F01`～`GS-F08` 與 `results.csv` 的狀態都沒有改。
- Playwright 瀏覽器端對端測試沒有跑（不在固定步驟裡）。

## 需要你親手做的事（照順序）

1. **重新啟動**：
   ```powershell
   cd D:\BA\Competition\finalproject\QuizFlow-SpecKit\backend
   uv run python scripts/run_local.py --build
   ```
   啟動時會自動套用兩個新的 migration（0004、0005），不用另外跑 alembic。
2. **學生頁**（`http://127.0.0.1:8000/`）按 `Ctrl + F5`，確認：
   - 進行中或等待中有「離開這個活動」，按了要再確認一次，離開後回到加入畫面。
   - 活動結束後有「加入其他活動」。
3. **教師頁**（`http://127.0.0.1:8000/teacher`）按 `Ctrl + F5`：
   - 建立活動時填「活動名稱」，清單上應顯示「名稱・活動碼（狀態）」。
   - 在「學習單與答案格」按「載入單題範例」，應出現 6 題；新活動按「載入題組範例」，應出現 4 題、6 個答案格。
   - 走完一次活動（開始 → 學生作答 → 結束），結果頁上方應有「參與摘要」表，下方有「下載結果 CSV」連結。用 Excel 開 CSV，看中文、換行、以 `=` 開頭的答案（應顯示成文字，前面多一個單引號）。
4. **用 `學習單test` 建新活動，再走一次「改用原生 Google 試算表」。** 上一輪改了向 Google 讀取的欄位清單，這一輪又多了一個「查資料夾分享設定」的請求，兩者都還沒對真實 Google 測過。注意看：
   - 選完檔案與資料夾後是否仍能成功建立快照（若失敗，請把錯誤訊息記下來）。
   - 對應預覽有沒有出現資料夾提醒：不公開的資料夾應該**沒有**提醒；若出現「無法確認輸出資料夾是否公開」，代表 `drive.file` 權限下讀不到，功能仍可用，只是提醒無效。
5. **用網頁填 Google 設定後實際登入一次。** 這要在**沒有**設 `QUIZFLOW_GOOGLE_*` 環境變數的新 PowerShell 視窗啟動（有設的話會優先用環境變數，表單不會出現）。步驟見 `docs/GOOGLE-SHEETS-SETUP.md` 第 1.5 節。存檔後頁面應只顯示「設定來源：網頁設定」，不會再顯示密鑰；接著按「連結 Google 帳號」。
   - 注意：在網頁上「清除設定」或換一個用戶端 ID，會一併取消 Google 帳號連結，需要重新連結。
6. 以上都沒問題，再自己 `git push`。

## 我自己做的判斷（規格沒寫的地方）

都已記在 OPERATIONS-LOG 對應的那一列，這裡只列標題：

- **Google 設定來源**：環境變數三個 OAuth 值（ID、密鑰、重新導向網址）都有時，整組用環境變數（含 Picker 兩個值），否則用網頁設定；兩邊不逐欄混用。環境變數生效時，網頁存檔回 409。
- **換用戶端 ID 或清除設定時一併取消帳號連結**（舊的 refresh token 屬於舊用戶端；參考 OpenSpec 的做法）。
- **Picker API 金鑰與專案編號要一起填或都不填。**
- 伺服器金鑰變了導致舊設定無法解密時，頁面提示「請清除後重新填寫」，仍可清除。
- **CSV**：「工作表」欄固定存在，只有同題號跨工作表時才有值；「小題」欄只有題組才有值；「是否最快」寫「是／否」；沒有提交的題目不產生列；檔名 `QuizFlow_{活動碼}_結果.csv`。`POST exports` 帶 `kind: csv` 仍回 422，訊息改成指向新的下載網址；原本含 `csv` 的參數化測試改成獨立一案並寫明原因。
- **參與摘要**：欄名用畫面既有的「有效提交題數」「最快題數」，不用 FRD 的「勝出」，避免被讀成答對。
- **範例學習單**沿用官方範本原檔名，所以完成版下載檔名會是「軟工期末專案_單題_範例_完成版.xlsx」。
- **活動名稱**最多 60 字，只給老師看，學生畫面不顯示；建立後不能改名。
- **資料夾公開檢查**只提醒、不擋，用獨立的請求讀權限，任何讀不到的情況都當「無法確認」（交接文件的前提）。OpenSpec 組是直接擋下，這是兩組行為不同的地方。
- `prompts/2026-11-12-overnight-parity.md`（你給我的交接文件）原本沒有 commit，我和這份摘要一起 commit 了，讓 `git status` 乾淨。

## 要同步給 OpenSpec 組或在 PR 說明的

- 上面「自己做的判斷」中跟使用者看得到的行為有關的（CSV 欄位、摘要欄名、資料夾只提醒不擋、活動名稱上限）都是本線立場，尚未經兩組核定。
- `specs/_shared/contracts/api-contract.md` 已補今晚新增／變更的端點；先前就沒寫進去的 `/api/teacher/google/{authorize,callback,account,check,picker-config}` 與 `google-source` 仍然沒有寫。
