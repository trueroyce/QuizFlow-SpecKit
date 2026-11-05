# QuizFlow｜Spec Kit

**第一版 Repo 資料：QF-STARTER-2026-11-05-v1｜CURRENT-FRD v1.3｜2026-11-05 UTC**

教師匯入 Guided Notes，學生分組簡答搶答，結束後回填最快有效答案。此 Repo 目前提供規格與開發交接，尚未包含可執行產品，所有產品驗收維持 NOT_RUN。

## 從這裡開始

完整操作手冊由 PM 提供；本 Repo 不另附手冊或課堂 PDF。

1. [共同基線與來源](common/BASELINE.md) → [完整 FRD](common/CURRENT-FRD.md) → [現行驗收](common/ACCEPTANCE.md)。
2. [已確認決策](common/DECISIONS.md)、[未解事項](common/OPEN-GAPS.md)、[共同限制提案](common/SHARED-LIMITS.md)。
3. [完整第一版 Prompt](prompts/STARTER-PROMPT.md)：可直接交給開發代理，先審規格再等實作指示。
4. [本組協作規則](AGENTS.md)、下方工具文件索引。
5. [目前狀態](docs/STATUS.md)、[整合差異](docs/BASELINE-MIGRATION.md)、[本次驗證](VALIDATION.md)。

`common/` 是兩組相同的七檔共同快照；舊 baseline 路徑只是導向頁。兩組不另建第三個共同 Repo。`BASELINE-MANIFEST.json` 和 `SHA256SUMS.txt` 可查核檔案，版號不是 Git tag。

## 文件檢查

以 Python 3 執行 `python3 tools/validate_documents.py`；首次快照另加 `--initial`。不需啟動資料庫，也不會連外或改檔。要比較另一組，使用 `--peer ../另一個repo目錄`。這只檢查文件、追溯、狀態及共同檔案，不能取代框架 CLI、PNG 看圖或產品測試。

課堂截止原文為 **2026-11-30 00:00（當日開始）**；時區、提交入口與 .xlsx／原件副本的課程認定仍待確認。

---

## 本組規格與開發導覽

**完整第一版規格草案｜2026-11-04｜尚未實作、未執行功能測試、遠端發布另由 Git 紀錄查核。**

本包把共同CURRENT-FRD v1.3（含§15–16）、已核准DEC-001～010與課堂PDF轉成可開發的Spec Kit文件。47條FR原文、7個子功能、具依賴的75項任務、人工驗收及可填證據已備。不是只給起始prompt，也不是已完成可用產品。

## 先看這三件事

1. **三張PlantUML來源已產生；PNG尚缺。** 原包記錄環境有Java/Graphviz，未找到PlantUML CLI，原包當時未安裝，沒有假PNG。plan為provisional，不宣稱通過Diagram First gate；詳[渲染紀錄](diagram-render-log.md)。
2. **.xlsx與完成版是否符合課程，仍待助教。** EXT-01/02未有答覆，不能當成已驗收。deadline時區與正式表單入口亦未確認。
3. **全部功能測試NOT_RUN。** 文件完整、靜態ID檢查通過，不等於程式、範本、併發、權限或版面保真已通過。

## 課堂文件對照

| 課堂產物 | 本包位置 | 狀態 |
|---|---|---|
| constitution | [.specify/memory/constitution.md](.specify/memory/constitution.md) | 完整草案，附錄原則VII具專案名 |
| spec | [specs/001-quizflow/spec.md](specs/001-quizflow/spec.md) | 47FR＋故事＋結果/邊界 |
| plan | [specs/001-quizflow/plan.md](specs/001-quizflow/plan.md) | 圖源先行的provisional設計 |
| tasks | [specs/001-quizflow/tasks.md](specs/001-quizflow/tasks.md) | 75項，全部未勾完成 |
| Component | [diagrams/component.puml](diagrams/component.puml) | 來源有；component.png缺 |
| Class | [diagrams/class.puml](diagrams/class.puml) | 來源有；class.png缺 |
| Sequence | [diagrams/sequence.puml](diagrams/sequence.puml) | 來源有；sequence.png缺 |
| 子功能拆分 | [SF01](specs/001-quizflow/subfeatures/SF01.md)～[SF07](specs/001-quizflow/subfeatures/SF07.md) | 各有scope/前置/驗收/任務 |

## 開發者與組員閱讀順序

1. [現行需求](common/CURRENT-FRD.md)、[決策](common/DECISIONS.md)、[外部未解問題](common/OPEN-GAPS.md)。歷史同名FR不可混用。
2. [constitution](.specify/memory/constitution.md) → [spec](specs/001-quizflow/spec.md) → 三張圖源 → [plan](specs/001-quizflow/plan.md)。
3. [資料模型](specs/001-quizflow/data-model.md)、[API契約](specs/001-quizflow/contracts/api-contract.md)、[共同限制提案](docs/shared-limits-proposal.md)、[研究選型](specs/001-quizflow/research.md)。
4. [tasks](specs/001-quizflow/tasks.md)、[47條追溯](docs/traceability.md)、[人工驗收](docs/manual-acceptance.md)、[故障/遷移](docs/failure-migration.md)。
5. [圖碼一致審查](docs/diagram-code-review.md)、[雙組與評分證據](docs/handoff/parity-and-rubric.md)、[Demo與繳交](docs/handoff/demo-and-submission.md)。
6. [團隊交接規則](AGENTS.md)、[實際啟動前檢查](specs/001-quizflow/quickstart.md)、[分階段代理prompt](prompts/speckit-workflow.md)。

## 功能與工程方案

P0是完整教師建組/匯入校正/開始/監控/結束/回填與學生加入/全題首答/重連/結果。P1題組、CSV、摘要、揭曉、Sheets URL仍為兩組共同目標，不可單組刪除。建議Spec Kit組React+TypeScript、FastAPI+PostgreSQL、openpyxl與scoped polling；這是技術提案，不是指定課程框架，也不代表已安裝。

`BASELINE-MANIFEST.json` 與 `SHA256SUMS.txt` 記錄本版共同來源及檔案 hash；不是Git tag或使用者核准證明。正式兩組共用基線建立後填入真commit/tag。Git 遠端與推送狀態以實際 Repo 歷史為準。

## 現況與下一個可完成結果

先由團隊審查共同限制及圖源，取得可用且經授權的PlantUML，執行CLI產同目錄PNG並看圖，再核准plan與implement。工程開發時由AI寫程式，人做需求/審查/人工驗證；依真實版本初始化Spec Kit，保留每階段對話/圖/測試證據。不要直接把所有tasks勾完或從草案生成成功報告。

詳細本次文件檢查見[document-validation.md](document-validation.md)。完整驗收所缺的工具、外部答覆、程式與影片都仍開啟。
