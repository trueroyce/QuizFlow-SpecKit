# 002-guided-notes｜實作計畫

狀態：G1／G2 由使用者以 SpecKit 組代表身分先行核准（2026-11-06），組長於 PR review 複核。根目錄三張 .puml 已有，CLI PNG 與人工看圖已完成（commit 9c80230、80fb068）。

## 由圖到責任

先讀 [component](../../diagrams/component.puml)、[class](../../diagrams/class.puml)、[sequence](../../diagrams/sequence.puml) 對應部分。三圖為全系統共享藍圖，更新由一位整合者合併，不能各 feature 複製一份。

- 元件：MappingService、Immutable originals、MappingPreview、ExportService 的 workbook writer（責任切片，非新增獨立元件）。
- 資料：Workbook、MappingVersion、Question、QuestionPart、AnswerTarget。實體、欄位與唯一約束只維護於 [共享資料模型](../_shared/data-model.md)。
- 共用契約只維護於 [API 契約](../_shared/contracts/api-contract.md)，不在這裡重新定義 payload。
- 技術細節：只需擴讀 [共享設計](../_shared/plan.md) 的「動態解析與映射、回填、CSV、摘要、P1 URL adapter」；工具與選型風險查 [research](../_shared/research.md)。
- 預定程式：backend/app/services/mapping.py；backend/app/services/xlsx_adapter.py（MappingService／ExportService 內部模組，本線唯一可讀寫 xlsx）；backend/app/storage/workbooks.py；backend/app/services/sheets_import.py（P1，本輪延後）；frontend/src/components/MappingPreview.tsx。以上路徑尚無產品程式。
- 預定測試：backend/tests/integration/test_mapping.py；backend/tests/unit/test_xlsx_isolation.py（adapter 以外不得 import openpyxl）；backend/tests/integration/test_sheets_url.py（P1，本輪延後）。先寫失敗測試，再依 [tasks](tasks.md) 實作。

## Clarify 決定落實

完整問答在 [spec](spec.md)；標「待核定」者是本線立場，待兩組代表核定並告知 OpenSpec 組。對照總表在 [共享設計](../_shared/plan.md) 的「Clarify決定落實」。

- 本輪只做 xlsx；原生 Sheets 延後至助教回覆 EXT-01／02。下方「Sheets前置驗證與完成門檻」保留，與本線順序的差異待組長決定。
- 格式隔離：跨越 adapter 邊界的只有工作表識別、錨點格、合併範圍、儲存格預覽文字與答案文字，規則見 [共享設計](../_shared/plan.md) 的「工作簿格式隔離」。
- 上傳限制：檔案 ≤10 MiB、解壓 ≤50 MiB、≤50 題、≤100 格（待核定）。
- 不支援物件：匯入時列出並由教師確認；必要內容核對失敗不產出（待核定）。
- 答案目標：公式、題目文字、小題標記拒絕；`（1）` 這類文字同列旁邊有空白格時判定為標記，沒有時標歧義；其他有文字格須確認「將被覆寫」（待核定）。
- 校正：可改答案格、增刪題目，用下拉工作表加 A1 位址並預覽；辨識不到題號時匯入失敗（待核定）。
- P0 遇同題多答案格標歧義並阻擋，提示「題組尚未支援」，不拆題。
- 測試資料：官方兩範本已在 `tests/fixtures/workbooks/`，人工 oracle 為單題 6 題／6 格、題組 4 題／6 格，只用於測試，不可寫進解析程式；變體待 T006 建立。

## 驗證與整合

Given 官方單題、P1 題組及移位／多表 fixture，When 匯入、校正、確認，再以指定的 ENDED 勝出資料回填，Then 題數／答案格正確、衝突擋下、xlsx原件 hash／native原件與frozen snapshot指紋不變且全部tabs非目標內容保留。

風險優先：固定座標、合併格重疊、多表同號、來源遺失、round-trip 版面損壞、公式文字、SSRF、無權限 Sheets；EXT-01/02 未決。

任務依賴 gate 的展開見 [feature map](../feature-map.json)；它是待達成的前置清單，不是完成證明。跨 feature 以共享契約和 fixture 起步；同檔案不平行改，API／模型／三圖由指定整合者 review。全系統測試、人工驗收與交付任務只在 [共享 tasks](../_shared/tasks.md)。

## Sheets前置驗證與完成門檻

工程次序為T076文件／唯讀盤點→通過三圖CLI PNG、人工看圖及G2→T077真實Sheets fixture spike→T065 P1 URL整合。T065仍保留F002_P0前置；未將URL UI升為P0，未改47FR或DEC-010。詳細協定只維護於[共同Sheets計畫](../../common/SHEETS-FEASIBILITY.md)、[共享模型](../_shared/data-model.md)與[API契約](../_shared/contracts/api-contract.md)。

完整原生workbook先copy成frozen snapshot，再以同一snapshot產completed copy；禁止寫原件／snapshot，copy後sheetId必須核對。固定winner fixture只能驗adapter；GS-F08須T066/T071完成教師與至少兩組的真產品E2E及實際完成副本比對。GS-F01～08皆NOT_RUN，新的OAuth／服務帳號／token保存／持續存取未授權且現階段不做；xlsx與EXT-01/02保留。

## 教師端 v2 規劃對齊（2026-11-15）

**主文件：** 匯入卡、安全摘要、逐子題覆寫風險、dirty 判定與確認守門的規劃，見 [003 plan](../003-live-quiz/plan.md) 檔尾「教師端 v2 規劃」。本輪 `/speckit-plan` 只對 active feature 003 執行，本段是手動協調的對齊說明。

**MappingService 與 xlsx adapter 不變：** 下列行為都不變，`mapping.py` 與 `xlsx_adapter.py` 不動。
- PATCH 檢查 `expectedRevision`，不符時回 409；
- 有文字的目標格沒勾覆寫時回 422；
- 確認後再 PATCH 會退回草稿；
- confirm 只確認伺服器的最新版本。

**前端的改動：** 只在 `MappingPreview.tsx`。
- 摘要只依伺服器最後一次回應計算；
- 改過的格位不推測內容；
- 有未儲存修改時，停用確認與會覆蓋草稿的操作；
- 請求的 payload 逐字不變。

**任務：** 不新增；呈現任務在 003 的 tasks。

## 九項增量規劃（QF-B01、QF-B09；2026-11-17）

早期拆分的完整技術規劃見 [006-question-text](../../docs/history/bonus-split-005-010/006-question-text/plan.md)、[007-mapping-draft](../../docs/history/bonus-split-005-010/007-mapping-draft/plan.md)（歷史紀錄，已併入；檔案路徑、API 與 migration 以該處及 [共用契約](../_shared/contracts/api-contract.md)「加分功能」段為準）。本節只列本 feature 承接的部分。Diagram First：三張圖已依九項修改並以 CLI 重新產生 PNG，**新版人工看圖尚未完成，本節規劃維持 provisional**；圖↔設計↔程式↔測試追溯見 [diagram-code-review.md](../../docs/diagram-code-review.md) 表 A、表 B。

| 項目 | 內容 |
|---|---|
| 資料 | migration `0007_question_text`（`mapping_versions.show_question_text`、`questions.question_text`、`question_parts.prompt_text`）、`0008_mapping_saved_at` |
| 後端 | `xlsx_adapter` 小題提示；`mapping` 預覽 `studentView`／`showQuestionText`／`savedAt`；`PATCH mapping` 的 `showQuestionText`（只改設定不使 CONFIRMED 回到草稿）；下一輪映射沿用上一輪 `show_question_text`（BF01-R08） |
| 前端 | `MappingPreview` 開關、學生端預覽、儲存狀態列（已儲存／有未儲存變更；失敗保留 dirty 可重試） |
| 圖 | class.puml：三個題目文字屬性；`saved_at` 不改圖（稽核時間戳，不改關係或流程） |
| 測試 | `test_question_text.py`、`test_mapping_draft.py`、`frontend/tests/question-text.test.tsx`、`frontend/tests/mapping-draft.test.tsx` |
| 相依 | T130、T135 依 F002_P0；下一輪草稿的輪次隔離由 003 的輪次邊界提供 |

## Google Sheets 為主要來源規劃（2026-11-17 晚；需求見 spec「Google Sheets 為主要來源」）

Diagram First：同 004「Google Sheets 寫回原件規劃」，使用者 2026-11-17 晚人工看圖通過。

| 項目 | 內容 |
|---|---|
| 匯入檢查 | `native_sheets.import_source` 在任何複製前呼叫 `google_oauth.require_write_access` 與檢查 `file_info` 的 `capabilities.canEdit`；不足回 403 `GOOGLE_SCOPE_INSUFFICIENT`／`GOOGLE_NO_EDIT_PERMISSION` |
| 教師頁 | `MappingPreview`：Google 帳號就緒時主要按鈕為「從 Google 試算表選取」，說明答案會寫回、會先建立備份快照；.xlsx 上傳標「備用」。步驟列「匯入學習單」 |
| 題目文字 | ~~原生來源顯示「Google Sheets 來源暫不支援顯示題目文字」（取代原「原生 Google 試算表本輪不提供題目文字」）~~ 2026-11-23 起與 .xlsx 相同：移除 `mapping.update_mapping` 的 422 `QUESTION_TEXT_UNSUPPORTED`；`native_sheets.import_source` 以 `mapping._inherited_question_text` 設定新版本的 `show_question_text`（下一輪沿用）；`MappingPreview.QuestionTextSetting` 不再依來源停用。抽取本來就共用 `xlsx_adapter.parse_workbook`（快照經 Drive 匯出為 .xlsx），不需 migration（T185、T186） |
| 測試 | `test_native_sheets.py` 匯入案例；`frontend/tests/native-sheets.test.tsx`、`question-text.test.tsx` |

## 收尾驗證增量（2026-11-20）
XLSX Adapter使用表頭的題文區與作答區，不更改資料表或API。用可辨認的題列／合併作答格作空題幹的證據；無法區分的純數字不猜為題目。既有圖已區分來源、匯入與不可寫入欄位，這是既有解析責任的邊界修正。
