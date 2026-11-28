# QuizFlow Spec Kit｜設計與實作計畫

本計畫說明三張圖如何分別引導架構、資料與交易，以及四條功能線如何依責任落地。

**對照版本：** [GitHub正式版本 `5b4767c`](https://github.com/trueroyce/QuizFlow-SpecKit/commit/5b4767c255a5955d8ff46e552ea604fea4930596)。本文件是繳交閱讀稿；原始分項文件與證據仍以指定提交為準。

## Diagram First：從Specify到Verify

| 設計圖 | Specify提出的問題 | Plan採用的設計 | Implement／Verify可追溯處 |
|---|---|---|---|
| [組件圖](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/diagrams/component.puml)／[PNG](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/diagrams/component.png) | 哪個角色可經哪個服務取得資料、操作活動與寫回？ | TeacherUI、StudentUI、ProjectorUI分角色；權限由後端檢查；映射與匯出經Sheets轉接，PostgreSQL是交易權威。 | `auth.py`、`projection.py`、`export.py`；`test_permission_edges.py`、`test_join_projection.py`。 |
| [類別圖](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/diagrams/class.puml)／[PNG](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/diagrams/class.png) | 怎麼沿用班級與組別，又隔離每輪資料？ | Activity保留身分及目前輪；Round區隔映射、提交、判定與匯出。AnswerTarget綁定題目小項及實際答案格。 | `models.py`、`rounds.py`、遷移0007–0010；`test_rounds.py`、`test_mapping.py`。 |
| [時序圖](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/diagrams/sequence.puml)／[PNG](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/diagrams/sequence.png) | 開始、送出、結束互相競爭時，如何確保順位和結果？ | 提交、結束與換輪共用活動列鎖，鎖內重查狀態與權限；成功提交後才回應收據；Sheets流程分凍結快照、寫前比對、寫入及讀回。 | `submission.py`、`activity.py`、`mapping.py`、`export.py`；`test_submission.py`、`test_rounds.py`、Sheets整合測試。 |

Specify階段先建立三張.puml；[CLI紀錄](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/diagram-render-log.md)保留PlantUML／Java版本、執行命令、結果、PNG及看圖狀態。Plan將三圖轉成資料模型、API、交易邊界與任務。Implement後以[圖碼追溯表](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/docs/diagram-code-review.md)由圖找實作與測試，再由實作反查圖。2026-11-18的收斂版留下使用者看圖紀錄；後續局部重繪（11/20時序、11/23類別）不能沿用舊版人工PASS。實作者的對照不取代整體非作者審核。時序圖保留「當批未提供原生題文」的舊註記，最終QF-B01以002規格及整合測試為準；這是需要記入圖碼複核的差異，不把照片或圖檔本身當作完整一致證據。

## 採用的協作流程與證據

前期《Spec Kit操作說明》與《QuizFlow-SpecKit九項加分續作手冊》是實作指引：由Constitution建立原則，Specify及G1先備齊三圖與CLI渲染，再Clarify業務規則，Plan及G2落成技術分責。Tasks與Analyze核對相依與覆蓋後進入Implement，最後Converge重繪受影響的圖並比對程式與測試。Coco的提示詞整理可輔助回看初始化、T002產圖校驗與四條功能線的分工，但不逐字轉載，也不把範本指令當成已執行命令。實際產物以GitHub指定提交、功能分項文件、渲染紀錄、圖碼追溯與合併PR為準。

## 技術分責與相依

系統使用React前端、Python FastAPI後端及PostgreSQL。活動狀態、映射凍結、送出與新成員核發以同一活動列交易保護；重連與畫面同步以伺服器快照及收據為準。

| 工作線 | 設計責任與交接 | 驗證重點 |
|---|---|---|
| 001 活動與身分 | 建立活動、組別、教師／學生session；提供加入連結給004呈現。 | 正確密碼、越權、加入與結束競態、QR不含密碼。 |
| 002 Guided Notes | 原生Sheets與本機工作簿解析、預覽、校正、草稿與映射；將確認的映射交給003開賽凍結。 | 真實結構不固定座標；單題、題組、移位、合併格；原生題文字預設關閉。 |
| 003 即時搶答 | 接收完整題組、計算有效順位、同步、切輪及正確性判定，將伺服器權威結果交004。 | 同組併發、送出與結束、過期輪次、斷線重試、判定與公布競態。 |
| 004 結算與回填 | 由同一勝出計算支援結果、回填預覽與匯出；另提供CSV、投影與歷史輪結果。 | 預覽與寫入範圍一致；權限、修改衝突、讀回、冪等與還原。 |

順序為共用基礎、001、002、003核心交易、004結果及匯出，再接合學生結果同步與驗收。跨輪資料邊界先定義，再加草稿、統計與歷史匯出；修改映射與匯出契約須一起跑回歸。Windows啟動修正獨立驗證，不視為課堂端Google與實體手機驗收。

**原始設計：** [整體計畫](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/specs/_shared/plan.md) · [資料模型](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/specs/_shared/data-model.md) · [API契約](https://github.com/trueroyce/QuizFlow-SpecKit/blob/5b4767c255a5955d8ff46e552ea604fea4930596/specs/_shared/contracts/api-contract.md)。各功能線內另有plan、spec及tasks。
