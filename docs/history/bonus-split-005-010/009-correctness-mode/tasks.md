# Tasks: 009-correctness-mode（BF-05、BF-07）

**Input**: [spec.md](spec.md)、[plan.md](plan.md)。四個子功能各有測試與實作任務；⑤⑦ 原例必須是自動化測試。

## Phase 1：Diagram First

- [X] T149 [BF-05] [BF-07]（依賴：T148。）更新 `diagrams/class.puml`（AnswerJudgment、SubmissionAnswer 附註）與 `diagrams/sequence.puml`（判定／遞補／公布段、匯出附註改為「速度模式不混組；正確性模式逐小題」），重新產生 PNG 並記入 `diagram-render-log.md`。

## Phase 2：009a 開賽前選模式

- [X] T150 [BF-05] [009a]（依賴：T149。）新增 `backend/tests/integration/test_correctness.py` 的選模式案例並確認紅燈：預設 SPEED；等待中可改；開賽後 409；準備中的下一輪可改；未知模式 422。
- [X] T151 [BF-05] [009a]（依賴：T150。）實作 migration `0010_answer_judgments`、`PUT /mode`、`mapping.preview.mode`，使 T150 轉綠。

## Phase 3：009b 逐小題判定與遞補

- [X] T152 [BF-05] [009b]（依賴：T151。）在 `test_correctness.py` 寫 ⑤ 原例並確認紅燈：A 第 1 (1)對(2)錯、B 第 2 兩題對 → (1) A、(2) B 且完成版分別回填；A(2) 未判定 → (2) 未定；全錯 → 無勝出不回填；A、B 各 1 次勝出、無題組勝出；單題勝出 1 次；速度模式不可判定。
- [X] T153 [BF-05] [009b]（依賴：T152。）實作 `correctness.py`、`AnswerJudgment`、`PUT /judgments`、結果與摘要的正確性欄位、`_winner_writes` 逐小題寫入，使 T152 轉綠且既有測試全過。

## Phase 4：009c 公布與鎖定

- [X] T154 [BF-05] [009c]（依賴：T153。）在 `test_correctness.py` 新增案例並確認紅燈：有未定小題時公布 409 並列出；公布前學生結果 403、快照 `awaitingPublication`、投影「等待公布」、不含勝出或判定；公布前可改判；公布後改判 409；未公布不可匯出與準備下一輪。
- [X] T155 [BF-05] [009c]（依賴：T154。）實作 `POST /publish`、學生端與投影的等待公布、匯出與下一輪的公布前置條件，使 T154 轉綠。

## Phase 5：009d 按題回顧

- [X] T156 [BF-07] [009d]（依賴：T153。）在 `test_correctness.py` 寫 ⑦ 原例並確認紅燈：5 組交、判 2 組 → 只有分類數量、答對率 null；題組一小題全判完有答對率、另一小題 null；速度模式只有作答／未作答組數。
- [X] T157 [BF-07] [009d]（依賴：T156。）實作 `GET /review`，使 T156 轉綠。

## Phase 6：前端

- [X] T158 [BF-05] [BF-07]（依賴：T155,T157。）新增 `frontend/tests/correctness.test.tsx` 並確認紅燈：映射預覽有模式選擇並送出 PUT；教師結果頁在正確性模式顯示對／錯／未判按鈕與小題狀態、送出 PUT judgments、公布按鈕；學生在等待公布時看到「等待教師公布結果」；回顧表開啟後才讀取，速度模式不顯示答對率。
- [X] T159 [BF-05] [BF-07]（依賴：T158。）實作 `MappingPreview` 模式選擇、`Results` 判定與公布、`Review.tsx`、`StudentPage` 等待公布，使 T158 轉綠且前端全部測試通過。

## Dependencies

T149 → T150 → T151 → T152 → T153 → T154 → T155；T153 → T156 → T157；T155＋T157 → T158 → T159。
