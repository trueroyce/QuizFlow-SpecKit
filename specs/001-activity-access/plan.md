# 001-activity-access｜實作計畫

狀態：G1／G2 由使用者以 SpecKit 組代表身分先行核准（2026-11-06），組長於 PR review 複核。根目錄三張 .puml 已有，CLI PNG 與人工看圖已完成（commit 9c80230、80fb068）。

## 由圖到責任

先讀 [component](../../diagrams/component.puml)、[class](../../diagrams/class.puml)、[sequence](../../diagrams/sequence.puml) 對應部分。三圖為全系統共享藍圖，更新由一位整合者合併，不能各 feature 複製一份。

- 元件：AuthService、ActivityService、TeacherUI／StudentUI 的加入區塊。
- 資料：TeacherSession、Activity、Group、MemberSession。實體、欄位與唯一約束只維護於 [共享資料模型](../_shared/data-model.md)。
- 共用契約只維護於 [API 契約](../_shared/contracts/api-contract.md)，不在這裡重新定義 payload。
- 技術細節：只需擴讀 [共享設計](../_shared/plan.md) 的「教師憑證與群組密碼、加入與結束的競態」；工具與選型風險查 [research](../_shared/research.md)。
- 預定程式：backend/app/services/auth.py；backend/app/services/activity.py；教師與學生頁的加入區塊。以上路徑尚無產品程式。
- 預定測試：backend/tests/integration/test_identity.py。先寫失敗測試，再依 [tasks](tasks.md) 實作。

## Clarify 決定落實

完整問答在 [spec](spec.md)；標「待核定」者是本線立場，待兩組代表核定並告知 OpenSpec 組。對照總表在 [共享設計](../_shared/plan.md) 的「Clarify決定落實」。

- ActivityService：組數 2～20 的整數（待核定）；活動碼 6 碼、隨機且不重複（待核定）；組別名稱「第 N 組」。
- AuthService：組別密碼 12 碼，字集為大寫英文與數字並排除 `0 O 1 I L`，輸入轉大寫並去前後空白（待核定）；工作階段閒置 8 小時、最長 24 小時，加入失敗 60 秒 10 次（待核定）；單一教師身分。
- 學生流程：以活動碼查 `join-options`，選組後驗證密碼。
- 測試：`test_identity.py` 含組數與字集邊界、輸入正規化、限流第 9／10／11 次，並用測試資料驗證「其他教師的活動」被拒。

## 驗證與整合

2026-11-22 權限回歸補充：沿用既有 TestClient 與拋棄式 PostgreSQL，於 `backend/tests/integration/test_permission_edges.py` 對新增教師端點執行三階段／五身分矩陣，逐請求核對業務資料不變。無 API／架構變更；[證據與範圍](../../docs/permission-edge-tests.md)。

Given 隔離的教師、A1/A2 同組與 B1 另一組，When 建立兩組並以正確、錯誤與跨活動憑證加入，Then 只有授權身分取得原組權限；ENDED 拒絕新身分，既有成員恢復不重設首答。

風險優先：錯誤密碼、直接教師 API 越權、他活動憑證、hash 驗證期間發生 end、重登入不能重設提交。

任務依賴 gate 的展開見 [feature map](../feature-map.json)；它是待達成的前置清單，不是完成證明。跨 feature 以共享契約和 fixture 起步；同檔案不平行改，API／模型／三圖由指定整合者 review。全系統測試、人工驗收與交付任務只在 [共享 tasks](../_shared/tasks.md)。

## 教師端 v2 規劃對齊（2026-11-15）

**主文件：** 登入卡片、活動入口、側欄建立活動的規劃，見 [003 plan](../003-live-quiz/plan.md) 檔尾「教師端 v2 規劃」。本輪 `/speckit-plan` 的 `setup-plan.ps1` 只對 active feature 003 執行，沒有對本 feature 另外執行；本段是手動協調的對齊說明。

**AuthService、ActivityService 不變：** 請求、教師授權、組數與活動碼規則都不變，`test_identity.py` 不動。

**前端的改動：**
- `TeacherPage.tsx` 的 LoginForm 與入口頁只改呈現；
- 活動清單按鈕的可存取名稱逐字不變；
- 「建立活動」表單同時只能有一份。

**任務：** 不新增；呈現任務在 003 的 tasks。

## 九項增量規劃（QF-B03；2026-11-17）

早期拆分的完整技術規劃見 [005-join-and-projection](../../docs/history/bonus-split-005-010/005-join-and-projection/plan.md)（歷史紀錄，已併入；檔案路徑、API 與 migration 以該處及 [共用契約](../_shared/contracts/api-contract.md)「加分功能」段為準）。本節只列本 feature 承接的部分。Diagram First：三張圖已依九項修改並以 CLI 重新產生 PNG，**新版人工看圖尚未完成，本節規劃維持 provisional**；圖↔設計↔程式↔測試追溯見 [diagram-code-review.md](../../docs/diagram-code-review.md) 表 A、表 B。

| 項目 | 內容 |
|---|---|
| 後端 | `backend/app/services/netinfo.py`（私有 IPv4 偵測、loopback 判斷）、`Settings.join_base_url`（`QUIZFLOW_JOIN_BASE_URL`）、`GET /api/teacher/activities/{id}/join-link`、`backend/scripts/run_local.py --lan`（明確選用，預設只聽 127.0.0.1） |
| 前端 | `StudentPage` 讀 `?code=` 預填（仍需組別密碼）；教師端連結與 QR 元件在 004（T128／T129） |
| 圖 | component.puml：StudentUI 讀 join link 的活動碼 |
| 測試 | `backend/tests/integration/test_join_projection.py`（連結、loopback、Host、密碼仍必要）；實體手機 QR 為人工驗收 |
| 相依 | T123 依 F001_P0；跨輪沿用身分由 003 的 QF-B08 驗收 |

## 收尾驗證增量（2026-11-20）
QF-B03剪貼簿失敗只由既有教師端JoinLink處理，選取已呈現的URL並提示使用者，不新增網路路徑。
