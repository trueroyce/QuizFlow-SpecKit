# 九項增量早期拆分（005～010）｜已併入 001～004 的歷史設計紀錄

> **這裡不是現行規格。** 2026-11-17 第一版九項增量曾在 `specs/` 下拆成 005～010 六個 feature。依 [Coco 九項續作手冊](../../coco-nine-items-handbook.md)「四個既有子功能繼續是系統拆分主體；九項是跨這四個子功能的增量需求」，已用 `git mv` 移到本資料夾，內容併入 001～004。本資料夾保留原 spec／plan／tasks／checklist 作為設計歷程證據，不刪除；任務正文的唯一位置已改為 owner feature 的 `tasks.md`（任務 ID 不變，只改依賴以符合四 feature 的相依順序）。

| 原資料夾 | QF-B | 現行 owner（任務） |
|---|---|---|
| [005-join-and-projection](005-join-and-projection/spec.md) | QF-B03、QF-B04 | B03 → [001](../../../specs/001-activity-access/spec.md)（T123～T125）；B04 → [004](../../../specs/004-results-export/spec.md)（T126～T129） |
| [006-question-text](006-question-text/spec.md) | QF-B01 | [002](../../../specs/002-guided-notes/spec.md)（T130～T134） |
| [007-mapping-draft](007-mapping-draft/spec.md) | QF-B09 | [002](../../../specs/002-guided-notes/spec.md)（T135～T138） |
| [008-rounds](008-rounds/spec.md) | QF-B08 | 輪次核心 → [003](../../../specs/003-live-quiz/spec.md)（T139～T143、T146）；各輪結果／匯出／前端 → [004](../../../specs/004-results-export/spec.md)（T144、T145、T147、T148） |
| [009-correctness-mode](009-correctness-mode/spec.md) | QF-B05、QF-B07 | 選模式、判定、逐小題勝出 → [003](../../../specs/003-live-quiz/spec.md)（T149～T153）；公布與鎖定、回顧 → [004](../../../specs/004-results-export/spec.md)（T154～T159） |
| [010-export-details](010-export-details/spec.md) | QF-B02、QF-B06 | [004](../../../specs/004-results-export/spec.md)（T160～T165） |

原編號 BF-01～BF-09 與手冊 QF-B01～QF-B09 一對一（①～⑨）。原 spec 開頭「與 `common/` 的差異（本線立場）」的註記，現行改以 [constitution「九項增量決議與取代紀錄」](../../../.specify/memory/constitution.md) 為準；`common/` 未修改，共同文字提案見 [docs/proposals](../../proposals/frd-v1.4-nine-items-proposal.md)。
