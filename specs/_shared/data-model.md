# Data Model：QuizFlow（草案）

藍圖：`../../diagrams/class.puml`。全部為預定schema，不是已執行migration。UUID為內部ID，display題號永不作跨表唯一識別。

| 實體 | 主要欄位 | 不變條件 |
|---|---|---|
| Activity | id, owner_id, activity_code, state, event_seq, frozen_mapping_version_id, ended_event_seq | activity_code唯一；state單向；event_seq只由有效提交/成功end增加 |
| Group | id, activity_id, display_name, password_verifier, password_version, password_display_ciphertext | unique(activity,id/name)；plaintext不持久化；password_version初始1，任何未來憑證更動需遞增供join重查（本版不新增重設功能）；顯示密文僅owner可解 |
| TeacherSession | id, teacher_id, token_hash, created_at,last_seen,expires_at,revoked_at | server-side；驗證owner；不受group password替代 |
| MemberSession | id, activity_id,group_id,token_hash,created_at,last_seen,expires_at,revoked_at | composite FK(group_id,activity_id)；不可改組；新加入僅WAITING/ACTIVE |
| Workbook | id,activity_id,storage_key,sha256,bytes,source_kind,source_sheet_metadata | 原始bytes不可變；來源key不可由URL任意指定 |
| MappingVersion | id,activity_id,workbook_id,revision,status,confirmed_at | DRAFT/CONFIRMED/FROZEN；新匯入產新version；freeze後不可編輯 |
| Question | id,activity_id,mapping_version_id,display_number,source_sheet,display_order | 必須屬freeze map；同表同題顯示規則由教師確認 |
| QuestionPart | id,question_id,label,part_order | P0恰一part；P1可多part；完整集合由server定 |
| AnswerTarget | id,mapping_version_id,question_part_id,sheet_name,canonical_anchor,merge_range,allowed_reason | unique(version,sheet,anchor)；每part一target；不能公式/題目區 |
| Submission | id,activity_id,question_id,group_id,mapping_version_id,request_id,payload_hash,accepted_event_seq,accepted_at | unique(activity,question,group)；unique(activity,event_seq)；unique(activity,group,request_id) |
| SubmissionAnswer | submission_id,question_part_id,answer_text | unique(submission,part)；required set恰完整；原文保存 |
| ExportArtifact | id,activity_id,mapping_version_id,source_hash,result_fingerprint,kind,status,path,error_code | ENDED才生成；只在重新開啟驗證後COMPLETE |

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

Export：REQUESTED → RUNNING → COMPLETE或FAILED。FAILED只可產生新嘗試，不改source/submit資料，下載端點只提供COMPLETE。

## Session恢復

MemberSession新增必須與Activity end持有同一Activity row lock；hash在交易外驗，鎖內重新查phase/group/verifier，再原子插入。join-before-end合法、end-before-join拒絕，不能憑較早的phase讀值核發。

opaque token cookie在HttpOnly、SameSite嚴格、HTTPS時Secure；本機HTTP例外需明確loopback-only配置。閒置8h/最長24h為共同提案；原session未過期可恢復同組。過期時ACTIVE重新驗證產新session但既有Group提交不變；ENDED不建立新作答身份，若已失效且無有效既有身份不得假稱能恢復，提示教師協助查看公開結果。瀏覽器清除cookie不是重置首答權。

## 索引與資料保留

(activity_id,question_id,accepted_event_seq)、(activity_id,group_id,question_id)、token_hash與activity_code索引用於核心查詢。資料保留到團隊明確清理；不在示範/重啟時自動清除。資料庫與原件備份必須配對；原件遺失不能用空白新表替代完成版。
