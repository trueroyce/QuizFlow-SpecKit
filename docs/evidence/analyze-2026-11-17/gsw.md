# /speckit-analyze：002＋004「Google Sheets 寫回原件」（2026-11-17 晚）

- 執行方式：Claude Code 以 Skill 工具實際呼叫 `/speckit-analyze`；先在 PowerShell 分別以 `SPECIFY_FEATURE_DIRECTORY=specs/004-results-export`、`specs/002-guided-notes` 執行 `check-prerequisites.ps1 -Json -RequireSpec -RequireTasks -IncludeTasks`（事後把 `.specify/feature.json` 改回 004）。無 `.specify/extensions.yml`，沒有 hook。
- 範圍：004 spec／plan「Google Sheets 寫回原件」與 T179～T184；002 spec／plan「Google Sheets 為主要來源」與 T176～T178；constitution「原生 Google Sheets 寫回原件決議與取代紀錄」；docs/sources/。
- 模型：Claude Opus 5.5（claude-opus-5-5）。

| ID | 類別 | 嚴重度 | 位置 | 摘要 | 處理（分析後另做） |
|---|---|---|---|---|---|
| C1 | Coverage | MEDIUM | 004 GSW-R11；T183 | 匯出前統計「將寫入原本的 Google 試算表」無任務 | T183 補上 |
| C2 | Coverage | MEDIUM | 004 邊界情況；T179 | 工作表改名／刪除、原件 404 無測試 | T179 補上 |
| C3 | Coverage | MEDIUM | 002 GSI-1 情境 2；T178 | 未連結帳號提示與 .xlsx 入口無前端測試 | T178 補上 |
| I1 | Inconsistency | MEDIUM | 004 GSW-R09 vs plan D4 | 可接受範圍不一致（plan 多 `drive`） | spec 改為三者其一 |
| I2 | Inconsistency | MEDIUM | results.csv QF-M02-09／M07-04 | 「原件未改」只涵蓋 .xlsx | QF-GSW issue 欄註明取代關係 |
| A1 | Ambiguity | LOW | 004 GSW-R02 | 未寫狀態碼 | 補 409 `TARGET_CHANGED` |
| U1 | Underspec | LOW | T184 | converge、文件、回歸合併成一個任務 | 接受，日誌分段記錄 |
| N1 | Sources | LOW | docs/sources/ | 公告只說直接讀寫，「寫回原件」是課程原文與使用者判讀 | constitution 已記為使用者決定，不改 |

- 需求 17（GSW-R 13、GSI-R 4）；任務 9（T176～T184）；分析時覆蓋率 16/17（GSW-R11 缺），修正後 17/17。
- CRITICAL 0。Constitution：新取代紀錄明確取代 DEC-010 與原則 IV 在原生來源的適用；G1 新圖人工看圖已通過；原則 VII 由 T184 處理。
