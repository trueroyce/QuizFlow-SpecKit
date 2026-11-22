# Diagram ↔ Code Review Record

2026-11-22 測試 PR：`test_permission_edges.py` 直接核對 component.puml 的 AuthService／ActivityService／ProjectionService／ExportService 教師擁有者邊界。產品程式、API、模型及圖源均未改動，無需重繪；本次結果見 [紀錄](permission-edge-tests.md)，不代簽既有人工圖審。

**現在：DRAFT ONLY；PNG 與人工看圖已完成（commit 9c80230、80fb068）；未完成實作一致性驗證。** .puml已於plan之前建立，原始產生/環境檢查見根目錄diagram-render-log.md。這份表等待實作後填寫，不能現在勾通過。

| 圖/元素 | 對應程式/證據 | 核對規則 | 驗收狀態 |
|---|---|---|---|
| component TeacherUI/StudentUI | frontend/src/pages/* | UI角色與server API分流，不只隱藏按鈕 | NOT_RUN |
| component AuthService | backend/app/services/auth.py | 權威session、owner、groups、join/end同鎖與重查、no cross-group secrets | NOT_RUN |
| component ActivityService | backend/app/services/activity.py | start/end與submit同一活動lock | NOT_RUN |
| component MappingService | backend/app/services/mapping.py | preview/correct/version freeze，無固定座標 | NOT_RUN |
| component SubmissionService | backend/app/services/submission.py | 完整驗證→atomic插入→commit後receipt | NOT_RUN |
| component ProjectionService | backend/app/services/projection.py | role＋phase snapshot、無rank/global counters洩漏 | NOT_RUN |
| component ExportService/Originals | backend/app/services/export.py,storage/workbooks.py | source immutable，winner parts、literal text copy | NOT_RUN |
| class Activity/Group/Sessions | backend/app/models.py,migrations/ | lifecycle、scope、credential fields/FK一致 | NOT_RUN |
| class Workbook/Mapping/Question/Part/Target | models.py | stable IDs、sheet/anchor、version、merge衝突一致 | NOT_RUN |
| class Submission/Answer | models.py | unique(activity,question,group)、event_seq、all-parts atomic、requestId | NOT_RUN |
| class ExportArtifact | models.py | cache/audit非ranking authority，只有COMPLETE可下載 | NOT_RUN |
| sequence submit/end | services/submission.py,activity.py | 同一lock線性化，rollback無counter，重播不重接受 | NOT_RUN |
| sequence reconnect | frontend/src/state/sync.ts,projection.py | response loss先讀權威、ENDED不補交 | NOT_RUN |
| sequence export | services/export.py | ENDED/frozen map/source hash/first winner、未答原樣 | NOT_RUN |

目前程式尚未實作，以上驗收均未執行；功能實作進度另記，不新增驗收狀態。排定驗收卻受阻時用 BLOCKED 並附原因，實際執行後才可依證據填 PASS 或 FAIL。

## 實作後程序

1. 記錄baseline、code commit、三張puml hash、PNG hash、PlantUML/Java/Graphviz版本與完整CLI命令；保留exit code。
2. 從圖逐元素走到實際code與test，檢查責任、依賴、欄位、FK/unique與sequence先後。
3. 再從實際code反查圖：有沒有新增服務/實體/外部權限/訊息流或省略lock？有差異先釐清是圖落後還是code偏離需求。
4. 合法調整先更新spec/plan及圖、重新CLI PNG，人工開三張PNG看文字/箭頭/裁切；不得以PNG檔存在取代看圖。
5. 執行受影響權限/競態/匯出/重連回歸，由非作者reviewer簽名與日期。未對齊者列FAIL或BLOCKED。

圖是主要架構藍圖，不等於每個helper function要畫；應包含所有影響需求與安全不變條件的組件、實體與互動。新增技術表可以標technical，不能偷偷改業務結果。核對通過後才能在README說「圖碼一致已驗證」。

## 原生Sheets新增對照（NOT_RUN）

實作後逐項對照SheetsAdapter、originalId／snapshotId／completedId分離、完整workbook copy、frozen mapping與canonical structure fingerprint、worksheet identity到新sheetId、RAW/stringValue最小field mask、全tabs讀回、copy/write UNKNOWN/reconcile與禁止自動刪除／擴權。T077需先過PNG／人工看圖與G2，GS-F08仍由T066/T071真產品E2E驗收；本輪圖源更新不代表圖碼或PNG驗證通過。

完整來源指紋需覆蓋答案目標原值／型別／公式；完成版只允許本次有winner且實際寫入的格值差異，未作答目標及全部必要格式不豁免。核對圖中的expected_write_set／written_cells和runtime機器verified；GS-F04／08人工驗收是分離測試，不可成為每次匯出人工gate。本項產品與PNG驗證仍NOT_RUN。

## 加分功能 005～010 圖↔碼對照（2026-11-17，AI 逐項核對；人工 reviewer 簽核前狀態維持 NOT_RUN）

方法：依上方「實作後程序」第 2、3 步，先從圖走到程式與測試，再從程式反查圖。核對者是實作者本身（Claude Opus 5.5），**不是非作者 reviewer**，所以下表只記「AI 核對結果」，驗收狀態一律 NOT_RUN，等人工看圖與 reviewer 簽名。三張 PNG 已用 CLI 重新產生（見 diagram-render-log.md 2026-11-17 各段），人工看圖未執行。

| 圖/元素 | 對應程式/證據 | 核對規則 | AI 核對結果 | 驗收狀態 |
|---|---|---|---|---|
| component ProjectorUI → ProjectionService（BF-04） | `frontend/src/pages/ProjectorPage.tsx`；`projection.projector_view`；`GET /projection`；`test_join_projection.py` | 擁有者教師限定；白名單欄位；無管理操作 | 一致：回應鍵集合測試不含 password/answers/rank/winner；頁面 0 個按鈕（vitest） | NOT_RUN |
| component TeacherUI → join link（BF-03） | `activity.join_link`、`join-info.join`、`netinfo.py`、`run_local.py --lan`、`JoinLink.tsx` | 只帶活動碼；只有非 loopback 位址才有 url／QR | 一致；**圖未畫出** `run_local --lan` 綁 0.0.0.0 與允許來源（部署細節，判定不需入圖） | NOT_RUN |
| component StudentUI ..> AuthService（QR 只預填） | `StudentPage.codeFromLink`；`test_code_from_link_still_needs_the_group_password` | 不跳過密碼 | 一致 | NOT_RUN |
| component ExportService 附註（BF-02/05/06/08） | `csv_export.py`、`export.preview`、`_winner_writes` | 預估與完成版同一 write set；CSV 正確性欄位；各輪 | 一致：`test_preview_equals_workbook_equals_csv_*` 兩模式 | NOT_RUN |
| class MappingVersion.show_question_text、Question.question_text、QuestionPart.prompt_text（BF-01） | `models.py`、migration 0007、`question_text.py` | 預設關；隨映射凍結；題組不虛構共同題幹 | 一致；**程式多了** `MappingVersion.saved_at`（BF-09，migration 0008），依 007 plan 判定不入圖 | NOT_RUN |
| class Round、Activity.current_round、*.round_number（BF-08） | `models.py`、migration 0009、`rounds.py` | 複合 FK 讓提交／匯出與映射同輪；活動列仍是唯一鎖 | 一致；**差異**：圖畫 `Round 1 — 0..* MappingVersion`，程式沒有 mapping_versions→rounds 外鍵（為了讓既有直接建列的測試維持通過，由 `ensure_round` 在建立活動／準備下一輪時保證），已記於 008 plan | NOT_RUN |
| class AnswerJudgment（BF-05） | `models.py`、migration 0010、`correctness.py` | 無列＝未判定；FK 到 submission_answers | 一致 | NOT_RUN |
| sequence「Next round（BF-08）」 | `rounds.prepare_next`、`mapping.start_activity`、`submission.submit` | 同一 FOR UPDATE；舊頁 409 不配序號；重送回原收據 | 一致：`test_old_page_answers_never_count_in_the_new_round` | NOT_RUN |
| sequence「Correctness mode（BF-05）」 | `correctness.set_verdict/publish/outcomes`、`export.member_results` | 依原始順位遞補；未定擋公布；公布後鎖；學生公布前 403 | 一致：⑤ 五例、公布鎖定測試；**圖中訊息由 Teacher → Export 表示**，程式的端點在 teacher router、計算在 correctness 模組（ExportService 邏輯職責範圍內） | NOT_RUN |
| sequence 匯出附註（速度不混組；正確性逐小題） | `export._winner_writes` | 兩模式分流 | 一致 | NOT_RUN |

反查（程式 → 圖）新增但未入圖的項目：`netinfo.py`（本機網卡讀取，無外部連線）、`saved_at`、`Review`／`RoundHistory` 前端元件、`GET /review`、`GET /export-preview`、`PUT /mode`。判定：都屬既有服務的邏輯職責，不改實體關係或交易順序；若 reviewer 認為需要，下一輪補圖。目前無 BLOCKED 項目。

## 九項增量追溯表 A、B（2026-11-17，依 Coco 續作手冊第 8 節）

**範圍說明：**本節是「本輪影響範圍」的 review 準備，只涵蓋九項增量（QF-B01～B09）改到的圖、程式與測試；**不是全系統 T072**。T072（整份作業的三圖↔程式一致性 review，含既有登入、匯入、準備、答題、結束、匯出流程）**維持未完成**，需由符合既有任務規定的非作者 reviewer 在指定 SHA 完成。表中「review 證據」欄只有 AI 核對（作者本身，Claude Opus 5.5）；三張新版 PNG 的人工看圖尚未進行，所以每列的驗收狀態都是 NOT_RUN。上一節「加分功能 005～010 圖↔碼對照」保留為歷史紀錄（當時的 feature 編號已併入 001～004）。

### 表 A：三圖的設計問題 → 圖元素 → 採用決策 → 實作 → 測試 → review 證據

| # | 設計問題（手冊 5.2／5.3） | 圖元素 | 採用決策 | owner feature／契約 | 實作 | 測試 | review 證據 |
|---|---|---|---|---|---|---|---|
| A1 | 同班換學習單時，班級／組別／身分不變，但提交與結果要按輪隔離 | class `Round`、`Activity.current_round`、`MappingVersion/Submission/ExportArtifact.round_number`；note「BF-08 rounds」 | 活動列代表目前輪、也是唯一序列化鎖；複合外鍵 `(activity_id, round_number, mapping_version_id)` 讓提交／匯出與映射同輪；`event_seq` 跨輪遞增、順位只在同輪同題 | 003（T139～T143）；api-contract「加分功能」 | migration `0009_rounds`、`models.Round`、`services/rounds.py`、`submission.submit` | `test_rounds.py`：migration、`test_submission_round_must_match_its_mapping_round`、`test_same_question_numbers_in_two_rounds_never_mix` | AI 核對一致；圖畫 Round 1—0..* MappingVersion，程式沒有 mapping_versions→rounds 外鍵（改由 `ensure_round` 保證），已記於上一節；人工看圖 NOT_RUN |
| A2 | 準備→開賽→結束→（判分→公布）→下一輪，學生何時切換；舊頁提交不可悄悄套到新輪 | sequence「Next round (BF-08)」：prepare、import/confirm、start next（同一 FOR UPDATE）、old page 409 MAPPING_FROZEN、same request_id 回原收據 | 準備期間學生讀上一輪；只有教師按開始下一輪才在同一把鎖內切換；舊頁新請求 409、不配序號；開始請求可安全重送 | 003（T142、T143、T170）；004（T144、T145） | `rounds.prepare_next`、`mapping.start_activity`、`submission.submit` | `test_students_keep_round_one_results_while_the_next_round_is_prepared`、`test_old_page_answers_never_count_in_the_new_round`、`test_two_simultaneous_start_next_requests_switch_the_round_only_once`、`test_reconnect_and_service_restart_keep_the_group_and_the_current_round` | AI 核對一致；人工看圖 NOT_RUN |
| A3 | 正確性模式的逐小題勝者要有唯一決策來源，結果／回填／預覽／統計不可各算一套 | class `AnswerJudgment`、note「CORRECTNESS: each part's winner is the earliest rank judged CORRECT」；sequence「Correctness mode (BF-05)」、匯出附註 SPEED 不混組／CORRECTNESS 逐小題 | `correctness.py` 是唯一計算處；前面順位未判定則未定；無人判對不回填；勝出以小題計 | 003（T149～T153、T171）；004（T154、T155、T160～T165、T173、T174） | `correctness.outcomes/review/publish`、`export._winner_writes`、`export.preview`、`csv_export` | `test_example5_*`、`test_three_groups_later_rank_may_stay_undecided_and_corrections_recompute`、`test_preview_equals_workbook_equals_csv_in_*`、`test_unpublished_undecided_parts_are_pending_not_without_winner` | AI 核對一致；T173 發現並修正「未定小題被算成無勝出」；人工看圖 NOT_RUN |
| A4 | 公布前可改判、公布後鎖定；學生公布前看不到判定或勝者；判定與公布併發的一致裁決 | sequence「publish」段：lock activity、require all parts decided、`Round.published_at`；class note「Publish requires every submitted part decided, then locks」 | 判定與公布都先鎖活動列；公布後判定 409；學生結果 403、快照只有 `awaitingPublication` | 004（T154、T155、T172） | `correctness.set_verdict/publish`、`projection.member_snapshot`、`export.member_results` | `test_publish_needs_every_part_decided_and_then_locks`、`test_students_only_see_waiting_before_publication`、`test_judging_and_publishing_at_the_same_time_are_serialized` | AI 核對一致；人工看圖 NOT_RUN |
| A5 | 投影頁只能拿最小必要資料，不能只靠 CSS 藏密碼／答案／管理操作 | component `ProjectorUI (no admin actions)` → ProjectionService「redacted projection」 | 伺服器白名單欄位；教師專用；無任何改變活動的操作 | 004（T126～T129、T172） | `projection.projector_view`、`GET /projection`、`ProjectorPage.tsx` | `test_projection_follows_the_phase_and_never_leaks`、`test_projection_is_owner_only`、`test_projector_after_reload_follows_the_current_round_and_never_shows_the_prepared_one`、`frontend/tests/join-projection.test.tsx` | AI 核對一致；兩視窗人工流程（V3）NOT_RUN |
| A6 | QR／加入連結只預填活動碼、不含組別密碼；只有 localhost 時不給假 QR | component TeacherUI → join link、StudentUI 讀活動碼（只預填） | 相對連結永遠有；完整網址只在明確 `--lan`／設定 `QUIZFLOW_JOIN_BASE_URL`／教師以非 loopback Host 開頁時提供 | 001（T123～T125）；004 前端（T128、T129） | `netinfo.py`、`GET /join-link`、`run_local.py --lan`、`JoinLink.tsx`、`StudentPage` | `test_join_link_*`、`test_loopback_host_gives_no_url`、`test_code_from_link_still_needs_the_group_password` | AI 核對一致；圖未畫 `--lan` 綁 0.0.0.0（部署細節）；實體手機（V3）NOT_RUN |
| A7 | 題目文字顯示是映射的一部分，開賽後隨映射凍結，不影響提交與匯出 | class `MappingVersion.show_question_text`、`Question.question_text`、`QuestionPart.prompt_text` | 預設關；下一輪沿用上一輪設定、開賽前可改；預覽與學生端同一份資料 | 002（T130～T134）；003（T167、T168） | migration `0007`、`question_text.py`、`mapping._inherited_question_text`、`projection.question_views` | `test_question_text.py` 全部，含 `test_next_round_inherits_the_question_text_setting_and_can_change_before_start` | AI 核對一致；人工看圖 NOT_RUN |
| A8 | 草稿手動儲存、重開續做；下一輪草稿不覆蓋上一輪已公布結果 | 不改圖：class 既有 MappingVersion DRAFT／CONFIRMED／FROZEN 與「only the preparing round's mapping is editable」 | `saved_at` 為稽核時間戳；儲存只寫可編輯的輪；舊 revision 409 | 002（T135～T138、T166）；003（T169） | migration `0008`、`mapping.update_mapping`、`MappingPreview.tsx` 儲存狀態列 | `test_mapping_draft.py` 全部、`frontend/tests/mapping-draft.test.tsx` | AI 核對一致；不改圖的理由見 002 plan |

### 表 B：四 feature 的需求 owner → spec → plan → task → 程式 → 測試

| owner feature | 既有 FR（數量） | 九項（QF-B） | spec | plan | task | 主要程式 | 測試 |
|---|---|---|---|---|---|---|---|
| 001-activity-access | FR-M01-01～08（8） | QF-B03 | [spec「九項增量」](../specs/001-activity-access/spec.md) | [plan](../specs/001-activity-access/plan.md) | T011～T019；T123～T125 | `services/activity.py`、`services/auth.py`、`netinfo.py`、`api/teacher.py` join-link、`StudentPage.tsx` | `test_identity.py`；`test_join_projection.py`（連結部分） |
| 002-guided-notes | FR-M02 等（10） | QF-B01、QF-B09 | [spec「九項增量」](../specs/002-guided-notes/spec.md) | [plan](../specs/002-guided-notes/plan.md) | T020～T030、T065；T130～T138、T166 | `xlsx_adapter.py`、`mapping.py`、`question_text.py`、`MappingPreview.tsx`、`AnswerForm.tsx` | `test_mapping.py`、`test_question_text.py`、`test_mapping_draft.py`、`frontend/tests/question-text.test.tsx`、`mapping-draft.test.tsx` |
| 003-live-quiz | FR-M03～M06 等（20） | QF-B08（輪次邊界）、QF-B05（選模式、判定、逐小題勝出），以及 QF-B01／B09 需要輪次的部分 | [spec「九項增量」](../specs/003-live-quiz/spec.md) | [plan](../specs/003-live-quiz/plan.md) | T031～T055、T078～T122；T139～T143、T146、T149～T153、T167～T171 | `submission.py`、`rounds.py`、`correctness.py`、`mapping.start_activity`、`Monitor.tsx` | `test_submission.py`、`test_sync.py`、`test_rounds.py`、`test_correctness.py`、`frontend/tests/correctness.test.tsx` |
| 004-results-export | FR-M07 等（9） | QF-B04、QF-B08（各輪結果與匯出）、QF-B05（公布與鎖定）、QF-B07、QF-B02、QF-B06 | [spec「九項增量」](../specs/004-results-export/spec.md) | [plan](../specs/004-results-export/plan.md) | T049、T056～T064、T088～T110；T126～T129、T144、T145、T147、T148、T154～T165、T172～T175 | `export.py`、`csv_export.py`、`projection.projector_view`、`Results.tsx`、`Review.tsx`、`RoundHistory.tsx`、`ProjectorPage.tsx`、`JoinLink.tsx` | `test_results_export.py`、`test_csv_export.py`、`test_export_details.py`、`test_join_projection.py`、`test_rounds.py`（各輪匯出）、`test_correctness.py`（公布／回顧）、對應前端測試 |

`specs/_shared` 是共用模型、契約與 quickstart，不算第五個 feature；九項在其中只新增 api-contract「加分功能」段。機器可讀的同一份追溯在 `specs/feature-map.json`（`bonus_ids`、`bonus_tests`、`supplementary_acceptance_tasks` 的 QF-B01～B09）與 `docs/traceability.json` 的 `bonus_items`。

## Google Sheets 寫回原件追溯（2026-11-17 晚；本輪影響範圍，不是全系統 T072）

圖面版本：寫回原件改圖經使用者人工看圖通過（commit 39a5e3b）；converge 文字修正（QF-B 命名、標題與圖例、class 補 migration 欄位）後的 PNG 待使用者最後看一次。review 證據欄為作者 AI 核對（Claude Opus 5.5），不是獨立 reviewer。

| # | 設計問題 | 圖元素 | 採用決策 | owner／契約 | 實作 | 測試 | review 證據 |
|---|---|---|---|---|---|---|---|
| A9 | 課程要求寫回原 Guided Notes，又不能蓋掉老師或他人的修改 | component「Native ORIGINAL / ONLY winner answer anchors written」「SNAPSHOT / BACKUP」；sequence 匯出段三種情況 | 快照為備份不寫；目標格三態（S／A／其他）；其他格不擋並回報；讀回核對 | 004（T179、T180）；api-contract「Google Sheets 寫回原件」 | `native_sheets.create_export`、`sheets_adapter.cell_value`／`other_changes`／`differences` | `test_write_back_changes_only_the_winning_targets_of_the_original`、`test_a_target_changed_by_someone_stops_everything`、`test_other_edits_in_the_original_are_kept_and_reported`、`test_a_readback_that_does_not_match_is_never_shown_as_done` | AI 核對一致；人工看圖通過（寫回設計） |
| A10 | 回覆遺失或重送時不重複寫、不寫錯 | sequence「write timeout or outcome unknown」「every target C == A」 | 同一 operationId；重讀原件依三態決定 | 004（T180） | 同上 | `test_a_lost_write_reply_is_unknown_then_confirmed_without_writing_again`、`test_a_write_that_never_happened_is_written_once_on_retry`、`test_a_partly_written_original_is_completed_without_rewriting` | AI 核對一致 |
| A11 | 寫錯要能回復 | sequence「Restore from snapshot」；class `NATIVE_RESTORE`、`snapshot_values`、`kept_cells` | 只還原仍是本系統寫入值的格 | 004（T182） | `native_sheets.restore`、`POST /exports/{id}/restore` | `test_restore_*` 四個 | AI 核對一致；`kept_cells` 是實作時新增欄位，converge 補進 class 圖 |
| A12 | 權限不足要明確提示 | component SheetsAdapter 附註、sequence 匯入段 alt | 授權範圍與 canEdit 在任何複製或寫入前檢查 | 002（T176、T177）；004（T179） | `google_oauth.require_write_access`、`sheets_adapter.can_edit` | `test_import_needs_*`、`test_write_back_needs_*` | AI 核對一致；真帳號 NOT_RUN |
| A13 | 各輪寫各自原件；正確性模式先公布 | sequence「Export only after ENDED (chosen round)」 | 與 .xlsx 路線同一套輪次與公布檢查 | 004（T181） | `native_sheets.exportable_workbook`、`rounds.round_info` 的 `sourceKind`、`RoundHistory` | `test_each_round_writes_its_own_original`、`test_correctness_mode_writes_each_part_from_its_own_winner_only_after_publication`、`rounds.test.tsx` | AI 核對一致 |


## 2026-11-20｜收尾圖碼核對

| 需求 | 圖與程式對應 | 證據範圍 |
|---|---|---|
| QF-B01／QF-B09 | 沿用既有匯入／映射箭頭。XLSX Adapter區分題文和答案，不猜表頭不明的題文；映射確認與覆寫門檻仍由Mapping服務管。 | 合成空題幹、含字／公式的答案格、無表頭及官方、移位範本的Backend測試。 |
| QF-B03／QF-B04 | JoinLink無法寫剪貼簿時選取已顯示的連結，沒有網路或授權變更。投影仍經既有Projection讀取。 | 瀏覽器元件覆蓋手動複製；Chrome獨立投影窗覆蓋等待、作答、待公布、已公布。實機掃碼及教室距離未測。 |
| QF-B05／QF-B08 | sequence.puml的Judge(N)及Publish(N)對應Results與teacher API；在活動鎖內確認N，舊輪只能個別查看。 | 實際Windows本機服務、教師與兩個學生的第2輪逐小題判定和公布、舊請求被拒，以及歷史輪唯讀。 |
| QF-B02／QF-B06／QF-B07 | sequence.puml的Refresh N對應TeacherRoundResults版本通知與useDeferredPanel。CSV和預估／回顧以指定輪讀取，不混舊輪。 | 真實Chrome第二輪保持兩個區塊展開驗證刷新、歷史CSV分離。沒有用假Google測試冒稱真實工作簿寫回。 |

本輪重新產生並檢視時序圖變更區；渲染命令與人工看圖限制見[渲染紀錄](../diagram-render-log.md)。
