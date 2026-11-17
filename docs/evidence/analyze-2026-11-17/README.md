# /speckit-analyze 輸出（2026-11-17，九項併入 001～004 後）

- 執行方式：Claude Code 以 Skill 工具實際呼叫 `/speckit-analyze`（Spec Kit 1.3.0，integration claude）；每次先在 PowerShell 執行 `$env:SPECIFY_FEATURE_DIRECTORY='specs/<feature>'; .\.specify\scripts\powershell\check-prerequisites.ps1 -Json -RequireSpec -RequireTasks -IncludeTasks`。
- 基準 commit：`251b8fa`（重組後、補測試前）。分析是唯讀的；下列修正在分析之後另做，記錄在 docs/OPERATIONS-LOG.md。
- 模型：Claude Opus 5.5（claude-opus-5-5）。
- 同一天稍早在 005～010 拆分時也跑過六次（基準 `485cc02`），結果摘要見 OPERATIONS-LOG 2026-11-17 18:5x 那一列。

| feature | CRITICAL | HIGH | MEDIUM | LOW | 報告 |
|---|---|---|---|---|---|
| 001-activity-access | 0 | 1 | 3 | 2 | [001.md](001.md) |
| 002-guided-notes | 0 | 3 | 1 | 1 | [002.md](002.md) |
| 003-live-quiz | 0 | 3 | 1 | 2 | [003.md](003.md) |
| 004-results-export | 0 | 4 | 3 | 0 | [004.md](004.md) |

四個 feature 共同的 HIGH「G1：新版三圖 PNG 尚未人工看圖」需要使用者人工 gate。其餘 HIGH 都是 QF-B 測試缺口，由新任務處理；報告中的建議編號是分析當下的草擬，實際落地為 T166～T175（002：T166；003：T167～T171；004：T172～T175，見各 tasks.md「續作手冊補缺」）。
