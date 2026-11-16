# 加分功能 005～010｜整體 analyze 與 converge 紀錄（2026-11-17）

**執行方式（誠實說明）**：Claude Code 本次工作目錄不在專案內，Skill 工具列不到專案的 speckit skills，所以 `/speckit-analyze` 與 `/speckit-converge` 是**依 `.claude/skills/speckit-analyze/SKILL.md`、`speckit-converge/SKILL.md` 的步驟人工執行**（讀 spec／plan／tasks、建需求與任務對照、偵測重複／模糊／缺漏／不一致；再比對程式與測試），不是 CLI 產出。執行者：Claude Opus 5.5（claude-opus-5-5）。

## Analyze（文件一致性）

| ID | 類別 | 嚴重度 | 位置 | 內容 | 處理 |
|---|---|---|---|---|---|
| A1 | 憲章／common 衝突 | MEDIUM | 008、009 spec | 與 CURRENT-FRD §1、§13、§15、FR-M07-06、QF-S03 文字不一致 | 只在選用模式下偏離、預設不變；已列 OPERATIONS-LOG 第 5 節「本線立場，待兩組核定」 |
| A2 | 覆蓋 | LOW | 006 tasks T131 | 「原生來源不可開啟」原本沒有測試 | 已補 `test_native_source_cannot_turn_text_on` |
| A3 | 不一致 | LOW | 005 tasks T124/T126 | 寫了「他人教師」，但產品只有單一教師身分 | 已改為「不存在的活動 404」 |
| A4 | 不一致 | LOW | 008 tasks T144 | 「位元組相同」無法成立（xlsx zip 含時間戳） | 改為「儲存格內容相同」 |
| A5 | 覆蓋 | MEDIUM | 008 tasks T147 | 教師「第 N 輪準備中」畫面、學生「未送出文字只列目前輪」沒有自動測試 | 任務文字已誠實標示；列入手動驗收（docs/bonus-manual-test.md 第 ⑧ 段） |
| A6 | 規格不足 | LOW | 005 | 投影頁連結與 QR 只在開賽前顯示（為了不改監看區既有焦點色與 e2e） | 已寫入 commit c542beb；投影頁本身會跟隨所有階段 |

CRITICAL：0；HIGH：0。

## Converge（程式 ↔ 規格）

| ID | 發現 | 嚴重度 | 處理 |
|---|---|---|---|
| C1 | 正確性模式下教師監看區仍把第 1 順位標為 winner（速度模式語意） | MEDIUM | 已修正：`teacher_snapshot` 在正確性模式不標 winner；新增 `test_monitor_does_not_call_rank_one_the_winner_in_correctness_mode` |
| C2 | 0009 downgrade 的限制名稱被 naming convention 套兩次 | HIGH（遷移無法降版） | 已修正（commit 8edb3db），`test_migration_downgrades_and_upgrades_cleanly` 通過 |
| C3 | 結果揭曉動畫以活動為單位記在 sessionStorage，第 2 輪不再播放 | LOW | 僅裝飾，不影響結果；未改 |
| C4 | 原生 Google 來源：只有目前輪可建立原生完成版；題目文字不支援 | LOW | 符合本輪範圍（決議 ① 不做原生；⑧ 未要求原生）；記錄 |
| C5 | 準備中的輪若教師不開始，會一直留著 | LOW | 符合 spec Edge Case（可留著、學生不受影響） |

收斂後所有 spec 的功能需求（BF01-R*～BF09-R*）都有對應程式與自動測試，除 A5 兩項 UI 行為列入手動驗收。

## 測試證據

見同資料夾 `automated-results.txt`。
