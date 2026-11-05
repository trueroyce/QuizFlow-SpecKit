# Implementation Plan: QuizFlow

**適用：全部四個 feature｜日期：2026-11-04｜狀態：PROVISIONAL DESIGN DRAFT**

輸入：四個 feature 的 `spec.md` 及 `overview.md`、共同CURRENT-FRD v1.3、`../../diagrams/component.puml`、`class.puml`、`sequence.puml`。三份圖源先生成並閱讀，再寫本plan；PNG尚因工具缺件未產生，故Diagram First完整gate未通過，不能宣稱已正式完成speckit.plan。未實作、未執行功能測試、遠端發布另由 Git 紀錄查核。

## Summary / Technical Context

建議以模組化單體後端與單一交易資料庫支援本機課堂搶答。所有服務名稱表示責任邊界，不是獨立微服務。選擇技術由本組決定，使用者可見結果與OpenSpec相同。

| 項目 | Spec Kit組提案 |
|---|---|
| 前端 | TypeScript、React、Vite；教師與學生分開route及資料契約 |
| 後端 | Python、FastAPI、Pydantic；同步DB transaction service |
| 儲存 | PostgreSQL、SQLAlchemy、Alembic；原始xlsx在持久化data volume，native Sheets原件／snapshot／完成副本分離且記血緣 |
| 工作簿 | T077先驗原生Sheets完整copy及最小文字回填；xlsx保留openpyxl已驗證子集；unsupported必須擋下或明示 |
| 身分 | 伺服器端opaque session；教師管理密碼驗證與學生群組密碼分流 |
| 測試 | pytest、真PostgreSQL integration、Playwright、人工工作簿比較 |
| 部署 | 本機單一origin，前端開發proxy；正式示範可同origin build，毋須外部server |
| 同步 | 每秒取得權限範圍內snapshot；不將教師payload廣播給學生 |
| 版本 | 尚未安裝/鎖定。T003盤點並提案Python/JS/DB版本，不產應用程式；T004在G2核准後依實際安裝版本產生lockfiles與版本清單，不在此虛構最新版 |

限制採 `../../docs/shared-limits-proposal.md`；數值待兩組核定。效能目標健康本機p95≤2秒，正確性優先於最短延遲。20組與單活動鎖是有意識的小型教室取捨，不能宣稱大規模容量已驗證。

## Constitution Check

| Gate | 設計對應 | 目前狀態 |
|---|---|---|
| I 同產品 | 47FR與P1、共用limits及parity表 | 文件對齊；正式簽核未完成 |
| II 唯一提交 | activity row lock、unique constraint、全小題交易 | 設計已描述；實測NOT_RUN |
| III 授權 | 三種scoped DTO、every request auth、deny by default | 設計已描述；實測NOT_RUN |
| IV 原件保護 | source hash、frozen map、literal text export | 設計已描述；真範本NOT_RUN |
| V 證據 | 47逐條QF＋邊界/人工evidence ledger | 計畫完成；無Pass紀錄 |
| VI 可恢復 | durable DB+source、reconcile；xlsx atomic rename／native非原子copy-write | 未實作 |
| VII Diagram First | .puml存在並作本plan主藍圖 | BLOCKED：缺真正CLI PNG及視覺檢查 |

**不允許把BLOCKED轉為Pass。** 以下是先行準備的工程草案；補齊CLI與PNG後，重查圖→plan→tasks再人工核准implementation gate。沒有批准的架構例外。

## 由圖到實作責任

| 圖中的元素 | 預定程式位置 | 責任與可觀察契約 |
|---|---|---|
| TeacherUI | frontend/src/pages/TeacherPage.tsx | 建組、匯入、映射、監控、結束確認、匯出 |
| StudentUI | frontend/src/pages/StudentPage.tsx | 加入、選題、完整提交、未知狀態、結果 |
| AuthService | backend/app/services/auth.py | 教師/成員session、限流、group scope、teacher ownership |
| ActivityService | backend/app/services/activity.py | 建立N組、start/end、同一activity lock |
| MappingService | backend/app/services/mapping.py | 動態候選、預覽/校正、驗證/版本凍結 |
| SubmissionService | backend/app/services/submission.py | 重送辨識、完整性、單次交易及權威順序 |
| ProjectionService | backend/app/services/projection.py | 同一snapshot狀態/資料、教師/組別/最終結果分流 |
| ExportService | backend/app/services/export.py | frozen map與winner來源唯一、文字回填副本/CSV |
| PostgreSQL | backend/app/models.py + migrations/ | 外鍵、unique constraints、權威狀態及持久化 |
| Immutable originals | backend/app/storage/workbooks.py | xlsx hash-addressed原檔、安全路徑、atomic rename |
| SheetsAdapter | backend/app/services/sheets_import.py + workbook storage boundary | native完整snapshot／completed copy、worksheet identity、最小文字寫入、全tabs驗證及UNKNOWN reconcile |

`../../docs/diagram-code-review.md`是實作後逐項對照表。檔案目前是預定位置，不代表已存在。

## Phase 0：研究與風險先行

1. T076先做文件、官方兩份Sheets唯讀來源及既有權限盤點；T077在T010/T009/T076、真CLI PNG／人工看圖與G2後做GS-F01～07真fixture spike，先驗完整原生workbook copy，不把公開xlsx讀取當native round-trip。另驗xlsx保留路線的openpyxl保真子集；必要格式／物件不符就拒絕或改已驗證adapter，不能靜默遺失。
2. 課程聯絡人確認EXT-01/02/03；只能保存真實回覆，不替助教接受xlsx。
3. 先作為測試計畫設計同組/跨組/submit-vs-end同步屏障，實作時用真資料庫測。
4. 確認工具/依賴可用與版本，使用lockfile；完成PlantUML CLI真正渲染後才解除G1。

研究結論與替代方案見 `research.md`。

## Phase 1：資料與API設計

完整資料模型在 `data-model.md`，API在 `contracts/api-contract.md`，外部傳輸/錯誤與狀態碼以契約為準。

### 教師憑證與群組密碼

本機部署由團隊在repo外安全配置教師密碼的Argon2id verifier，沒有公開建立教師帳號端點。教師登入後核發opaque HttpOnly session cookie；group password不能交換teacher session。session只存token hash；服務啟動需同一持久化秘密金鑰，缺失時明確拒絕，不重新生成假相容key。

每組12字元crypto-random密碼以Argon2id驗證，另存加密顯示副本，僅該活動教師能重新查看分發資訊；加密key在repo外，任何序列化與日誌預設剔除secret。頁面不向分析服務發送加入資料。教師和學生使用隔離browser context，避免同origin cookie混用。

### 加入與結束的競態

AuthService先在交易外做昂貴的群組密碼hash驗證，保存此次驗證的group/activity與credential verifier版本或指紋；驗證成功不代表已核發身分。接著BEGIN並取得與end相同的Activity row lock，重新確認活動仍WAITING或ACTIVE、group仍隸屬該活動且密碼verifier與剛才驗證一致，再於同一交易插入MemberSession並commit。若已ENDED或credential變更，rollback、不核發cookie；必要時重新驗證而非信任過期結果。先join commit的session可在end後作既有成員看結果；end先commit則join不得新增身分。現有session的只讀恢復不屬新增加入。

QF-M01-07與QF-S04都必須測兩種鎖順序及密碼驗證後故意暫停再end的交錯，直接查session表而非只看UI。學生無法利用較早開始的慢密碼請求越過ENDED gate。

### 提交與結束的線性化契約

選擇PostgreSQL READ COMMITTED加對同一Activity列的`SELECT ... FOR UPDATE`。不是只靠讀到ACTIVE，也不是用前端防雙擊。**所有會更動活動階段、映射凍結、核發新成員身分或有效提交的路徑都先鎖Activity，鎖順序一致。** 身分先作一般檢查，取得鎖後重新查有效session/擁有者及狀態；昂貴密碼驗證不在提交交易內做。

提交交易：
1. 鎖Activity；從session取得權威activity/group，不相信body.groupId。
2. requestId以(activity_id,group_id,request_id)唯一，不包含questionId；payload hash以questionId、mappingVersionId及按partId排序的exact raw answers作canonical序列化，跨question/version重用ID視為不同payload。已接受的同scope requestId且相同payload先回傳既有receipt，即使現已ENDED也不新增資料；同requestId不同payload為REQUEST_ID_CONFLICT。
3. 對新提交確認ACTIVE、question屬於frozen_mapping_version、完整且只包含規定parts、每part trim後非空且在長度上限。
4. 查(activity,question,group)是否已有提交；有則ALREADY_SUBMITTED，不覆寫。invalid不寫入任何submission或counter。
5. activity.event_seq加1，使用此值插入submission及全部answers；unique與外鍵雙保險。任一步失敗全交易rollback，計數也rollback。
6. COMMIT成功才回accepted。回覆只含自己本組receipt與答案，不帶rank或accepted_event_seq。timeout/connection-loss先查本組snapshot，不能直接宣稱失敗。

結束交易：教師二次確認後鎖同Activity，核查owner與ACTIVE，event_seq加1、記ended_event_seq、設ENDED後commit。若先有有效提交commit，該筆在結束之前；若end先commit，後續new submit讀到ENDED拒絕。重複end傳回既有ENDED而不新增event。WAITING直接end不允許。start只在WAITING且完整confirmed map時成功，凍結mapping；不提供reopen。

權威順序為交易序列，不承諾網路抵達FIFO；不使用timestamp打破平手。event_seq是activity全域內部序列，各題rank以同題有效submission的accepted_event_seq升序1..n推導，因此跨題不互相搶名次。學生賽中不可見任何rank或global counter。資料庫鎖語意參考[PostgreSQL官方鎖定文件](https://www.postgresql.org/docs/current/explicit-locking.html)。

### Snapshot與重連

Projection使用read-only REPEATABLE READ交易，在同一snapshot取得授權session、phase和資料，再按role投影；不得把READ COMMITTED的多個SQL statement當成同一snapshot。提交/end的寫入交易仍採前述READ COMMITTED＋activity row lock。教師有所有答案與順位；學生WAITING/ACTIVE只含phase、題目、本人group已接受的答案/狀態；ENDED既有session可讀最終公開結果。不得在驗證phase與查結果之間用不一致snapshot導致提早洩漏。所有回應Cache-Control:no-store；無共用快取；如需ETag，只hash該角色可見內容，不hash全活動event_seq。

前端每次只採用較新「本次請求序」回應，避免慢回應覆蓋ENDED。離線或逾時顯示未知/重連中，不把尚未被伺服器確認的答案標成功；可以保留本機未送出文字但不自動排隊延後提交。重連先GET self，找原requestId；無有效紀錄且仍ACTIVE才允許使用者再送。

### 動態解析與映射

- 上傳先檢查xlsx ZIP結構、壓縮/展開限制、路徑穿越、惡意XML、外部連結/宏；不接受.xlsm與未知可執行內容。限制是一致顯示的產品訊息。
- xlsx建立immutable bytes及SHA；native先完整copy為immutable snapshot並記canonical structure fingerprint（非xlsx SHA）。掃所有workbook sheets與merge ranges，不假定第一張。題號/小題標記、格式與鄰近結構形成候選與理由；空白本身不足以成為答案格。
- 優先辨識教師可選用的明確標記，例如`[[Q:1]]`、`[[A:1.a]]`；這是附加的來源資料規範，不是固定座標，不強迫官方未修改範本已有標記。無標記則用題號/區塊結構候選；歧義必須校正。
- 教師可選用哪些有題目的來源工作表，逐題檢視display_number、part label、sheet/anchor/merge range。多表同號需加sheet qualifier確認，不能靜默合併題目或忽略sheet。
- 所有合併格normalize到左上anchor；mapping唯一鍵為(version,worksheet identity,anchor)，另綁question-part ID與canonical structure fingerprint；copy後sheetId須實際對照。缺漏/衝突/超出來源範圍/公式/非允許答案區一律拒絕確認。
- WAITING可另建mapping version，採expected_revision避免兩教師頁互相覆蓋。ACTIVE後禁止匯入/更換/校正，所有submission外鍵綁freeze版本。

### 回填、CSV、摘要

以下atomic rename僅指xlsx檔案路線，不適用Google copy/write。ENDED以同一frozen map及每題minimum accepted_event_seq winner，取該筆全部parts，永不混組。來源hash確認後load原工作簿副本，使用mapping指定sheet與canonical anchor，設定儲存格literal string，保留raw answer；未答不動。先寫臨時檔，重新打開核對目標及非目標，完成才atomic rename並提供download；不能覆蓋原件路徑。

openpyxl不是全Excel格式保證，尤其未知物件可能在round-trip遺失。必須對必要格式清單（values/formulas/merge/row height/column width/font/fill/border/alignment/number format/print settings/所有sheet）作比對；失敗不標成功。官方[openpyxl教學](https://openpyxl.readthedocs.io/en/stable/tutorial.html)說明複製/儲存限制，這是選型風險而非已驗證相容性。

CSV是P1，每筆submission-part一列，含題號、part、組別、answer_text、accepted_order、rank、winner。正規CSV quoting之外，所有不可信文字欄（含題號/小題label、組名與答案）都處理，不只answer。文字若以apostrophe開頭，或共用trim集合去前置空白後以=,+,-,@開頭，或原字串以TAB/CR/LF開頭，則在原字串前加一個apostrophe；原本leading apostrophe因此加倍。記錄`text_encoding=spreadsheet_safe_apostrophe_v1`。解碼僅在符合此編碼規則時移除一個前綴，含原本apostrophe也可還原；不得任意strip所有apostrophe。原始DB與xlsx literal文字不改。驗收比較解碼後邏輯文字，且實際用Sheets/Excel開啟不執行；單靠CSV雙引號不算防注入。摘要只計win_count/participated_question_count，不做correctness或accuracy。

### P1 URL adapter

URL只接受HTTPS的docs.google.com/spreadsheets合法ID格式；server從驗證後ID建官方端點，不抓任意URL、不跟隨至內網/任意host。權限不足明示，不要求公開分享，不自動變更permissions。只盤點來源讀取、整檔複製與完成副本寫入所需的各別最小權限；不能把唯讀access當可寫授權。新的OAuth、服務帳號、token保存或持續存取需當次明確授權，現階段未建立也不得建立。取得來源後仍以同樣snapshot→preview→confirm，不另開特例跳過mapping gate。平台權限路線未定前不能假稱已完成。

## Phase 2：實作與驗證順序

依 specs/feature-map.json 與各 tasks.md：共享基礎 → 001 活動加入 → 002 學習單 → 003 核心提交與同步/UI → 004 結算報表 → 共用 P1／安全／人工／圖碼一致／兩組 parity。T076文件盤點可在圖前；T077真Sheets spike仍在Diagram First/G2後、T065前。002可用指定勝出fixture隔離adapter，004再接真實結果，但GS-F08一定由T066/T071走教師＋兩組真實產品E2E，不能以fixture宣稱完成；URL adapter與教師UI仍留在002的P1。同一檔案不可兩人同時改；可平行的只有明確標[P]且依賴完成的任務。三圖先review再改code；改圖須重render且記理由。

## Project Structure（規劃路徑；非現有程式）

```text
backend/app/{main.py,models.py,api/,services/,storage/}
backend/migrations/
backend/tests/{unit/,integration/,contract/}
frontend/src/{pages/,components/,api/,state/}
frontend/tests/
tests/e2e/
tests/fixtures/workbooks/
diagrams/{component,class,sequence}.{puml,png}
specs/001-activity-access/{spec,plan,tasks}.md
specs/002-guided-notes/{spec,plan,tasks}.md
specs/003-live-quiz/{spec,plan,tasks}.md
specs/004-results-export/{spec,plan,tasks}.md
specs/_shared/{overview,plan,tasks,research,data-model,quickstart}.md
specs/_shared/{contracts/,checklists/}
docs/{baseline/,evidence/,handoff/}
```

## 故障、遷移與回復

完整表在`../../docs/failure-migration.md`。第一版從空DB開始，由Alembic建立schema與unique/FK，不以app start自動刪表。fixture與真活動分庫。遷移前備份DB與原件hash索引、記版本並先在複本演練；活動進行中不做破壞性migration。若舊資料缺frozen map/可判定權威順序，隔離舊活動，不自動捏造排名。回復不能重開ENDED，也不能消失已接受提交。

## Complexity Tracking

沒有架構例外申請。選PostgreSQL而非只用記憶體是為了多請求交易與重啟持久化；選每活動單鎖是為了submit/end同一順序，代價是同活動序列化，須在共同規模實測。前端poll是減少broadcast洩漏和重連複雜度；若實測延遲不足再評估SSE，須維持相同scope與snapshot契約。加密display副本僅為教師重新開啟分發資訊，不代替密碼hash。

## 原生Sheets snapshot／完成版協定

依[共同Sheets可行性計畫](../../common/SHEETS-FEASIBILITY.md)、[唯一資料模型](data-model.md)與[API契約](contracts/api-contract.md)執行。originalId→完整native snapshotId→completedId三者分離，mapping確認後鎖snapshot，匯出不可再讀可變原件並改綁；禁止寫原件或snapshot，禁止只copy單tab或重建摘要表。

SheetsAdapter為MappingService／ExportService共享技術邊界，負責整檔copy、canonical structure fingerprint、worksheet identity對照、RAW或stringValue最小field mask寫入、全部tabs讀回與故障reconcile。copy/write非原子；已知ID與operationId先記錄，timeout為UNKNOWN並查結果，不盲重試、不自動刪除／擴權。原生不是.xlsx binary SHA；來源指紋涵蓋全部tabs所有格的值／型別／公式（含答案目標原值）、merge與必要格式。完成版以本次真winner推導expected_write_set，要求實際寫入並讀回的written_cells恰等於它；只對該集合的答案值套預期文字比較，其他所有格（含未作答目標）及全部必要格式須與snapshot一致，不能把全部mapping targets排除。題組G5/G6/G8/G9是小題標記不可覆寫；H5/H6/H8/H9與G11/G13只是fixture oracle，須核對merge且不能寫死。

GS-F01～08全部NOT_RUN；T077不能標為PREPARATION繞圖／G2，T076不能偷偷執行spike。P0/P1、47FR及DEC-010不變，.xlsx保留且EXT-01/02持續OPEN。

每次匯出COMPLETE／verified是機器核對：重新核對完整snapshot指紋、確認本次winner完整parts的expected_write_set等於實際written_cells、所有答案讀回為預期字串、其餘格與格式不變。GS-F04／GS-F08另有測試執行者在Google Sheets開啟的人工驗收，是驗收案例PASS所需證據，不是每次匯出的runtime人工核准條件。
