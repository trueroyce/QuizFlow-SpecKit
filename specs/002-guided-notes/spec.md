# 002-guided-notes｜Guided Notes 匯入與回填

狀態：Draft；產品測試 NOT_RUN；三張 CLI PNG 已產生並人工看圖（commit 9c80230、80fb068），G1 正式過關待 T010 審查。建議 feature branch 為 `002-guided-notes`，尚未建立，也未執行官方 specify。

## Clarifications

### Session 2026-11-06

第 1～4 題是**本線立場，待兩組核定並告知 OpenSpec 組**；核定前 `common/SHARED-LIMITS.md` 維持 PROPOSED，QF-S10 不得標通過。本輪 P0 走 xlsx 路線；原生 Sheets 相關事項延後至助教回覆 EXT-01／02，下方「Sheets前置驗證與完成門檻」的順序與本線差異待組長決定。

- Q: 上傳檔案和題數上限是否接受共同提案？ → A: 接受。檔案 ≤10 MiB、解壓後 ≤50 MiB、≤50 題、≤100 個答案格。（本線立場，待兩組核定並告知 OpenSpec 組）
- Q: 學習單含系統無法保留的物件（如圖片、圖表）時怎麼辦？ → A: 匯入時列出這些物件並警告，教師確認後才能繼續；匯出時若必要內容與格式核對失敗，就不產出完成版。（本線立場，待兩組核定並告知 OpenSpec 組）
- Q: 教師可以把已有內容的儲存格設為答案格嗎？ → A: 公式格與題目文字一律拒絕。佔位符文字（如（1）、（2））可被辨識為答案格，並在回填時覆寫；其他有文字的格子可以選，但要顯示「將被覆寫」並由教師確認。不把特定座標寫死為禁止目標。（本線立場，待兩組核定並告知 OpenSpec 組）
- Q: 教師人工校正可以改到什麼程度？ → A: 可以改答案格、新增漏掉的題目、刪除誤判的題目；用下拉選工作表再輸入 A1 位址，並預覽該格內容。完全辨識不到題號時，仍顯示匯入失敗。（本線立場，待兩組核定並告知 OpenSpec 組）
- Q: 本輪只做單題（P0），教師匯入題組範本時怎麼辦？ → A: 同一題辨識出多個答案格時，標為歧義並阻擋確認，提示「題組尚未支援」，絕不拆成多題。

**待確認：** （1）（2）究竟是答案格內的佔位符還是不可覆寫的小題標記，要等官方 `.xlsx` 放入 `tests/fixtures/workbooks/` 後，依真實檔案（含合併範圍）判定。使用者提供的題組範本 CSV 顯示它們位於「作答」欄（第 G 欄），但 `common/SHEETS-FEASIBILITY.md` §4 寫 G5/G6/G8/G9 是小題標記、不得覆寫；兩者不一致，待判定後處理，判定前不得以任一說法當成已確認事實。

## 使用者價值與範圍

教師能動態匯入、預覽與校正學習單；同一映射能將給定的勝出答案安全寫入原件副本。

包含來源快照、動態 mapping、回填 adapter、失敗處理與 P1 Sheets URL adapter。以共享契約的固定勝出 fixture 測回填，這裡不重新計算 winner。004 負責把真實活動結果接入 adapter，兩者不是循環依賴。URL 不獨立成只有一項任務的 feature。

Stories：US-010, US-011, US-012, US-013。共同故事全文與成功條件見 [產品概觀](../_shared/overview.md)。

## 驗收情境

Given 官方單題、P1 題組及移位／多表 fixture，When 匯入、校正、確認，再以指定的 ENDED 勝出資料回填，Then 題數／答案格正確、衝突擋下、xlsx原件 hash／native原件與frozen snapshot指紋不變且全部tabs非目標內容保留。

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

## Sheets前置驗證與完成門檻

工程次序為T076文件／唯讀盤點→通過三圖CLI PNG、人工看圖及G2→T077真實Sheets fixture spike→T065 P1 URL整合。T065仍保留F002_P0前置；未將URL UI升為P0，未改47FR或DEC-010。詳細協定只維護於[共同Sheets計畫](../../common/SHEETS-FEASIBILITY.md)、[共享模型](../_shared/data-model.md)與[API契約](../_shared/contracts/api-contract.md)。

完整原生workbook先copy成frozen snapshot，再以同一snapshot產completed copy；禁止寫原件／snapshot，copy後sheetId必須核對。固定winner fixture只能驗adapter；GS-F08須T066/T071完成教師與至少兩組的真產品E2E及實際完成副本比對。GS-F01～08皆NOT_RUN，新的OAuth／服務帳號／token保存／持續存取未授權且現階段不做；xlsx與EXT-01/02保留。
