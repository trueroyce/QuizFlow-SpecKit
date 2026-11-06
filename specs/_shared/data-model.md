# Data Model：QuizFlow（草案）

藍圖：`../../diagrams/class.puml`。全部為預定schema，不是已執行migration。UUID為內部ID，display題號永不作跨表唯一識別。

| 實體 | 主要欄位 | 不變條件 |
|---|---|---|
| Activity | id, owner_id, activity_code, state, event_seq, frozen_mapping_version_id, ended_event_seq | activity_code唯一，6碼，字集同組別密碼（本線立場待核定）；state單向；event_seq只由有效提交/成功end增加 |
| Group | id, activity_id, display_name, password_verifier, password_version, password_display_ciphertext | unique(activity,id/name)；display_name自動為「第 N 組」；plaintext不持久化；password_version初始1，任何未來憑證更動需遞增供join重查（本版不新增重設功能）；顯示密文僅owner可解 |
| TeacherSession | id, teacher_id, token_hash, created_at,last_seen,expires_at,revoked_at | server-side；驗證owner；不受group password替代 |
| MemberSession | id, activity_id,group_id,token_hash,created_at,last_seen,expires_at,revoked_at | composite FK(group_id,activity_id)；不可改組；新加入僅WAITING/ACTIVE |
| Workbook | id,activity_id,source_kind,immutable_storage_key,original_filename,original_hash,bytes,original_id,snapshot_id,source_sheet_metadata,canonical_structure_fingerprint,fingerprint_version | xlsx原始bytes不可變；Google原生須完整workbook snapshot並凍結，original_id與snapshot_id分離；原件與snapshot皆禁止回填；original_hash/bytes只適用xlsx，不偽裝Google原生byte hash |
| MappingVersion | id,activity_id,workbook_id,revision,status,confirmed_at,snapshot_id,canonical_structure_fingerprint,fingerprint_version,draft_document,created_at | DRAFT/CONFIRMED/FROZEN；綁同一snapshot及canonical structure fingerprint；新匯入產新version；freeze後不可編輯 |
| Question | id,activity_id,mapping_version_id,display_number,source_sheet,display_order | 必須屬freeze map；同表同題顯示規則由教師確認 |
| QuestionPart | id,question_id,label,part_order | P0恰一part；P1可多part；完整集合由server定 |
| AnswerTarget | id,mapping_version_id,question_part_id,worksheet_identity,snapshot_sheet_id,sheet_name,canonical_merged_anchor,merged_range,canonical_structure_fingerprint,allowed_reason | unique(version,worksheet_identity,canonical_merged_anchor)；每part一target；canonical merge anchor必須由實際merge確認；教師確認覆寫有文字的格子時記於allowed_reason；不能公式/題目／小題標記區；不假定複製sheetId不變 |
| Submission | id,activity_id,question_id,group_id,mapping_version_id,request_id,payload_hash,accepted_event_seq,accepted_at | unique(activity,question,group)；unique(activity,event_seq)；unique(activity,group,request_id) |
| SubmissionAnswer | submission_id,question_part_id,answer_text | unique(submission,part)；required set恰完整；原文保存 |
| ExportArtifact | id,activity_id,mapping_version_id,source_hash,snapshot_id,completed_id,operation_id,result_fingerprint,kind,status,path,error_code,worksheet_identity_map,expected_write_set,written_cells | ENDED才生成；native original/snapshot/completed三ID不同，completed只從frozen snapshot複製；先讀回驗證才COMPLETE；timeout為UNKNOWN待reconcile，不可盲重試 |

MappingVersion.draft_document 只存確認前的候選與教師校正；確認後才建立 Question、QuestionPart、AnswerTarget。這與 class 圖「draft 候選不是 confirmed target」的註記一致。

ExportArtifact為實作層暫存/稽核紀錄，非新的業務權威；class圖已標為technical artifact cache/audit，正式schema確認與實作後仍須對照檢查。

## 資料庫約束與交易內檢查

- foreign keys用複合(activity_id,id)等鍵約束Group/Question/MappingVersion跨活動一致；不能僅靠UUID「看起來不會撞」。
- application transaction再確認question.mapping_version_id等於Activity.frozen_mapping_version_id；constraints做最後防線。
- SubmissionAnswer的part必須屬Submission.question；可用複合FK(submission_id,question_id)與(question_part_id,question_id)，或同等DB約束，禁止僅UI驗證。
- required parts集合大小及每題恰一target屬跨列不變條件，在confirm/submit鎖內驗證。提交中不存在「先接受主表、之後補小題」路線。
- 狀態transition只有ActivityService；DB schema檢查合法enum，service不可逆且所有路徑同鎖。沒有更新答案的API。
- requestId以(activity,group,request_id)唯一；canonical payload hash包含questionId、mappingVersionId及按partId排序的原文answers。跨題/版本重用ID是conflict，不可當另一新請求。
- rank非獨立可編輯欄：對同question依accepted_event_seq排序取得1..n，winner=rank1。拒絕不占位；跨題的event_seq間隔不影響名次連續。
- timestamps只做診斷，不決定順序；對外顯示時間需標時區，課程deadline仍獨立確認。

## 狀態圖（文字規則）

Activity：WAITING --start(valid confirmed map)--> ACTIVE --end(owning teacher confirmed)--> ENDED。不能逆轉，不能WAITING直接end。

Mapping：DRAFT --validated+teacher confirmed--> CONFIRMED --activity start--> FROZEN。WAITING重校正建立revision或新version；CONFIRMED的修改需取消確認再驗；FROZEN不可改。

Export：REQUESTED → RUNNING → COMPLETE／FAILED／UNKNOWN。Google copy與write非原子；UNKNOWN先以operation_id、已知副本ID與寫入讀回判定結果，不能宣稱成功或盲目重做copy。只有確認未執行或已查明可安全接續，才使用相同frozen mapping／snapshot與結果指紋重試；不自動刪除副本或擴權。只提供已驗證COMPLETE成果。與共同附錄的狀態語意對照：REQUESTED／RUNNING=pending，COMPLETE=verified，FAILED=failed，UNKNOWN=unknown；內部命名不同不改成功／未知的使用者語意。

## Session恢復

MemberSession新增必須與Activity end持有同一Activity row lock；hash在交易外驗，鎖內重新查phase/group/verifier，再原子插入。join-before-end合法、end-before-join拒絕，不能憑較早的phase讀值核發。

opaque token cookie在HttpOnly、SameSite嚴格、HTTPS時Secure；本機HTTP例外需明確loopback-only配置。閒置8h/最長24h為共同提案；原session未過期可恢復同組。過期時ACTIVE重新驗證產新session但既有Group提交不變；ENDED不建立新作答身份，若已失效且無有效既有身份不得假稱能恢復，提示教師協助查看公開結果。瀏覽器清除cookie不是重置首答權。

## 索引與資料保留

(activity_id,question_id,accepted_event_seq)、(activity_id,group_id,question_id)、token_hash與activity_code索引用於核心查詢。資料保留到團隊明確清理；不在示範/重啟時自動清除。資料庫與原件備份必須配對；原件遺失不能用空白新表替代完成版。

## 原生Sheets資料血緣與指紋

詳細工程驗證見[共同Sheets計畫](../../common/SHEETS-FEASIBILITY.md)。originalId僅來源，snapshotId為完整原生workbook複本且凍結，completedId由同一snapshot產生，三者不能混用。snapshot不得因匯出而重新讀原件或重建；來源後改動只能進入新版本，不能改既有活動。

canonical structure fingerprint依有版本的canonical序列化涵蓋worksheet identity／順序、grid範圍與空白表示、題目及part識別、merge ranges／anchors、所有格值／型別／公式與必要格式，包括答案目標格原值；不能只記非目標。它不把copy後可能改變的sheetId直接當跨檔相等依據。須建立並核對snapshot worksheet identity→completed sheetId對照，缺漏、重名歧義、結構改動或目標衝突即拒絕寫入。source fingerprint與completed驗證使用不同規則：前者不豁免任何目標格，後者僅允許本次有winner且實際寫入格的值差異，未作答目標亦須等於snapshot；Google原生不是.xlsx SHA。

題組來源G5/G6/G8/G9為小題標記，禁止覆寫。H5/H6/H8/H9及G11/G13只是官方fixture候選oracle，須讀實際merge核對canonical anchor；動態解析不可寫死座標或假定所有空白為答案格。

凍結是產品寫入guard與讀回指紋不變條件，不宣稱第三方ACL已被改成唯讀。若外部仍可修改snapshot，匯出前指紋比對必須偵測並拒絕；不得為了凍結擅自改分享或擴權。故障注入僅用專用可復原測試副本，不修改官方原表。

### 可機器查核的來源／完成版不變條件

- SOURCE_FINGERPRINT：來源canonical fingerprint包含全部tabs所有格的值／型別／公式，包括所有答案目標格的原值；不以mapping targets遮罩排除任何來源格。
- COMPLETED_DIFF：完成版比較只豁免本次真正有winner且實際寫入的cells；未作答格不豁免且須與snapshot一致，不得豁免所有mapping targets。
- RUNTIME_VERIFIED：每次匯出COMPLETE／verified由機器讀回核對決定；GS-F04／GS-F08人工驗收另行記錄，不是每次匯出runtime人工gate。

先由本次最終有效winner及其完整parts算出expected_write_set E，再記錄實際寫入且成功讀回的written_cells W。成功必須W=E，各格須與該winner原文字串相同且型別為string、沒有公式。不能藉少記W逃過缺寫偵測，也不能把僅有mapping、沒有winner或未實際寫入的格列入W。

完成版只有W內格的答案value／valueType／formula依預期文字規則與snapshot不同；W外全部格（含未作答的mapping targets）必須連同空白狀態、值、型別與公式保持snapshot原樣。必要格式、merge、worksheet metadata等在W內也不得豁免。來源／snapshot再次核對一律使用完整fingerprint，不使用W遮罩；任何答案原值被改亦須偵測。
