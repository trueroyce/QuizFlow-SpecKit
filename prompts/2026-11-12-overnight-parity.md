# 夜間工作交接：補齊與 OpenSpec 組的差距（2026-11-12）

這份文件是給在使用者電腦上執行的 Claude Code 讀的。使用者去睡了，中途沒有人可以回答問題。請照順序做，做不完沒關係，但每一項都要留下誠實的紀錄。

開始前先讀：`AGENTS.md`、`CLAUDE.md`、`docs/OPERATIONS-LOG.md` 第 7 節最後 15 列、`docs/GOOGLE-SHEETS-SETUP.md`。`AGENTS.md` 的規則優先於這份文件。

## 現況

- 分支 `work/claude-p0`，最新 commit `2187614 feat: group questions`，已推到 `origin`。
- 尚未 commit 的修改有三個檔案，是「學生可離開活動」的修正（紀錄見 OPERATIONS-LOG 2026-11-12 02:25）：
  - `frontend/src/pages/StudentPage.tsx`
  - `frontend/tests/live.test.tsx`
  - `docs/OPERATIONS-LOG.md`
- 對照用的另一組專案在 `D:\BA\Competition\finalproject\QuizFlow-OpenSpec`。只能讀，不要改它，也不要整段照抄它的程式。

## 不可以做的事

1. 不要 `git push`，不要開 PR，不要動 `main`。
2. 不要把任何 Google 用戶端 ID、密鑰、API 金鑰、密碼、cookie 寫進檔案或 commit。環境變數裡的值不要印出來，也不要寫進紀錄。
3. 不要對真實 Google 發出請求，也不要宣稱任何真實 Google 的結果。你沒有瀏覽器可以操作選檔器；凡是需要真人操作的，一律記成「未驗證，待使用者操作」。
4. 不要捏造測試結果。`docs/OPERATIONS-LOG.md` 第 7 節只能往下加列，不能改舊列；每列寫實際執行的指令與實際輸出的數字。
5. 不要刪除或跳過既有測試來讓結果變綠。測試失敗就修程式；修不好就停在那一項，把狀況寫清楚。
6. 不要改 `common/` 底下的共同文件，不要改 `.puml`（改圖需要重新輸出並人工檢查，留給使用者）。
7. `GS-F01`～`GS-F08`、`docs/evidence/results.csv` 的狀態不要自己標 PASS。
8. 不要修改 `D:\BA\Competition\finalproject\quizflow-local`（本機資料庫）以外的系統設定，不要安裝全域套件。

## 每做完一項的固定步驟

```powershell
cd D:\BA\Competition\finalproject\QuizFlow-SpecKit\backend
$env:PYTHONUTF8=1
uv run pytest
cd ..\frontend
npm test
npm run build
```

- 後端完整測試約 6 分鐘，需要 PATH 上有 `initdb`、`pg_ctl`（使用者的環境已經有）。
- 三個指令都成功才算這一項完成。
- 在 `docs/OPERATIONS-LOG.md` 第 7 節加一列：時間（UTC+8）、做了什麼、執行者（寫你自己的模型名稱與執行方式）、實際結果數字、commit、還沒驗證的部分。
- 通過後在本機 commit 一次，一項一個 commit。commit 訊息結尾照你收到的系統指示加上協作標註。**只 commit，不 push。**
- 沒通過就不要 commit 那一項，直接跳到「結束時」的步驟。

## 工作項目（照順序）

### 0. 先確認並提交現有的修正

跑一次上面的固定步驟。目前預期：後端 322 passed，前端 49 passed。通過就把三個未提交的檔案 commit。數字不同的話，先查清楚原因再往下。

### 1. 在教師頁填寫 Google 設定（最優先）

**為什麼**：現在要設五個環境變數才能用 Google 功能，助教拿到程式用不了。OpenSpec 組讓教師在網頁上貼憑證（參考 `QuizFlow-OpenSpec/src/server/google-routes.ts` 的 `/api/google/config` 與 `google-client.ts`）。

**要做到**：
- 新增一張資料表存 Google 設定（用戶端 ID、用戶端密鑰、重新導向網址、Picker API 金鑰、專案編號），用新的 Alembic migration `0004_...`。密鑰與 API 金鑰用現有的 `DisplayCipher` 加密後才存。
- 新增 API（放在 `backend/app/api/google.py`，路徑沿用 `/api/teacher/google/...`）：存入設定、清除設定。兩者都要教師工作階段與 CSRF 檢查。
- `GET /api/teacher/google/status` 只回報「是否已設定」「設定來源是環境變數還是網頁」，**任何情況都不回傳密鑰或 API 金鑰**。`/picker-config` 現有行為不變。
- 讀取順序：環境變數有值就用環境變數；沒有才用資料庫裡的。現有 `Settings.google_configured`／`google_picker_configured` 的呼叫點都要改成走這個合併後的結果。
- 重新導向網址沒填時，預設用 `{allowed_origins[0]}/api/teacher/google/callback`（先確認現有 callback 的實際路徑再寫）。
- 前端 `GoogleAccountPanel`（在 `frontend/src/pages/TeacherPage.tsx`）：未設定時顯示表單，密鑰欄位用 `type="password"`，存檔後清空欄位；已設定時顯示來源與「清除設定」。
- 輸入驗證：用戶端 ID 要以 `.apps.googleusercontent.com` 結尾，專案編號只能是數字，長度上限合理，空白要去掉。
- 測試至少涵蓋：未登入不能存、存入後 status 變成已設定且回應裡找不到密鑰、資料庫裡不是明文、環境變數優先、清除後回到未設定、存入後 `/authorize` 能產生含該用戶端 ID 的網址。
- 更新 `docs/GOOGLE-SHEETS-SETUP.md`：加一節說明可以在網頁上填，並寫明密鑰存在本機資料庫（已加密）。

**驗證不到的部分**：用網頁填的憑證實際登入 Google。記成待使用者操作。

### 2. CSV 匯出結果

**為什麼**：OpenSpec 有 `GET /api/activities/:id/export/csv`（`product.ts` 第 96 行附近，`workbook.ts` 的 `csvCell`）。`common/CURRENT-FRD.md` 把 CSV 列為共同 P1。

**要做到**：
- 活動結束後，教師可下載 CSV：每一列是一筆有效提交，欄位至少有題號、工作表（同號跨表時）、小題標記、組別、順位、是否最快、答案。
- 防公式注入：答案開頭是 `=`、`+`、`-`、`@`、Tab、CR 時，前面加單引號。換行、逗號、雙引號要正確加引號。檔案開頭加 UTF-8 BOM，Excel 才不會亂碼。
- 只有活動擁有者能下載；活動未結束回 409。走現有的錯誤格式。
- 先看 `backend/app/services/export.py` 的 `create_export`，裡面目前寫死 `kind != "xlsx"` 就拒絕，`test_results_export.py` 有一個參數化測試 `test_other_export_kinds_are_not_available_in_this_round` 包含 `"csv"`。CSV 用獨立的 GET 端點做，那個測試的 `csv` 參數要相應調整並說明原因。
- 前端結果區加「下載結果 CSV」連結。
- 測試：內容正確、題組多小題各一列、公式字串被中和、中文與換行、未結束與非擁有者被拒。

### 3. 一鍵載入範例學習單

**為什麼**：OpenSpec 有 `POST /api/activities/:id/example`（單題／題組）。展示和助教驗收時很方便。

**要做到**：
- 範例檔用 `tests/fixtures/workbooks/` 那兩份官方範本。它們現在在測試資料夾，正式程式不該從測試資料夾讀；請複製到 `backend/app/samples/`（或類似位置），並確認 `run_local.py` 的啟動方式讀得到。
- 新增 API，參數是 `single` 或 `grouped`，內部走和上傳完全相同的 `mapping.import_workbook`，不要另寫一套解析。
- 前端在「學習單與答案格」加兩個按鈕。
- 測試：兩種範例各自得到 6 題 6 格、4 題 6 格；活動開始後被拒；非擁有者被拒。

### 4. 參與摘要

**為什麼**：`common/CURRENT-FRD.md` 的共同 P1 有「結果摘要」。先讀 FRD 裡的原文再決定欄位，不要自己發明規則。

**要做到**：
- 在現有 `/api/activities/{id}/results` 的回應加一個摘要區塊：每組的有效提交題數與最快題數。學生在活動結束前仍然拿不到（沿用現有權限檢查）。
- 不要加入「答對率」之類的東西，系統不判斷對錯。
- 前端結果頁在逐題結果上方顯示摘要表。
- 測試：數字與逐題結果一致；沒有任何提交的組別顯示 0。
- 揭曉動畫不做。

### 5. 有時間再做（照這個順序）

- **活動命名**：建立活動時可填名稱，教師的活動清單顯示名稱。需要 migration。
- **輸出資料夾公開檢查**：OpenSpec 在 `google-service.ts` 的 `folder()` 檢查 `permissions` 沒有 `anyone`／`domain`。這需要多要一個 Drive 欄位，而新欄位沒辦法在今晚對真實 Google 驗證，所以**只有在能做成「讀不到權限時不擋、只提醒」的前提下才做**，並在紀錄寫明未對真實 Google 測過。
- **貼 Google 試算表網址匯入**：不要做。它會讓伺服器去抓使用者給的網址，有安全風險（SSRF），需要使用者決定。

## 也請順手更新的文件

每做完一項，同步更新這幾處，只改跟該項有關的內容：

- `specs/_shared/contracts/api-contract.md`：新增或變更的端點。
- `docs/GOOGLE-SHEETS-SETUP.md`：第 1 項。
- 不要改 `docs/traceability.json`、`docs/evidence/results.csv`、`.puml`；在最後的摘要列出它們還沒更新。

## 結束時（不管做到哪裡）

1. 確認 `git status` 乾淨，或只剩沒通過測試而故意不 commit 的檔案。
2. 在 `docs/OPERATIONS-LOG.md` 第 7 節加最後一列「夜間工作小結」。
3. 新增 `docs/handoff/2026-11-12-overnight-summary.md`，用使用者早上一眼看得懂的方式寫：
   - 完成了哪幾項，各自的 commit 與測試數字。
   - 哪幾項沒做或沒做完，卡在哪裡。
   - **需要使用者親手做的事**，照順序列出，至少包含：
     - 重新啟動後，學生頁按 `Ctrl + F5`，確認「加入其他活動」「離開這個活動」。
     - 用 `學習單test` 建新活動，再走一次「改用原生 Google 試算表」。上一輪改了向 Google 讀取的欄位清單，還沒對真實 Google 重測過。
     - 用網頁填 Google 設定後實際登入一次。
     - 檢查沒問題後自己 `git push`。
   - 過程中做了哪些自己的判斷（規格沒寫、你自己決定的地方）。
4. 把這份摘要 commit。不要 push。
