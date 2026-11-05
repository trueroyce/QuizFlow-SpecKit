# 004-results-export｜實作計畫

狀態：PROVISIONAL。根目錄三張 .puml 已有，CLI PNG 與人工看圖已完成（commit 9c80230、80fb068），plan gate 仍待 G1／G2 審查。

## 由圖到責任

先讀 [component](../../diagrams/component.puml)、[class](../../diagrams/class.puml)、[sequence](../../diagrams/sequence.puml) 對應部分。三圖為全系統共享藍圖，更新由一位整合者合併，不能各 feature 複製一份。

- 元件：ExportService、ProjectionService final results、Results、TeacherUI end confirmation。
- 資料：final results projection、completed workbook、CSV rows、participation summary。實體、欄位與唯一約束只維護於 [共享資料模型](../_shared/data-model.md)。
- 共用契約只維護於 [API 契約](../_shared/contracts/api-contract.md)，不在這裡重新定義 payload。
- 技術細節：只需擴讀 [共享設計](../_shared/plan.md) 的「回填、CSV、摘要、Snapshot與重連」；工具與選型風險查 [research](../_shared/research.md)。
- 預定程式：backend/app/services/export.py；projection.py；frontend/src/components/Results.tsx；教師結束與學生結果區塊。以上路徑尚無產品程式。
- 預定測試：backend/tests/integration/test_results_export.py；tests/e2e/teacher.spec.ts；student.spec.ts。先寫失敗測試，再依 [tasks](tasks.md) 實作。

## 驗證與整合

Given A 第一、B 第二且另一題未答的活動，When 取消／確認結束、查結果與重複匯出，Then 取消不改 phase，確認後 winner 及順位同源、未答無假答案、原件不變；學生只在 ENDED 取得他組結果。

風險優先：只取 winner 的全部小題、未答維持原樣、賽前洩漏、CSV 公式注入、把速度當正確率、手機與 reduced motion。

任務依賴 gate 的展開見 [feature map](../feature-map.json)；它是待達成的前置清單，不是完成證明。跨 feature 以共享契約和 fixture 起步；同檔案不平行改，API／模型／三圖由指定整合者 review。全系統測試、人工驗收與交付任務只在 [共享 tasks](../_shared/tasks.md)。
