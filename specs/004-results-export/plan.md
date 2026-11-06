# 004-results-export｜實作計畫

狀態：G1／G2 由使用者以 SpecKit 組代表身分先行核准（2026-11-06），組長於 PR review 複核。根目錄三張 .puml 已有，CLI PNG 與人工看圖已完成（commit 9c80230、80fb068）。

## 由圖到責任

先讀 [component](../../diagrams/component.puml)、[class](../../diagrams/class.puml)、[sequence](../../diagrams/sequence.puml) 對應部分。三圖為全系統共享藍圖，更新由一位整合者合併，不能各 feature 複製一份。

- 元件：ExportService、ProjectionService final results、Results、TeacherUI end confirmation。
- 資料：final results projection、completed workbook、CSV rows、participation summary。實體、欄位與唯一約束只維護於 [共享資料模型](../_shared/data-model.md)。
- 共用契約只維護於 [API 契約](../_shared/contracts/api-contract.md)，不在這裡重新定義 payload。
- 技術細節：只需擴讀 [共享設計](../_shared/plan.md) 的「回填、CSV、摘要、Snapshot與重連」；工具與選型風險查 [research](../_shared/research.md)。
- 預定程式：backend/app/services/export.py；projection.py；frontend/src/components/Results.tsx；教師結束與學生結果區塊。以上路徑尚無產品程式。
- 預定測試：backend/tests/integration/test_results_export.py；tests/e2e/teacher.spec.ts；student.spec.ts。先寫失敗測試，再依 [tasks](tasks.md) 實作。

## Clarify 決定落實

完整問答在 [spec](spec.md)；標「待核定」者是本線立場，待兩組代表核定並告知 OpenSpec 組。對照總表在 [共享設計](../_shared/plan.md) 的「Clarify決定落實」。

- 本輪只做 xlsx 完成版；CSV、組別摘要、揭曉動畫（P1）與原生 Sheets 匯出延後。
- ExportService：透過 xlsx adapter 寫入，不直接使用 openpyxl；不調整列高、欄寬或換行（待核定）。
- 已知遺失物件：必要內容核對通過才可下載，並標示「以下物件未保留」和清單；核對失敗不提供檔案（待核定）。
- 全無有效提交：可匯出，提示「本次沒有勝出答案，內容與原學習單相同」（待核定）。
- 學生端：偵測到 ENDED 自動切結果頁並提示「活動已結束」；未送出草稿可複製，並標明未送出、不計入（待核定）。
- 教師端：結束確認框顯示已提交題數與總題數並提示不可復原；下載檔名「原檔名_完成版.xlsx」；結果頁用「最快有效提交」，不用「正確」。

## 驗證與整合

Given A 第一、B 第二且另一題未答的活動，When 取消／確認結束、查結果與重複匯出，Then 取消不改 phase，確認後 winner 及順位同源、未答無假答案、原件不變；學生只在 ENDED 取得他組結果。

風險優先：只取 winner 的全部小題、未答維持原樣、賽前洩漏、CSV 公式注入、把速度當正確率、手機與 reduced motion。

任務依賴 gate 的展開見 [feature map](../feature-map.json)；它是待達成的前置清單，不是完成證明。跨 feature 以共享契約和 fixture 起步；同檔案不平行改，API／模型／三圖由指定整合者 review。全系統測試、人工驗收與交付任務只在 [共享 tasks](../_shared/tasks.md)。
