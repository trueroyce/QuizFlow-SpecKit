# Specification Quality Checklist：教師端 v2 呈現增量

**用途：** 進入 plan 前，檢查規格是否完整、品質是否足夠。
**建立：** 2026-11-15（`/speckit-specify`，args 見外部證據 `teacher-implementation-14/14a-specify-args.txt`）
**規格：** [003 spec](../spec.md) 檔尾「教師端 v2 呈現增量」；對齊段在 [001 spec](../../001-activity-access/spec.md)、[002 spec](../../002-guided-notes/spec.md) 檔尾。
**檔案說明：** 這是新檔；既有的 `requirements.md`、`requirements-signal.md` 都沒有覆寫。

## Content Quality

- [x] No implementation details (languages, frameworks, APIs)：沒有指定語言、框架或程式結構。有一處例外：成功條件為了讓版面可以自動判定，用到少數 DOM 量測用語（computed position、`elementFromPoint`、`aria-current`）與守門路徑。這和本 repo 先前 UI-003、SIG-003 的做法一致，見下方 Notes。
- [x] Focused on user value and business needs：教師的起點、確認前的覆寫安全、開賽後的監看。
- [x] Written for non-technical stakeholders：故事、情境、反例都用課堂用語寫。
- [x] All mandatory sections completed：使用者情境、邊界情況、需求、成功條件、假設都有；沒有新的資料實體，所以省略 Key Entities。

## Requirement Completeness

- [x] No [NEEDS CLARIFICATION] markers remain：有三個原本可能要問的點，都已依使用者指示與程式核對直接決定，並寫入假設：
  - 純前端守門是否可行；
  - 確認後是否鎖表；
  - 原型的「目前內容」能不能照搬。
- [x] Requirements are testable and unambiguous：TV2-01～13 每條都有對應的情境或 SC。
- [x] Success criteria are measurable：SC-TV2-02～04 可以自動判定（請求 payload、版次、矩形、computed style）；SC-TV2-01 是真流程，以 hash、rank、逐格比對判定；SC-TV2-07 看圖，結果寫入紀錄。
- [x] Success criteria are technology-agnostic：以使用者看得到的結果為主；量測方法只是驗證手段。
- [x] All acceptance scenarios are defined：TV2-1～TV2-4，共 17 個情境。
- [x] Edge cases are identified：包括兩個最強反例（假安全、猜配）、無法歸屬的問題、422／409、重新匯入、確認後再校正、長名稱與大量資料、封存、載入中、窄螢幕、減少動態。
- [x] Scope is clearly bounded：只限教師端；列出不變條款、守門路徑，以及要保留的既有操作清單。
- [x] Dependencies and assumptions identified：以讀程式確認的 API 行為為假設，plan 再逐項核對；既有證據限制保留。

## Feature Readiness

- [x] All functional requirements have clear acceptance criteria
- [x] User scenarios cover primary flows：登入 → 入口 → 匯入 → 校正 → 確認 → 開始 → 監看 → 結束（結束後沿用 004 既有畫面）。
- [x] Feature meets measurable outcomes defined in Success Criteria
- [x] No implementation details leak into specification：DOM 量測用語只出現在驗證方法。

## Notes

- 一次就全部通過，沒有需要重寫的項目。
- **刻意偏離（已在規格寫明）：**
  - SIG-003-07「三端同配色」，在教師端由 TV2-11 取代；
  - 原型「確認後鎖表」不採用，保留既有的再校正。
- **不在本清單判定範圍：** 人對新版面的觀感、實體 Windows 字型渲染差異。這兩項列入 SC-TV2-07 看圖紀錄，不作通過條件。
