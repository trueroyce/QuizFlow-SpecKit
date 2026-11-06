# Specification Analysis Report（2026-11-06）

`/speckit-analyze` 唯讀分析，基線 `827f7bd`，對象為四個 feature 的 spec／plan／tasks、`specs/_shared/`、constitution。依 skill 規定，本次未修改 spec、plan、tasks。這是文件分析，不是產品測試。

| ID | Category | Severity | Location(s) | Summary | Recommendation |
|----|----------|----------|-------------|---------|----------------|
| D1 | Constitution | CRITICAL | `specs/_shared/tasks.md` T066、T071～T075；`specs/feature-map.json`；constitution 原則 VII、G4 | T072（圖碼核對）與 T071（人工驗收）依賴 T066，T066 又依賴 P1 任務與 T065→T077。本輪只做 P0 且延後 T077，依現有定義這些任務無法完成，原則 VII 要求的實作後圖碼驗證也就做不到 | 由組長決定本輪驗收方式（例如另定 P0 範圍的驗收）；不可自行改 feature-map |
| D2 | Constitution | CRITICAL | constitution 原則 I；`docs/OPERATIONS-LOG.md` 必守規則 2；四份 spec 的 Clarifications | 原則 I 要求改動先更新共同基線再同步兩組；規則 2 要求同步後才實作。clarify 中多項使用者可見決定目前只是本線立場，尚未告知 OpenSpec 組 | 開始實作前告知 OpenSpec 組並核定；OpenSpec 代表待組長協調 |
| I1 | Inconsistency | HIGH | `common/CURRENT-FRD.md` §5；`specs/_shared/plan.md` Phase 0、Phase 2、「本線本輪範圍」 | 共同需求要求在主要功能擴展前先驗證原生 Sheets，本線 P0 先做 xlsx。憲法的優先順序是現行共同需求高於工程提案；差異已記錄，但尚無決定 | 由組長決定後更新文件；決定前兩份文字都保留 |
| U1 | Underspecification | HIGH | `specs/_shared/tasks.md` T003、T006、T008、T010 | T010 的前置未完成：T003 缺版本提案、T006 缺變體、T008 未整理。G1／G2 因此無法審查 | 先完成這三項，再進行 T010 |
| F1 | Inconsistency | MEDIUM | `diagrams/class.puml`；`specs/_shared/data-model.md` | 欄位名稱與圖不同：`canonical_merged_anchor`／`canonical_anchor`、`merged_range`／`merge_range`、`canonical_structure_fingerprint`／`structure_fingerprint`、`immutable_storage_key`／`storage_key`、`original_hash`／`sha256` | 圖是主要藍圖，建議把資料模型名稱改成與圖一致，不需改圖，否則 T072 會出現差異 |
| F2 | Inconsistency | MEDIUM | `prompts/speckit-workflow.md:7`；`docs/diagram-code-review.md:3`；`specs/_shared/checklists/requirements.md:17` | 仍寫尚未初始化或 PNG BLOCKED。`VALIDATION.md:35`、`docs/FEATURE-MIGRATION.md:43` 同類，但屬當時的歷史紀錄 | 前三處更新現況；歷史紀錄保留 |
| C1 | Coverage | MEDIUM | `diagrams/sequence.puml` | P0 xlsx 匯入未在序列圖呈現 | 使用者已決定先不補，T072 前與組長決定 |
| U2 | Ambiguity | MEDIUM | `specs/_shared/contracts/api-contract.md` | 教師登入與 `join-options` 只寫「限流」，沒有數值；提交端點沒有限流規定 | 於 T004／T016 前定值；若影響使用者可見行為，列入共同限制 |
| A1 | Duplication | LOW | `specs/_shared/contracts/api-contract.md` | `GET /api/activities/{id}/self` 對 owner 與 `GET /api/teacher/activities/{id}/snapshot` 用途重疊 | `self` 只留給 member，或註明 owner 的回傳內容 |
| U3 | Underspecification | LOW | `specs/_shared/contracts/api-contract.md` | WAITING 不回傳題目後，學生直接對猜到的 qid 送出時應回 NOT_STARTED 或 404，契約未明定 | 建議一律回 NOT_STARTED，且不揭露題目是否存在 |

## Coverage Summary

| Feature | FR | 有任務 | Task IDs |
|---------|----|--------|----------|
| 001-activity-access | FR-M01-01～08 | 8／8 | T012～T019 |
| 002-guided-notes | FR-M02-01～10 | 10／10 | T021～T030 |
| 003-live-quiz | FR-M03-01～07、M04-01～05、M05-01～03、M05-05、M06-01～04 | 20／20 | T032～T038、T040～T044、T046～T048、T050、T052～T055 |
| 004-results-export | FR-M05-04、M06-05、M07-01～07 | 9／9 | T049、T056、T058～T064 |

FR 與任務的對應由 `tools/validate_documents.py` 的追溯檢查確認（56/56）。P1 任務 T034、T062～T066 有對應，但本輪不做。

## Constitution Alignment Issues

D1、D2。其餘原則未發現新的衝突：xlsx 隔離沒有新增服務，`.puml` 未改，原則 VII 的 PNG 與人工看圖已完成，G1 待 T010。

## Unmapped Tasks

沒有。未對應 FR 的任務都是基礎、測試腳手架、跨功能或交付任務（T001～T010、T011、T020、T031、T039、T045、T051、T057、T065～T077）。

## Metrics

- Total Requirements：47
- Total Tasks：77
- Coverage：100%（47／47）
- Ambiguity Count：1
- Duplication Count：1
- Critical Issues Count：2

## Next Actions

- D1、D2、I1 要由組長決定，解決前不要進入 `/speckit-implement`。
- U1 是下一步可先做的工作：T003 版本提案、T006 變體、T008 整理。
- F1、F2、U2、U3 可在進入 T010 前修正；依 skill 規定，修正須另行核准，本次未套用。
