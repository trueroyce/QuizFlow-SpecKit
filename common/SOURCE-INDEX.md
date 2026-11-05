# QuizFlow 來源索引

此索引只包含本專題來源。Notion 是討論與整理入口；Repo 依 BASELINE.md 的明確快照版本開發。

## 現行來源

| 項目 | 來源 |
| --- | --- |
| 主頁 | https://app.notion.com/p/3f2a2834bd4e81c68572dd4bf40eec5f |
| 組員導讀 | https://app.notion.com/p/40ea2834bd4e81e6863ae1ba4e9eaf46 |
| CURRENT-FRD v1.3 | https://app.notion.com/p/40ea2834bd4e81968379c0557d6b47c5 |
| 現行驗收與審查歷程 | https://app.notion.com/p/40ea2834bd4e81778566e2ec4a4600fb |
| OPEN-GAPS | https://app.notion.com/p/40ea2834bd4e8189ad22dcf213c38ed4 |
| 決策歷程 | https://app.notion.com/p/40ea2834bd4e8199aeb4cba5df81c1f3 |
| OpenSpec 完整 Prompt | https://app.notion.com/p/40ea2834bd4e8111a117d8fcc0d241f4 |
| Spec Kit 完整 Prompt | https://app.notion.com/p/40ea2834bd4e8150afcdeae85f4ed3ca |
| 共同基線與雙 Repo 交接 | https://app.notion.com/p/40fa2834bd4e818fb7cdef40637faf24 |

## 課堂原件與測試素材

- 課堂期末專題 PDF：使用者提供的原始作業檔。以 Repo 隨附原件及 README 實際路徑為準；如果未提供，需補檔，不能用推測補出逐字規範。
- 單題官方 Guided Notes（6 題／6 答案格）：https://docs.google.com/spreadsheets/d/12uh5xhIx2wXFMy42KU8lN7rLFQ8GDugt9zfAFEvu-1E/edit
- 題組＋單題官方 Guided Notes（4 題／6 答案格，P1）：https://docs.google.com/spreadsheets/d/1PXXwWiBKJNpPkLRoJLMzZWsAh4Jzn2bThHTeRAiq3Hg/edit
- 至少另準備一份移列／移欄／改工作表名的測試變體；不能為通過範本而寫死座標。
- 本次整理來源不代表已實際解析、回填或經助教接受；缺口見 OPEN-GAPS.md。

## 共同限制來源

SHARED-LIMITS.md 沿用已交付規格包中的 L-draft-1 與 Spec Kit v0.1 共同提案，保留 code points、空白字元集合、限流第 10 次失敗與 60 秒退避等已對齊語意。仍是 PROPOSED，不是新 DEC 或課程規定。

## 歷史，不作現行輸入

- v0.2～v1.1：https://app.notion.com/p/40ea2834bd4e81c5af17d5b62752bb2b
- v1.2：https://app.notion.com/p/40ea2834bd4e81da8936db2fd24fa9f5

## Sheets工程文件修訂來源

SHEETS-FEASIBILITY-r1為本輪已授權的工程順序調整；正文見[SHEETS-FEASIBILITY.md](SHEETS-FEASIBILITY.md)。2026-11-05透過既有連線唯讀檢視兩份官方樣本metadata與限定範圍的值（不是完整工作簿或完整merge資料），可另記READ_ONLY_REVIEWED；未取得完整merge／copy／write／產品OAuth或E2E證據，所有GS案例仍NOT_RUN。題組G5/G6/G8/G9是小題標記，僅作人工oracle提示，不是寫入目標。

技術依據：Google Sheets scopes、Drive files.copy、ValueInputOption RAW官方文件（連結見附錄）。本修訂不冒稱Notion已同步或助教已核准；正式採用時以兩repo相同文件、實際commit及Notion同步紀錄追溯。
