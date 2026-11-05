# Diagram ↔ Code Review Record

**現在：DRAFT ONLY；PNG 與人工看圖已完成（commit 9c80230、80fb068）；未完成實作一致性驗證。** .puml已於plan之前建立，原始產生/環境檢查見根目錄diagram-render-log.md。這份表等待實作後填寫，不能現在勾通過。

| 圖/元素 | 對應程式/證據 | 核對規則 | 驗收狀態 |
|---|---|---|---|
| component TeacherUI/StudentUI | frontend/src/pages/* | UI角色與server API分流，不只隱藏按鈕 | NOT_RUN |
| component AuthService | backend/app/services/auth.py | 權威session、owner、groups、join/end同鎖與重查、no cross-group secrets | NOT_RUN |
| component ActivityService | backend/app/services/activity.py | start/end與submit同一活動lock | NOT_RUN |
| component MappingService | backend/app/services/mapping.py | preview/correct/version freeze，無固定座標 | NOT_RUN |
| component SubmissionService | backend/app/services/submission.py | 完整驗證→atomic插入→commit後receipt | NOT_RUN |
| component ProjectionService | backend/app/services/projection.py | role＋phase snapshot、無rank/global counters洩漏 | NOT_RUN |
| component ExportService/Originals | backend/app/services/export.py,storage/workbooks.py | source immutable，winner parts、literal text copy | NOT_RUN |
| class Activity/Group/Sessions | backend/app/models.py,migrations/ | lifecycle、scope、credential fields/FK一致 | NOT_RUN |
| class Workbook/Mapping/Question/Part/Target | models.py | stable IDs、sheet/anchor、version、merge衝突一致 | NOT_RUN |
| class Submission/Answer | models.py | unique(activity,question,group)、event_seq、all-parts atomic、requestId | NOT_RUN |
| class ExportArtifact | models.py | cache/audit非ranking authority，只有COMPLETE可下載 | NOT_RUN |
| sequence submit/end | services/submission.py,activity.py | 同一lock線性化，rollback無counter，重播不重接受 | NOT_RUN |
| sequence reconnect | frontend/src/state/sync.ts,projection.py | response loss先讀權威、ENDED不補交 | NOT_RUN |
| sequence export | services/export.py | ENDED/frozen map/source hash/first winner、未答原樣 | NOT_RUN |

目前程式尚未實作，以上驗收均未執行；功能實作進度另記，不新增驗收狀態。排定驗收卻受阻時用 BLOCKED 並附原因，實際執行後才可依證據填 PASS 或 FAIL。

## 實作後程序

1. 記錄baseline、code commit、三張puml hash、PNG hash、PlantUML/Java/Graphviz版本與完整CLI命令；保留exit code。
2. 從圖逐元素走到實際code與test，檢查責任、依賴、欄位、FK/unique與sequence先後。
3. 再從實際code反查圖：有沒有新增服務/實體/外部權限/訊息流或省略lock？有差異先釐清是圖落後還是code偏離需求。
4. 合法調整先更新spec/plan及圖、重新CLI PNG，人工開三張PNG看文字/箭頭/裁切；不得以PNG檔存在取代看圖。
5. 執行受影響權限/競態/匯出/重連回歸，由非作者reviewer簽名與日期。未對齊者列FAIL或BLOCKED。

圖是主要架構藍圖，不等於每個helper function要畫；應包含所有影響需求與安全不變條件的組件、實體與互動。新增技術表可以標technical，不能偷偷改業務結果。核對通過後才能在README說「圖碼一致已驗證」。

## 原生Sheets新增對照（NOT_RUN）

實作後逐項對照SheetsAdapter、originalId／snapshotId／completedId分離、完整workbook copy、frozen mapping與canonical structure fingerprint、worksheet identity到新sheetId、RAW/stringValue最小field mask、全tabs讀回、copy/write UNKNOWN/reconcile與禁止自動刪除／擴權。T077需先過PNG／人工看圖與G2，GS-F08仍由T066/T071真產品E2E驗收；本輪圖源更新不代表圖碼或PNG驗證通過。

完整來源指紋需覆蓋答案目標原值／型別／公式；完成版只允許本次有winner且實際寫入的格值差異，未作答目標及全部必要格式不豁免。核對圖中的expected_write_set／written_cells和runtime機器verified；GS-F04／08人工驗收是分離測試，不可成為每次匯出人工gate。本項產品與PNG驗證仍NOT_RUN。
