# 004-results-export｜結算、結果與報表

狀態：Draft；產品測試 NOT_RUN；三張 CLI PNG 已產生並人工看圖（commit 9c80230、80fb068），G1 由使用者以 SpecKit 組代表身分先行核准（2026-11-06），組長於 PR review 複核。建議 feature branch 為 `004-results-export`，尚未建立，也未執行官方 specify。

## Clarifications

### Session 2026-11-06

第 1～4 題是**本線立場，待兩組核定並告知 OpenSpec 組**。本輪 P0 走 xlsx 路線；CSV、組別摘要、揭曉動畫（P1）與原生 Sheets 匯出延後。

- Q: 答案太長、儲存格放不下時，要調整列高或自動換行嗎？ → A: 不調整，只寫入完整文字，版面維持原樣；完整內容可在結果頁和點選儲存格時看到。（本線立場，待兩組核定並告知 OpenSpec 組）
- Q: 學習單裡有圖片等已知會遺失的物件時，完成版怎麼提供？ → A: 必要內容與格式核對通過就讓教師下載，並在下載處標示「以下物件未保留」和清單；必要內容核對失敗則不提供檔案。（本線立場，待兩組核定並告知 OpenSpec 組）
- Q: 整場活動沒有任何有效提交時，可以匯出完成版嗎？ → A: 可以，提示「本次沒有勝出答案，內容與原學習單相同」，答案格全部維持原樣。（本線立場，待兩組核定並告知 OpenSpec 組）
- Q: 活動結束時，學生畫面如何切換？ → A: 下一次輪詢偵測到 ENDED 就自動切到結果頁並提示「活動已結束」；正在輸入但未送出的文字在提示裡保留可複製，並標明未送出、不計入。（本線立場，待兩組核定並告知 OpenSpec 組）

使用者已接受的預設：下載檔名為「原檔名_完成版.xlsx」；結束確認框顯示已有提交的題數和總題數，並提示不可復原；結果頁用「最快有效提交」，不用「正確」。

## 使用者價值與範圍

教師確認結束後取得真實順位、原題完成版與報表，學生在 ENDED 後看到手機友善的結果。

使用 003 的有效提交與 end 交易，呼叫 002 的工作簿 writer，不重作排序或映射。P0 包括可讀結果與完成版；CSV、組別摘要、可略過揭曉是共同 P1，不因結構重整刪掉。

Stories：US-012, US-013, US-017, US-018, US-019, US-020, US-021, US-022, US-023。共同故事全文與成功條件見 [產品概觀](../_shared/overview.md)。

## 驗收情境

Given A 第一、B 第二且另一題未答的活動，When 取消／確認結束、查結果與重複匯出，Then 取消不改 phase，確認後 winner 及順位同源、未答無假答案、原件不變；學生只在 ENDED 取得他組結果。

主要失敗情境：只取 winner 的全部小題、未答維持原樣、賽前洩漏、CSV 公式注入、把速度當正確率、手機與 reduced motion。

精確逐條步驟／期待結果以 [共同驗收](../../common/ACCEPTANCE.md) 的同號 QF 為準；先跑隔離 fixture，再跑整合流程，不能把 fixture 通過當整個產品完成。結果只用 NOT_RUN／PASS／FAIL／BLOCKED。

## 本 feature 的 FR 所有權

以下只列 ID；唯一規範正文在 [CURRENT-FRD v1.3](../../common/CURRENT-FRD.md)，不可另改一份。所有 FR 對應任務、測試與故事見 [追溯表](../../docs/traceability.md)。

- FR-M05-04
- FR-M06-05
- FR-M07-01
- FR-M07-02
- FR-M07-03
- FR-M07-04
- FR-M07-05
- FR-M07-06
- FR-M07-07

## 前置與完成條件

前置 feature：001-activity-access, 002-guided-notes, 003-live-quiz。確切依賴與階段 gate 以 [feature-map.json](../feature-map.json) 和 [tasks](tasks.md) 為準。

本 feature 任務：T049, T056, T057, T058, T059, T060, T061, T062, T063, T064。先讀 [plan](plan.md) 的共享契約章節，僅擴讀必要上下文。

Done：範圍內 QF 有實測證據，必要人工檢查完成，三圖與程式一致，雙組同一範圍。P1 未啟用維持 NOT_RUN 並寫原因，不能標 PASS。共同基線、10 個 DEC 與 P1 若要改，須兩組同步處理。
