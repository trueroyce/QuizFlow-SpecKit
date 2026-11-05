# 001-activity-access｜活動與安全加入

狀態：Draft；產品測試 NOT_RUN；Diagram First BLOCKED。建議 feature branch 為 `001-activity-access`，尚未建立，也未執行官方 specify。

## 使用者價值與範圍

教師建立活動與恰好 N 組；學生以活動碼與組別密碼加入、恢復原組工作階段。

包含教師授權、組別密碼與成員 session；不處理動態匯入、作答交易或結果計算。加入與結束共用鎖的契約由共享設計定義，測試可使用 ENDED fixture，不必等完整搶答 UI。

Stories：US-004, US-006, US-007, US-008, US-009。共同故事全文與成功條件見 [產品概觀](../_shared/overview.md)。

## 驗收情境

Given 隔離的教師、A1/A2 同組與 B1 另一組，When 建立兩組並以正確、錯誤與跨活動憑證加入，Then 只有授權身分取得原組權限；ENDED 拒絕新身分，既有成員恢復不重設首答。

主要失敗情境：錯誤密碼、直接教師 API 越權、他活動憑證、hash 驗證期間發生 end、重登入不能重設提交。

精確逐條步驟／期待結果以 [共同驗收](../../common/ACCEPTANCE.md) 的同號 QF 為準；先跑隔離 fixture，再跑整合流程，不能把 fixture 通過當整個產品完成。結果只用 NOT_RUN／PASS／FAIL／BLOCKED。

## 本 feature 的 FR 所有權

以下只列 ID；唯一規範正文在 [CURRENT-FRD v1.3](../../common/CURRENT-FRD.md)，不可另改一份。所有 FR 對應任務、測試與故事見 [追溯表](../../docs/traceability.md)。

- FR-M01-01
- FR-M01-02
- FR-M01-03
- FR-M01-04
- FR-M01-05
- FR-M01-06
- FR-M01-07
- FR-M01-08

## 前置與完成條件

前置 feature：無其他產品 feature；先完成共享基礎。確切依賴與階段 gate 以 [feature-map.json](../feature-map.json) 和 [tasks](tasks.md) 為準。

本 feature 任務：T011, T012, T013, T014, T015, T016, T017, T018, T019。先讀 [plan](plan.md) 的共享契約章節，僅擴讀必要上下文。

Done：範圍內 QF 有實測證據，必要人工檢查完成，三圖與程式一致，雙組同一範圍。P1 未啟用維持 NOT_RUN 並寫原因，不能標 PASS。共同基線、10 個 DEC 與 P1 若要改，須兩組同步處理。
