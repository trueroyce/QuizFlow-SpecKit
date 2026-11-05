# 全專案共用任務

這裡只保留基礎、跨功能測試與交付任務，不是第五個產品 feature。T 編號不重排，所有任務仍未完成。業務任務各自只在四個 feature 的 tasks.md。

## 基礎與 gates

- [ ] T001 [FOUNDATION] 核對common/*.md、47 FR、DEC及來源hash；由兩組記錄同一候選版，正式核准未取得不得標完成。 依賴：none。

- [x] T002 [FOUNDATION] 完成diagrams/*.puml的真正PlantUML CLI PNG與視覺檢查，保存diagram-render-log.md；已依827f7bd圖源完成（commit 9c80230、80fb068）。 依賴：T001。

- [x] T003 [FOUNDATION] 依正式環境初始化Spec Kit並記specify version/integration；盤點並提案Python/JS/DB版本，尚不產出應用程式；不得覆寫本包未備份文件。 依賴：T001。

- [x] T004 [FOUNDATION] G2核准後建立backend/app/main.py、api/router.py、frontend/src/api/client.ts、backend/app/config.py、共用錯誤/CSRF/Origin規則，依 specs/_shared/contracts/api-contract.md；產依賴lockfiles/backend/pyproject.toml/frontend/package.json。 依賴：T010。

- [x] T005 [FOUNDATION] 建立backend/app/models.py及backend/migrations/，含跨活動複合FK與提交unique，先寫backend/tests/integration/test_constraints.py。 依賴：T004。

- [x] T006 [FOUNDATION] 建立tests/fixtures/workbooks/的官方兩範本及移位/合併/多表/公式/惡意文字資料，記來源hash，敏感資料不入repo。 依賴：T003。

- [x] T007 [FOUNDATION] 建立backend/tests/conftest.py隔離DB與多session fixtures，race barrier及lost-response injection；不以sleep猜同時。 依賴：T005。

- [x] T008 [FOUNDATION] 在docs/shared-limits-proposal.md記錄共同核定值與邊界fixture設計，不先寫程式；T004與各FR任務再落實config/前後端驗證。未核定維持QF-S10 pending。 依賴：T001。

- [ ] T009 [FOUNDATION] 建立backend/app/storage/workbooks.py的immutable source/key/volume策略及backup/restore演練規格；先寫storage故障測試。 依賴：T005,T006。

- [x] T010 [FOUNDATION] 完成spec/plan/contracts/diagram文件人工checklist並讀only analyze；G1/G2未過不得開始實作功能。 依賴：T002,T003,T006,T008。

## 整合、品質與交付

- [ ] T066 [P1] 補tests/e2e/extensions.spec.ts：題組所有part同筆、四題六格、CSV安全匯出、win/participation摘要、可skip動畫、URLadapter及GS-F08教師＋至少兩組的真實產品E2E（匯入／確認／start／submit／end／完成版讀回）；禁止固定winner fixture代替；兩組對齊啟用清單。 依賴：F001_P0,F002_P0,F003_P0,F004_P0,T034,T062,T063,T064,T065。

- [ ] T067 [SECURITY] 在backend/tests/integration/test_authorization_matrix.py逐endpoint測匿名/member/別活動teacher/owner；檢查snapshot/ETag無跨組洩漏、CSRF、cookie、logs無秘密。 依賴：F001_P0,F002_P0,F003_P0,F004_P0。

- [ ] T068 [RACE] 在backend/tests/integration/test_races.py各100輪同組、跨組、submit-vs-end；核對權威DB、唯一、event_seq/rank/ended邊界；保存去敏原始結果。 依賴：F003_CORE。

- [ ] T069 [RECOVERY] 按docs/failure-migration.md實作backend/tests/integration/test_recovery.py：三phase restart、lost response、DB失效、source遺失、磁碟滿、key遺失。 依賴：F001_P0,F002_P0,F003_P0,F004_P0。

- [ ] T070 [LIMITS] 執行tests/e2e/limits-and-latency.spec.ts，QF-S10邊界與至少100事件sync p95，記硬體/實際人數/版本；未核定數值不得Pass。 依賴：T008,F003_P0。

- [ ] T071 [MANUAL] 由非該模組作者依docs/manual-acceptance.md跑教師＋A1/A2＋B1完整流程，官方兩範本/移位變體/人工格式檢查，並執行GS-F08真實產品E2E與native completed copy人工比對，不能以spike或固定winner fixture代替；逐項留證據。 依賴：T066,T067,T068,T069,T070。

- [ ] T072 [DIAGRAM] 實作後逐列完成docs/diagram-code-review.md，code↔3圖雙向查核、必要修改圖、CLI重新渲染PNG、版本hash與人工簽核。 依賴：F001_P0,F002_P0,F003_P0,F004_P0,T066。

- [ ] T073 [PARITY] 完成docs/handoff/parity-and-rubric.md雙組47FR+P1比較與來源版本；差異先共同變更，不默默忽略。 依賴：T071,T072。

- [ ] T074 [DELIVERY] 依docs/handoff/demo-and-submission.md錄≤5min YouTube影片並檢查權限，整理AI對話/模型用量/分工/心得；GitHub branch/PR須實際紀錄，未授權不推送。 依賴：T073。

- [ ] T075 [RELEASE] 確認EXT-01/02/03、表單開放與正確deadline時區，正式提交前人工核對repo/video/records；未授權不代送表單。 依賴：T074。

## 協作

先完成基礎；001 → 002 → 003 核心提交 → 003 同步/UI 與 004 結果整合。穩定契約可用 fixture 先寫測試，但不能跳過依賴宣稱完成。同一 shared model、API、三圖同時只由一位 owner 修改。每個 PR 引用 FR/T/QF、圖影響與實際證據；不製造 branch、review 或 PASS 紀錄。

## 新增前置文件任務

原 T001～T075 的階段語意固定，不能靠改標籤略過產品 gate。新增的共用純文件／準備工作可用新全域 T 編號，在 Markdown 任務開頭加 `[DOCUMENTATION]` 或 `[PREPARATION]`，並在 specs/feature-map.json 的 task_stages 記同一 ID／值；至少依賴 T001，且不能被 FR trace 當作實作或產品測試任務。例：圖前術語釐清可依 T001，無須等 PNG／T010。未明確分類的新任務預設保留產品 gate。這是工作性質聲明，人工仍須確認任務確實不寫產品程式或跑產品測試。

## Sheets 可行性前移（不改產品優先級）

- [ ] T076 [PREPARATION] 依common/SHEETS-FEASIBILITY.md整理Sheets文件契約、官方兩來源的唯讀盤點與現有權限能力清單、GS-F01～08待驗證清單；只文件／唯讀，不寫產品程式、不建立fixture副本、不操作OAuth／服務帳號／token保存／持續存取、不擴權；無法讀取記錄原因而不宣稱通過。 依賴：T001。

- [ ] T077 建立與執行真實Sheets fixture spike，先有明確實作及目標副本操作授權，且Diagram First的三圖CLI PNG／人工看圖及G2完整通過；驗GS-F01～07：整份native workbook原件→frozen snapshot→completed copy、動態mapping與merge核對、讀回所有tabs非目標值／公式／必要格式、RAW或stringValue文字安全、權限／撤銷／429／逾時reconcile及凍結重試；固定winner僅隔離adapter，不取代T066/T071的GS-F08真產品E2E，未跑維持NOT_RUN；缺授權即停在相依動作，不能偷換成PREPARATION繞gate。 依賴：T010,T009,T076。

T076可在PNG前整理文件；T077不可。T065仍屬002並保留F002_P0前置再加T077，URL教師UI仍P1；.xlsx保留，EXT-01/02仍OPEN。三份圖源改動後需重新CLI渲染與人工檢視；本分支已完成（commit 9c80230、80fb068）。

## 本輪補充（依 plan，2026-11-06）

T 編號、標籤與依賴都未變；未核定的數值以 [SHARED-LIMITS](../../common/SHARED-LIMITS.md) 與 QF-S10 為準。

- 本輪不做：T077 與 T076 的 Google 部分（延後至助教回覆 EXT-01／02）；P1 的 T034、T062～T066。任務都保留，狀態維持未完成並寫明原因。
- T001：本機 hash 核對已完成，尚缺兩組記錄同一候選版。SpecKit 代表為使用者，OpenSpec 代表待組長協調。
- T003：已完成。Spec Kit 初始化見 commit 62494e1，版本提案見 `docs/evidence/toolchain.txt`。
- T006：已完成。官方兩範本見 commit fdac9e6；變體、來源、hash 與人工 oracle 見 `tests/fixtures/workbooks/manifest.json`，由 `build_variants.py` 產生。
- T008：邊界測試設計已寫入 `docs/shared-limits-proposal.md`；本線立場見各 feature spec。兩組核定未取得，QF-S10 維持 pending（EX-001）。
- T010：使用者以 SpecKit 組代表身分先行核准（2026-11-06），組長於 PR review 複核；read-only analyze 見 `docs/evidence/speckit-analyze-2026-11-06-r2.md`。
- T071～T075：依賴鏈含 T066、T077，本輪如何算完成待組長決定，見 `docs/OPERATIONS-LOG.md` 第 6 節。
- T072：P0 xlsx 匯入未在 `sequence.puml` 呈現，核對前需與組長決定是否補圖。
