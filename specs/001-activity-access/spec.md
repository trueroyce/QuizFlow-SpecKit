# 001-activity-access｜活動與安全加入

狀態：Draft；產品測試 NOT_RUN；三張 CLI PNG 已產生並人工看圖（commit 9c80230、80fb068），G1 由使用者以 SpecKit 組代表身分先行核准（2026-11-06），組長於 PR review 複核。建議 feature branch 為 `001-activity-access`，尚未建立，也未執行官方 specify。

## Clarifications

### Session 2026-11-06

第 1～4 題是**本線立場，待兩組代表核定 SHARED-LIMITS**；核定前 `common/SHARED-LIMITS.md` 維持 PROPOSED，QF-S10 不得標通過。

- Q: 一個活動允許幾組？ → A: 2～20 組的整數。（本線立場，待兩組代表核定 SHARED-LIMITS）
- Q: 組別密碼用什麼字元，要不要分大小寫？ → A: 12 碼隨機，只用大寫英文和數字，排除 `0 O 1 I L`；輸入時自動轉大寫並去掉前後空白。（本線立場，待兩組代表核定 SHARED-LIMITS）
- Q: 活動碼用什麼格式？ → A: 6 碼，字集和輸入規則與組別密碼相同，由系統隨機產生且不重複。（本線立場，待兩組代表核定 SHARED-LIMITS）
- Q: 工作階段期限和加入失敗限制是否接受現有提案？ → A: 接受。工作階段閒置 8 小時失效、最長 24 小時；同一組合（活動碼＋組別＋來源）60 秒內失敗 10 次後，暫停加入至 60 秒屆滿。（本線立場，待兩組代表核定 SHARED-LIMITS）
- Q: 本機演示要幾個教師身分？ → A: 一個教師、一組管理密碼，帳號設定放在 repo 外；擁有者檢查照做，「其他教師的活動」用測試資料驗證。

使用者已接受的預設：依 CURRENT-FRD 學生流程，以活動碼查詢組別清單後選組，再驗證密碼；組別名稱自動為「第 N 組」，教師不自訂。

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

## 教師端 v2 呈現增量對齊（2026-11-15）

本段只是對齊說明，不是另一份規格。

**主文件：** 教師登入卡片與活動入口（建立活動、開啟既有活動）的呈現補充，寫在 [003 spec](../003-live-quiz/spec.md) 檔尾「教師端 v2 呈現增量」的 TV2-02、TV2-03、TV2-04、TV2-13。之所以集中在 003，是因為教師流程的呈現增量（UI-003、SIG-003）都在那裡；由 `/speckit-specify` 產生，args 存於外部證據 `teacher-implementation-14/14a-specify-args.txt`。

**本 feature 不變的部分：** FR 所有權、Clarifications 第 1～5 題、教師授權與活動建立的伺服器規則（組數 2～20、活動碼、單一教師身分、擁有者檢查）、請求與回應，全部不變；不新增 FR，也不新增任務到本檔的 tasks。

**本 feature 相關的呈現改動：**
- 登入改成單一焦點卡片；
- 未選活動時有獨立的活動入口頁；
- 活動清單按鈕的可存取名稱逐字不變；
- 截圖遮罩活動碼與密碼。
