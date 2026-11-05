# 002-guided-notes｜Guided Notes 匯入與回填

狀態：Draft；產品測試 NOT_RUN；Diagram First BLOCKED。建議 feature branch 為 `002-guided-notes`，尚未建立，也未執行官方 specify。

## 使用者價值與範圍

教師能動態匯入、預覽與校正學習單；同一映射能將給定的勝出答案安全寫入原件副本。

包含來源快照、動態 mapping、回填 adapter、失敗處理與 P1 Sheets URL adapter。以共享契約的固定勝出 fixture 測回填，這裡不重新計算 winner。004 負責把真實活動結果接入 adapter，兩者不是循環依賴。URL 不獨立成只有一項任務的 feature。

Stories：US-010, US-011, US-012, US-013。共同故事全文與成功條件見 [產品概觀](../_shared/overview.md)。

## 驗收情境

Given 官方單題、P1 題組及移位／多表 fixture，When 匯入、校正、確認，再以指定的 ENDED 勝出資料回填，Then 題數／答案格正確、衝突擋下、原件 hash 不變且非目標內容保留。

主要失敗情境：固定座標、合併格重疊、多表同號、來源遺失、round-trip 版面損壞、公式文字、SSRF、無權限 Sheets；EXT-01/02 未決。

精確逐條步驟／期待結果以 [共同驗收](../../common/ACCEPTANCE.md) 的同號 QF 為準；先跑隔離 fixture，再跑整合流程，不能把 fixture 通過當整個產品完成。結果只用 NOT_RUN／PASS／FAIL／BLOCKED。

## 本 feature 的 FR 所有權

以下只列 ID；唯一規範正文在 [CURRENT-FRD v1.3](../../common/CURRENT-FRD.md)，不可另改一份。所有 FR 對應任務、測試與故事見 [追溯表](../../docs/traceability.md)。

- FR-M02-01
- FR-M02-02
- FR-M02-03
- FR-M02-04
- FR-M02-05
- FR-M02-06
- FR-M02-07
- FR-M02-08
- FR-M02-09
- FR-M02-10

## 前置與完成條件

前置 feature：001-activity-access。確切依賴與階段 gate 以 [feature-map.json](../feature-map.json) 和 [tasks](tasks.md) 為準。

本 feature 任務：T020, T021, T022, T023, T024, T025, T026, T027, T028, T029, T030, T065。先讀 [plan](plan.md) 的共享契約章節，僅擴讀必要上下文。

Done：範圍內 QF 有實測證據，必要人工檢查完成，三圖與程式一致，雙組同一範圍。P1 未啟用維持 NOT_RUN 並寫原因，不能標 PASS。共同基線、10 個 DEC 與 P1 若要改，須兩組同步處理。
