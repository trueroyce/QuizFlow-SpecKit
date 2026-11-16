開始任何工作前，先讀 AGENTS.md 與 docs/OPERATIONS-LOG.md，確認目前階段與必守規則；每完成一步立即在 OPERATIONS-LOG.md 追加日誌。

## 自行決策規則（減少等待使用者）

使用者不熟技術細節，先前由 claude.ai 依下列原則代為判斷。符合「可自行決定」的事項，直接採用你的建議、記入日誌並繼續，不要停下來問。

### 可自行決定（採建議、記錄、繼續）
1. 照 common/SHARED-LIMITS.md 或其他共同提案的數值與行為。記為「本線立場，待兩組核定」，並加入 docs/OPERATIONS-LOG.md 第 5 節「需同步 OpenSpec 的變更」。
2. 課堂 PDF 明文允許或要求的做法（例如只顯示題號）。
3. P0 範圍內最簡單、且不違反 DEC-001～010、47 FR、constitution 的方案。P1 只記錄為候選，不實作、不刪除。
4. 只更新事實的文件修改（狀態、版本、已執行的命令與結果）。
5. 不改原則語意的結構整理、用詞修正、格式調整。
6. 你提出且已附理由的預設值，只要符合以上各點。
7. 本線技術選擇（plan 內的模組劃分、測試方式），只要不改使用者可見行為。

### 必須停下來問使用者
1. 修改 common/ 的任何檔案，或任何會改變 47 FR、DEC、P0/P1 範圍的事。
2. 需要組長、OpenSpec 組或助教決定或核准的事（列出問題後可繼續做不受影響的部分）。
3. 修改 diagrams/*.puml（改圖）。
4. 修改組長撰寫的工具或測試（tools/、tests/ 既有檔）的邏輯。
5. git push、開 PR、合併、rebase、刪除檔案或其他不可逆操作。
6. 需要帳號、金鑰、外部服務授權，或任何可能洩漏機敏資料的操作。
7. 安裝新的全域工具或系統層級設定。
8. 你的建議與文件衝突，或你沒有把握的判斷。

### 回報格式
- 每完成一個 Spec Kit 指令或一個 feature 的一段工作，commit（不 push）後簡短回報：完成了什麼、需要使用者決定的事、阻擋事項。
- 自行決定的事項在回報中列一行標題即可，細節寫在日誌。
- 沒有需要決定的事時，直接進行下一個步驟，直到遇到「必須停下來問」的情況或完成使用者指定的範圍。

## 加分功能規則（2026-11-17）

本節只適用於分支 `work/claude-bonus-20261117` 上的九項加分功能；與上方規則衝突時，本節優先（僅限本輪）。

### 需求來源與邊界
- 需求來源：[docs/bonus-features-2026-11-16.md](docs/bonus-features-2026-11-16.md)（團隊 Notion 決議副本）。以表格的「本輪範圍」與「共同驗收重點」為準；未寫的行為不自行擴充。
- 不修改 `common/`。加分功能與 `common/` 文字或 OpenSpec 版本行為有差異時，記入 docs/OPERATIONS-LOG.md 第 5 節「需同步 OpenSpec 的變更」，標「本線立場，待兩組核定」。
- 預設行為不變：所有加分功能關閉或採預設值（速度模式、題目文字關閉、單輪）時，既有 47 FR、DEC-001～010 與既有測試結果必須完全不變。
- 加權延遲、跨班複製、原生 Google Sheets 的題目文字、題目文字手動編輯，本輪不做。

### 子功能拆分（每個 feature 一個 `specs/<id>/` 資料夾）
| feature | 對應 | 內容 |
|---|---|---|
| 005-join-and-projection | ③④ | QR／連結加入、教師投影頁 |
| 006-question-text | ① | .xlsx 題目文字預覽、開關與學生端顯示 |
| 007-mapping-draft | ⑨ | 映射草稿手動儲存、已儲存／未儲存狀態、重開續做 |
| 008-rounds | ⑧ | 同一活動多輪、換學習單、各輪獨立 |
| 009-correctness-mode | ⑤⑦ | 內部再拆：(a) 開賽前選模式 (b) 收件後逐小題判定與遞補 (c) 公布與鎖定 (d) 按題回顧 |
| 010-export-details | ②⑥ | 全部有效提交 CSV、匯出前統計 |

- 實作順序依上表。⑨ 的「下一輪草稿與上一輪結果隔離」驗收放在 008（007 時尚無多輪）。010 依賴 008、009（每輪獨立、逐小題勝出）。
- 每個 feature 在 `specs/feature-map.json` 加一筆：`fr_ids: []`（加分功能不是 47 FR，不可掛 FR）、`bonus_ids`（如 `["BF-03","BF-04"]`，對應決議表 ①～⑨ → BF-01～BF-09）、`task_ids`、`depends_on`、`tests`（測試檔路徑）。
- `tools/validate_documents.py` 的限制（不改此工具）：feature 一列入 feature-map，`spec.md`／`plan.md`／`tasks.md` 三檔就必須存在 → **在 /speckit-tasks 完成後才把該 feature 加入 feature-map**。spec.md 不得有 `- FR-Mxx-yy` 開頭的行，且要含 `NOT_RUN`、`BLOCKED` 字樣，不得含 `NOT_IMPLEMENTED`。新任務的依賴必須能追溯到 T010（Diagram First／G2），跨 feature 依賴需符合 `depends_on` 順序；tasks.md 的「依賴：…。」要與 `task_dependencies` 一致。

### 任務編號
- 接在現有最大編號之後（目前最大 T122，新任務從 T123 起），不重編、不刪除既有任務。

### 每個 feature 的流程
1. `/speckit-specify`
2. 判斷是否需要改圖（見下節 Diagram First）
3. `/speckit-plan` → `/speckit-tasks` → `/speckit-analyze`（CRITICAL／HIGH 須先處理）
4. `/speckit-implement`：先寫失敗測試並確認紅燈，再實作
5. 前後端測試全過 → `/speckit-converge` → commit

### Diagram First
- 本輪授權修改 `diagrams/*.puml` 以反映加分功能。修改後轉 PNG：
  `java -DPLANTUML_LIMIT_SIZE=16384 -jar ..\plantuml.jar "./diagrams/*.puml"`
- **只要改了圖，就在進入 /speckit-plan 前停下，請使用者人工看圖**；使用者看過才繼續。
- 沒改圖：在日誌記錄「不需改圖」的理由後繼續。
- 改圖後，既有 PNG 人工看圖結果（commit 9c80230、80fb068）對新版不再適用；以新的看圖紀錄為準。

### 每批結束
- 後端 `uv run pytest`、前端 `npm --prefix frontend test`（必要時加 e2e）全過 → commit → `git push origin work/claude-bonus-20261117`（本輪已授權）→ 簡短回報。
- 不開 PR、不動 main、不 rebase、不 force push。
- `Claude outputs/` 是本機資料夾，不 commit。
