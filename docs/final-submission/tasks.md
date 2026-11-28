# QuizFlow Spec Kit｜任務與驗證

以下依四個功能線列出原始任務範圍、測試入口與驗收界線。原始工作清單可能保留較早的作法；遇到原生Sheets輸出差異，依後續原件寫回規格判斷。

**對照版本：** [GitHub正式版本 `5b4767c`](https://github.com/trueroyce/QuizFlow-SpecKit/commit/5b4767c255a5955d8ff46e552ea604fea4930596)。本文件是繳交閱讀稿；原始分項文件與證據仍以指定提交為準。

## 任務追溯

| 範圍 | 原始任務與已實作重點 | 可查證的自動測試 |
|---|---|---|
| 共用入口 | 共用T001–T010：基礎、門檻及共同測試；四組工作線依Feature Map相依排序。 | `specs/_shared/tasks.md`、`specs/feature-map.json`。 |
| 001 | T011–T019身分、活動與加入；T123–T125加入連結／QR。 | `test_identity.py`、`test_join_projection.py`的加入案例。 |
| 002 | T020–T030、T065學習單解析與映射；T130–T138及T166題文與草稿；T176–T178原生Sheets匯入；11/23增量補上原生題文。 | `test_mapping.py`、`test_native_question_text.py`、`test_question_text.py`、`test_mapping_draft.py`。 |
| 003 | T031–T055開始／送交／結束／同步；T139–T143輪次核心；T149–T153判定與小題勝出；T167–T171跨輪及競態補測。 | `test_submission.py`、`test_sync.py`、`test_rounds.py`、`test_correctness.py`。 |
| 004 | T056–T061結果與回填核心；T126–T129投影；T144、T145、T147、T148歷史輪隔離；T154、T155公布鎖定；T160–T165匯出明細及預覽；T179–T184原生Sheets寫回。 | `test_results_export.py`、`test_join_projection.py`、`test_csv_export.py`、`test_export_details.py`、原生Sheets整合測試。 |
| 啟動修正 | Windows單機／區網啟動、服務就緒後顯示首次密碼、登入及重啟沿用。 | `backend/tests/test_local_startup.py`與最終啟動修正的Windows隔離副本驗證。 |

**原始工作清單：** [共用任務](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/specs/_shared/tasks.md) · [tasks](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/specs/001-activity-access/tasks.md)（001） · [tasks](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/specs/002-guided-notes/tasks.md)（002） · [tasks](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/specs/003-live-quiz/tasks.md)（003） · [tasks](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/specs/004-results-export/tasks.md)（004）。

## 協作來源與交付證據

早期《Spec Kit操作說明》和《QuizFlow-SpecKit九項加分續作手冊》用來安排任務；Coco的提示詞整理提供初始化、產圖驗證及按功能拆分的脈絡。這些是流程來源，不是執行成功證明。已執行的工作以原始任務、GitHub提交／合併PR及測試輸出查證；本文件不將例示提示詞、示意命令或預計驗收改寫為已完成。

## 已有證據與未覆核項目

- **自動驗證：** 啟動修正回歸紀錄有499項後端測試通過。Windows隔離副本核對單機與區網入口：第一次顯示密碼並可登入，再開不重印且原密碼仍可登入；區網入口回應正常。這不是實體手機掃碼通過。
- **分項證據：** [結果表](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/docs/evidence/results.csv)與各功能線tasks保留測試ID、當次提交及人工狀態。其舊版PASS只適用表中對應情境與執行方式，不推成最終版本的人工PASS。
- **人工端到端（T071）：** 尚無本次正式版的新增真實Google／實體手機驗收證據。需用可編輯的原生試算表各跑單題、題組與移位實例，確認實際勝出答案的位置、其他格未改及快照未寫；手機需在可信任同一Wi-Fi實際掃碼、完成分組登入。按原人工程序留版本、結果、畫面與原因，勿記錄憑證。
- **獨立圖碼審核（T072）：** 已有三圖、CLI輸出及分項圖碼追溯，但不代簽全面非作者審核。共同T070的負載與延遲、T073的跨組一致性等亦依原證據欄，不自行補勾。

[九項及線上寫回驗收程序](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/docs/bonus-manual-test.md) · [圖碼核對與待辦](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/docs/diagram-code-review.md) · [正式操作入口](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/README.md)
