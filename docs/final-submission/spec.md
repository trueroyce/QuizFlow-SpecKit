# QuizFlow Spec Kit｜產品規格

QuizFlow讓教師從Guided Notes建立分組搶答，讓學生依組作答，並在活動後把勝出答案寫回線上學習單。

**對照版本：** [GitHub正式版本 `5b4767c`](https://github.com/trueroyce/QuizFlow-SpecKit/commit/5b4767c255a5955d8ff46e552ea604fea4930596)。本文件是繳交閱讀稿；原始分項文件與證據仍以指定提交為準。

## 核心使用情境與驗收條件

| 功能 | 使用情境及完成條件 |
|---|---|
| 001 活動與權限 | 教師登入、建立活動與組別；學生以活動碼與組別密碼加入。用錯密碼、冒用其他組別或跨活動操作不得取得未授權資料。 |
| 002 學習單與答案格 | 教師連結Google帳號，選擇線上學習單與備份位置。解析題號、小題及合併格；可校正後確認。開賽前未確認不得開始；開始後不變更本輪答案格。移位版仍填到對應空格，而非固定儲存格。 |
| 003 即時作答 | 等待時不能送出；開始後全題開放，依組收件。同組同題只採第一筆有效提交；題組須一次填完小題。教師可監看，學生在收件期間不見他組作答。階段同步；結束後的新提交不被接受，斷線重連不重開首答權。 |
| 004 結算與回填 | 結束後顯示結果。速度模式按最早有效提交；正確性模式依原始順位逐小題判定，公布後鎖定。原生Sheets只把勝出答案寫回原件對應空格，未作答及無勝出格不動。學生只看已開放結果。 |

## 九項功能增量

| 驗收代號 | 可觀察行為 | 責任 |
|---|---|---|
| QF-B01 題目文字 | 教師可選是否顯示可辨識的題文；預設關閉，缺文字退回題號。原生Sheets與.xlsx都適用。 | 002；003負責跨輪沿用 |
| QF-B02 有效提交CSV | 教師下載指定輪所有有效提交，含未勝出或被判錯者；保留順位及小題對應。它不是學習單回填。 | 004 |
| QF-B03 QR／加入連結 | 區網可用時提供QR或連結，只預填活動碼；仍須組別密碼。單機模式不產生假區網QR；剪貼簿被阻擋時可手動複製。 | 001；004負責畫面呈現 |
| QF-B04 獨立投影 | 教師開唯讀投影頁，顯示階段及必要入場／提交進度，不含管理操作、答案或組別密碼。 | 004 |
| QF-B05 正確性模式 | 開始前選模式，開賽後鎖定。結束後按原始順位確認各小題最早答對者；不同組可分別勝出。公布前學生等待，公布後鎖定。速度仍是預設，不做加權。 | 003判定；004公布及匯出 |
| QF-B06 匯出前統計 | 顯示回填格數，把未提交、未判定、已判但無勝出區分；CSV筆數不等於回填格數。 | 004 |
| QF-B07 按題回顧 | 教師按題及小題查看提交／未提交與判定；答對率只在相應項目判定完畢後顯示。 | 004 |
| QF-B08 同班下一輪 | 沿用分組、活動碼、組別密碼及工作階段；新輪才切換題目。歷史輪提交、結果與匯出隔離，舊頁不得把答案送進新輪。 | 003輪次；004歷史結果及匯出 |
| QF-B09 手動保存草稿 | 教師明確儲存後重開可續做；失敗保留未儲存提示及本機改動。只寫可編輯輪，拒絕過期版本覆蓋。 | 002；003負責跨輪隔離 |

## 異常處理

權限不足、映射衝突、目標格被他人改過、逾時未確認等情況須說明原因，不宣稱完成。原件其他格的改動不會被這次回填覆寫；如果使用還原，只還原仍是本系統上次寫入值的格。驗收以原件、快照及本次目標格對照，不把本機.xlsx當作原生Sheets證據。

| 原始功能線 | 規格及追溯 |
|---|---|
| 001-activity-access | [spec](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/specs/001-activity-access/spec.md) · [plan](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/specs/001-activity-access/plan.md) · [tasks](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/specs/001-activity-access/tasks.md) |
| 002-guided-notes | [spec](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/specs/002-guided-notes/spec.md) · [plan](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/specs/002-guided-notes/plan.md) · [tasks](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/specs/002-guided-notes/tasks.md) |
| 003-live-quiz | [spec](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/specs/003-live-quiz/spec.md) · [plan](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/specs/003-live-quiz/plan.md) · [tasks](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/specs/003-live-quiz/tasks.md) |
| 004-results-export | [spec](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/specs/004-results-export/spec.md) · [plan](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/specs/004-results-export/plan.md) · [tasks](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/specs/004-results-export/tasks.md) |

共同編號與案例見 [Feature Map](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/specs/feature-map.json)、[共同驗收案例](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/common/ACCEPTANCE.md)。
