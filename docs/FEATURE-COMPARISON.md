# QuizFlow 雙 Repo 功能對照

<!-- GENERATED: tools/update_feature_comparison.py. Do not edit report cells by hand. -->

這份表供兩組對齊功能、追蹤證據及撰寫期末報告。需求正文仍在 common/；本表由既有追溯與測試紀錄產生，不建立另一份手工狀態。

## 版本與閱讀方式

- 需求採 v1.3 schema；交接／工程修訂以 [固定來源 BASELINE][os-0ee0e90b8df1] 為準。
- OpenSpec 輸入：[d748da9d2de3d60b4015ab1428146d243dea4213](https://github.com/trueroyce/QuizFlow-OpenSpec/commit/d748da9d2de3d60b4015ab1428146d243dea4213)。
- Spec Kit 輸入：[6bb7042d0d90579683878d4994549300b61b04a9](https://github.com/trueroyce/QuizFlow-SpecKit/commit/6bb7042d0d90579683878d4994549300b61b04a9)。
- 上述是產生本報告的來源 commit，不是收錄本報告的輸出 commit；輸出版本以 Git 歷史為準。固定來源由 feature-comparison-sources.json 記錄。
- NOT_RUN＝未執行；PASS／FAIL＝ledger 記錄的實測結果；BLOCKED＝已記錄阻擋。缺少列顯示 MISSING 並列警告，不改造成 NOT_RUN 或 PASS。
- 文件、任務勾選、CLI、PNG、產品與人工驗收分開。兩邊 PASS 也要覆核相同 fixture、共同限制及業務結果，才可判定功能一致。
- OpenSpec capability 與 Spec Kit feature 分法不同，按 FR 對齊。共同 P1：題組、CSV、摘要、可略過揭曉、URL 匯入；URL 與 GS 不新增 FR。
- 競態比較唯一性、不可覆寫及結束屏障，不要求兩次獨立競態由同一組勝出。輸出工作簿比較語意與格式，不要求檔案位元組相同。
- 維護與重產步驟：[操作指南](FEATURE-COMPARISON-GUIDE.md)。

## 本次資料檢查

- Oracle 人工覆核提醒：23 筆補充案例 expected 文字不同，完整差異見下方專節；此處不自動判斷語意等價。
- 共同基線：八檔逐位元相同。
- FR：OpenSpec 47、Spec Kit 47；共同契約為 47 FR、62 QF、8 GS。
- Ledger：OpenSpec 93 例、Spec Kit 90 例；相同 ID 交集 70 例。補充測試拆法不同，不能用總數評比功能完成度。
- openspec ledger 狀態：NOT_RUN 93。
- speckit ledger 狀態：NOT_RUN 90。

### 警告

- 未偵測到結構／狀態／證據欄位矛盾。此結果只屬文件檢查，不是產品測試通過或證據內容已人工核實。

## 47 條 FR 對照

| FR／優先級 | 共同功能 | OpenSpec 定位 | Spec Kit 定位 | QF | OpenSpec 結果／證據 | Spec Kit 結果／證據 | 對齊結論 |
|---|---|---|---|---|---|---|---|
| FR-M01-01 / P0 | 教師建立活動，輸入組數 N，自動建立恰好 N 個組別與各組獨立密碼。 | [activity-identity][os-6a81efa1997d] / [build-quizflow-v1:2.1][os-3614ff94f6d3] | [001-activity-access][sk-b7837af56e7f] / [T012][sk-f858b83bad3a]；測試 T011 | QF-M01-01 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M01-02 / P0 | 學生必須提供活動碼與對應組別密碼才可加入該組。 | [activity-identity][os-6a81efa1997d] / [build-quizflow-v1:2.2][os-3614ff94f6d3] | [001-activity-access][sk-b7837af56e7f] / [T013][sk-f858b83bad3a]；測試 T011 | QF-M01-02 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M01-03 / P0 | 每名學生有其成員工作階段，同組可以多裝置；後端以經驗證身份決定組別，不接受前端任意修改組別。 | [activity-identity][os-6a81efa1997d] / [build-quizflow-v1:2.3][os-3614ff94f6d3] | [001-activity-access][sk-b7837af56e7f] / [T014][sk-f858b83bad3a]；測試 T011 | QF-M01-03 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M01-04 / P0 | 教師操作以獨立的教師授權保護；學生身分或組別密碼不能操作開始、結束、完整提交查詢、匯出。 | [activity-identity][os-6a81efa1997d] / [build-quizflow-v1:2.4][os-3614ff94f6d3] | [001-activity-access][sk-b7837af56e7f] / [T015][sk-f858b83bad3a]；測試 T011 | QF-M01-04 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M01-05 / P0 | 組別密碼不得向其他組暴露或寫入程式、repo、日誌；建議伺服器端安全驗證、失敗次數限制。 | [activity-identity][os-6a81efa1997d] / [build-quizflow-v1:2.5][os-3614ff94f6d3] | [001-activity-access][sk-b7837af56e7f] / [T016][sk-f858b83bad3a]；測試 T011 | QF-M01-05 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M01-06 / P0 | 學生重新整理、暫時離線後恢復同一組工作階段；重新驗證不得重新取得已提交題目的首次提交權。 | [activity-identity][os-6a81efa1997d] / [build-quizflow-v1:2.3][os-3614ff94f6d3] | [001-activity-access][sk-b7837af56e7f] / [T017][sk-f858b83bad3a]；測試 T011 | QF-M01-06 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M01-07 / P0 | 允許 ACTIVE 期間使用正確憑證加入既有組別；已存在的該組提交狀態不改變。ENDED 不再開放新增作答身份。 | [activity-identity][os-6a81efa1997d] / [build-quizflow-v1:2.3][os-3614ff94f6d3] | [001-activity-access][sk-b7837af56e7f] / [T018][sk-f858b83bad3a]；測試 T011 | QF-M01-07 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M01-08 / P0 | 活動碼無效、密碼錯誤、服務暫時不可用時顯示明確錯誤，不暴露敏感驗證資訊。 | [activity-identity][os-6a81efa1997d] / [build-quizflow-v1:2.2][os-3614ff94f6d3] | [001-activity-access][sk-b7837af56e7f] / [T019][sk-f858b83bad3a]；測試 T011 | QF-M01-08 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M02-01 / P0 | Guided Notes 原始來源為 Google Sheets；P0 單題官方範本為 6 題／6 格；啟用共同 P1 題組功能時，題組＋單題範本須為 4 題／6 格。 | [guided-notes][os-0c798d3aca9b] / [build-quizflow-v1:3.1][os-3614ff94f6d3] | [002-guided-notes][sk-0f212432c294] / [T021][sk-515dadb0c2ff]；測試 T020 | QF-M02-01 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M02-02 / P0 | 題數與原學習單題號一致；不強制匯入題目敘述，允許只顯示題號。 | [guided-notes][os-0c798d3aca9b] / [build-quizflow-v1:3.1][os-3614ff94f6d3] | [002-guided-notes][sk-0f212432c294] / [T022][sk-515dadb0c2ff]；測試 T020 | QF-M02-02 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M02-03 / P0 | 動態讀取儲存格、合併區間、題號與候選答案格關係；不得以固定列欄或範本座標作解析與匯出通用邏輯。 | [guided-notes][os-0c798d3aca9b] / [build-quizflow-v1:3.2][os-3614ff94f6d3] | [002-guided-notes][sk-0f212432c294] / [T023][sk-515dadb0c2ff]；測試 T020 | QF-M02-03 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M02-04 / P0 | 題號與小題用穩定邏輯 ID；保存來源工作表及答案格位置映射（含合併區間處理）。 | [guided-notes][os-0c798d3aca9b] / [build-quizflow-v1:3.2][os-3614ff94f6d3] | [002-guided-notes][sk-0f212432c294] / [T024][sk-515dadb0c2ff]；測試 T020 | QF-M02-04 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M02-05 / P0 | 顯示解析預覽、無法辨識警告、候選映射；教師可人工校正。 | [guided-notes][os-0c798d3aca9b] / [build-quizflow-v1:3.3][os-3614ff94f6d3] | [002-guided-notes][sk-0f212432c294] / [T025][sk-515dadb0c2ff]；測試 T020 | QF-M02-05 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M02-06 / P0 | 映射缺漏、超出工作表範圍、非允許寫入目標或多題意外共用相同位置時不得確認／開賽。 | [guided-notes][os-0c798d3aca9b] / [build-quizflow-v1:3.3][os-3614ff94f6d3] | [002-guided-notes][sk-0f212432c294] / [T026][sk-515dadb0c2ff]；測試 T020 | QF-M02-06 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M02-07 / P0 | 教師確認映射後本活動使用該版本；活動 ACTIVE 後不得任意換映射影響已提交資料。 | [guided-notes][os-0c798d3aca9b] / [build-quizflow-v1:3.4][os-3614ff94f6d3] | [002-guided-notes][sk-0f212432c294] / [T027][sk-515dadb0c2ff]；測試 T020 | QF-M02-07 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M02-08 / P0 | 結束後只將每題最快有效提交答案寫入對應原題答案格；無有效提交者保持空白／原樣。 | [guided-notes][os-0c798d3aca9b] / [build-quizflow-v1:5.1][os-3614ff94f6d3] | [002-guided-notes][sk-0f212432c294] / [T028][sk-515dadb0c2ff]；測試 T020 | QF-M02-08 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M02-09 / P0 | 原始來源保持不變，另輸出包含原本學習單題目、格式與完成答案的副本，不能以全新摘要表冒充原學習單。 | [guided-notes][os-0c798d3aca9b] / [build-quizflow-v1:5.1][os-3614ff94f6d3] | [002-guided-notes][sk-0f212432c294] / [T029][sk-515dadb0c2ff]；測試 T020 | QF-M02-09 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M02-10 / P0 | 解析與匯出失敗時提供可理解的錯誤，不宣告成功或產生靜默錯位資料。 | [guided-notes][os-0c798d3aca9b] / [build-quizflow-v1:3.5][os-3614ff94f6d3] | [002-guided-notes][sk-0f212432c294] / [T030][sk-515dadb0c2ff]；測試 T020 | QF-M02-10 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M03-01 / P0 | 開始後全部題號同時可選；每題獨立有效提交序列。 | [answer-racing][os-197c3f3bc589] / [build-quizflow-v1:4.1][os-3614ff94f6d3] | [003-live-quiz][sk-ec297b0ef71c] / [T032][sk-8360907a8b2d]；測試 T031 | QF-M03-01 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M03-02 / P0 | 提交檢查活動 ACTIVE、身分正確、該組尚未有效提交本題、答案非空白。 | [answer-racing][os-197c3f3bc589] / [build-quizflow-v1:4.1][os-3614ff94f6d3] | [003-live-quiz][sk-ec297b0ef71c] / [T033][sk-8360907a8b2d]；測試 T031 | QF-M03-02 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M03-03 / P1 | 題組（P1）須所有小題完整才形成一筆不可拆分的有效提交。 | [answer-racing][os-197c3f3bc589] / [build-quizflow-v1:7.1][os-3614ff94f6d3] | [003-live-quiz][sk-ec297b0ef71c] / [T034][sk-8360907a8b2d]；測試 T031 | QF-M03-03 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M03-04 / P0 | 對活動／題號／組別建立唯一有效提交約束，兩裝置競態下只接受一筆。 | [answer-racing][os-197c3f3bc589] / [build-quizflow-v1:4.2][os-3614ff94f6d3] | [003-live-quiz][sk-ec297b0ef71c] / [T035][sk-8360907a8b2d]；測試 T031 | QF-M03-04 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M03-05 / P0 | 依系統唯一權威順序記錄各題順位；最快者為勝出，其餘組別可以繼續提交並列後續順位。 | [answer-racing][os-197c3f3bc589] / [build-quizflow-v1:4.2][os-3614ff94f6d3] | [003-live-quiz][sk-ec297b0ef71c] / [T036][sk-8360907a8b2d]；測試 T031 | QF-M03-05 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M03-06 / P0 | 已成功提交不能覆寫；被拒絕的空白或非法請求不能占順位。 | [answer-racing][os-197c3f3bc589] / [build-quizflow-v1:4.2][os-3614ff94f6d3] | [003-live-quiz][sk-ec297b0ef71c] / [T037][sk-8360907a8b2d]；測試 T031 | QF-M03-06 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M03-07 / P0 | 結束事件後禁止新增有效提交；與並發提交應有明確的先後與交易處理。 | [answer-racing][os-197c3f3bc589] / [build-quizflow-v1:4.3][os-3614ff94f6d3] | [003-live-quiz][sk-ec297b0ef71c] / [T038][sk-8360907a8b2d]；測試 T031 | QF-M03-07 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M04-01 / P0 | 教師與學生端都能取得一致 WAITING／ACTIVE／ENDED。 | [activity-sync][os-3cc4e8e8a278] / [build-quizflow-v1:6.1][os-3614ff94f6d3] | [003-live-quiz][sk-ec297b0ef71c] / [T040][sk-8360907a8b2d]；測試 T039 | QF-M04-01 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M04-02 / P0 | 同組某成員成功提交後，其他裝置取得該組已提交狀態，不顯示他組資訊。 | [activity-sync][os-3cc4e8e8a278] / [build-quizflow-v1:6.1][os-3614ff94f6d3] | [003-live-quiz][sk-ec297b0ef71c] / [T041][sk-8360907a8b2d]；測試 T039 | QF-M04-02 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M04-03 / P0 | 離線時顯示「連線中斷／狀態未知」；未經伺服器確認不得宣稱已提交。 | [activity-sync][os-3cc4e8e8a278] / [build-quizflow-v1:6.2][os-3614ff94f6d3] | [003-live-quiz][sk-ec297b0ef71c] / [T042][sk-8360907a8b2d]；測試 T039 | QF-M04-03 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M04-04 / P0 | 重新連線先同步伺服器狀態與本組答案；若送出回覆遺失，先查是否已被接受，再決定處理。 | [activity-sync][os-3cc4e8e8a278] / [build-quizflow-v1:6.2][os-3614ff94f6d3] | [003-live-quiz][sk-ec297b0ef71c] / [T043][sk-8360907a8b2d]；測試 T039 | QF-M04-04 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M04-05 / P0 | 結束後即使舊頁面顯示 ACTIVE，後端也必須拒絕提交。 | [activity-sync][os-3cc4e8e8a278] / [build-quizflow-v1:6.2][os-3614ff94f6d3] | [003-live-quiz][sk-ec297b0ef71c] / [T044][sk-8360907a8b2d]；測試 T039 | QF-M04-05 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M05-01 / P0 | 設定組數、分發加入資訊、匯入與確認 Guided Notes 映射。 | [teacher-console][os-8970f40fc52d] / [build-quizflow-v1:6.3][os-3614ff94f6d3] | [003-live-quiz][sk-ec297b0ef71c] / [T046][sk-8360907a8b2d]；測試 T045 | QF-M05-01 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M05-02 / P0 | 開賽前確認至少有有效題目與完整映射；開始後展示同步狀態。 | [teacher-console][os-8970f40fc52d] / [build-quizflow-v1:3.4][os-3614ff94f6d3] | [003-live-quiz][sk-ec297b0ef71c] / [T047][sk-8360907a8b2d]；測試 T045 | QF-M05-02 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M05-03 / P0 | 即時檢視全部組別的作答內容、每題提交數與順位。 | [teacher-console][os-8970f40fc52d] / [build-quizflow-v1:6.3][os-3614ff94f6d3] | [003-live-quiz][sk-ec297b0ef71c] / [T048][sk-8360907a8b2d]；測試 T045 | QF-M05-03 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M05-04 / P0 | 結束操作二次確認；結束後檢視結果與匯出。 | [teacher-console][os-8970f40fc52d] / [build-quizflow-v1:6.3][os-3614ff94f6d3] | [004-results-export][sk-26ba55cfa419] / [T049][sk-2cd93719cb4d]；測試 T045 | QF-M05-04 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M05-05 / P0 | 所有教師特權在後端實際驗證。 | [teacher-console][os-8970f40fc52d] / [build-quizflow-v1:2.4][os-3614ff94f6d3] | [003-live-quiz][sk-ec297b0ef71c] / [T050][sk-8360907a8b2d]；測試 T045 | QF-M05-05 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M06-01 / P0 | 活動碼＋組別密碼驗證；同組多人加入。 | [student-experience][os-1aa6f23c3190] / [build-quizflow-v1:2.3][os-3614ff94f6d3] | [003-live-quiz][sk-ec297b0ef71c] / [T052][sk-8360907a8b2d]；測試 T051 | QF-M06-01 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M06-02 / P0 | 開始後顯示全部可選題號；同組已提交者顯示唯讀或禁用狀態。 | [student-experience][os-1aa6f23c3190] / [build-quizflow-v1:6.4][os-3614ff94f6d3] | [003-live-quiz][sk-ec297b0ef71c] / [T053][sk-8360907a8b2d]；測試 T051 | QF-M06-02 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M06-03 / P0 | 送出前完整性驗證；狀態明確區分成功、重送拒絕、未開始、已結束、斷線與錯誤。 | [student-experience][os-1aa6f23c3190] / [build-quizflow-v1:6.4][os-3614ff94f6d3] | [003-live-quiz][sk-ec297b0ef71c] / [T054][sk-8360907a8b2d]；測試 T051 | QF-M06-03 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M06-04 / P0 | 結束前只可讀本組提交狀態與已公布活動階段；不得經 UI 或 API 看到其他組答案、進度或名次。 | [student-experience][os-1aa6f23c3190] / [build-quizflow-v1:6.1][os-3614ff94f6d3] | [003-live-quiz][sk-ec297b0ef71c] / [T055][sk-8360907a8b2d]；測試 T051 | QF-M06-04 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M06-05 / P0 | 結束後揭曉逐題勝出組別與答案，手機可用且動畫可略過。 | [student-experience][os-1aa6f23c3190] / [build-quizflow-v1:6.4][os-3614ff94f6d3] | [004-results-export][sk-26ba55cfa419] / [T056][sk-2cd93719cb4d]；測試 T051 | QF-M06-05 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M07-01 / P0 | 每題一名勝出組別（最快有效提交），其餘組別保留順位。 | [results-reporting][os-2e36598e4ee6] / [build-quizflow-v1:5.2][os-3614ff94f6d3] | [004-results-export][sk-26ba55cfa419] / [T058][sk-2cd93719cb4d]；測試 T057 | QF-M07-01 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M07-02 / P0 | 教師可查看完整歷程；學生只在 ENDED 後取得他組結果。 | [results-reporting][os-2e36598e4ee6] / [build-quizflow-v1:5.2][os-3614ff94f6d3] | [004-results-export][sk-26ba55cfa419] / [T059][sk-2cd93719cb4d]；測試 T057 | QF-M07-02 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M07-03 / P0 | 無人有效提交題目沒有勝出者；不填寫假答案。 | [results-reporting][os-2e36598e4ee6] / [build-quizflow-v1:5.2][os-3614ff94f6d3] | [004-results-export][sk-26ba55cfa419] / [T060][sk-2cd93719cb4d]；測試 T057 | QF-M07-03 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M07-04 / P0 | 依教師已確認映射輸出獨立完成版 Guided Notes，保留原內容與必要版面格式。 | [results-reporting][os-2e36598e4ee6] / [build-quizflow-v1:5.1][os-3614ff94f6d3] | [004-results-export][sk-26ba55cfa419] / [T061][sk-2cd93719cb4d]；測試 T057 | QF-M07-04 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M07-05 / P1 | CSV 匯出題號、小題、組別、答案、有效提交序號／順位及勝出標示，與畫面內容一致。 | [results-reporting][os-2e36598e4ee6] / [build-quizflow-v1:7.2][os-3614ff94f6d3] | [004-results-export][sk-26ba55cfa419] / [T062][sk-2cd93719cb4d]；測試 T057 | QF-M07-05 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M07-06 / P1 | 組別勝出題數、有效參與題數摘要，不能視為答對率。 | [results-reporting][os-2e36598e4ee6] / [build-quizflow-v1:7.3][os-3614ff94f6d3] | [004-results-export][sk-26ba55cfa419] / [T063][sk-2cd93719cb4d]；測試 T057 | QF-M07-06 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| FR-M07-07 / P1 | 簡潔的結算揭曉效果，不影響匯出或功能。 | [results-reporting][os-2e36598e4ee6] / [build-quizflow-v1:7.3][os-3614ff94f6d3] | [004-results-export][sk-26ba55cfa419] / [T064][sk-2cd93719cb4d]；測試 T057 | QF-M07-07 | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |

## 補充共同驗收：QF-S、QF-DEL 與 GS

連結指向各來源的正式驗收與追溯。QF-DEL02／03 分別由 OpenSpec／Spec Kit 提供工具流程證據，另一組是跨組查核，不要求複製另一框架產物。GS-F08 必須完整產品教師＋至少兩組 E2E，固定 winner spike 不能代替。

| 案例 | 共同驗收條件 | OpenSpec 追溯 | Spec Kit 任務 | OpenSpec 結果／證據 | Spec Kit 結果／證據 | 對齊結論 |
|---|---|---|---|---|---|---|
| GS-F01 | 以產品受控測試身分實際讀兩官方來源，核對來源選取、可讀／可複製／目的可寫權限與完整snapshot；保存時間、ID／去敏連結、支援限制。不以助理唯讀結果替代產品執行。 | [共同／工程追溯][os-7b284bcf37eb] | [T077][sk-12944bdc368c] | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| GS-F02 | 官方單題6/6、題組4/6及未知動態變體；保存人工expected mapping、實際mapping、merge anchor與衝突拒絕。不得覆寫題組小題標記，不拆題組成6題。 | [共同／工程追溯][os-7b284bcf37eb] | [T077, T065][sk-12944bdc368c] | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| GS-F03 | 從凍結snapshot另建完成版，只填合法winner目標、無提交不動；original與snapshot前後不變，三ID及寫入guard可證明；外部改未作答答案格亦須被來源指紋或完成版比較偵測，不得豁免。 | [共同／工程追溯][os-7b284bcf37eb] | [T077, T065][sk-12944bdc368c] | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| GS-F04 | 所有tabs、除本次實際寫入winner cells外的值與公式（含未作答答案格）、merges、行高列寬、字型／填色／邊框／對齊／必要版面與驗證逐項比較，驗收時實際在Google Sheets開啟人工覆核（不是每次匯出的runtime gate）；不支援物件明示或阻擋。 | [共同／工程追溯][os-7b284bcf37eb] | [T077, T065][sk-12944bdc368c] | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| GS-F05 | =1+1、+1、-1、@樣貌、前導零、Unicode、多行、長答案等以RAW／stringValue讀回為原文字串，無公式／HTML執行或型別轉換。 | [共同／工程追溯][os-7b284bcf37eb] | [T077, T065][sk-12944bdc368c] | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| GS-F06 | 來源不可讀／不可copy、輸出不可寫、授權撤銷／過期、403/404/429／逾時，均可理解失敗；無空表假成功、原件誤寫、公開或擴權。 | [共同／工程追溯][os-7b284bcf37eb] | [T077, T065][sk-12944bdc368c] | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| GS-F07 | 原件確認後變動、snapshot被改、mapping stale、copy成功但回覆遺失、write成功但回覆遺失；先查再重試，無錯位、重複成功輸出或unknown冒充verified。 | [共同／工程追溯][os-7b284bcf37eb] | [T077, T065][sk-12944bdc368c] | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| GS-F08 | 完整產品教師＋至少兩組學生，經匯入、預覽／校正、確認、真實作答、結束，到取得原生完成版並讀回；最終winner來自正式活動，不以固定fixture或手工寫入取代。題組產品分支依共同P1完成狀態如實記錄。 | [共同／工程追溯][os-7b284bcf37eb] | [T066, T071][sk-12944bdc368c] | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| QF-DEL01 | 兩個不同 Repo，記錄同一規格版本與選定 P1 範圍，逐條核對功能及驗收結果。 | [共同／工程追溯][os-7b284bcf37eb] | [T073][sk-12944bdc368c] | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| QF-DEL02 | 可定位 proposal、spec、design、tasks 與實作／測試對應。 | [共同／工程追溯][os-7b284bcf37eb] | [T073][sk-12944bdc368c] | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| QF-DEL03 | constitution 含附錄原則且 XX 已替換；specify 先產三種 .puml 與 CLI PNG，plan 依圖，實作後有圖文程式一致性紀錄。 | [共同／工程追溯][os-7b284bcf37eb] | [T002, T010, T072][sk-12944bdc368c] | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| QF-DEL04 | 每版影片 ≤5 分鐘，老師＋至少兩學生組別，示範匯入、作答、結束、結果與原題回填；影片連結可開。 | [共同／工程追溯][os-7b284bcf37eb] | [T074][sk-12944bdc368c] | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| QF-DEL05 | 確認課程時區與提交入口，於 11/30 00:00 前完成；不得用未知時區判定已準時。 | [共同／工程追溯][os-7b284bcf37eb] | [T075][sk-12944bdc368c] | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| QF-S01 | 空字串、空格、換行、定位字元答案均拒；含正常文字接受；保留有效答案內容。 | [共同／工程追溯][os-7b284bcf37eb] | [T031, T033, T037][sk-12944bdc368c] | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| QF-S02 | 無效請求後修正可再答；成功後重新驗證、換裝置或重送都不能覆寫。 | [共同／工程追溯][os-7b284bcf37eb] | [T017, T037, T043][sk-12944bdc368c] | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| QF-S03 | 題組勝出答案整組來自同一筆有效提交，不拼接不同組的最快小題。 | [共同／工程追溯][os-7b284bcf37eb] | [T034, T058, T061, T066][sk-12944bdc368c] | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| QF-S04 | ENDED 時既有成員可重連看結果，新訪客不能取得新作答身分。 | [共同／工程追溯][os-7b284bcf37eb] | [T018, T059, T067][sk-12944bdc368c] | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| QF-S05 | 不同工作表有重複題號時提示歧義；不能默認第一張表或只憑顯示題號覆蓋資料。 | [共同／工程追溯][os-7b284bcf37eb] | [T020, T024, T025][sk-12944bdc368c] | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| QF-S06 | 兩映射指向同一合併區間時阻擋；合法映射寫到該區左上主格。 | [共同／工程追溯][os-7b284bcf37eb] | [T024, T026, T028][sk-12944bdc368c] | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| QF-S07 | 不受支援格式、公式目標或非答案位置要明確拒絕／警告，不能靜默破壞。 | [共同／工程追溯][os-7b284bcf37eb] | [T026, T029, T030][sk-12944bdc368c] | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| QF-S08 | 答案包含 =1+1、+1、-1、@SUM(A1:A2)、HTML 標記 → 當文字顯示／匯出，不執行公式或 HTML。 | [共同／工程追溯][os-7b284bcf37eb] | [T054, T061, T062, T067][sk-12944bdc368c] | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| QF-S09 | 本機隔離工作階段呈現教師＋A/B 學生組，仍經真正後端權限檢查。 | [共同／工程追溯][os-7b284bcf37eb] | [T067, T071][sk-12944bdc368c] | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |
| QF-S10 | 兩組對組數、答案長度、檔案大小及工作階段限制採相同核定值，測邊界內／外並記錄。未定值前此項不得標通過。 | [共同／工程追溯][os-7b284bcf37eb] | [T008, T070][sk-12944bdc368c] | [NOT_RUN][os-e9a29c512992] | [NOT_RUN][sk-9736ac6479f7] | 尚未驗證功能一致 |

## 各組補充案例，全部保留

這些是各組不同的驗證拆分，不能默認一對一等價，也不能因另一組沒有同名 ID 就刪除。URL 的 QF-P1-URL01～03 與 SK-URL01～03 可先比較對應情境，仍需人工覆核 oracle。

### openspec

| 案例 | 結果／證據 | 原始驗收／追溯 |
|---|---|---|
| QF-H01 | [NOT_RUN][os-e9a29c512992] | [原始案例][os-a8f053047a14] |
| QF-H02 | [NOT_RUN][os-e9a29c512992] | [原始案例][os-a8f053047a14] |
| QF-H03 | [NOT_RUN][os-e9a29c512992] | [原始案例][os-a8f053047a14] |
| QF-H04 | [NOT_RUN][os-e9a29c512992] | [原始案例][os-a8f053047a14] |
| QF-H05 | [NOT_RUN][os-e9a29c512992] | [原始案例][os-a8f053047a14] |
| QF-H06 | [NOT_RUN][os-e9a29c512992] | [原始案例][os-a8f053047a14] |
| QF-H07 | [NOT_RUN][os-e9a29c512992] | [原始案例][os-a8f053047a14] |
| QF-H08 | [NOT_RUN][os-e9a29c512992] | [原始案例][os-a8f053047a14] |
| QF-H09 | [NOT_RUN][os-e9a29c512992] | [原始案例][os-a8f053047a14] |
| QF-H10 | [NOT_RUN][os-e9a29c512992] | [原始案例][os-a8f053047a14] |
| QF-H11 | [NOT_RUN][os-e9a29c512992] | [原始案例][os-a8f053047a14] |
| QF-H12 | [NOT_RUN][os-e9a29c512992] | [原始案例][os-a8f053047a14] |
| QF-H13 | [NOT_RUN][os-e9a29c512992] | [原始案例][os-a8f053047a14] |
| QF-H14 | [NOT_RUN][os-e9a29c512992] | [原始案例][os-a8f053047a14] |
| QF-H15 | [NOT_RUN][os-e9a29c512992] | [原始案例][os-a8f053047a14] |
| QF-H16 | [NOT_RUN][os-e9a29c512992] | [原始案例][os-a8f053047a14] |
| QF-H17 | [NOT_RUN][os-e9a29c512992] | [原始案例][os-a8f053047a14] |
| QF-H18 | [NOT_RUN][os-e9a29c512992] | [原始案例][os-a8f053047a14] |
| QF-H19 | [NOT_RUN][os-e9a29c512992] | [原始案例][os-a8f053047a14] |
| QF-H20 | [NOT_RUN][os-e9a29c512992] | [原始案例][os-a8f053047a14] |
| QF-P1-URL01 | [NOT_RUN][os-e9a29c512992] | [原始案例][os-5f77d9b61138] |
| QF-P1-URL02 | [NOT_RUN][os-e9a29c512992] | [原始案例][os-5f77d9b61138] |
| QF-P1-URL03 | [NOT_RUN][os-e9a29c512992] | [原始案例][os-5f77d9b61138] |
### speckit

| 案例 | 結果／證據 | 原始驗收／追溯 |
|---|---|---|
| SK-AUTH01 | [NOT_RUN][sk-9736ac6479f7] | [原始案例][sk-4d9d387653f0] |
| SK-FAIL01 | [NOT_RUN][sk-9736ac6479f7] | [原始案例][sk-4d9d387653f0] |
| SK-FAIL02 | [NOT_RUN][sk-9736ac6479f7] | [原始案例][sk-4d9d387653f0] |
| SK-FAIL03 | [NOT_RUN][sk-9736ac6479f7] | [原始案例][sk-4d9d387653f0] |
| SK-FAIL04 | [NOT_RUN][sk-9736ac6479f7] | [原始案例][sk-4d9d387653f0] |
| SK-FAIL05 | [NOT_RUN][sk-9736ac6479f7] | [原始案例][sk-4d9d387653f0] |
| SK-FMT01 | [NOT_RUN][sk-9736ac6479f7] | [原始案例][sk-4d9d387653f0] |
| SK-IDEM01 | [NOT_RUN][sk-9736ac6479f7] | [原始案例][sk-4d9d387653f0] |
| SK-PERF01 | [NOT_RUN][sk-9736ac6479f7] | [原始案例][sk-4d9d387653f0] |
| SK-PRIV01 | [NOT_RUN][sk-9736ac6479f7] | [原始案例][sk-4d9d387653f0] |
| SK-RACE01 | [NOT_RUN][sk-9736ac6479f7] | [原始案例][sk-4d9d387653f0] |
| SK-RACE02 | [NOT_RUN][sk-9736ac6479f7] | [原始案例][sk-4d9d387653f0] |
| SK-RACE03 | [NOT_RUN][sk-9736ac6479f7] | [原始案例][sk-4d9d387653f0] |
| SK-REC01 | [NOT_RUN][sk-9736ac6479f7] | [原始案例][sk-4d9d387653f0] |
| SK-REC02 | [NOT_RUN][sk-9736ac6479f7] | [原始案例][sk-4d9d387653f0] |
| SK-REC03 | [NOT_RUN][sk-9736ac6479f7] | [原始案例][sk-4d9d387653f0] |
| SK-URL01 | [NOT_RUN][sk-9736ac6479f7] | [原始案例][sk-4d9d387653f0] |
| SK-URL02 | [NOT_RUN][sk-9736ac6479f7] | [原始案例][sk-4d9d387653f0] |
| SK-URL03 | [NOT_RUN][sk-9736ac6479f7] | [原始案例][sk-4d9d387653f0] |
| SK-UX01 | [NOT_RUN][sk-9736ac6479f7] | [原始案例][sk-4d9d387653f0] |

## Oracle 文字差異：待人工覆核

共有 23 筆補充案例的 ledger expected 與共同驗收原文不同，以下逐筆保留原文。這包含文件指引及合理摘要，也可能包含矛盾；程式不判斷語意是否等價，不能因結構檢查無警告就認定 oracle 一致。這些提醒不自動改 PASS／FAIL，也不阻擋保留現有草稿。正式驗收前必須逐項對照完整共同條件。

| 組別／案例 | ledger 原 expected | 共同 oracle | 處理 |
|---|---|---|---|
| speckit/GS-F01 | 以產品受控測試身分讀兩官方來源，核對可讀／可copy／目的可寫權限與完整snapshot，記ID、全部tabs／merge及限制；不以助理唯讀盤點替代產品執行。 | 以產品受控測試身分實際讀兩官方來源，核對來源選取、可讀／可複製／目的可寫權限與完整snapshot；保存時間、ID／去敏連結、支援限制。不以助理唯讀結果替代產品執行。 | 文字不同，待人工覆核；不自動認定等價或相反 |
| speckit/GS-F02 | 實測單題6題6格、題組4題6格及移位／多tab動態變體；核對實際merge anchor，小題標記不覆寫，fixture座標不得寫死。 | 官方單題6/6、題組4/6及未知動態變體；保存人工expected mapping、實際mapping、merge anchor與衝突拒絕。不得覆寫題組小題標記，不拆題組成6題。 | 文字不同，待人工覆核；不自動認定等價或相反 |
| speckit/GS-F03 | 整份native原件copy為frozen snapshot，再由同一snapshot產completed copy；三ID分離，原件與snapshot均未被答案寫入。 | 從凍結snapshot另建完成版，只填合法winner目標、無提交不動；original與snapshot前後不變，三ID及寫入guard可證明；外部改未作答答案格亦須被來源指紋或完成版比較偵測，不得豁免。 | 文字不同，待人工覆核；不自動認定等價或相反 |
| speckit/GS-F04 | 讀回全部tabs，比對非目標值／公式／merge與必要格式；只改有winner的核准答案anchor，不能重建摘要表。 | 所有tabs、除本次實際寫入winner cells外的值與公式（含未作答答案格）、merges、行高列寬、字型／填色／邊框／對齊／必要版面與驗證逐項比較，驗收時實際在Google Sheets開啟人工覆核（不是每次匯出的runtime gate）；不支援物件明示或阻擋。 | 文字不同，待人工覆核；不自動認定等價或相反 |
| speckit/GS-F05 | RAW或stringValue及最小field mask保留公式前綴／apostrophe／TAB／空白／換行原文為文字，無公式執行或非目標格式覆寫。 | =1+1、+1、-1、@樣貌、前導零、Unicode、多行、長答案等以RAW／stringValue讀回為原文字串，無公式／HTML執行或型別轉換。 | 文字不同，待人工覆核；不自動認定等價或相反 |
| speckit/GS-F06 | 實測權限不足／撤銷／429／逾時；不擴權或假成功，遵retry-after且先查先前結果；UNKNOWN保留去敏證據。 | 來源不可讀／不可copy、輸出不可寫、授權撤銷／過期、403/404/429／逾時，均可理解失敗；無空表假成功、原件誤寫、公開或擴權。 | 文字不同，待人工覆核；不自動認定等價或相反 |
| speckit/GS-F07 | 來源後改不改frozen snapshot；copy/write非原子，timeout先查已知副本與寫入結果再安全接續，不盲重試／自動刪除。 | 原件確認後變動、snapshot被改、mapping stale、copy成功但回覆遺失、write成功但回覆遺失；先查再重試，無錯位、重複成功輸出或unknown冒充verified。 | 文字不同，待人工覆核；不自動認定等價或相反 |
| speckit/GS-F08 | 教師與至少兩組經真實產品匯入→校正確認→start→完整提交→end→結果→native completed copy讀回；真winner及全部parts一致，不以固定winner fixture取代E2E。 | 完整產品教師＋至少兩組學生，經匯入、預覽／校正、確認、真實作答、結束，到取得原生完成版並讀回；最終winner來自正式活動，不以固定fixture或手工寫入取代。題組產品分支依共同P1完成狀態如實記錄。 | 文字不同，待人工覆核；不自動認定等價或相反 |
| speckit/QF-DEL01 | See manual-acceptance.md / baseline/ACCEPTANCE.md | 兩個不同 Repo，記錄同一規格版本與選定 P1 範圍，逐條核對功能及驗收結果。 | 文字不同，待人工覆核；不自動認定等價或相反 |
| speckit/QF-DEL02 | See manual-acceptance.md / baseline/ACCEPTANCE.md | 可定位 proposal、spec、design、tasks 與實作／測試對應。 | 文字不同，待人工覆核；不自動認定等價或相反 |
| speckit/QF-DEL03 | See manual-acceptance.md / baseline/ACCEPTANCE.md | constitution 含附錄原則且 XX 已替換；specify 先產三種 .puml 與 CLI PNG，plan 依圖，實作後有圖文程式一致性紀錄。 | 文字不同，待人工覆核；不自動認定等價或相反 |
| speckit/QF-DEL04 | See manual-acceptance.md / baseline/ACCEPTANCE.md | 每版影片 ≤5 分鐘，老師＋至少兩學生組別，示範匯入、作答、結束、結果與原題回填；影片連結可開。 | 文字不同，待人工覆核；不自動認定等價或相反 |
| speckit/QF-DEL05 | See manual-acceptance.md / baseline/ACCEPTANCE.md | 確認課程時區與提交入口，於 11/30 00:00 前完成；不得用未知時區判定已準時。 | 文字不同，待人工覆核；不自動認定等價或相反 |
| speckit/QF-S01 | See manual-acceptance.md / baseline/ACCEPTANCE.md | 空字串、空格、換行、定位字元答案均拒；含正常文字接受；保留有效答案內容。 | 文字不同，待人工覆核；不自動認定等價或相反 |
| speckit/QF-S02 | See manual-acceptance.md / baseline/ACCEPTANCE.md | 無效請求後修正可再答；成功後重新驗證、換裝置或重送都不能覆寫。 | 文字不同，待人工覆核；不自動認定等價或相反 |
| speckit/QF-S03 | See manual-acceptance.md / baseline/ACCEPTANCE.md | 題組勝出答案整組來自同一筆有效提交，不拼接不同組的最快小題。 | 文字不同，待人工覆核；不自動認定等價或相反 |
| speckit/QF-S04 | See manual-acceptance.md / baseline/ACCEPTANCE.md | ENDED 時既有成員可重連看結果，新訪客不能取得新作答身分。 | 文字不同，待人工覆核；不自動認定等價或相反 |
| speckit/QF-S05 | See manual-acceptance.md / baseline/ACCEPTANCE.md | 不同工作表有重複題號時提示歧義；不能默認第一張表或只憑顯示題號覆蓋資料。 | 文字不同，待人工覆核；不自動認定等價或相反 |
| speckit/QF-S06 | See manual-acceptance.md / baseline/ACCEPTANCE.md | 兩映射指向同一合併區間時阻擋；合法映射寫到該區左上主格。 | 文字不同，待人工覆核；不自動認定等價或相反 |
| speckit/QF-S07 | See manual-acceptance.md / baseline/ACCEPTANCE.md | 不受支援格式、公式目標或非答案位置要明確拒絕／警告，不能靜默破壞。 | 文字不同，待人工覆核；不自動認定等價或相反 |
| speckit/QF-S08 | See manual-acceptance.md / baseline/ACCEPTANCE.md | 答案包含 =1+1、+1、-1、@SUM(A1:A2)、HTML 標記 → 當文字顯示／匯出，不執行公式或 HTML。 | 文字不同，待人工覆核；不自動認定等價或相反 |
| speckit/QF-S09 | See manual-acceptance.md / baseline/ACCEPTANCE.md | 本機隔離工作階段呈現教師＋A/B 學生組，仍經真正後端權限檢查。 | 文字不同，待人工覆核；不自動認定等價或相反 |
| speckit/QF-S10 | See manual-acceptance.md / baseline/ACCEPTANCE.md | 兩組對組數、答案長度、檔案大小及工作階段限制採相同核定值，測邊界內／外並記錄。未定值前此項不得標通過。 | 文字不同，待人工覆核；不自動認定等價或相反 |

## 共同來源 SHA-256

| 檔案 | OpenSpec | Spec Kit |
|---|---|---|
| common/ACCEPTANCE.md | 82137755583be6806cdbdc62b8d3e6b4e4f6ed25a4241f28532877364732f2f0 | 82137755583be6806cdbdc62b8d3e6b4e4f6ed25a4241f28532877364732f2f0 |
| common/BASELINE.md | 343156c83fa7cb2e99ee49559d736fba2a05de5311bb63d73b28a6c95c1fa12b | 343156c83fa7cb2e99ee49559d736fba2a05de5311bb63d73b28a6c95c1fa12b |
| common/CURRENT-FRD.md | 4ca516f8df41beb8d00c3e17fd9de2c7eda2b42987d2e6aa752b83f7a7f36a2c | 4ca516f8df41beb8d00c3e17fd9de2c7eda2b42987d2e6aa752b83f7a7f36a2c |
| common/DECISIONS.md | ab0ea4a7442240c1be33475de3174ce0295a5e35958adcee56ec229d4bb2946c | ab0ea4a7442240c1be33475de3174ce0295a5e35958adcee56ec229d4bb2946c |
| common/OPEN-GAPS.md | 6b47b9437373cd8b0af1c0f19705bcaa525c5eac361a90be1e86d822407fc738 | 6b47b9437373cd8b0af1c0f19705bcaa525c5eac361a90be1e86d822407fc738 |
| common/SHARED-LIMITS.md | 4ac5759665d82a930a9b756cb3e144958057041500aef8d1529197a146defbdd | 4ac5759665d82a930a9b756cb3e144958057041500aef8d1529197a146defbdd |
| common/SHEETS-FEASIBILITY.md | 52496b250b09a3565a0dcef577a16f28a08a5a40a8436cb0dabea31df3e9c016 | 52496b250b09a3565a0dcef577a16f28a08a5a40a8436cb0dabea31df3e9c016 |
| common/SOURCE-INDEX.md | b11b346812dc8ae0dce4bf58c777e580e1d74d80fed007578bfe650cc7dc2a7a | b11b346812dc8ae0dce4bf58c777e580e1d74d80fed007578bfe650cc7dc2a7a |

## 期末報告引用與維護

報告引用本表時，記錄上方兩個來源 commit、實際 Demo／驗收證據及尚未完成的項目。需求或共同限制改動先由兩組確認，再更新 common/ 與原追溯；只更新一邊不可宣稱已對齊。

修改產品或證據後先完成各組來源提交，再依操作指南重產並同步此表。保留失敗及重測紀錄，不把 expected 複製成 actual。共同限制核定、EXT-01／02／03、CLI、Spec Kit PNG／人工看圖與 Demo 仍以各自原始證據為準。

[os-0c798d3aca9b]: https://github.com/trueroyce/QuizFlow-OpenSpec/blob/d748da9d2de3d60b4015ab1428146d243dea4213/openspec/changes/build-quizflow-v1/specs/guided-notes/spec.md
[os-0ee0e90b8df1]: https://github.com/trueroyce/QuizFlow-OpenSpec/blob/d748da9d2de3d60b4015ab1428146d243dea4213/common/BASELINE.md
[os-197c3f3bc589]: https://github.com/trueroyce/QuizFlow-OpenSpec/blob/d748da9d2de3d60b4015ab1428146d243dea4213/openspec/changes/build-quizflow-v1/specs/answer-racing/spec.md
[os-1aa6f23c3190]: https://github.com/trueroyce/QuizFlow-OpenSpec/blob/d748da9d2de3d60b4015ab1428146d243dea4213/openspec/changes/build-quizflow-v1/specs/student-experience/spec.md
[os-2e36598e4ee6]: https://github.com/trueroyce/QuizFlow-OpenSpec/blob/d748da9d2de3d60b4015ab1428146d243dea4213/openspec/changes/build-quizflow-v1/specs/results-reporting/spec.md
[os-3614ff94f6d3]: https://github.com/trueroyce/QuizFlow-OpenSpec/blob/d748da9d2de3d60b4015ab1428146d243dea4213/openspec/changes/build-quizflow-v1/tasks.md
[os-3cc4e8e8a278]: https://github.com/trueroyce/QuizFlow-OpenSpec/blob/d748da9d2de3d60b4015ab1428146d243dea4213/openspec/changes/build-quizflow-v1/specs/activity-sync/spec.md
[os-5f77d9b61138]: https://github.com/trueroyce/QuizFlow-OpenSpec/blob/d748da9d2de3d60b4015ab1428146d243dea4213/docs/ACCEPTANCE.md
[os-6a81efa1997d]: https://github.com/trueroyce/QuizFlow-OpenSpec/blob/d748da9d2de3d60b4015ab1428146d243dea4213/openspec/changes/build-quizflow-v1/specs/activity-identity/spec.md
[os-7b284bcf37eb]: https://github.com/trueroyce/QuizFlow-OpenSpec/blob/d748da9d2de3d60b4015ab1428146d243dea4213/docs/TRACEABILITY.md
[os-8970f40fc52d]: https://github.com/trueroyce/QuizFlow-OpenSpec/blob/d748da9d2de3d60b4015ab1428146d243dea4213/openspec/changes/build-quizflow-v1/specs/teacher-console/spec.md
[os-a8f053047a14]: https://github.com/trueroyce/QuizFlow-OpenSpec/blob/d748da9d2de3d60b4015ab1428146d243dea4213/docs/HIGH-RISK-TESTS.md
[os-e9a29c512992]: https://github.com/trueroyce/QuizFlow-OpenSpec/blob/d748da9d2de3d60b4015ab1428146d243dea4213/docs/evidence/test-results.csv
[sk-0f212432c294]: https://github.com/trueroyce/QuizFlow-SpecKit/blob/6bb7042d0d90579683878d4994549300b61b04a9/specs/002-guided-notes/spec.md
[sk-12944bdc368c]: https://github.com/trueroyce/QuizFlow-SpecKit/blob/6bb7042d0d90579683878d4994549300b61b04a9/specs/feature-map.json
[sk-26ba55cfa419]: https://github.com/trueroyce/QuizFlow-SpecKit/blob/6bb7042d0d90579683878d4994549300b61b04a9/specs/004-results-export/spec.md
[sk-2cd93719cb4d]: https://github.com/trueroyce/QuizFlow-SpecKit/blob/6bb7042d0d90579683878d4994549300b61b04a9/specs/004-results-export/tasks.md
[sk-4d9d387653f0]: https://github.com/trueroyce/QuizFlow-SpecKit/blob/6bb7042d0d90579683878d4994549300b61b04a9/docs/manual-acceptance.md
[sk-515dadb0c2ff]: https://github.com/trueroyce/QuizFlow-SpecKit/blob/6bb7042d0d90579683878d4994549300b61b04a9/specs/002-guided-notes/tasks.md
[sk-8360907a8b2d]: https://github.com/trueroyce/QuizFlow-SpecKit/blob/6bb7042d0d90579683878d4994549300b61b04a9/specs/003-live-quiz/tasks.md
[sk-9736ac6479f7]: https://github.com/trueroyce/QuizFlow-SpecKit/blob/6bb7042d0d90579683878d4994549300b61b04a9/docs/evidence/results.csv
[sk-b7837af56e7f]: https://github.com/trueroyce/QuizFlow-SpecKit/blob/6bb7042d0d90579683878d4994549300b61b04a9/specs/001-activity-access/spec.md
[sk-ec297b0ef71c]: https://github.com/trueroyce/QuizFlow-SpecKit/blob/6bb7042d0d90579683878d4994549300b61b04a9/specs/003-live-quiz/spec.md
[sk-f858b83bad3a]: https://github.com/trueroyce/QuizFlow-SpecKit/blob/6bb7042d0d90579683878d4994549300b61b04a9/specs/001-activity-access/tasks.md
