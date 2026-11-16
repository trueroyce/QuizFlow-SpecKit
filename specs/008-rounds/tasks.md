# Tasks: 008-rounds（BF-08，含 BF-09 跨輪隔離）

**Input**: [spec.md](spec.md)、[plan.md](plan.md)。
**Tests**: 先寫失敗測試並確認紅燈；既有測試必須全過。

## Phase 1：Diagram First

- [X] T139 [BF-08]（依賴：T138。）更新 `diagrams/class.puml`（Round、current_round、round_number）與 `diagrams/sequence.puml`（準備／開始下一輪、舊頁拒絕），重新產生 PNG 並記入 `diagram-render-log.md`。依使用者 2026-11-17 指示，人工看圖延到隔天。

## Phase 2：資料模型與遷移（US1～US3 共同基礎）

- [X] T140 [BF-08]（依賴：T139。）新增 `backend/tests/integration/test_rounds.py` 的遷移與約束案例並確認紅燈：升級後既有活動有第 1 輪且 current_round=1；提交的輪次與其映射版本輪次不符時資料庫拒絕。
- [X] T141 [BF-08]（依賴：T140。）實作 migration `0009_rounds`、`models.Round` 與輪次欄位、`rounds.ensure_round` 與建立活動時建立第 1 輪，使 T140 轉綠且既有後端測試全過。

## Phase 3：User Story 1＋2 — 準備與開始下一輪（BF-08）

- [X] T142 [BF-08]（依賴：T141。）在 `test_rounds.py` 新增流程案例並確認紅燈：未結束不可準備；準備後學生快照與結果仍是第 1 輪（逐欄位相同）、新學生不可加入；準備中的輪可匯入／確認、第 1 輪映射不變；開始下一輪後學生原工作階段讀到第 2 輪並可提交；舊頁（第 1 輪映射版本）的新請求被拒且無新提交、無序號；舊請求編號重送回覆第 1 輪原收據；同時只能一個準備中的輪。
- [X] T143 [BF-08]（依賴：T142。）實作 `rounds.py`（editable_round、prepare_next、round_info）、`mapping` 可編輯輪與開始下一輪、`submission` 寫入輪次、`POST /rounds`、教師／學生／投影快照的 `round`，使 T142 轉綠。

## Phase 4：User Story 3 — 各輪獨立結果與匯出（BF-08、BF-09）

- [X] T144 [BF-08] [BF-09]（依賴：T143。）在 `test_rounds.py` 新增案例並確認紅燈：兩輪各自結果只含該輪提交；第 1 輪完成版在第 2 輪匯出前後的儲存格內容相同（xlsx 壓縮檔內含時間戳，不能比位元組）、兩輪匯出不互相覆蓋；`results.csv?round=1` 與 `?round=2` 各自內容；第 2 輪草稿編輯時第 1 輪映射與結果不變；不存在或尚未結束的輪不可匯出；沒有跨輪總榜欄位。
- [X] T145 [BF-08] [BF-09]（依賴：T144。）實作 `export` 依輪次的結果／CSV／完成版與 API `round` 參數，使 T144 轉綠且既有後端測試全過。

## Phase 5：User Story 4 — 模式沿用（BF-08）

- [X] T146 [BF-08]（依賴：T143。）在 `test_rounds.py` 新增案例並確認紅燈：新輪的 mode 沿用上一輪；（模式設定 API 由 009 提供）。實作 `prepare_next` 沿用規則使其轉綠。（本案例與 T142 同時寫成並同時確認紅燈。）

## Phase 6：前端

- [X] T147 [BF-08]（依賴：T145,T146。）新增 `frontend/tests/rounds.test.tsx` 並確認紅燈：結束後監看區有「準備下一輪」並送出 POST；快照回報準備中的輪（onRound）；過去的輪可選擇查看並以 `?round=` 讀取結果、以 `round` 匯出；學生頁顯示第 N 輪。**converge 缺口：**教師端「第 N 輪準備中」畫面與學生「未送出文字只列目前輪」沒有自動測試，列入手動驗收。
- [X] T148 [BF-08]（依賴：T147。）實作 `Monitor`、`TeacherPage.ActivityPanel`、`Results`／`ExportPanel` 的 `round`、`RoundHistory`、`StudentPage`，使 T147 轉綠且前端全部測試通過。

## Dependencies

T139 → T140 → T141 → T142 → T143 → T144 → T145；T143 → T146；T145＋T146 → T147 → T148。
