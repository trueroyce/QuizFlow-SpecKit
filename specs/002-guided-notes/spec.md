# 002-guided-notes｜Guided Notes 匯入與回填

狀態：Draft；產品測試 NOT_RUN；三張 CLI PNG 已產生並人工看圖（commit 9c80230、80fb068），G1 由使用者以 SpecKit 組代表身分先行核准（2026-11-06），組長於 PR review 複核。建議 feature branch 為 `002-guided-notes`，尚未建立，也未執行官方 specify。九項增量改圖後（2026-11-17），新版三張 PNG 人工看圖尚未完成，舊看圖紀錄不適用新版。2026-11-18 更新（上句保留為紀錄）：寫回原件改圖後的最新三張 PNG 已人工看圖通過（見 diagram-render-log.md）；之後 class.puml 一行附註小修只有 AI 看圖。

## Clarifications

### Session 2026-11-06

第 1～4 題是**本線立場，待兩組核定並告知 OpenSpec 組**；核定前 `common/SHARED-LIMITS.md` 維持 PROPOSED，QF-S10 不得標通過。本輪 P0 走 xlsx 路線；原生 Sheets 相關事項延後至助教回覆 EXT-01／02，下方「Sheets前置驗證與完成門檻」的順序與本線差異待組長決定。

- Q: 上傳檔案和題數上限是否接受共同提案？ → A: 接受。檔案 ≤10 MiB、解壓後 ≤50 MiB、≤50 題、≤100 個答案格。（本線立場，待兩組核定並告知 OpenSpec 組）
- Q: 學習單含系統無法保留的物件（如圖片、圖表）時怎麼辦？ → A: 匯入時列出這些物件並警告，教師確認後才能繼續；匯出時若必要內容與格式核對失敗，就不產出完成版。（本線立場，待兩組核定並告知 OpenSpec 組）
- Q: 教師可以把已有內容的儲存格設為答案格嗎？ → A: 公式格、題目文字與判定為小題標記的格子一律拒絕。（1）、（2）這類文字若同列旁邊有空白答案格，判定為小題標記，答案寫入旁邊的格子；旁邊沒有空白格時標為歧義，由教師校正。其他有文字的格子可以選，但要顯示「將被覆寫」並由教師確認。一律依當次檔案的結構判定，不把特定座標寫死。（本線立場，待兩組核定並告知 OpenSpec 組）
- Q: 教師人工校正可以改到什麼程度？ → A: 可以改答案格、新增漏掉的題目、刪除誤判的題目；用下拉選工作表再輸入 A1 位址，並預覽該格內容。完全辨識不到題號時，仍顯示匯入失敗。（本線立場，待兩組核定並告知 OpenSpec 組）
- Q: 本輪只做單題（P0），教師匯入題組範本時怎麼辦？ → A: 同一題辨識出多個答案格時，標為歧義並阻擋確認，提示「題組尚未支援」，絕不拆成多題。（2026-11-12 更新：題組已開放，同一題的多個小題仍是一題、一次提交，不再阻擋確認；仍然絕不拆成多題。）

**判定（2026-11-06，依官方 `.xlsx`）：** 題組範本的（1）（2）是小題標記，不是答案格，與 `common/SHEETS-FEASIBILITY.md` §4 相符。表頭「作答」是 G4:H4 合併，所以 CSV 看起來位於作答欄。第 5、6、8、9 列的 G、H 未合併：G 欄窄（寬 8）、文字置中，H 欄寬（寬 24）且空白；單題列則是 G:H 合併。答案格為 H5、H6、H8、H9、G11、G13，共 6 格，符合 4 題／6 格。這是依檔案結構的判定，檔案本身沒有標示答案格的欄位。檢查輸出見 `docs/evidence/official-workbooks-inspection.txt`。

## 使用者價值與範圍

教師能動態匯入、預覽與校正學習單；同一映射能將給定的勝出答案安全寫入原件副本。

包含來源快照、動態 mapping、回填 adapter、失敗處理與 P1 Sheets URL adapter。以共享契約的固定勝出 fixture 測回填，這裡不重新計算 winner。004 負責把真實活動結果接入 adapter，兩者不是循環依賴。URL 不獨立成只有一項任務的 feature。

Stories：US-010, US-011, US-012, US-013。共同故事全文與成功條件見 [產品概觀](../_shared/overview.md)。

## 驗收情境

Given 官方單題、P1 題組及移位／多表 fixture，When 匯入、校正、確認，再以指定的 ENDED 勝出資料回填，Then 題數／答案格正確、衝突擋下、xlsx原件 hash／native原件與frozen snapshot指紋不變且全部tabs非目標內容保留。

主要失敗情境：固定座標、合併格重疊、多表同號、來源遺失、round-trip 版面損壞、公式文字、SSRF、無權限 Sheets；EXT-01/02 未決。

精確逐條步驟／期待結果以 [共同驗收](../../common/ACCEPTANCE.md) 的同號 QF 為準；先跑隔離 fixture，再跑整合流程，不能把 fixture 通過當整個產品完成。結果只用 NOT_RUN／PASS／FAIL／BLOCKED。

## 本 feature 的 FR 所有權

以下只列 ID；唯一規範正文在 [CURRENT-FRD v1.3](../../common/CURRENT-FRD.md)，不可另改一份。所有 FR 對應任務、測試與故事見 [追溯表](../../docs/traceability.md)。

- FR-M02-01
- FR-M02-02
- FR-M02-03
- FR-M02-04
- FR-M02-05
- FR-M02-06
- FR-M02-07
- FR-M02-08
- FR-M02-09
- FR-M02-10

## 前置與完成條件

前置 feature：001-activity-access。確切依賴與階段 gate 以 [feature-map.json](../feature-map.json) 和 [tasks](tasks.md) 為準。

本 feature 任務：T020, T021, T022, T023, T024, T025, T026, T027, T028, T029, T030, T065；九項增量：T130～T138、T166（BF01-R08 的下一輪沿用與 BF09-R05 的輪次檢查需要輪次，由 003 的 T167～T169 承接）（見「九項增量」一節）。先讀 [plan](plan.md) 的共享契約章節，僅擴讀必要上下文。

Done：範圍內 QF 有實測證據，必要人工檢查完成，三圖與程式一致，雙組同一範圍。P1 未啟用維持 NOT_RUN 並寫原因，不能標 PASS。共同基線、10 個 DEC 與 P1 若要改，須兩組同步處理。

## Sheets前置驗證與完成門檻

工程次序為T076文件／唯讀盤點→通過三圖CLI PNG、人工看圖及G2→T077真實Sheets fixture spike→T065 P1 URL整合。T065仍保留F002_P0前置；未將URL UI升為P0，未改47FR或DEC-010。詳細協定只維護於[共同Sheets計畫](../../common/SHEETS-FEASIBILITY.md)、[共享模型](../_shared/data-model.md)與[API契約](../_shared/contracts/api-contract.md)。

完整原生workbook先copy成frozen snapshot，再以同一snapshot產completed copy；禁止寫原件／snapshot，copy後sheetId必須核對。固定winner fixture只能驗adapter；GS-F08須T066/T071完成教師與至少兩組的真產品E2E及實際完成副本比對。GS-F01～08皆NOT_RUN，新的OAuth／服務帳號／token保存／持續存取未授權且現階段不做；xlsx與EXT-01/02保留。

## 教師端 v2 呈現增量對齊（2026-11-15）

本段只是對齊說明，不是另一份規格。

**主文件：** 匯入區、確認前安全摘要、逐子題覆寫風險、映射表、動作列與確認守門的呈現補充，寫在 [003 spec](../003-live-quiz/spec.md) 檔尾「教師端 v2 呈現增量」的 TV2-05～TV2-09。由 `/speckit-specify` 產生，args 存於外部證據 `teacher-implementation-14/14a-specify-args.txt`。

**本 feature 不變的部分：** 下列全部不變；不新增 FR，也不新增任務到本檔的 tasks。
- 動態解析；
- 小題標記與公式拒絕；
- 有文字目標格須勾選覆寫；
- 伺服器 revision 檢查；
- 確認後凍結；
- 回填與匯出規則；
- Sheets 門檻。

**對本 feature 的意義：**

- 摘要只依伺服器最後一次儲存的版本計算；
- 覆寫風險逐子題對準實際格位，不用整題合併字串猜配；
- 有未儲存校正時，前端先停用確認。這是純前端守門，伺服器規則不變。
- 映射確認後仍可再校正，沿用既有行為：儲存後伺服器退回草稿。

## 九項增量（QF-B01、QF-B09；2026-11-17）

需求準則：[Coco 九項續作手冊](../../docs/coco-nine-items-handbook.md) 附錄 A 的 QF-B01、QF-B09（BF-0n 即 QF-B0n）。本節是這些需求在本 feature 的唯一規格正文；早期拆分的完整原文與決策歷程見 [006-question-text](../../docs/history/bonus-split-005-010/006-question-text/spec.md)、[007-mapping-draft](../../docs/history/bonus-split-005-010/007-mapping-draft/spec.md)（歷史紀錄，已併入）。與 v1.3 共同文字的取代關係見 [constitution「九項增量決議與取代紀錄」](../../.specify/memory/constitution.md)；`common/` 未修改。預設（速度模式、題目文字關閉、單輪）時本 feature 既有 FR 行為不變。產品人工驗收 NOT_RUN；實體手機等無法在本機達成的項目在條件不足時記 BLOCKED。

### QF-B01 教師選擇顯示題目文字（owner 002；任務 T130～T134）

#### User Scenarios & Testing *(mandatory)*

##### User Story 1 - 教師確認學習單時預覽並選擇是否顯示題目文字（Priority: P1）

教師匯入 .xlsx 後，在映射預覽看到「學生端顯示題目文字」開關（預設關閉）。打開後，預覽中每題顯示學生會看到的內容：單題顯示題幹；題組只在各小題旁顯示來源列上的小題提示，不另外拼出共同題幹；來源沒有文字的題目或小題只顯示題號／小題標記。開賽後開關鎖定。

**Why this priority**: 教師要先看到效果才能決定；開賽後改變會讓不同學生看到不同內容。

**Independent Test**: 匯入官方單題、題組與移位檔，切換開關，檢查預覽與學生端回應一致；開賽後切換被拒。

**Acceptance Scenarios**:

1. **Given** 剛匯入的學習單，**When** 讀取映射預覽，**Then** 開關為關閉。
2. **Given** 開關關閉並開賽，**When** 學生讀取題目，**Then** 回應與加分功能前完全相同（只有題號與小題標記）。
3. **Given** 開關打開並開賽，**When** 學生讀取單題，**Then** 看到該題題幹；讀取題組時，各小題看到該小題來源列的提示，題目本身沒有共同題幹。
4. **Given** 某題來源題幹為空，**When** 開關打開，**Then** 該題只顯示題號，仍可作答。
5. **Given** 活動已開始，**When** 教師嘗試切換開關，**Then** 被拒並維持原值。
6. **Given** 開關打開，**When** 學生提交、教師結束並匯出，**Then** 順位、完成版與 CSV 與開關關閉時相同。

##### Edge Cases

- 移位檔（題號、題目欄位位置改變）：題目文字仍取自解析出的題目格，不用固定座標。
- 原生 Google 試算表來源：本輪不提供，開關不可打開（伺服器拒絕）。
- 加分功能前已存在的映射草稿沒有小題提示資料：視為空，退回題號。
- 題目文字很長：學生端完整顯示並自動換行，不截斷、不擋作答區。

#### Requirements *(mandatory)*

##### Functional Requirements

- **BF01-R01**: 系統 MUST 在映射中保存「學生端顯示題目文字」設定，新匯入時預設關閉。
- **BF01-R02**: 教師 MUST 能在活動開始前切換設定；切換不改變答案格映射，也不使已確認的映射回到草稿。
- **BF01-R03**: 活動開始後設定 MUST 鎖定（與映射一同凍結）。
- **BF01-R08**（2026-11-17 依手冊 QF-B01 第 1 項補充）: 下一輪的映射 MUST 預設沿用上一輪的題目文字設定；開賽前可改，開始後鎖定。
- **BF01-R04**: 設定開啟時，學生端題目 MUST 為：單題附題幹；題組只附各小題的來源提示；空文字不附欄位。設定關閉時學生端回應 MUST 與加分功能前相同。
- **BF01-R05**: 教師預覽 MUST 顯示與學生端相同的文字來源（同一份保存資料）。
- **BF01-R06**: 題目文字 MUST NOT 影響提交、順位、結果、完成版與 CSV。
- **BF01-R07**: 系統 MUST NOT 顯示解答，也不提供手動編輯題目文字（本輪範圍外）。

##### Key Entities

- **MappingVersion.showQuestionText**：布林，預設 false，隨映射凍結。
- **Question.questionText／QuestionPart.promptText**：確認映射時由草稿複製的來源文字。

#### Success Criteria *(mandatory)*

- **SC-006-01**: 開關關閉時，學生端題目回應與加分前逐欄位相同（自動測試）。
- **SC-006-02**: 單題、題組、移位三份檔案的預覽文字與學生端文字 100% 一致（自動測試）。
- **SC-006-03**: 開賽後切換開關的請求 100% 被拒（自動測試）。
- **SC-006-04**: 開與關兩種設定下完成版寫入內容相同（自動測試）。

#### Assumptions

- 「小題提示」指題組每一小題所在列的題目格文字（官方題組範本 C5／C6 等）。
- 預覽的「相符」以同一份保存的文字為準，學生端與教師預覽用相同資料。

### QF-B09 手動儲存草稿、重開續做（owner 002；任務 T135～T138）

#### 既有功能盤點（2026-11-17）

| 決議要求 | 現況 | 結論 |
|---|---|---|
| 手動儲存 | 「儲存校正」送 `PATCH mapping`，伺服器把草稿寫入 `mapping_versions.draft_document`（migration 0002），不自動儲存 | 已有 |
| 有未儲存變更的提示 | 預覽列出「● 已修改，待儲存」「有未儲存的校正」 | 已有 |
| 明示「已儲存」 | 只在摘要顯示「草稿・第 N 版」，沒有「已儲存」字樣與時間 | **缺** |
| 關頁重開可從已存內容繼續 | `GET mapping` 讀最新版本，前端以伺服器版本為準 | 已有（缺自動測試直接驗收「重開」） |
| 不要求自動儲存、捲動位置 | 無 | 符合 |
| 準備下一輪時不影響上一輪結果 | 已有多輪（003／004） | 跨輪隔離由 QF-B08 的 T144 驗收 |

#### User Scenarios & Testing *(mandatory)*

##### User Story 1 - 教師清楚知道映射是否已儲存，關頁後可續做（Priority: P1）

教師修改答案格對應後，畫面顯示「有未儲存變更」；按「儲存校正」後顯示「已儲存（時間）」。關閉分頁再打開同一活動，看到的是已儲存的對應。

**Why this priority**: 教師常在課前分次準備，必須知道哪些修改已保存。

**Independent Test**: 修改一格、儲存、以新的教師工作階段重開，對應仍在且顯示已儲存時間；未儲存的修改在重開後不存在。

**Acceptance Scenarios**:

1. **Given** 已匯入的映射且無本機修改，**When** 檢視預覽，**Then** 顯示「已儲存」與最後儲存時間。
2. **Given** 教師改了一格但未儲存，**When** 檢視預覽，**Then** 顯示「有未儲存變更」，不顯示「已儲存」。
3. **Given** 教師儲存修改後關頁，**When** 重新開啟同一活動，**Then** 修改後的答案格仍在、最後儲存時間不早於儲存當下。
4. **Given** 教師修改但未儲存就關頁，**When** 重新開啟，**Then** 顯示的是上次儲存的內容（不要求還原未儲存內容）。

##### Edge Cases

- 儲存失敗（例如版本衝突）：維持「有未儲存變更」與錯誤訊息，不顯示「已儲存」。
- 已確認的映射再修改並儲存：回到草稿（既有行為），仍顯示已儲存時間。
- 加分功能前建立的映射沒有儲存時間：以建立時間代替。

#### Requirements *(mandatory)*

##### Functional Requirements

- **BF09-R01**: 系統 MUST 在每次成功儲存映射時記錄最後儲存時間，並在預覽回應中提供。
- **BF09-R02**: 預覽 MUST 在沒有本機修改時明示「已儲存」與時間；有本機修改時明示「有未儲存變更」。
- **BF09-R03**: 重開同一活動 MUST 顯示最後一次儲存的映射（既有行為，以自動測試守住）。
- **BF09-R04**: 系統 MUST NOT 自動儲存。
- **BF09-R05**（2026-11-17 依手冊 QF-B09 補充）: 儲存失敗時 MUST 保留「有未儲存變更」並可再按儲存重試；儲存端點 MUST 只寫目前可編輯的輪並檢查教師權限；儲存請求所依據的映射版本與伺服器目前版本不符時 MUST 拒絕並提示重新載入，不覆蓋。

##### Key Entities

- **MappingVersion.savedAt**：最後一次成功儲存（匯入、校正、設定切換、確認）的時間。

#### Success Criteria *(mandatory)*

- **SC-007-01**: 儲存後重開，已儲存對應保留率 100%（自動測試）。
- **SC-007-02**: 有本機修改時「已儲存」字樣出現次數為 0（自動測試）。

#### Assumptions

- 「重開」指同一位教師之後再開啟同一活動，可能是新的瀏覽器工作階段。

## Google Sheets 為主要來源（2026-11-17 晚；匯入端，寫回原件由 004 主責）

狀態：Draft；改圖後待人工看圖，本節所有檢查 NOT_RUN；真 Google 帳號驗收在條件不足時記 BLOCKED。

**來源與取代關係：** 同 [004「Google Sheets 寫回原件」](../004-results-export/spec.md) 與 [constitution「原生 Google Sheets 寫回原件決議與取代紀錄」](../../.specify/memory/constitution.md)：助教 2026-11-17 公告要求直接串接雲端 Google Sheets 讀寫，`.xlsx` 下載匯入只保留為備用。`common/` 未修改。

### 使用者情境與測試

#### User Story GSI-1 - 老師預設從 Google Sheets 選學習單（Priority: P1）

**Acceptance Scenarios**:

1. **Given** 教師頁「學習單與答案格」，**When** 尚未匯入，**Then** 主要動作是「從 Google 試算表選取」，說明寫明結束後答案會寫回這份試算表、匯入時會先建立備份快照；「上傳 .xlsx（備用）」放在次要位置。
2. **Given** 尚未連結 Google 帳號，**When** 開啟該頁，**Then** 提示先連結帳號，並保留 .xlsx 備用入口。
3. **Given** 老師對所選試算表沒有編輯權，**When** 選取，**Then** 拒絕並提示「你對這份試算表沒有編輯權，無法把答案寫回」；不建立快照。
4. **Given** 帳號授權範圍不足，**When** 選取，**Then** 提示重新連結 Google 帳號；不建立快照。
5. **Given** 原生來源，**When** 老師看題目文字設定，**Then** 顯示「Google Sheets 來源暫不支援顯示題目文字」，開關不可開啟（QF-B01 本批不做）。

### 需求

- **GSI-R01**：匯入 MUST 在建立快照前檢查原件的編輯權（`capabilities.canEdit`）與帳號授權範圍；不足 MUST 明確拒絕，不留下任何 Drive 副本。
- **GSI-R02**：既有匯入流程（整份快照、snapshotId ≠ originalId、指紋比對、動態映射）不變；快照即寫回時的備份。
- **GSI-R03**：教師頁與步驟列 MUST 以 Google Sheets 為主要來源；`.xlsx` 標為備用，解析與映射行為不變。
- **GSI-R04**：原生來源題目文字 MUST 顯示「Google Sheets 來源暫不支援顯示題目文字」。

### 成功條件

- **SC-GSI-01**（自動，假 Google adapter）：無編輯權或範圍不足時，複製請求數為 0、錯誤碼明確。
- **SC-GSI-02**（自動，前端）：未匯入時主要按鈕是 Google 選取，.xlsx 標「備用」。
