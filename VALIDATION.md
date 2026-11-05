# 本次文件靜態檢查｜2026-11-05 UTC

範圍：第一版 Repo 文件整合；不是產品驗收或官方框架 CLI 檢查。

命令：`python3 tools/validate_documents.py --initial --peer ../quizflow-openspec`

退出狀態：0。

```text
PASS: 47 unique v1.3 FR declarations
PASS: 62 shared acceptance IDs: 47 FR plus 15 supplementary
PASS: 10 confirmed decisions
PASS: seven baseline file hashes match manifest
PASS: baseline version appears in starter prompt
PASS: other repo common snapshot is byte-identical
PASS: 47 exact FR declarations preserved in Spec Kit spec
PASS: 47 unique trace rows match baseline
PASS: trace tasks, test tasks and acceptance cases exist
PASS: trace sources include stories
PASS: original 75 task IDs retained and all task IDs unique
PASS: initial snapshot: exactly 75 tasks
PASS: Diagram First appendix names QuizFlow and stages
PASS: seven subfeature specs exist
PASS: component PlantUML source delimiters | not syntax compilation or PNG inspection
PASS: class PlantUML source delimiters | not syntax compilation or PNG inspection
PASS: sequence PlantUML source delimiters | not syntax compilation or PNG inspection
PASS: acceptance docs use the four ledger statuses
PASS: plan aligns T003 inventory and T004 lockfiles
PASS: planned ledger IDs are unique and retain required coverage
PASS: ledger uses valid status values
PASS: executed or blocked cases have required evidence fields
PASS: initial snapshot: all product cases NOT_RUN
PASS: initial snapshot: implementation tasks unchecked
PASS: live local Markdown links resolve | 51 links checked
PASS: shared limits use a supported status
PASS: approved limits include joint review metadata and evidence link | document fields only; human review must verify evidence authenticity
PASS: initial snapshot: shared limits remain proposed
NOTE: No application, workbook, database, official framework CLI, PlantUML compilation, PNG visual, browser, remote Git or submission test is performed by this script.
SUMMARY: 28/28 document checks passed.
```

## 獨立狀態

- 共同七檔與來源快照逐位元一致，兩 Repo 的 common/ 逐位元一致。
- 已檢查來源包差異，47 FR 語意不變；新舊入口與共同限制補正詳 docs/BASELINE-MIGRATION.md。
- `command -v openspec`、`command -v specify`、`command -v plantuml` 在本環境 PATH 無結果，官方流程／PNG：BLOCKED。本輪未下載或安裝工具。Java 與 Graphviz 存在，不等於 PlantUML PNG 已完成。
- 應用程式尚未實作；產品、工作簿、資料庫、API、瀏覽器、人工驗收均 NOT_RUN。
- Spec Kit plan 保持 provisional；未執行圖碼一致性檢查。
- 掃描常見 GitHub／API token、私鑰／AWS key／JWT 及使用者私人郵箱模式：未發現命中。這是啟發式掃描，不是安全性保證。未加入真實學生資料或登入憑證。
- 共同限制仍為 PROPOSED；EXT-01／02／03 仍待外部明確證據。

## 如何在開發後使用

日常執行不加 `--initial`，允許有證據的測試結果和合法進度。不要為了讓初始快照檢查通過而取消已完成任務或改回 NOT_RUN。`--peer` 為可選跨組共同快照檢查。

## 獨立審查修正後複驗

2026-11-05：已修正實作授權門檻、驗收狀態契約與T003／T004職責引用，並加入對應文件回歸檢查。以上命令為修正後實際重跑，退出碼0。共同七檔未變、產品測試仍NOT_RUN。

## Validator進度回歸測試（臨時複本）

- 追加唯一T076：預設模式退出0（PASS），保留原始75項並允許補救任務。
- 同一份76任務複本加`--initial`：退出1，符合首次快照恰75項的預期拒絕。
- 重複T075：預設模式退出1，符合ID唯一性的預期拒絕。
- 測試使用臨時複本，不修改Repo實際75任務；原始文件檢查與產品測試仍分開。

## 共同限制狀態回歸測試（臨時合成資料）

- APPROVED但缺雙組核定紀錄／證據：預設退出1，符合預期拒絕。
- APPROVED且具合成雙組代表、含時區時間、臨時證據檔：預設退出0，證明核定後不因舊草案字串卡住。
- 同一APPROVED複本加`--initial`：退出1，符合初始草案限定。
- 全部合成核准資料僅位於已清理的臨時複本，未放入Repo；實際common/、限制提案與所有產品案例未變。

## 任務勾選進度回歸測試（臨時複本）

- Spec Kit的T004分別勾`[x]`及`[X]`：預設皆退出0；`--initial`皆退出1。
- Spec Kit與OpenSpec分別將所有實作任務勾選：預設皆退出0；`--initial`皆退出1。
- 共8個預期結果皆符合；兩份validator無殘留固定`[ ]`正規式。實際Repo任務仍未勾，未冒稱任何產品實作或驗收完成。
