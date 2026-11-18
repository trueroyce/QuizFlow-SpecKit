# QuizFlow Spec Kit 組｜五類文件總覽（constitution、spec、plan、tasks、圖表）

> 給助教與組員的導覽：本檔說明 Spec Kit 組要檢驗的五類文件在哪裡、怎麼產生、目前狀態，以及它們如何互相對應。
> 整理日期：2026-11-18｜分支：`work/claude-bonus-20261117`｜整理人：Coco（jokerchou-07）
> 本檔只是索引，不取代各文件正文；狀態以各文件與 `docs/OPERATIONS-LOG.md` 的實際紀錄為準。

## 1. 一眼看懂

| 文件 | 位置 | 產生方式 | 目前狀態 |
|---|---|---|---|
| Constitution | `.specify/memory/constitution.md` | `/speckit-constitution` 審查組長初稿 | 原則 I～VII 與品質門檻 G0～G5；版本 `0.1.0-draft`，待組長核准 |
| Spec | `specs/001～004/spec.md` | 組長撰寫初稿，`/speckit-clarify` 補齊未決事項 | 四個 feature 皆含 Clarifications、驗收情境、FR 所有權與後續增量 |
| Plan | `specs/_shared/plan.md`（及同資料夾的 data-model、contracts 等）、`specs/001～004/plan.md` | `/speckit-plan`，以三張圖為主要藍圖 | 共用設計集中於 `_shared`，各 feature 只寫自己的決策 |
| Tasks | `specs/_shared/tasks.md`、`specs/001～004/tasks.md` | `/speckit-tasks` | 全域連續編號 T001～T184，含依賴、FR／QF 對應與測試 |
| 圖表 | `diagrams/*.puml` 與同名 `.png` | PlantUML CLI 產生，人工看圖 | component、class、sequence 三張；最新版 2026-11-18 人工看圖通過（之後 class 一行附註小修只有 AI 看圖） |

Spec Kit 版本：**1.3.0**（Claude 與 Codex 兩種整合，見 `docs/evidence/toolchain.txt`）。
指令定義：`.claude/skills/speckit-*/SKILL.md`（Claude）、`.agents/skills/speckit-*/`（Codex）；腳本在 `.specify/scripts/powershell/`，範本在 `.specify/templates/`。

## 2. Constitution

- **核心原則**：I 同一產品兩種流程／II 有效提交的唯一權威／III 身分與資料最小暴露／IV 動態映射、原件不可變（Google 來源的「原件不改」已由下方取代紀錄改為寫回原件）／V 先驗證需求再以測試守住規則／VI 簡單架構與可恢復失敗／**VII 圖表生成（Diagram First，規則文字取自課堂 PDF）**。
- **額外限制**：優先順序為「課堂強制規定 ＞ 已核准 DEC ＞ 現行共同需求 ＞ 工程提案」。
- **品質門檻**：G0～G5，含 G1 Diagram First（三張 CLI PNG、版本、命令與看圖紀錄）。
- **取代紀錄**（舊文字保留、不刪除）：
  - 2026-11-17「九項增量決議與取代紀錄」：依 `docs/coco-nine-items-handbook.md`，正確性模式、同班下一輪等取代的舊敘述。
  - 2026-11-17 晚「原生 Google Sheets 寫回原件決議與取代紀錄」：依 `docs/sources/` 的課程原文與助教公告，取代 DEC-010 在 Google Sheets 來源的「原件不改」。
- **審查紀錄**：`/speckit-constitution` 審查結果與修改見 `docs/OPERATIONS-LOG.md`（2026-11-06），commit `428433f`。

## 3. Spec（子功能拆分）

系統拆成**四個可獨立驗收的 feature**；九項加分功能與 Google Sheets 寫回都歸入這四個 feature，不另立平行系統。依賴關係記錄於 `specs/feature-map.json`。

| Feature | 責任 | 核心需求 | 後續增量 |
|---|---|---|---|
| `001-activity-access` | 建立活動、分組、學生加入與身分 | FR-M01-01～08 | QF-B03 QR／連結加入 |
| `002-guided-notes` | 學習單匯入、答案格動態對應與校正 | FR-M02-01～10 | QF-B01 題目文字、QF-B09 草稿、Google Sheets 為主要來源（匯入檢查 T176～T178） |
| `003-live-quiz` | 開始／結束、有效提交、同步、教師監控、學生作答 | FR-M03、FR-M04 全部；FR-M05、FR-M06（不含 FR-M05-04、FR-M06-05） | QF-B08 輪次核心、QF-B05 選模式與逐小題判定 |
| `004-results-export` | 結果、公布、匯出回填 | FR-M05-04、FR-M06-05、FR-M07-01～07 | QF-B04 投影、QF-B08 各輪匯出、QF-B05 公布鎖定、QF-B07 回顧、QF-B02 CSV、QF-B06 匯出前統計、**寫回原 Google Sheets** |

每份 `spec.md` 開頭的 **Clarifications** 記錄 `/speckit-clarify` 的問答（共 19 題，2026-11-06）。四個 feature 的 FR 合計 8＋10＋20＋9＝47 條，與 `specs/feature-map.json` 一致。需求原文以 `common/CURRENT-FRD.md`（47 條 FR）為準，驗收以 `common/ACCEPTANCE.md` 為準。

> 歷史：2026-11-17 曾把九項拆成 005～010 六個 feature，後依組長手冊併回四個 feature；原拆分保留於 `docs/history/bonus-split-005-010/` 作為設計紀錄。

## 4. Plan

- **共用**（`specs/_shared/`）：`plan.md`（技術棧、架構、交易與錯誤處理）、`data-model.md`、`contracts/api-contract.md`、`research.md`、`quickstart.md`、`overview.md`、`checklists/`。
- **技術棧**：React + Vite + TypeScript／FastAPI + Pydantic／PostgreSQL + SQLAlchemy + Alembic。
- **重要設計決策**：
  - 學習單讀寫集中在匯入／匯出 adapter（`xlsx_adapter.py`、`sheets_adapter.py`），其他模組只用格式無關的資料，並有架構測試守住。
  - 寫回原 Google Sheets：寫入前比對目標格、只寫勝出答案格、讀回核對、可從快照還原、重試不重複寫入。
- **與圖的關係**：plan 以三張已人工看過的 PNG 為藍圖；圖未通過時 plan 維持 provisional。

## 5. Tasks

| 範圍 | 任務 | 位置 |
|---|---|---|
| 基礎 | T001～T010（初始化、PNG、模型、fixture、儲存、checklist） | `specs/_shared/tasks.md` |
| 001 核心 | T011～T019 | `specs/001-activity-access/tasks.md` |
| 002 核心 | T020～T030（P1：T065） | `specs/002-guided-notes/tasks.md` |
| 003 核心 | T031～T055（不含 T049，屬 004；P1：T034） | `specs/003-live-quiz/tasks.md` |
| 004 核心 | T049、T056～T061（P1：T062～T064） | `specs/004-results-export/tasks.md` |
| 驗證與交付 | T066～T077（權限、競態、復原、人工驗收、T072 圖碼核對、交付） | `specs/_shared/tasks.md` |
| UI 呈現增量（2026-11-15） | 003：T078～T087、T098～T103、T111～T122；004：T088～T097、T104～T110（美工改版、號誌視覺、教師端 v2） | `003`、`004` 的 `tasks.md` |
| 九項加分 | T123～T175（依 owner 分散在 001～004；T166～T175 為續作手冊補缺） | 各 feature `tasks.md` |
| 寫回原 Google Sheets | 002：T176～T178；004：T179～T184 | `002`、`004` 的 `tasks.md` |

每個任務標明依賴、對應 FR／QF-B、測試檔與完成證據；實作採「先寫失敗測試 → 實作 → 測試通過」。

## 6. 圖表與 Diagram First

| 圖 | 內容 |
|---|---|
| `component` | 教師端、學生端、投影頁與各服務（Activity、Mapping、Submission、Projection、Export、Auth、SheetsAdapter）；原件只寫勝出答案格、快照為備份、xlsx 為備用 |
| `class` | Activity、Round、Group、Workbook、MappingVersion、Question／QuestionPart、Submission、AnswerJudgment、AnswerTarget、ExportArtifact 等資料模型與約束（欄位對應 migration 0001～0011） |
| `sequence` | Google 原生匯入（檢查權限、建立並讀回快照）、加入、提交、結束、輪次切換、正確性判定與公布、輪詢復原、匯出（xlsx 備用／寫回原 Google Sheets）、從快照還原 |

**產生命令**（repo 根目錄）：

```powershell
java -DPLANTUML_LIMIT_SIZE=16384 -jar ..\plantuml.jar -charset UTF-8 "./diagrams/*.puml"
```

**Diagram First 的實際順序**（紀錄見 `diagram-render-log.md`）：

1. 2026-11-05：依組長圖源產 PNG，sequence 因預設 4096px 上限被截斷 → 加大上限重產 → 人工看圖。
2. 組長更新圖源後重新產圖並人工看圖。
3. 2026-11-17 九項加分（當時拆成 005～010）：先改圖並以 CLI 產 PNG 才進 plan；但當時**人工看圖未執行**（`diagram-render-log.md` 記「使用者隔天補看」），這版之後被下一步的改圖取代。
4. 2026-11-17 晚寫回原 Google Sheets：先改圖、產 PNG，人工看圖通過（commit `39a5e3b` 版）才進 plan；實作後 converge 修正編號、標題並補欄位，2026-11-18 最後人工看圖通過；之後 class 附註一行小修（CSV 已實作，commit `6b70338`）只有 AI 看圖。

**圖碼一致性**：`docs/diagram-code-review.md` 含兩張追溯表——
- **表 A**：設計問題 → 圖元素 → 採用決策 → 程式 → 測試 → review。
- **表 B**：四個 feature 的需求 → spec → plan → task → 程式 → 測試。

## 7. 檢查與證據

| 證據 | 位置 |
|---|---|
| `/speckit-analyze` 報告 | `docs/evidence/speckit-analyze-2026-11-06*.md`、`docs/evidence/analyze-2026-11-17/` |
| 文件一致性檢查（`tools/validate_documents.py`） | `docs/evidence/document-checks*.txt`（各次執行輸出；2026-11-18 最近一次執行 56/56） |
| 自動測試結果 | `docs/evidence/results.csv`、`docs/evidence/bonus-2026-11-17/` |
| 全域追溯 | `docs/traceability.md`、`docs/traceability.json` |
| 每一步操作與決策 | `docs/OPERATIONS-LOG.md` |

## 8. 尚未完成（如實列出）

- **人工驗證**：真 Google 帳號寫回測試 G1～G6、實體手機 QR、投影兩視窗、手冊 V0～V3 人工腳本尚未執行。
- **全系統 T072 圖碼核對**：本輪影響範圍已核對，全系統尚未完成。
- **Constitution 核准**：仍為 `0.1.0-draft`，待組長與 OpenSpec 組審查。
- **待組長決定**：DEC-010 被取代後的共同文件更新、Google Sheets 來源的題目文字（QF-B01）、助教取得 Google 憑證的方式。
