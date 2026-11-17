# QuizFlow 共同交接基線

- 交接版號：QF-STARTER-2026-11-05-v1
- 工程文件修訂：SHEETS-FEASIBILITY-r1（不另建Git tag、不變需求版本）
- 需求版本：CURRENT-FRD v1.4 草案（依 2026-11-16 團隊決議修訂，待組長與 OpenSpec 組確認；47 條 FR 不變；第 1–17 節）。前版：CURRENT-FRD v1.3 補完稿（第 1–16 節）
- 匯出日期：2026-11-05 UTC
- 狀態：規格與交接草案已準備。不是產品驗收，也不是已建立的 Git tag。
- 兩組需求、驗收、DEC、共同限制及選定 P1 應同版；各組技術可不同。
- 來源：[Notion 主頁](https://app.notion.com/p/3f2a2834bd4e81c68572dd4bf40eec5f)、[共同交接](https://app.notion.com/p/40fa2834bd4e818fb7cdef40637faf24)。

## 使用順序

讀 CURRENT-FRD.md 全文、ACCEPTANCE.md、DECISIONS.md、OPEN-GAPS.md、SHARED-LIMITS.md與SHEETS-FEASIBILITY.md，再讀該組工具文件及 prompts/STARTER-PROMPT.md。既有文件要沿用、對照與補齊，不從零重新初始化。

ACCEPTANCE.md 只抽出 Notion 的「現行逐條驗收清單」，包括 47 條 QF-M 對照及 QF-S01～10、QF-DEL01～05，共 62 項現行檢查。歷史 M01-T／INT 等測試仍可從來源查閱，但不把早期待決敘述當成現況。正式 FRD 中歷史測試 ID 的引用由現行 QF 對照解釋。

## 版本與一致性

來源優先順序：課程正式要求 > 已確認 DEC-001～010 > CURRENT-FRD v1.3 > 共同工程提案。若實際矛盾，列出來源和影響、保留未決，不自行覆蓋。歷史 v0.x、v1.2 的同名 FR 不能混入。

本輪在兩個 Repo 各放一份相同 common/ 快照，以版號、檔案比對及 commit 留下證據，不另建立第三個共同 Repo。來源更新時，先審查差異，再同時更新兩份共同資料與追溯；不可只憑 Notion 比較新就偷偷改一組。

本交接版號不是 Git tag。正式發布時記錄實際 Repo URL、commit、共同檔案雜湊及標籤（若有）；未建立標籤就明寫未建立。

## 已有與仍待驗證

已有：兩組規格包、47 條 FR、已確認 10 項 DEC、現行驗收計畫、本輪完整第一版 Prompt。OpenSpec 與 Spec Kit 的命令／檢查是否已跑，以實際 evidence 為準。

未執行產品測試一律 NOT_RUN；只有實際結果及證據才可 PASS。工具驗證、文件靜態檢查、產品自動測試、人工驗收分開。Spec Kit 已有三份 .puml 圖源，但 PNG 與人工看圖門檻仍待真正完成，plan 在門檻前保持 provisional。

外部待確認：.xlsx 中介、完成版副本的課程認定；2026-11-30 00:00 的時區及提交入口。內部待核定：SHARED-LIMITS.md 的共同提案值、選定 P1 的排程。已確認 DEC 不重問。

兩組各交付一部 ≤5 分鐘 Demo 影片，包含教師＋至少兩組學生及所選共同 P1。完整教學另見各組教材，不用本檔代替操作教學。

## 本輪共同文件清單

common/共八檔：BASELINE、CURRENT-FRD、ACCEPTANCE、DECISIONS、OPEN-GAPS、SHARED-LIMITS、SOURCE-INDEX、SHEETS-FEASIBILITY（皆.md）。新增8項GS工程驗證不取代既有62項QF；前移驗證順序、不變業務需求。DECISIONS與SHARED-LIMITS正文沿用，核定狀態不變。
