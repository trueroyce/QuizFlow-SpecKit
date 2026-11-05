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
PASS: 75 unique task IDs retained
PASS: Diagram First appendix names QuizFlow and stages
PASS: seven subfeature specs exist
PASS: component PlantUML source delimiters | not syntax compilation or PNG inspection
PASS: class PlantUML source delimiters | not syntax compilation or PNG inspection
PASS: sequence PlantUML source delimiters | not syntax compilation or PNG inspection
PASS: planned ledger IDs are unique and retain required coverage
PASS: ledger uses valid status values
PASS: executed or blocked cases have required evidence fields
PASS: initial snapshot: all product cases NOT_RUN
PASS: initial snapshot: implementation tasks unchecked
PASS: live local Markdown links resolve | 51 links checked
PASS: common limits explicitly remain proposals
NOTE: No application, workbook, database, official framework CLI, PlantUML compilation, PNG visual, browser, remote Git or submission test is performed by this script.
SUMMARY: 23/23 document checks passed.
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
