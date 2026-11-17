# Tasks: 010-export-details（BF-02、BF-06）

**Input**: [spec.md](spec.md)、[plan.md](plan.md)。

## Phase 1：Diagram First

- [X] T160 [BF-02] [BF-06]（依賴：T159。）更新 `diagrams/component.puml`（ExportService：正確性模式 CSV 欄位、export preview 與完成版同一 write set），重新產生 PNG 並記入 `diagram-render-log.md`。

## Phase 2：User Story 1 — 全部有效提交明細（BF-02）

- [X] T161 [BF-02]（依賴：T160。）新增 `backend/tests/integration/test_export_details.py` 並確認紅燈：速度模式 A 先 B 後 → 完成版只回填 A、CSV 有 A 第 1 與 B 第 2、表頭與加分前相同；正確性模式題組 ⑤ 例 → CSV 四列含 A 被判錯的 (2)、判定與本小題勝出欄正確。
- [X] T162 [BF-02]（依賴：T161。）實作 `csv_export` 正確性模式表頭與列，使 T161 轉綠且既有 CSV 測試全過。

## Phase 3：User Story 2 — 匯出前統計（BF-06）

- [X] T163 [BF-06]（依賴：T162。）在 `test_export_details.py` 新增案例並確認紅燈：題組兩小題一個有勝出 → 回填 1 格、1 小題無勝出、題組算有人提交；全錯算有人提交無勝出；無提交題數；速度與正確性模式都核對「預估回填格數 = 完成版 written_cells 數 = CSV 勝出列數」、CSV 筆數 = CSV 資料列數。
- [X] T164 [BF-06]（依賴：T163。）實作 `export.preview` 與 `GET /export-preview`，使 T163 轉綠。
- [X] T165 [BF-06]（依賴：T164。）新增 `frontend/tests/export-details.test.tsx` 並確認紅燈：匯出區有「匯出前統計」、打開才讀取、顯示來源範本、預計回填格數、題數與答案格數、無人提交與無勝出數、CSV 筆數；不出現確認視窗。實作 `ExportPanel` 預估使其轉綠且前端全部測試通過。

## Dependencies

T160 → T161 → T162 → T163 → T164 → T165。
