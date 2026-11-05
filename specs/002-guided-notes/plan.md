# 002-guided-notes｜實作計畫

狀態：PROVISIONAL。根目錄三張 .puml 已有，CLI PNG 與人工看圖已完成（commit 9c80230、80fb068），plan gate 仍待 G1／G2 審查。

## 由圖到責任

先讀 [component](../../diagrams/component.puml)、[class](../../diagrams/class.puml)、[sequence](../../diagrams/sequence.puml) 對應部分。三圖為全系統共享藍圖，更新由一位整合者合併，不能各 feature 複製一份。

- 元件：MappingService、Immutable originals、MappingPreview、ExportService 的 workbook writer（責任切片，非新增獨立元件）。
- 資料：Workbook、MappingVersion、Question、QuestionPart、AnswerTarget。實體、欄位與唯一約束只維護於 [共享資料模型](../_shared/data-model.md)。
- 共用契約只維護於 [API 契約](../_shared/contracts/api-contract.md)，不在這裡重新定義 payload。
- 技術細節：只需擴讀 [共享設計](../_shared/plan.md) 的「動態解析與映射、回填、CSV、摘要、P1 URL adapter」；工具與選型風險查 [research](../_shared/research.md)。
- 預定程式：backend/app/services/mapping.py；backend/app/storage/workbooks.py；backend/app/services/sheets_import.py；frontend/src/components/MappingPreview.tsx。以上路徑尚無產品程式。
- 預定測試：backend/tests/integration/test_mapping.py；backend/tests/integration/test_sheets_url.py。先寫失敗測試，再依 [tasks](tasks.md) 實作。

## 驗證與整合

Given 官方單題、P1 題組及移位／多表 fixture，When 匯入、校正、確認，再以指定的 ENDED 勝出資料回填，Then 題數／答案格正確、衝突擋下、xlsx原件 hash／native原件與frozen snapshot指紋不變且全部tabs非目標內容保留。

風險優先：固定座標、合併格重疊、多表同號、來源遺失、round-trip 版面損壞、公式文字、SSRF、無權限 Sheets；EXT-01/02 未決。

任務依賴 gate 的展開見 [feature map](../feature-map.json)；它是待達成的前置清單，不是完成證明。跨 feature 以共享契約和 fixture 起步；同檔案不平行改，API／模型／三圖由指定整合者 review。全系統測試、人工驗收與交付任務只在 [共享 tasks](../_shared/tasks.md)。

## Sheets前置驗證與完成門檻

工程次序為T076文件／唯讀盤點→通過三圖CLI PNG、人工看圖及G2→T077真實Sheets fixture spike→T065 P1 URL整合。T065仍保留F002_P0前置；未將URL UI升為P0，未改47FR或DEC-010。詳細協定只維護於[共同Sheets計畫](../../common/SHEETS-FEASIBILITY.md)、[共享模型](../_shared/data-model.md)與[API契約](../_shared/contracts/api-contract.md)。

完整原生workbook先copy成frozen snapshot，再以同一snapshot產completed copy；禁止寫原件／snapshot，copy後sheetId必須核對。固定winner fixture只能驗adapter；GS-F08須T066/T071完成教師與至少兩組的真產品E2E及實際完成副本比對。GS-F01～08皆NOT_RUN，新的OAuth／服務帳號／token保存／持續存取未授權且現階段不做；xlsx與EXT-01/02保留。
