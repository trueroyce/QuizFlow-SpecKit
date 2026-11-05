# API Contract：QuizFlow v0.1 draft

這是實作契約，不是已存在API。JSON走同origin；所有state-changing request檢查Origin/CSRF並由server授權。id為opaque UUID，密碼/工作階段token只在必要安全流程使用，不進URL/query/log。Content-Type與大小白名單。所有學生/教師資料回應no-store。

## Endpoints / Permissions

| Method / Path | 身分與階段 | Request | Success / side effect |
|---|---|---|---|
| POST /api/teacher/session | 管理密碼驗證；限流 | password | 200，HttpOnly teacher cookie；不回secret |
| DELETE /api/teacher/session | 教師session | CSRF | 204，撤銷自己session |
| POST /api/teacher/activities | 教師 | groupCount | 201，activity＋恰N組；密碼分發資料僅owner |
| GET /api/teacher/activities/{id}/join-info | owning teacher | — | 200，活動碼與各組密碼；無公共cache |
| POST /api/member/session | WAITING/ACTIVE | activityCode,groupId,groupPassword | 201，member cookie；group由驗證結果固定 |
| DELETE /api/member/session | member | CSRF | 204，撤銷自己session但不刪group提交 |
| GET /api/activities/{id}/self | member/owner | — | 200，自己的role-scoped snapshot |
| POST /api/teacher/activities/{id}/workbooks | owner,WAITING | multipart xlsx | 201 sourceId+candidate map/warnings；不自動確認 |
| GET /api/teacher/activities/{id}/mapping | owner | — | 200 preview，sheet/anchor/merge/confidence/reason |
| PATCH /api/teacher/activities/{id}/mapping | owner,WAITING | expectedRevision,targets,selectedSheets | 200新revision；409 stale；不越過確認 |
| POST /api/teacher/activities/{id}/mapping/confirm | owner,WAITING | expectedRevision | 200 confirmed version或422 mapping errors |
| POST /api/teacher/activities/{id}/start | owner,WAITING | mappingVersionId | 200 ACTIVE、凍結版本；不接受未確認或不完整映射 |
| POST /api/activities/{id}/questions/{qid}/submissions | verified member | requestId,mappingVersionId,answers[{partId,text}] | 201只回本組receipt；重播200；新答案只能ACTIVE |
| GET /api/teacher/activities/{id}/snapshot | owner | — | 200 phase+所有組別答案/順位/題提交數 |
| POST /api/teacher/activities/{id}/end | owner,ACTIVE | confirmed:true | 200 ENDED；重送既有ENDED不增加序列 |
| GET /api/activities/{id}/results | existing member/owner | — | member ENDED才200；teacher可讀相應狀態全部結果 |
| POST /api/teacher/activities/{id}/exports | owner,ENDED | kind:xlsx或csv | 201完整artifact，或202 job；結果必須可查狀態 |
| GET /api/teacher/activities/{id}/exports/{eid} | owner | — | 200狀態；COMPLETE才附同origin授權下載路徑 |
| GET /api/teacher/activities/{id}/exports/{eid}/download | owner,COMPLETE | — | 200 binary；不可藉eid跨活動下載 |
| POST /api/teacher/activities/{id}/sheets-import | owner,WAITING,P1 | validatedSheetsUrl | 同xlsx candidate流程；權限不足明示 |

共同限流提案：每(輸入活動碼,目標組別,來源)的rolling60秒內10次failed join；第10次失敗本身回JOIN_INVALID，之後拒絕後續join60秒並附retry-after，拒絕請求不重設期限；成功驗證不累積失敗。值仍待實際兩組核定。

加入前可查活動的組別顯示名稱清單供選組，但不得暴露密碼、成員數、已提交題數、答案或順位；建議 `GET /api/join-options?activityCode=...` 僅回活動基本狀態與組別label/id，統一限流。活動碼不是私密授權，組別密碼才是加入驗證一部分。若想不公開清單，可使用老師分發groupId的加入連結，但不得在link帶密碼/token。

## 加入交易與end競態

POST /api/member/session先在交易外驗證password hash；通過後鎖與end相同Activity列，在鎖內重讀phase、group/activity binding及credential verifier/version一致性，僅WAITING/ACTIVE才插入MemberSession並commit。驗證到commit間若end先取得鎖，回ACTIVITY_ENDED且不插session/不發cookie；join先commit則是既有成員，可在end後讀結果但不能新增答案。匿名或失效session不得藉ENDED重新驗證新增作答身分。失敗登錄不取得長時間Activity鎖。

驗收QF-M01-07/QF-S04：在hash完成後設barrier，分別強制join-first與end-first，核對session表、cookie與活動狀態。cookie傳輸遺失不意味需要重設組別提交；不得為了補cookie在ENDED核發另一新身份。

## 三種response projection

1. TeacherSnapshot：activity/state, question display IDs, group display IDs,全部有效提交raw text、accepted_event_seq、per-question rank、counts。只有owning teacher。
2. MemberSnapshot（WAITING/ACTIVE）：activity/state, questions/required parts, ownGroup id/name, ownSubmissions[qid,answers,status,receiptId,requestId]。**不得包含rank（即使本組）、他組submitCount、他組memberCount、全域event_seq、全域updatedAt或由他組內容造成的ETag。** 跨組事件不應改變同phase下此回應的業務payload。
3. FinalSnapshot（ENDED）：題號、逐題各組有效答案與rank/winner、未答明示、選用summary。密碼/session/internal source path仍永不公開。

Response在read-only REPEATABLE READ交易的一致snapshot讀session、state及rows，再以該state判權限，不能先回ACTIVE header卻附ENDED公開資料。Teacher、Member session cookie名稱分開且role不可由body選；驗收用完全隔離browser contexts。

## Request / response examples（無真實秘密）

```json
{"requestId":"client-generated-uuid","mappingVersionId":"confirmed-version-uuid","answers":[{"partId":"part-uuid","text":"  學生原答案\n第二行  "}]}
```

首次成功201：
```json
{"status":"accepted","receiptId":"submission-uuid","requestId":"client-generated-uuid","questionId":"question-uuid","answers":[{"partId":"part-uuid","text":"  學生原答案\n第二行  "}]}
```

requestId去重scope為(activity,經驗證group,requestId)，不包含question；canonical payload含questionId、mappingVersionId、按partId排序且保留exact raw text的answers。跨question或mapping重用requestId為conflict。原requestId同payload重播200同receipt不新增資料；同requestId不同payload409；另一requestId同組同題409 ALREADY_SUBMITTED並可附安全本組receipt。此不區分或暴露其他組是否已答。當活動已ENDED且查到原requestId，只確認先前已接受，不「重新接受」。body裡額外groupId/unknown fields明確拒絕422而非當作授權。

## Error Contract

`{error:{code,message,retryable,correlationId,details?}}`，details僅含本人可知資訊。訊息繁體中文，代碼穩定。未知活動與錯密碼的登入訊息採「活動或組別資訊不正確」避免敏感驗證差異；可對服務失敗另顯示暫時不可用。

| HTTP | Code | 不變條件/回復 |
|---|---|---|
| 400 | INVALID_REQUEST / INVALID_SOURCE_URL | 不改資料；教使用者修正 |
| 401 | SESSION_REQUIRED / SESSION_EXPIRED / JOIN_INVALID | 不改資料；ACTIVE可再驗證；ENDED不新增身份 |
| 403 | FORBIDDEN / RESULTS_NOT_PUBLIC | 不改資料；不附他組資料 |
| 404 | RESOURCE_NOT_FOUND | 不揭露跨活動敏感存在性 |
| 409 | NOT_STARTED / ACTIVITY_ENDED / ALREADY_SUBMITTED / MAPPING_FROZEN / REVISION_CONFLICT / REQUEST_ID_CONFLICT | 不新增提交、不覆寫；回可理解狀態 |
| 413 | FILE_TOO_LARGE / EXPANSION_TOO_LARGE | 不持久化可用workbook |
| 422 | INCOMPLETE_ANSWER / INVALID_PART_SET / INVALID_MAPPING / UNSUPPORTED_WORKBOOK | 錯誤定位到自己的part或教師mapping |
| 429 | RATE_LIMITED | retry-after；不回密碼有效性 |
| 503 | TEMPORARILY_UNAVAILABLE / EXPORT_UNAVAILABLE | 顯示未確認；先重查accepted狀態 |

資料庫unique violation與鎖timeout必須轉成契約錯誤，不回SQL/stack/secret。網路中斷後client不能從503/timeout推論交易一定rollback，仍先GET self。

## 狀態與傳輸安全測試

每個teacher endpoint用匿名/member/他活動teacher/正確owner四種身分；member endpoint用跨activity與竄改group；results在三phase；download用別人的eid；CSRF與Origin錯誤不得有副作用。輸入字串用React文字節點，禁止dangerouslySetInnerHTML。URL adapter不得SSRF任意下載，規則見plan；實際OAuthgrant建立另走明確授權流程。
