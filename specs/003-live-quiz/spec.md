# 003-live-quiz｜即時搶答與課堂流程

狀態：Draft；產品測試 NOT_RUN；三張 CLI PNG 已產生並人工看圖（commit 9c80230、80fb068），G1 由使用者以 SpecKit 組代表身分先行核准（2026-11-06），組長於 PR review 複核。建議 feature branch 為 `003-live-quiz`，尚未建立，也未執行官方 specify。

## Clarifications

### Session 2026-11-06

第 1～5 題是**本線立場，待兩組核定並告知 OpenSpec 組**；核定前 `common/SHARED-LIMITS.md` 維持 PROPOSED，QF-S10 不得標通過。

- Q: 答案長度和同步速度是否接受共同提案？ → A: 接受。每個答案 1～2000 個 Unicode code points，本機同步目標 p95 ≤2 秒。（本線立場，待兩組核定並告知 OpenSpec 組）
- Q: 學生作答時，要看到題目文字還是只看到題號？ → A: P0 只顯示題號，同號跨工作表時加上工作表名稱；學生對照教師發的 Guided Notes 作答。（本線立場，待兩組核定並告知 OpenSpec 組）
- Q: 學生按「送出」前要不要多一個確認步驟？ → A: 不要，按一次就送出；送出中按鈕停用並顯示傳送狀態；答案輸入框按 Enter 只換行，不會送出。（本線立場，待兩組核定並告知 OpenSpec 組）
- Q: A2 正在打字時，同組 A1 先送出成功，A2 的畫面怎麼處理？ → A: 該題轉為唯讀並顯示本組已接受的答案，提示「組員已送出」；A2 未送出的草稿在提示裡保留可複製，但不能再送出。（本線立場，待兩組核定並告知 OpenSpec 組）
- Q: 活動開始前（WAITING），學生要看到題號嗎？ → A: 不顯示，只顯示等候畫面和所屬組別；題目列表等 ACTIVE 才提供，API 也不回傳。（本線立場，待兩組核定並告知 OpenSpec 組；API 契約修改留到 /speckit-plan）

使用者已接受的預設：FR-M05-02 的「同步狀態」指活動階段、連線狀態和最後更新時間。

## 使用者價值與範圍

教師開始與監控，學生手機選題、首次有效提交與重連；權威排序、狀態與賽中保密保持一致。

將提交、同步、教師監控與學生作答放同一完整業務流程；不按前後端或畫面硬拆。先做核心提交，再同步和 UI。M05-04 的結束確認＋結果匯出，以及 M06-05 的結束揭曉歸 004，避免兩個 feature 互等完整驗收。T038 在這裡驗證 end 的後端交易。

Stories：US-001, US-002, US-003, US-005, US-008, US-014, US-015, US-016, US-017, US-018, US-019。共同故事全文與成功條件見 [產品概觀](../_shared/overview.md)。

## 驗收情境

Given 已授權 A1/A2/B1 與確認映射，When 同組、跨組及 submit/end 競態、遺失回覆和重連發生，Then 每組每題最多一筆、順位唯一、結束後無新增，學生在 WAITING/ACTIVE 永遠看不到他組資訊。

主要失敗情境：同組競態、跨組續答、非法答案占位、requestId 衝突、ENDED replay、慢回應覆蓋、global counter/ETag 洩漏、題組非原子。

精確逐條步驟／期待結果以 [共同驗收](../../common/ACCEPTANCE.md) 的同號 QF 為準；先跑隔離 fixture，再跑整合流程，不能把 fixture 通過當整個產品完成。結果只用 NOT_RUN／PASS／FAIL／BLOCKED。

## 本 feature 的 FR 所有權

以下只列 ID；唯一規範正文在 [CURRENT-FRD v1.3](../../common/CURRENT-FRD.md)，不可另改一份。所有 FR 對應任務、測試與故事見 [追溯表](../../docs/traceability.md)。

- FR-M03-01
- FR-M03-02
- FR-M03-03
- FR-M03-04
- FR-M03-05
- FR-M03-06
- FR-M03-07
- FR-M04-01
- FR-M04-02
- FR-M04-03
- FR-M04-04
- FR-M04-05
- FR-M05-01
- FR-M05-02
- FR-M05-03
- FR-M05-05
- FR-M06-01
- FR-M06-02
- FR-M06-03
- FR-M06-04

## 前置與完成條件

前置 feature：001-activity-access, 002-guided-notes。確切依賴與階段 gate 以 [feature-map.json](../feature-map.json) 和 [tasks](tasks.md) 為準。

本 feature 任務：T031, T032, T033, T034, T035, T036, T037, T038, T039, T040, T041, T042, T043, T044, T045, T046, T047, T048, T050, T051, T052, T053, T054, T055。先讀 [plan](plan.md) 的共享契約章節，僅擴讀必要上下文。

Done：範圍內 QF 有實測證據，必要人工檢查完成，三圖與程式一致，雙組同一範圍。P1 未啟用維持 NOT_RUN 並寫原因，不能標 PASS。共同基線、10 個 DEC 與 P1 若要改，須兩組同步處理。
