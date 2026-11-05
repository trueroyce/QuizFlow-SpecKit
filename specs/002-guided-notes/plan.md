# 002-guided-notes｜實作計畫

狀態：PROVISIONAL。根目錄三張 .puml 已有，CLI PNG 與人工看圖未完成，不能視為 plan gate 通過。

## 由圖到責任

先讀 [component](../../diagrams/component.puml)、[class](../../diagrams/class.puml)、[sequence](../../diagrams/sequence.puml) 對應部分。三圖為全系統共享藍圖，更新由一位整合者合併，不能各 feature 複製一份。

- 元件：MappingService、Immutable originals、MappingPreview、ExportService 的 workbook writer（責任切片，非新增獨立元件）。
- 資料：Workbook、MappingVersion、Question、QuestionPart、AnswerTarget。實體、欄位與唯一約束只維護於 [共享資料模型](../_shared/data-model.md)。
- 共用契約只維護於 [API 契約](../_shared/contracts/api-contract.md)，不在這裡重新定義 payload。
- 技術細節：只需擴讀 [共享設計](../_shared/plan.md) 的「動態解析與映射、回填、CSV、摘要、P1 URL adapter」；工具與選型風險查 [research](../_shared/research.md)。
- 預定程式：backend/app/services/mapping.py；backend/app/storage/workbooks.py；backend/app/services/sheets_import.py；frontend/src/components/MappingPreview.tsx。以上路徑尚無產品程式。
- 預定測試：backend/tests/integration/test_mapping.py；backend/tests/integration/test_sheets_url.py。先寫失敗測試，再依 [tasks](tasks.md) 實作。

## 驗證與整合

Given 官方單題、P1 題組及移位／多表 fixture，When 匯入、校正、確認，再以指定的 ENDED 勝出資料回填，Then 題數／答案格正確、衝突擋下、原件 hash 不變且非目標內容保留。

風險優先：固定座標、合併格重疊、多表同號、來源遺失、round-trip 版面損壞、公式文字、SSRF、無權限 Sheets；EXT-01/02 未決。

任務依賴 gate 的展開見 [feature map](../feature-map.json)；它是待達成的前置清單，不是完成證明。跨 feature 以共享契約和 fixture 起步；同檔案不平行改，API／模型／三圖由指定整合者 review。全系統測試、人工驗收與交付任務只在 [共享 tasks](../_shared/tasks.md)。
