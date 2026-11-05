# Tasks: QuizFlow

**Status：所有實作任務均未完成。文件草案已準備≠任務驗收完成。Task格式為Tnnn＋[SFxx]，依賴完成才可開始。**

## Foundation / gates

- [ ] T001 [FOUNDATION] 核對common/*.md、47 FR、DEC及來源hash；由兩組記錄同一候選版，正式核准未取得不得標完成。 依賴：none。
- [ ] T002 [FOUNDATION] 完成diagrams/*.puml的真正PlantUML CLI PNG與視覺檢查，保存diagram-render-log.md；目前BLOCKED。 依賴：T001。
- [ ] T003 [FOUNDATION] 依正式環境初始化Spec Kit並記specify version/integration；盤點並提案Python/JS/DB版本，尚不產出應用程式；不得覆寫本包未備份文件。 依賴：T002。
- [ ] T004 [FOUNDATION] G2核准後建立backend/app/main.py、api/router.py、frontend/src/api/client.ts、backend/app/config.py、共用錯誤/CSRF/Origin規則，依contracts/api-contract.md；產依賴lockfiles/backend/pyproject.toml/frontend/package.json。 依賴：T010。
- [ ] T005 [FOUNDATION] 建立backend/app/models.py及backend/migrations/，含跨活動複合FK與提交unique，先寫backend/tests/integration/test_constraints.py。 依賴：T004。
- [ ] T006 [FOUNDATION] 建立tests/fixtures/workbooks/的官方兩範本及移位/合併/多表/公式/惡意文字資料，記來源hash，敏感資料不入repo。 依賴：T003。
- [ ] T007 [FOUNDATION] 建立backend/tests/conftest.py隔離DB與多session fixtures，race barrier及lost-response injection；不以sleep猜同時。 依賴：T005。
- [ ] T008 [FOUNDATION] 在docs/shared-limits-proposal.md記錄共同核定值與邊界fixture設計，不先寫程式；T004與各FR任務再落實config/前後端驗證。未核定維持QF-S10 pending。 依賴：T001。
- [ ] T009 [FOUNDATION] 建立backend/app/storage/workbooks.py的immutable source/key/volume策略及backup/restore演練規格；先寫storage故障測試。 依賴：T005,T006。
- [ ] T010 [FOUNDATION] 完成spec/plan/contracts/diagram文件人工checklist並讀only analyze；G1/G2未過不得開始實作功能。 依賴：T002,T003,T006,T008。

## SF01 / M01：安全加入與建組

- [ ] T011 [SF01] 先在 `backend/tests/integration/test_identity.py` 寫本節全部QF-M01-xx對應測試與失敗訊號，依 `common/ACCEPTANCE.md` 逐項覆蓋；P1明列未啟用狀態。依賴：T006,T007,T010。
- [ ] T012 [SF01] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M01-01：教師建立活動，輸入組數 N，自動建立恰好 N 個組別與各組獨立密碼。 位置：`backend/app/services/auth.py; backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx; frontend/src/pages/StudentPage.tsx`。依賴：T011。完成證據：QF-M01-01及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T013 [SF01] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M01-02：學生必須提供活動碼與對應組別密碼才可加入該組。 位置：`backend/app/services/auth.py; backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx; frontend/src/pages/StudentPage.tsx`。依賴：T011。完成證據：QF-M01-02及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T014 [SF01] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M01-03：每名學生有其成員工作階段，同組可以多裝置；後端以經驗證身份決定組別，不接受前端任意修改組別。 位置：`backend/app/services/auth.py; backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx; frontend/src/pages/StudentPage.tsx`。依賴：T011。完成證據：QF-M01-03及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T015 [SF01] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M01-04：教師操作以獨立的教師授權保護；學生身分或組別密碼不能操作開始、結束、完整提交查詢、匯出。 位置：`backend/app/services/auth.py; backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx; frontend/src/pages/StudentPage.tsx`。依賴：T011。完成證據：QF-M01-04及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T016 [SF01] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M01-05：組別密碼不得向其他組暴露或寫入程式、repo、日誌；建議伺服器端安全驗證、失敗次數限制。 位置：`backend/app/services/auth.py; backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx; frontend/src/pages/StudentPage.tsx`。依賴：T011。完成證據：QF-M01-05及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T017 [SF01] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M01-06：學生重新整理、暫時離線後恢復同一組工作階段；重新驗證不得重新取得已提交題目的首次提交權。 位置：`backend/app/services/auth.py; backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx; frontend/src/pages/StudentPage.tsx`。依賴：T011。完成證據：QF-M01-06及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T018 [SF01] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M01-07：允許 ACTIVE 期間使用正確憑證加入既有組別；已存在的該組提交狀態不改變。ENDED 不再開放新增作答身份。加入須hash交易外驗證，再與end同Activity鎖重查stage/group/verifier並原子插session，測兩種先後。 位置：`backend/app/services/auth.py; backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx; frontend/src/pages/StudentPage.tsx`。依賴：T011。完成證據：QF-M01-07及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T019 [SF01] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M01-08：活動碼無效、密碼錯誤、服務暫時不可用時顯示明確錯誤，不暴露敏感驗證資訊。 位置：`backend/app/services/auth.py; backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx; frontend/src/pages/StudentPage.tsx`。依賴：T011。完成證據：QF-M01-08及必要回歸，結果記`docs/evidence/results.csv`。

**本節checkpoint：** 上述P0案例可獨立以fixture重跑並人工檢視；P1不可標Pass代替完成。共用檔案依序合併，不標[P]。

## SF02 / M02：匯入預覽與映射

- [ ] T020 [SF02] 先在 `backend/tests/integration/test_mapping.py` 寫本節全部QF-M02-xx對應測試與失敗訊號，依 `common/ACCEPTANCE.md` 逐項覆蓋；P1明列未啟用狀態。依賴：T006,T007,T010。
- [ ] T021 [SF02] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M02-01：Guided Notes 原始來源為 Google Sheets；P0 單題官方範本為 6 題／6 格；啟用共同 P1 題組功能時，題組＋單題範本須為 4 題／6 格。 位置：`backend/app/services/mapping.py; backend/app/storage/workbooks.py; frontend/src/components/MappingPreview.tsx`。依賴：T020,T009。完成證據：QF-M02-01及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T022 [SF02] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M02-02：題數與原學習單題號一致；不強制匯入題目敘述，允許只顯示題號。 位置：`backend/app/services/mapping.py; backend/app/storage/workbooks.py; frontend/src/components/MappingPreview.tsx`。依賴：T020,T009。完成證據：QF-M02-02及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T023 [SF02] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M02-03：動態讀取儲存格、合併區間、題號與候選答案格關係；不得以固定列欄或範本座標作解析與匯出通用邏輯。 位置：`backend/app/services/mapping.py; backend/app/storage/workbooks.py; frontend/src/components/MappingPreview.tsx`。依賴：T020,T009。完成證據：QF-M02-03及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T024 [SF02] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M02-04：題號與小題用穩定邏輯 ID；保存來源工作表及答案格位置映射（含合併區間處理）。 位置：`backend/app/services/mapping.py; backend/app/storage/workbooks.py; frontend/src/components/MappingPreview.tsx`。依賴：T020,T009。完成證據：QF-M02-04及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T025 [SF02] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M02-05：顯示解析預覽、無法辨識警告、候選映射；教師可人工校正。 位置：`backend/app/services/mapping.py; backend/app/storage/workbooks.py; frontend/src/components/MappingPreview.tsx`。依賴：T020,T009。完成證據：QF-M02-05及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T026 [SF02] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M02-06：映射缺漏、超出工作表範圍、非允許寫入目標或多題意外共用相同位置時不得確認／開賽。 位置：`backend/app/services/mapping.py; backend/app/storage/workbooks.py; frontend/src/components/MappingPreview.tsx`。依賴：T020,T009。完成證據：QF-M02-06及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T027 [SF02] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M02-07：教師確認映射後本活動使用該版本；活動 ACTIVE 後不得任意換映射影響已提交資料。 位置：`backend/app/services/mapping.py; backend/app/storage/workbooks.py; frontend/src/components/MappingPreview.tsx`。依賴：T020,T009。完成證據：QF-M02-07及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T028 [SF02] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M02-08：結束後只將每題最快有效提交答案寫入對應原題答案格；無有效提交者保持空白／原樣。 位置：`backend/app/services/mapping.py; backend/app/storage/workbooks.py; frontend/src/components/MappingPreview.tsx`。依賴：T020,T009。完成證據：QF-M02-08及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T029 [SF02] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M02-09：原始來源保持不變，另輸出包含原本學習單題目、格式與完成答案的副本，不能以全新摘要表冒充原學習單。 位置：`backend/app/services/mapping.py; backend/app/storage/workbooks.py; frontend/src/components/MappingPreview.tsx`。依賴：T020,T009。完成證據：QF-M02-09及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T030 [SF02] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M02-10：解析與匯出失敗時提供可理解的錯誤，不宣告成功或產生靜默錯位資料。 位置：`backend/app/services/mapping.py; backend/app/storage/workbooks.py; frontend/src/components/MappingPreview.tsx`。依賴：T020,T009。完成證據：QF-M02-10及必要回歸，結果記`docs/evidence/results.csv`。

**本節checkpoint：** 上述P0案例可獨立以fixture重跑並人工檢視；P1不可標Pass代替完成。共用檔案依序合併，不標[P]。

## SF03 / M03：首次有效提交

- [ ] T031 [SF03] 先在 `backend/tests/integration/test_submission.py` 寫本節全部QF-M03-xx對應測試與失敗訊號，依 `common/ACCEPTANCE.md` 逐項覆蓋；P1明列未啟用狀態。依賴：T006,T007,T010。
- [ ] T032 [SF03] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M03-01：開始後全部題號同時可選；每題獨立有效提交序列。 位置：`backend/app/services/submission.py; backend/app/models.py`。依賴：T031,SF01的P0驗收,SF02的P0驗收。完成證據：QF-M03-01及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T033 [SF03] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M03-02：提交檢查活動 ACTIVE、身分正確、該組尚未有效提交本題、答案非空白。 位置：`backend/app/services/submission.py; backend/app/models.py`。依賴：T031,SF01的P0驗收,SF02的P0驗收。完成證據：QF-M03-02及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T034 [SF03] [P1] 實現v1.3/FR-M03-03：題組（P1）須所有小題完整才形成一筆不可拆分的有效提交。 位置：`backend/app/services/submission.py; backend/app/models.py`。依賴：T031,SF01的P0驗收,SF02的P0驗收。完成證據：QF-M03-03及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T035 [SF03] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M03-04：對活動／題號／組別建立唯一有效提交約束，兩裝置競態下只接受一筆。 位置：`backend/app/services/submission.py; backend/app/models.py`。依賴：T031,SF01的P0驗收,SF02的P0驗收。完成證據：QF-M03-04及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T036 [SF03] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M03-05：依系統唯一權威順序記錄各題順位；最快者為勝出，其餘組別可以繼續提交並列後續順位。 位置：`backend/app/services/submission.py; backend/app/models.py`。依賴：T031,SF01的P0驗收,SF02的P0驗收。完成證據：QF-M03-05及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T037 [SF03] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M03-06：已成功提交不能覆寫；被拒絕的空白或非法請求不能占順位。 位置：`backend/app/services/submission.py; backend/app/models.py`。依賴：T031,SF01的P0驗收,SF02的P0驗收。完成證據：QF-M03-06及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T038 [SF03] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M03-07：結束事件後禁止新增有效提交；與並發提交應有明確的先後與交易處理。 位置：`backend/app/services/submission.py; backend/app/models.py`。依賴：T031,SF01的P0驗收,SF02的P0驗收。完成證據：QF-M03-07及必要回歸，結果記`docs/evidence/results.csv`。

**本節checkpoint：** 上述P0案例可獨立以fixture重跑並人工檢視；P1不可標Pass代替完成。共用檔案依序合併，不標[P]。

## SF04 / M04：同步與重連

- [ ] T039 [SF04] 先在 `backend/tests/integration/test_sync.py` 寫本節全部QF-M04-xx對應測試與失敗訊號，依 `common/ACCEPTANCE.md` 逐項覆蓋；P1明列未啟用狀態。依賴：T006,T007,T010。
- [ ] T040 [SF04] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M04-01：教師與學生端都能取得一致 WAITING／ACTIVE／ENDED。 位置：`backend/app/services/projection.py; frontend/src/state/sync.ts`。依賴：T039,SF01的P0驗收,SF02的P0驗收,SF03的P0驗收。完成證據：QF-M04-01及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T041 [SF04] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M04-02：同組某成員成功提交後，其他裝置取得該組已提交狀態，不顯示他組資訊。 位置：`backend/app/services/projection.py; frontend/src/state/sync.ts`。依賴：T039,SF01的P0驗收,SF02的P0驗收,SF03的P0驗收。完成證據：QF-M04-02及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T042 [SF04] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M04-03：離線時顯示「連線中斷／狀態未知」；未經伺服器確認不得宣稱已提交。 位置：`backend/app/services/projection.py; frontend/src/state/sync.ts`。依賴：T039,SF01的P0驗收,SF02的P0驗收,SF03的P0驗收。完成證據：QF-M04-03及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T043 [SF04] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M04-04：重新連線先同步伺服器狀態與本組答案；若送出回覆遺失，先查是否已被接受，再決定處理。 位置：`backend/app/services/projection.py; frontend/src/state/sync.ts`。依賴：T039,SF01的P0驗收,SF02的P0驗收,SF03的P0驗收。完成證據：QF-M04-04及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T044 [SF04] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M04-05：結束後即使舊頁面顯示 ACTIVE，後端也必須拒絕提交。 位置：`backend/app/services/projection.py; frontend/src/state/sync.ts`。依賴：T039,SF01的P0驗收,SF02的P0驗收,SF03的P0驗收。完成證據：QF-M04-05及必要回歸，結果記`docs/evidence/results.csv`。

**本節checkpoint：** 上述P0案例可獨立以fixture重跑並人工檢視；P1不可標Pass代替完成。共用檔案依序合併，不標[P]。

## SF04 / M05：教師控制流程

- [ ] T045 [SF04] 先在 `tests/e2e/teacher.spec.ts` 寫本節全部QF-M05-xx對應測試與失敗訊號，依 `common/ACCEPTANCE.md` 逐項覆蓋；P1明列未啟用狀態。依賴：T006,T007,T010。
- [ ] T046 [SF04] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M05-01：設定組數、分發加入資訊、匯入與確認 Guided Notes 映射。 位置：`backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx`。依賴：T045,SF01的P0驗收,SF02的P0驗收,SF03的P0驗收。完成證據：QF-M05-01及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T047 [SF04] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M05-02：開賽前確認至少有有效題目與完整映射；開始後展示同步狀態。 位置：`backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx`。依賴：T045,SF01的P0驗收,SF02的P0驗收,SF03的P0驗收。完成證據：QF-M05-02及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T048 [SF04] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M05-03：即時檢視全部組別的作答內容、每題提交數與順位。 位置：`backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx`。依賴：T045,SF01的P0驗收,SF02的P0驗收,SF03的P0驗收。完成證據：QF-M05-03及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T049 [SF04] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M05-04：結束操作二次確認；結束後檢視結果與匯出。 位置：`backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx`。依賴：T045,SF01的P0驗收,SF02的P0驗收,SF03的P0驗收。完成證據：QF-M05-04及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T050 [SF04] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M05-05：所有教師特權在後端實際驗證。 位置：`backend/app/services/activity.py; frontend/src/pages/TeacherPage.tsx`。依賴：T045,SF01的P0驗收,SF02的P0驗收,SF03的P0驗收。完成證據：QF-M05-05及必要回歸，結果記`docs/evidence/results.csv`。

**本節checkpoint：** 上述P0案例可獨立以fixture重跑並人工檢視；P1不可標Pass代替完成。共用檔案依序合併，不標[P]。

## SF05 / M06：手機學生互動

- [ ] T051 [SF05] 先在 `tests/e2e/student.spec.ts` 寫本節全部QF-M06-xx對應測試與失敗訊號，依 `common/ACCEPTANCE.md` 逐項覆蓋；P1明列未啟用狀態。依賴：T006,T007,T010。
- [ ] T052 [SF05] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M06-01：活動碼＋組別密碼驗證；同組多人加入。 位置：`frontend/src/pages/StudentPage.tsx; frontend/src/components/AnswerForm.tsx; backend/app/services/projection.py`。依賴：T051,SF01的P0驗收,SF02的P0驗收,SF03的P0驗收。完成證據：QF-M06-01及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T053 [SF05] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M06-02：開始後顯示全部可選題號；同組已提交者顯示唯讀或禁用狀態。 位置：`frontend/src/pages/StudentPage.tsx; frontend/src/components/AnswerForm.tsx; backend/app/services/projection.py`。依賴：T051,SF01的P0驗收,SF02的P0驗收,SF03的P0驗收。完成證據：QF-M06-02及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T054 [SF05] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M06-03：送出前完整性驗證；狀態明確區分成功、重送拒絕、未開始、已結束、斷線與錯誤。 位置：`frontend/src/pages/StudentPage.tsx; frontend/src/components/AnswerForm.tsx; backend/app/services/projection.py`。依賴：T051,SF01的P0驗收,SF02的P0驗收,SF03的P0驗收。完成證據：QF-M06-03及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T055 [SF05] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M06-04：結束前只可讀本組提交狀態與已公布活動階段；不得經 UI 或 API 看到其他組答案、進度或名次。 位置：`frontend/src/pages/StudentPage.tsx; frontend/src/components/AnswerForm.tsx; backend/app/services/projection.py`。依賴：T051,SF01的P0驗收,SF02的P0驗收,SF03的P0驗收。完成證據：QF-M06-04及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T056 [SF05] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M06-05：結束後揭曉逐題勝出組別與答案，手機可用且動畫可略過。 位置：`frontend/src/pages/StudentPage.tsx; frontend/src/components/AnswerForm.tsx; backend/app/services/projection.py`。依賴：T051,SF01的P0驗收,SF02的P0驗收,SF03的P0驗收。完成證據：QF-M06-05及必要回歸，結果記`docs/evidence/results.csv`。

**本節checkpoint：** 上述P0案例可獨立以fixture重跑並人工檢視；P1不可標Pass代替完成。共用檔案依序合併，不標[P]。

## SF06 / M07：結果回填報表

- [ ] T057 [SF06] 先在 `backend/tests/integration/test_results_export.py` 寫本節全部QF-M07-xx對應測試與失敗訊號，依 `common/ACCEPTANCE.md` 逐項覆蓋；P1明列未啟用狀態。依賴：T006,T007,T010。
- [ ] T058 [SF06] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M07-01：每題一名勝出組別（最快有效提交），其餘組別保留順位。 位置：`backend/app/services/export.py; backend/app/services/projection.py; frontend/src/components/Results.tsx`。依賴：T057,SF01的P0驗收,SF02的P0驗收,SF03的P0驗收。完成證據：QF-M07-01及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T059 [SF06] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M07-02：教師可查看完整歷程；學生只在 ENDED 後取得他組結果。 位置：`backend/app/services/export.py; backend/app/services/projection.py; frontend/src/components/Results.tsx`。依賴：T057,SF01的P0驗收,SF02的P0驗收,SF03的P0驗收。完成證據：QF-M07-02及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T060 [SF06] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M07-03：無人有效提交題目沒有勝出者；不填寫假答案。 位置：`backend/app/services/export.py; backend/app/services/projection.py; frontend/src/components/Results.tsx`。依賴：T057,SF01的P0驗收,SF02的P0驗收,SF03的P0驗收。完成證據：QF-M07-03及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T061 [SF06] [P0（含FR內明示P1條件時另測）] 實現v1.3/FR-M07-04：依教師已確認映射輸出獨立完成版 Guided Notes，保留原內容與必要版面格式。 位置：`backend/app/services/export.py; backend/app/services/projection.py; frontend/src/components/Results.tsx`。依賴：T057,SF01的P0驗收,SF02的P0驗收,SF03的P0驗收。完成證據：QF-M07-04及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T062 [SF06] [P1] 實現v1.3/FR-M07-05：CSV 匯出題號、小題、組別、答案、有效提交序號／順位及勝出標示，與畫面內容一致。 位置：`backend/app/services/export.py; backend/app/services/projection.py; frontend/src/components/Results.tsx`。依賴：T057,SF01的P0驗收,SF02的P0驗收,SF03的P0驗收。完成證據：QF-M07-05及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T063 [SF06] [P1] 實現v1.3/FR-M07-06：組別勝出題數、有效參與題數摘要，不能視為答對率。 位置：`backend/app/services/export.py; backend/app/services/projection.py; frontend/src/components/Results.tsx`。依賴：T057,SF01的P0驗收,SF02的P0驗收,SF03的P0驗收。完成證據：QF-M07-06及必要回歸，結果記`docs/evidence/results.csv`。
- [ ] T064 [SF06] [P1] 實現v1.3/FR-M07-07：簡潔的結算揭曉效果，不影響匯出或功能。 位置：`backend/app/services/export.py; backend/app/services/projection.py; frontend/src/components/Results.tsx`。依賴：T057,SF01的P0驗收,SF02的P0驗收,SF03的P0驗收。完成證據：QF-M07-07及必要回歸，結果記`docs/evidence/results.csv`。

**本節checkpoint：** 上述P0案例可獨立以fixture重跑並人工檢視；P1不可標Pass代替完成。共用檔案依序合併，不標[P]。

- [ ] T065 [SF07] 在backend/tests/integration/test_sheets_url.py寫合法來源、權限不足、host/redirect/SSRF測試，再建backend/app/services/sheets_import.py接回MappingService；不得新增無授權OAuth grant。 依賴：SF02的P0驗收。

- [ ] T066 [P1] 補tests/e2e/extensions.spec.ts：題組所有part同筆、四題六格、CSV安全匯出、win/participation摘要、可skip動畫、URLadapter；兩組對齊啟用清單。 依賴：SF01–SF06的P0驗收。

- [ ] T067 [SECURITY] 在backend/tests/integration/test_authorization_matrix.py逐endpoint測匿名/member/別活動teacher/owner；檢查snapshot/ETag無跨組洩漏、CSRF、cookie、logs無秘密。 依賴：SF01–SF06的P0驗收。

- [ ] T068 [RACE] 在backend/tests/integration/test_races.py各100輪同組、跨組、submit-vs-end；核對權威DB、唯一、event_seq/rank/ended邊界；保存去敏原始結果。 依賴：SF03的P0驗收。

- [ ] T069 [RECOVERY] 按docs/failure-migration.md實作backend/tests/integration/test_recovery.py：三phase restart、lost response、DB失效、source遺失、磁碟滿、key遺失。 依賴：SF01–SF06的P0驗收。

- [ ] T070 [LIMITS] 執行tests/e2e/limits-and-latency.spec.ts，QF-S10邊界與至少100事件sync p95，記硬體/實際人數/版本；未核定數值不得Pass。 依賴：T008,SF04的P0驗收。

- [ ] T071 [MANUAL] 由非該模組作者依docs/manual-acceptance.md跑教師＋A1/A2＋B1完整流程，官方兩範本/移位變體/人工格式檢查，逐項留證據。 依賴：SF01–SF07選定範圍實作與自動測試完成。

- [ ] T072 [DIAGRAM] 實作後逐列完成docs/diagram-code-review.md，code↔3圖雙向查核、必要修改圖、CLI重新渲染PNG、版本hash與人工簽核。 依賴：功能實作完成。

- [ ] T073 [PARITY] 完成docs/handoff/parity-and-rubric.md雙組47FR+P1比較與來源版本；差異先共同變更，不默默忽略。 依賴：MANUAL/DIAGRAM驗收完成。

- [ ] T074 [DELIVERY] 依docs/handoff/demo-and-submission.md錄≤5min YouTube影片並檢查權限，整理AI對話/模型用量/分工/心得；GitHub branch/PR須實際紀錄，未授權不推送。 依賴：PARITY驗收完成。

- [ ] T075 [RELEASE] 確認EXT-01/02/03、表單開放與正確deadline時區，正式提交前人工核對repo/video/records；未授權不代送表單。 依賴：DELIVERY完成。

## Parallel / delivery strategy

兩人分工建議：A負責identity/transaction/projection；B負責workbook/teacher UI/student UI，雙方交叉review。SF01與SF02在foundation後可分支平行，合併共用model時指定一位owner；SF03要等兩者核心；SF04/05 UI可在穩定契約下分開檔案平行；SF06與P1在P0可跑後增補。不得只為平行而跳過驗證。
每次只取可驗收小task，先紅測試再綠再refactor；相同檔案同時間只由一人修改。每個PR描述FR/QF、圖影響與實際測試，不填虛構Pass。機器analyze/converge不得替代人工驗收或PNG gate。

未執行任務以[ ]保留；只有完整證據與review後才勾。角色名稱尚未指定到真實組員。
