> 歷史遷移紀錄：本文75任務／82案例與原七檔敘述屬Sheets修訂前快照。現行SHEETS-FEASIBILITY-r1為77任務／90案例／共同八檔，見[最新驗證](../VALIDATION.md)與[目前狀態](STATUS.md)；不要把歷史數量當現行限制。

# 多 feature 結構遷移決策｜2026-11-05

## 依據與目的

對照 AIDLC_best_practice.pptx.pdf 第 22–28 頁及「期末專題說明.pdf」第 1–5 頁。p22 要求一個可管理 feature 一個資料夾、上下文可控、任務可追溯；p28 與作業附錄要求根 diagrams/ 三類 PlantUML、CLI PNG、依圖規劃、實作後圖碼核對。不是照抄範例的 feature 名稱，也不是每個 FR 模組必須獨立成一個 feature。

本次只遷移規格／交接結構，不做產品實作、不安裝工具、不生成假 PNG。共同七檔原文不改，CURRENT-FRD v1.3、47 FR、10 DEC、62 共用驗收與 20 個 Spec Kit 補充案例都保留。

## 為何四個 feature

| 新 feature | 可驗收責任 | 舊範圍 | FR / T |
|---|---|---|---|
| 001-activity-access | 建活動、建組、驗證與恢復 | SF01 | 8 / 9 |
| 002-guided-notes | 一套來源→mapping→writer 契約，含 URL adapter | SF02 + SF07 | 10 / 12 |
| 003-live-quiz | 首答交易、同步、監控、學生作答 | SF03 + SF04/05 主體 | 20 / 24 |
| 004-results-export | 確認結束、結果可見、完成版串接與報表 | SF06 + SF04/05 的結算 | 9 / 10 |
| _shared | 全域基礎／整合／交付，非產品 feature | FOUNDATION + T066–075 | 0 / 20 |

即時流程若按 API、同步、老師頁、學生頁拆開，兩人更容易反覆改同一狀態／投影／頁面；合併後一條完整流程可驗。Sheets URL 與動態匯入使用同一 adapter／mapping，不為一項 T065 任務另開空殼 feature。

## 重要所有權與依賴決策

1. 47 條 FR 正文只保留於 common/CURRENT-FRD.md，feature spec 只列各自 FR ID、使用者情境與邊界。所有 FR 恰有一個 owner，沒有縮減需求。
2. T001～T075 不重編、不複製；四個 tasks.md 共 55 項，_shared/tasks.md 共 20 項。既有 code/test 路徑與 stories 保留在 traceability.json。task 內不再複製整段 FR 正文。
3. FR-M05-04／T049（結束確認＋結果匯出）與 FR-M06-05／T056（結束結果與動畫）歸 004。T045／T051 仍是既有 teacher/student 測試 scaffold，跨 feature 連結明列；003 的 T038 保留 end 後端交易驗證。避免 003 和 004 互等完整驗收。
4. 002 的 T028／T029 用共享 winner fixture 驗證 writer 與原件保真；004 的 T061 才接入 003 真實提交結果。runtime 是結果服務呼叫 writer，002 不依賴 004 程式，不循環相依。
5. task dependencies 和 milestone 展開只維護於 specs/feature-map.json，對應 Markdown 依賴須相同。F001_P0、F002_P0、F003_CORE、F003_P0、F004_RESULTS_CORE、F004_P0 都是 task 集合，不是額外行政審批或已通過的宣稱。
6. T003 初始化／版本盤點改依賴 T001，而非等待 T002 PNG；工具初始化與圖表準備可分別處理。T010 仍要等 T002／T003／T006／T008，T004 仍要等 T010，沒有跳過 Diagram First 開始實作。
7. P1 題組、CSV、摘要、揭曉與 URL 全保留；T066 明列它們的整合依賴。若團隊共同改選範圍，需先同步基線與 map，不能靠刪 task 隱藏未完成。

## 共享文件只留一份

- 全域憲章：.specify/memory/constitution.md。
- 需求／決策／驗收：common/，兩 Repo byte-identical。
- 架構細節／data-model／research／API 契約／quickstart：specs/_shared/；每個 feature plan 只加自身責任與必要閱讀章節。
- 根 diagrams/ 三圖：保留原檔及 PNG 缺件狀態，不為每個 feature 複製三張。
- docs/traceability.json 為既有 FR 追溯資料；specs/feature-map.json 補 feature／task／gate／補充 QF／SK 映射；二者一致性由 validator 查核。

## p22 初始化狀態

`.specify/scripts/` 與 `.specify/templates/` 尚未初始化，沒有建立空資料夾或自製官方模板。只有實際授權、版本選定、備份後由官方工具產生並 diff 合併，才可改成已初始化。四個 feature 名稱不是已建立的 Git branch；不假造 active feature state。

p22 的 data-model/research/contracts 是範例產物配置，本案跨 feature 共用一份，避免 payload 與交易規則四份分叉。每個 feature 都有實質 spec／plan／tasks；工具若要求 feature-local 產物，正式初始化時在確認版本後調整引用，不覆寫共享正文。backend/／frontend/ 是既有技術提案，與 specs/ 平行，並不需要為像投影片而假建 src/。

## 新舊位置

| 舊位置 | 新位置 |
|---|---|
| specs/001-quizflow/spec.md | common/CURRENT-FRD.md 唯一 FR 正文；四個 spec 加 _shared/overview.md |
| specs/001-quizflow/plan.md | _shared/plan.md + 四個局部 plan |
| specs/001-quizflow/tasks.md | 四個 tasks + _shared/tasks.md，T 編號不變 |
| specs/001-quizflow/subfeatures/SF01–SF07.md | 四個實質 feature；legacy 標籤只留在映射供追溯 |
| data-model/research/quickstart/contracts/checklists | specs/_shared/ 同名檔 |

單一舊 feature 目錄已移除，不用保留另一套活躍規格。舊報告在 import-history 僅供歷史查核；最新驗證只看 [VALIDATION](../VALIDATION.md)。本次 staging 原始資料有完整可恢復副本，未碰遠端。

## 檢查與限制

文件驗證會查 47 FR 唯一 owner、75 T 唯一正文、FR/T/QF 與所有 82 案映射、feature 與 task/gate 無環、跨 feature test/task 關係、共同七檔 hash／雙組相同、狀態及有效 Markdown 連結。另以臨時複本注入錯誤測 validator，實際結果見 VALIDATION。

這些檢查不代表官方 Spec Kit CLI、PlantUML 編譯／PNG、產品、自動／人工測試或課程外部認定通過。全部產品驗收仍 NOT_RUN，所有 plan 保持 provisional，EXT-01～03 和共同限制 PROPOSED 不變。

## 本次查閱來源雜湊

- AIDLC_best_practice.pptx.pdf：SHA-256 `ee10c3858235ba96d84538a28d245e7c38d2c58a0d4662f19527bae9f0b5d0a5`。
- 期末專題說明.pdf：SHA-256 `b7adead684c91ac09b94c805b735d573646b99f1781da9fb184f49694d96a840`。

## 獨立審查補強

驗證器除比對 map 與 Markdown、檢查無環外，另固定檢查階段語意：T010 必須傳遞依賴 T001／T002／T003／T006／T008；除這些前置準備工作與 T010 本身，以及符合下述新增純文件分類的任務外，後續任務必須保有上述前置及 T010。同步修改 map 和 Markdown 不能跳過 PNG／G2。這只驗證規劃依賴存在，仍不證明門檻已實際完成。

若正式工具需要 feature-local data-model.md 或 contracts/api-contract.md，允許「標題＋唯一相對 Markdown 連結」的純指標，目標必須是對應的 specs/_shared canonical 檔。添加規範正文、改指其他 feature 或遠端網址都拒絕，避免為了工具相容性製造第二份真相。

新增的純文件／準備任務可以在 shared tasks 用新 ID，並於 Markdown 與 feature-map.task_stages 同時標 DOCUMENTATION／PREPARATION；至少有 T001 前置、不得作 FR 實作或產品測試映射。只有新增 ID 可使用此例外，原 T001～T075 的實作身份不因改標籤而改變。無明確分類或分類不一致仍拒絕繞過 G1／G2。
