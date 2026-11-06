# T076 Sheets 文件與唯讀盤點

狀態：**部分完成，T076 尚未勾選。** 2026-11-06（+08:00）依基線 `827f7bd` 整理。本文件只做文件與本機盤點，不是 GS 產品證據，也沒有建立 fixture 副本。

任務定義見[共用任務 T076](../specs/_shared/tasks.md)，規範正文見[共同 Sheets 計畫](../common/SHEETS-FEASIBILITY.md)。本文件只列索引，不複製規範內容。

## 1. Sheets 文件契約索引

| 主題 | 權威位置 |
| --- | --- |
| 原生資料路徑、權限與重試安全、官方樣本 oracle、GS-F01～08 | [SHEETS-FEASIBILITY.md](../common/SHEETS-FEASIBILITY.md) §2～§6 |
| 三 ID、指紋、`SOURCE_FINGERPRINT`／`COMPLETED_DIFF`／`RUNTIME_VERIFIED` | [共享資料模型](../specs/_shared/data-model.md)「原生Sheets資料血緣與指紋」 |
| Adapter 與復原契約 | [API 契約](../specs/_shared/contracts/api-contract.md)「原生Sheets adapter與復原契約」 |
| Snapshot／完成版協定 | [共享 plan](../specs/_shared/plan.md)「原生Sheets snapshot／完成版協定」 |
| 人工驗收必跑證據 | [人工驗收](manual-acceptance.md)「GS-F01～08 原生Sheets必跑證據」 |
| 證據格式 | [證據說明](evidence/README.md) |
| ENG-06 與 EXT-01／02 追蹤 | [OPEN-GAPS](../common/OPEN-GAPS.md) |
| 圖源 | `diagrams/component.puml`、`class.puml`、`sequence.puml`；看圖紀錄見[渲染紀錄](../diagram-render-log.md) |

## 2. 官方兩來源唯讀盤點

| 來源（見 [SOURCE-INDEX](../common/SOURCE-INDEX.md)） | 文件記載 | 本次狀態 |
| --- | --- | --- |
| 單題官方 Guided Notes | 6 題／6 答案格；候選座標僅供核對 | **BLOCKED** |
| 題組＋單題官方 Guided Notes | 4 題／6 答案格；G5/G6/G8/G9 是小題標記，不是答案格 | **BLOCKED** |

**BLOCKED 原因：** 本輪使用者指示需要 Google 帳號或權限的部分不得嘗試登入，所以只做本機盤點。本次**未嘗試**存取這兩份來源，也未呼叫任何 Google 連接器，這不代表來源無法讀取或工具失敗。

本次未取得的項目：工作表清單、merge 範圍、儲存格值與公式、必要格式、擁有者與分享設定、是否可複製、目的位置權限。

**先前紀錄：** [SOURCE-INDEX](../common/SOURCE-INDEX.md) 記載 2026-11-05 曾透過既有連線唯讀檢視 metadata 與限定範圍的值，可記 READ_ONLY_REVIEWED，但不是完整工作簿或完整 merge 資料。該次檢視不是本次執行，本文件未重新驗證。

## 3. 現有權限與能力清單（本機）

只查指令、環境變數名稱、Python 套件與 repo 內追蹤檔名，未讀取任何憑證內容，也未搜尋 repo 以外的檔案。

| 項目 | 結果 |
| --- | --- |
| `gcloud`、`gws`、`rclone`、`oauth2l` 指令 | 皆未找到 |
| `GOOGLE_APPLICATION_CREDENTIALS`、`GOOGLE_OAUTH_CLIENT_ID`、`GOOGLE_CLIENT_ID`、`GOOGLE_API_KEY` | 皆未設定 |
| Python：`googleapiclient`、`google_auth_oauthlib`、`gspread` | 未安裝 |
| Python：`google.auth` | 已安裝，但沒有設定任何憑證 |
| Python：`openpyxl` | 已安裝，與 .xlsx 路線相關，不代表原生 Sheets 能力 |
| repo 追蹤檔中的憑證、token、`.env`、試算表檔 | 檔名比對無結果 |
| `tests/fixtures/workbooks/` | 2026-11-06 已有使用者下載的官方兩範本 `.xlsx`；這是 xlsx 檢查，不是原生 Sheets 讀取，T006 的變體尚未建立 |
| OAuth client、服務帳號、token 保存、持續存取 | 本次未建立；repo 內未見相關設定 |
| Claude 工作階段的 Google Drive 連接器 | 工作階段工具清單中可見，本次**未呼叫**；依 SHEETS-FEASIBILITY §3，助理或連接器讀得到，不代表 QuizFlow 應用已取得存取 |
| `drive.file` 與使用者選檔流程是否適用任意既有 URL | 未測試，留待 T077 實測 |

**BLOCKED：** 測試身分在兩份來源的實際讀取、複製與目的位置寫入權限，需要 Google 帳號才能確認。

## 4. GS-F01～08 待驗證清單

ledger（[results.csv](evidence/results.csv)）目前 8 案全為 NOT_RUN。任務對應取自 `specs/feature-map.json`。

| ID | 待驗證重點 | 對應任務 | 狀態 |
| --- | --- | --- | --- |
| GS-F01 | 以產品受控測試身分讀兩來源、權限、完整 snapshot | T077 | NOT_RUN |
| GS-F02 | 官方兩範本與未知變體的動態 mapping、merge anchor、衝突拒絕 | T077、T065 | NOT_RUN |
| GS-F03 | 從凍結 snapshot 另建完成版，三 ID 分離，原件與 snapshot 不變 | T077、T065 | NOT_RUN |
| GS-F04 | 全部 tabs 與必要格式逐項比較，並在 Google Sheets 人工覆核 | T077、T065 | NOT_RUN |
| GS-F05 | 特殊文字以 RAW／stringValue 讀回仍為原文字串 | T077、T065 | NOT_RUN |
| GS-F06 | 權限失敗、授權撤銷、403/404/429、逾時都能明確失敗 | T077、T065 | NOT_RUN |
| GS-F07 | 來源變動、mapping stale、回覆遺失時先查再重試 | T077、T065 | NOT_RUN |
| GS-F08 | 教師＋至少兩組的完整產品 E2E，不能用固定 winner 取代 | T066、T071 | NOT_RUN |

## 5. 要完成 T076 還缺什麼

1. 取得可使用 Google 帳號或既有連線的授權後，重做第 2 節的唯讀盤點，或由使用者決定沿用 SOURCE-INDEX 的先前紀錄。
2. 第 3 節的 Google 權限項目需要同一項授權才能確認。

T077 另需 T010、T009、T076、G2 與明確的操作授權，本文件不授權也不執行。ENG-06 維持 OPEN，EXT-01／02 不受影響。
