# QuizFlow｜Spec Kit

兩組共同查看：[功能對照與證據](docs/FEATURE-COMPARISON.md)、[變更時如何一併更新](docs/FEATURE-COMPARISON-GUIDE.md)。對照表由既有追溯／ledger 產生並版控，不手改第二份狀態。

教師匯入 Guided Notes，學生分組搶答，結束後將最快有效答案回填完成版。

**P0 核心功能已在本分支實作（xlsx 路線，操作日誌 2026-11-06），自動測試通過，但人工驗收（T071）尚未進行。** 本機啟動方式見 [quickstart](specs/_shared/quickstart.md)。 47 條 FR、77 項任務（原75項＋T076/T077）及 10 個 DEC 都保留；產品測試全為 NOT_RUN。三張 PlantUML 原始圖已有，PNG 已用 CLI 產生並完成人工看圖（commit 9c80230、80fb068；操作日誌 2026-11-05 23:56、23:59），各 plan 仍為 provisional。

## 新手只走這三步

1. 讀 [共同需求](common/CURRENT-FRD.md) 和 [已確認決策](common/DECISIONS.md)，了解做什麼。
2. 選下方一個 feature，只讀它的 spec → 根目錄三圖相關部分 → plan → tasks。plan 會連到必要共享契約，不必一次讀整個 repo。
3. 把 [起始提示詞](prompts/STARTER-PROMPT.md) 貼給 AI，填上選定 feature。先審查，等工具與圖表門檻完成及明確實作指示，再寫產品程式。

## 四個 feature

| 順序 | 使用者可驗收的成果 | FR / 任務數 | 入口 |
|---|---|---|---|
| 001 | 活動、建組與安全加入 | 8 / 9 | [spec → plan → tasks](specs/001-activity-access/spec.md) |
| 002 | Guided Notes 動態匯入、校正與回填 adapter，含 P1 URL | 10 / 12 | [spec → plan → tasks](specs/002-guided-notes/spec.md) |
| 003 | 首次有效提交、同步、教師監控與學生作答 | 20 / 24 | [spec → plan → tasks](specs/003-live-quiz/spec.md) |
| 004 | 結束確認、結果、完成版串接與報表 | 9 / 10 | [spec → plan → tasks](specs/004-results-export/spec.md) |

另外 22 項[共用任務](specs/_shared/tasks.md)處理基礎、跨功能測試與交付。所有 T 編號全專案唯一且未重編；[FR/T/QF 對照](docs/traceability.md)可查每條需求歸誰負責。002可用指定勝出fixture隔離回填，004接真實結果；GS-F08仍須教師＋兩組真實產品E2E，不可被fixture取代，也不形成循環依賴。

## 對照課堂 p22–28

```text
.specify/memory/constitution.md    全域憲章
specs/
  001-activity-access/             spec.md / plan.md / tasks.md
  002-guided-notes/                spec.md / plan.md / tasks.md
  003-live-quiz/                   spec.md / plan.md / tasks.md
  004-results-export/              spec.md / plan.md / tasks.md
  _shared/                        唯一共享設計、模型、契約與共用任務
  feature-map.json                 可驗證的所有權與依賴
common/                           兩組相同的需求、驗收與決策正文
diagrams/                         component / class / sequence .puml
```

`.specify/scripts/`、`.specify/templates/` 已由官方工具初始化（specify 1.3.0；integration：claude、codex；commit 62494e1；操作日誌 2026-11-05 14:02）。初始化前的手寫文件仍不能當工具已跑過。初始化與切換 feature 見 [quickstart](specs/_shared/quickstart.md)。不擅自安裝或用 force 蓋掉文件。

圖表先行順序：constitution → specify 與根目錄三圖 → PlantUML CLI 產同目錄 PNG 並看圖 → plan → tasks／analyze → 獲准 implement → 圖碼一致性檢查。PNG 產生與看圖紀錄見 [渲染紀錄](diagram-render-log.md)（commit 9c80230、80fb068）。

程式預定放 backend/ 與 frontend/，與 specs/ 平行；不是所有專案都必須叫 src/。backend/ 與 frontend/ 目前只有基礎骨架（T004 起），未列於任務的功能尚不存在。

## 要查細節時

- [驗收](common/ACCEPTANCE.md)、[未決事項](common/OPEN-GAPS.md)、[共同限制](common/SHARED-LIMITS.md)
- [共享架構](specs/_shared/plan.md)、[資料模型](specs/_shared/data-model.md)、[API 契約](specs/_shared/contracts/api-contract.md)
- [目前狀態](docs/STATUS.md)、[結構遷移決策](docs/FEATURE-MIGRATION.md)、[文件檢查](VALIDATION.md)
- [人工驗收](docs/manual-acceptance.md)、[圖碼審查](docs/diagram-code-review.md)、[交付清單](docs/handoff/demo-and-submission.md)

執行 `python3 tools/validate_documents.py` 檢查文件；檢查本修訂版未實作快照加 `--initial`（77任務／90案例皆未執行）；比較另一組加 `--peer ../quizflow-openspec`。這不是官方 CLI、PNG 或產品驗收。

共同需求版本仍為 CURRENT-FRD v1.3，來源基線為 QF-STARTER-2026-11-05-v1；四feature結構仍為 QF-FEATURES-v2，本次追加Sheets工程文件修訂，不代表 Git tag。課程截止為 2026-11-30 00:00（當日開始），時區／提交入口及 .xlsx／完成版認定仍未確認。

## 先驗證Sheets工程風險

[共同Sheets可行性計畫](common/SHEETS-FEASIBILITY.md)：T076只整理文件、唯讀來源與現有權限盤點；T077實際fixture spike仍要T010/T009/T076、三張CLI PNG／人工看圖與G2，不能搶跑。T065仍屬002並依F002_P0＋T077；Sheets URL教師UI保持P1。

原生完整workbook需原件→frozen snapshot→完成副本，三ID分離、動態mapping、只寫安全文字並讀回全部tabs。GS-F01～08全NOT_RUN，三圖修改後PNG已重新產生並人工看圖（commit 9c80230、80fb068；操作日誌 2026-11-05 23:56、23:59）、plan仍provisional；沒有建立OAuth、服務帳號、token保存或持續存取，.xlsx保留，EXT-01/02仍OPEN。本修訂標記SHEETS-FEASIBILITY-r1，不是產品完成、正式核准或Git tag。
