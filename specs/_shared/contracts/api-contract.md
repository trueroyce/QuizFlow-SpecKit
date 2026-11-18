# API Contract：QuizFlow v0.1 draft

這是實作契約，不是已存在API。JSON走同origin；所有state-changing request檢查Origin/CSRF並由server授權。id為opaque UUID，密碼/工作階段token只在必要安全流程使用，不進URL/query/log。Content-Type與大小白名單。所有學生/教師資料回應no-store。

## Endpoints / Permissions

| Method / Path | 身分與階段 | Request | Success / side effect |
|---|---|---|---|
| POST /api/teacher/session | 管理密碼驗證；限流 | password | 200，HttpOnly teacher cookie；不回secret |
| GET /api/teacher/session | 教師session | — | 200，供頁面重新整理時確認登入狀態 |
| DELETE /api/teacher/session | 教師session | CSRF | 204，撤銷自己session |
| GET /api/teacher/activities | 教師 | — | 200，自己擁有的活動清單（id、activityCode、name、state） |
| POST /api/teacher/activities | 教師 | groupCount（2～20的整數，本線立場待核定）、name?（選填，去前後空白，最多 60 字、不含控制字元；本線，2026-11-12） | 201，activity＋恰N組＋name（未填為 null）；密碼分發資料僅owner；組別名稱「第 N 組」；name 只回給 owner，不出現在學生端回應 |
| GET /api/teacher/activities/{id}/join-info | owning teacher | — | 200，活動碼與各組密碼；無公共cache |
| GET /api/join-options | 匿名；統一限流 | activityCode | 200，活動基本狀態與組別label/id；不含密碼、成員數或進度 |
| POST /api/member/session | WAITING/ACTIVE | activityCode,groupId,groupPassword（活動碼與密碼先轉大寫並去前後空白） | 201，member cookie；group由驗證結果固定 |
| GET /api/member/session | member | — | 200，自己的activityId、groupId、組別名稱；供重新整理恢復原組 |
| DELETE /api/member/session | member | CSRF | 204，撤銷自己session但不刪group提交 |
| GET /api/activities/{id}/self | member/owner | — | 200，自己的role-scoped snapshot |
| POST /api/teacher/activities/{id}/workbooks | owner,WAITING | multipart xlsx | 201 sourceId+candidate map/warnings（含不支援物件清單）；不自動確認；題組（一題多個小題）保留為同一題，不拆題（2026-11-12 起可確認，原為 P0 阻擋） |
| POST /api/teacher/activities/{id}/example | owner,WAITING | kind：single（單題範例）或 grouped（題組範例） | 201 同 workbooks 的 preview；讀 `backend/app/samples/` 的兩份官方範本，走與上傳相同的 import_workbook；活動已開始 409 MAPPING_FROZEN；其他 kind 422；非 owner 404（本線，2026-11-12） |
| GET /api/teacher/activities/{id}/mapping | owner | — | 200 preview，sheet/anchor/merge/previewText/confidence/reason |
| PATCH /api/teacher/activities/{id}/mapping | owner,WAITING | expectedRevision,targets,selectedSheets（可改答案格、增刪題目；有文字的格子須overwriteConfirmed） | 200新revision；409 stale；不越過確認；公式、題目文字、小題標記一律拒絕 |
| POST /api/teacher/activities/{id}/mapping/confirm | owner,WAITING | expectedRevision,acknowledgedWarnings | 200 confirmed version或422 mapping errors；有未確認的不支援物件警告時422 |
| POST /api/teacher/activities/{id}/start | owner,WAITING | mappingVersionId | 200 ACTIVE、凍結版本；不接受未確認或不完整映射 |
| POST /api/activities/{id}/questions/{qid}/submissions | verified member | requestId,mappingVersionId,answers[{partId,text}] | 201只回本組receipt；重播200；新答案只能ACTIVE |
| GET /api/teacher/activities/{id}/snapshot | owner | — | 200 phase+所有組別答案/順位/題提交數 |
| POST /api/teacher/activities/{id}/end | owner,ACTIVE | confirmed:true | 200 ENDED；重送既有ENDED不增加序列 |
| GET /api/activities/{id}/results | existing member/owner | — | member ENDED才200，否則403 RESULTS_NOT_PUBLIC；teacher可讀相應狀態全部結果；逐題winner、各組順位與答案；`summary`：每組 groupId、groupName、submitted（有效提交題數）、fastest（最快題數），沒有提交的組別為 0，不含答對率（本線，FR-M07-06，2026-11-12） |
| POST /api/teacher/activities/{id}/exports | owner,ENDED | kind:xlsx或已授權sheets（本線 csv 改由下一列 GET 提供，此處回 422 並指向該路徑，2026-11-12）；operationId | 201已驗證artifact，或202 job；UNKNOWN只回待核對，不給成功或完成連結 |
| GET /api/teacher/activities/{id}/results.csv | owner,ENDED | — | 200 `text/csv; charset=utf-8`，UTF-8 BOM；欄位：題號、工作表（同號跨表時才有值）、小題（題組才有值）、組別、順位、是否最快、答案；每筆有效提交的每個小題一列，與 results 同一份資料；以 =、+、-、@、Tab、CR 開頭的儲存格前加單引號；未結束 409 NOT_STARTED；非 owner 404、未登入 401（本線，FR-M07-05，2026-11-12） |
| GET /api/teacher/activities/{id}/exports/{eid} | owner | — | 200狀態；COMPLETE才附授權下載路徑或核實可存取的completed copy連結，並附unpreservedObjects與noWinners提示；不自動擴權 |
| POST /api/teacher/activities/{id}/exports/{eid}/restore | owner；來源匯出為已完成的原生寫回 | operationId | 201 還原結果（restoredCells、keptCells、openUrl）；同一 operationId 重送 200 原結果；只把仍等於本系統寫入值的答案格改回備份快照值，被他人改過的格列在 keptCells 不動；讀回核對失敗 503 VERIFY_FAILED（2026-11-17 晚） |
| GET /api/teacher/activities/{id}/exports/{eid}/download | owner,COMPLETE | — | 200 binary，檔名「原檔名_完成版.xlsx」且經安全處理；不可藉eid跨活動下載 |
| POST /api/teacher/activities/{id}/sheets-import | owner,WAITING,P1 | validatedSheetsUrl,operationId | 完整native workbook snapshot後同candidate→preview→confirm流程；權限不足明示，不退回宣稱成功 |
| GET /api/teacher/google/status | 教師 | — | 200 connected、email、configured、pickerConfigured、source（environment／web／null）、unreadable、redirectUri、defaultRedirectUri；**任何情況都不回傳用戶端密鑰或 Picker API 金鑰**（本線，2026-11-12） |
| POST /api/teacher/google/config | 教師；CSRF | clientId（須以 .apps.googleusercontent.com 結尾）、clientSecret、redirectUri?（空白時用 `{allowed_origins[0]}/api/teacher/google/callback`）、pickerApiKey?、projectNumber?（純數字，與 pickerApiKey 一起填或都不填）；前後空白去除 | 200 同 status；密鑰與 API 金鑰以 DisplayCipher 加密存本機資料庫；422 INVALID_REQUEST（details.field）；環境變數已提供完整用戶端時 409 GOOGLE_CONFIG_FROM_ENVIRONMENT；更換 clientId 會移除舊用戶端發出的帳號連結（本線，2026-11-12） |
| DELETE /api/teacher/google/config | 教師；CSRF | — | 204 刪除網頁設定；當時未用環境變數時一併移除帳號連結；重複呼叫無副作用（本線，2026-11-12） |

原生來源的 mapping preview（`google-source`、`GET/PATCH mapping`、`confirm`）在 `warnings.outputFolderSharing` 回報輸出資料夾的分享狀態：PUBLIC（anyone）、DOMAIN、PRIVATE、UNKNOWN（讀不到權限）。只提醒，不阻擋確認或開始；上傳 .xlsx 的 preview 沒有這個欄位（本線，2026-11-12，未對真實 Google 驗證）。

Google 設定讀取順序（本線，2026-11-12）：環境變數有完整 OAuth 用戶端（ID、密鑰、重新導向網址）時整組使用環境變數（含 Picker 值），否則使用網頁設定；兩個來源不逐欄混用。其他 `/api/teacher/google/*` 端點（authorize、callback、account、check、picker-config）與 `google-source` 尚未寫入本表，見 docs/OPERATIONS-LOG.md 第 8 節。

共同限流提案：每(輸入活動碼,目標組別,來源)的rolling60秒內10次failed join；第10次失敗本身回JOIN_INVALID，之後拒絕後續join60秒並附retry-after，拒絕請求不重設期限；成功驗證不累積失敗。值仍待實際兩組核定。

本線技術設定（不改使用者可見流程，2026-11-06）：教師登入以來源為鍵，rolling 60 秒 10 次失敗後同樣回 429 與 retry-after；`GET /api/join-options` 以來源為鍵，60 秒 60 次；提交端點 P0 不另限流，由工作階段與唯一約束保護。

加入前可查活動的組別顯示名稱清單供選組，但不得暴露密碼、成員數、已提交題數、答案或順位；本線採 `GET /api/join-options?activityCode=...`，僅回活動基本狀態與組別label/id，統一限流；不採加入連結。活動碼不是私密授權，組別密碼才是加入驗證一部分。

## 加入交易與end競態

POST /api/member/session先在交易外驗證password hash；通過後鎖與end相同Activity列，在鎖內重讀phase、group/activity binding及credential verifier/version一致性，僅WAITING/ACTIVE才插入MemberSession並commit。驗證到commit間若end先取得鎖，回ACTIVITY_ENDED且不插session/不發cookie；join先commit則是既有成員，可在end後讀結果但不能新增答案。匿名或失效session不得藉ENDED重新驗證新增作答身分。失敗登錄不取得長時間Activity鎖。

驗收QF-M01-07/QF-S04：在hash完成後設barrier，分別強制join-first與end-first，核對session表、cookie與活動狀態。cookie傳輸遺失不意味需要重設組別提交；不得為了補cookie在ENDED核發另一新身份。

## 三種response projection

1. TeacherSnapshot：activity/state, question display IDs, group display IDs,全部有效提交raw text、accepted_event_seq、per-question rank、counts。只有owning teacher。
2. MemberSnapshot（`GET /api/activities/{id}/self`）：WAITING只含activity/state、ownGroup id/name，**不回傳題目、required parts或mappingVersionId**（clarify 003第5題，本線立場待核定）。ACTIVE另含mappingVersionId、questions/required parts（題號，同號跨工作表時加工作表名稱）、ownSubmissions[qid,answers,status,receiptId,requestId]。**不得包含rank（即使本組）、他組submitCount、他組memberCount、全域event_seq、全域updatedAt或由他組內容造成的ETag。** 跨組事件不應改變同phase下此回應的業務payload。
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

requestId去重scope為(activity,經驗證group,requestId)，不包含question；canonical payload含questionId、mappingVersionId、按partId排序且保留exact raw text的answers。跨question或mapping重用requestId為conflict。原requestId同payload重播200同receipt不新增資料；同requestId不同payload409；另一requestId同組同題409 ALREADY_SUBMITTED並可附安全本組receipt。WAITING時對任何qid送出一律回409 NOT_STARTED，不揭露題目是否存在。此不區分或暴露其他組是否已答。當活動已ENDED且查到原requestId，只確認先前已接受，不「重新接受」。body裡額外groupId/unknown fields明確拒絕422而非當作授權。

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
| 422 | INCOMPLETE_ANSWER / INVALID_PART_SET / INVALID_MAPPING / UNSUPPORTED_WORKBOOK / GROUP_QUESTION_UNSUPPORTED / WARNINGS_NOT_ACKNOWLEDGED | 錯誤定位到自己的part或教師mapping |
| 429 | RATE_LIMITED | retry-after；不回密碼有效性 |
| 503 | TEMPORARILY_UNAVAILABLE / EXPORT_UNAVAILABLE | 顯示未確認；先重查accepted狀態 |

資料庫unique violation與鎖timeout必須轉成契約錯誤，不回SQL/stack/secret。網路中斷後client不能從503/timeout推論交易一定rollback，仍先GET self。

## 狀態與傳輸安全測試

每個teacher endpoint用匿名/member/他活動teacher/正確owner四種身分；member endpoint用跨activity與竄改group；results在三phase；download用別人的eid；CSRF與Origin錯誤不得有副作用。輸入字串用React文字節點，禁止dangerouslySetInnerHTML。URL adapter不得SSRF任意下載，規則見plan；實際OAuthgrant建立另走明確授權流程。

## 原生Sheets adapter與復原契約（工程驗證前移，URL UI仍P1）

- 原件→完整native workbook snapshot→completed copy，禁止只複製單一tab、重建摘要表或將.xlsx轉回Google檔冒充保真。**2026-11-17 晚取代（見下段「Google Sheets 寫回原件」）：不再建 completed copy，答案寫回原件。**originalId／snapshotId／completedId分離，原件與snapshot不接受學生答案寫入。完成版必須出自活動已凍結的同一snapshot。
- mapping含worksheet identity、canonical merge anchor、question-part ID、mapping version與canonical structure fingerprint；來源fingerprint包含全部tabs所有格的值／型別／公式及必要格式，包括所有答案目標格的原值，不得用目標遮罩省略。snapshot與completed的sheetId須重新對照，不能假定相同。
- 寫入只限已核准答案anchor。values寫入使用valueInputOption=RAW，或updateCells的userEnteredValue.stringValue配最小fields（只寫userEnteredValue）；不得USER_ENTERED、公式值或廣泛field mask覆蓋格式。必須核對本次真winner完整parts的expected_write_set與實際written_cells完全一致並讀回預期文字；完成版只對此實際寫入集合允許答案值差異，其他全部格（含未作答mapping targets）的值／型別／公式與空白狀態須等於snapshot，全部必要格式即使在已寫格也不豁免。保留前後空白、換行與以=,+,-,@、apostrophe、TAB開頭的原文。
- copy與write不是跨服務原子交易。用operationId與持久化稽核記錄已知snapshotId／completedId及步驟，timeout／斷線先查現有副本與目標讀回；不能由超時推斷沒有執行，UNKNOWN不得宣稱成功、盲目重試、擅刪副本或擴權。429依服務retry-after與有界backoff，仍先辨識先前operation結果。
- 錯誤需區別SOURCE_FORBIDDEN、ACCESS_REVOKED、RATE_LIMITED、SOURCE_CHANGED、COPY_UNKNOWN、WRITE_UNKNOWN、VERIFY_FAILED；權限或撤銷不得以公開分享繞過。原始response去敏，秘密、token、學生資料不得進日誌。
- T076僅文件與唯讀來源／權限盤點。T077須T010/T009/T076及完整Diagram First/G2；新的OAuth grant、服務帳號、token保存或持續存取必須當次明確授權，現階段不得做。.xlsx仍為保留替代路線；任一工程驗證成功不能關閉EXT-01/02或當助教認可。
- GS-F01～07 spike的指定winner只驗adapter；GS-F08須教師＋至少兩組經真實產品匯入、確認、開始、完整提交、結束、結果與完成副本讀回，不能以fixture直接注入winner替代。

COMPLETE／verified回應代表runtime機器讀回與保真核對完成，不需要每次匯出等待人工簽核。GS-F04／GS-F08的人工Sheets開啟檢視另屬產品驗收證據，不能以runtime verified取代案例人工PASS，也不能把人工驗收反加成每次匯出gate。

## 加分功能 API（2026-11-17，本線立場，待兩組核定）

需求來源：[九項加分功能決議](../../../docs/bonus-features-2026-11-16.md)。以下皆為新增；預設設定下既有端點的既有欄位語意不變。

### 005｜BF-03 加入連結、BF-04 投影

- `GET /api/teacher/activities/{id}/join-info` 新增 `join: {path, url, lan}`（其餘欄位不變）。
- `GET /api/teacher/activities/{id}/join-link` → `{path: "/?code=ABC234", url: string|null, lan: bool}`。`url` 只在設定 `QUIZFLOW_JOIN_BASE_URL`（`run_local.py --lan` 會自動設定）或教師請求 Host 非 loopback 時提供。連結不含組別與密碼。
- `GET /api/teacher/activities/{id}/projection` → `{state, activityCode, joinUrl, groupCount, groups:[{name, joined}], questions:[{displayNumber, sheetName?, submittedGroups}], awaitingPublication, round?}`。白名單欄位；不含密碼、答案、順位、勝出、提交組別。擁有者教師限定。

## Google Sheets 寫回原件（2026-11-17 晚；本線，待兩組核定）

依課程原文與助教 2026-11-17 公告（docs/sources/）及 constitution「原生 Google Sheets 寫回原件決議與取代紀錄」：

- `POST /exports {kind:"sheets", operationId, round?}`：把指定輪（預設目前輪）勝出答案寫回該輪來源的原件；不建副本。正確性模式未公布 409 `NOT_PUBLISHED`；這一輪不是 Google 來源 422。回應 `writtenCells`（持有本系統答案的目標格數）、`otherChanges`（目標格以外與快照不同、已保留的格數）、`openUrl`（原件）。
- 寫入前：帳號授權範圍需含 `drive.file`／`drive`／`spreadsheets` 其一，否則 403 `GOOGLE_SCOPE_INSUFFICIENT`；對原件需有編輯權（Drive `capabilities.canEdit`），否則 403 `GOOGLE_NO_EDIT_PERMISSION`；快照指紋不符 503 `SNAPSHOT_CHANGED`；快照的工作表在原件對應不到 409 `SOURCE_CHANGED`；任一目標格既非快照值也非本次答案 409 `TARGET_CHANGED`（`details.cells` 列出），一格不寫。
- 寫入後讀回整份原件：目標格等於答案、其他格與寫入前相同，否則 503 `VERIFY_FAILED`。回覆遺失記 UNKNOWN，同一 operationId 重送先讀回再決定，不重複寫。
- `POST /google-source` 在建立快照前做同樣的授權範圍與編輯權檢查。
- snapshot 的 `round.rounds[].sourceKind`：各輪來源（`NATIVE_SHEETS`／`XLSX`／null），前端依此決定寫回或下載 .xlsx。
