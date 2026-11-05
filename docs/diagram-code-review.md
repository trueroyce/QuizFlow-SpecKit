# Diagram ↔ Code Review Record

**現在：DRAFT ONLY；NO CODE；PNG BLOCKED；未完成實作一致性驗證。** .puml已於plan之前建立，原始產生/環境檢查見根目錄diagram-render-log.md。這份表等待實作後填寫，不能現在勾通過。

| 圖/元素 | 對應程式/證據 | 核對規則 | 現況 |
|---|---|---|---|
| component TeacherUI/StudentUI | frontend/src/pages/* | UI角色與server API分流，不只隱藏按鈕 | NOT_IMPLEMENTED |
| component AuthService | backend/app/services/auth.py | 權威session、owner、groups、join/end同鎖與重查、no cross-group secrets | NOT_IMPLEMENTED |
| component ActivityService | backend/app/services/activity.py | start/end與submit同一活動lock | NOT_IMPLEMENTED |
| component MappingService | backend/app/services/mapping.py | preview/correct/version freeze，無固定座標 | NOT_IMPLEMENTED |
| component SubmissionService | backend/app/services/submission.py | 完整驗證→atomic插入→commit後receipt | NOT_IMPLEMENTED |
| component ProjectionService | backend/app/services/projection.py | role＋phase snapshot、無rank/global counters洩漏 | NOT_IMPLEMENTED |
| component ExportService/Originals | backend/app/services/export.py,storage/workbooks.py | source immutable，winner parts、literal text copy | NOT_IMPLEMENTED |
| class Activity/Group/Sessions | backend/app/models.py,migrations/ | lifecycle、scope、credential fields/FK一致 | NOT_IMPLEMENTED |
| class Workbook/Mapping/Question/Part/Target | models.py | stable IDs、sheet/anchor、version、merge衝突一致 | NOT_IMPLEMENTED |
| class Submission/Answer | models.py | unique(activity,question,group)、event_seq、all-parts atomic、requestId | NOT_IMPLEMENTED |
| class ExportArtifact | models.py | cache/audit非ranking authority，只有COMPLETE可下載 | NOT_IMPLEMENTED |
| sequence submit/end | services/submission.py,activity.py | 同一lock線性化，rollback無counter，重播不重接受 | NOT_IMPLEMENTED |
| sequence reconnect | frontend/src/state/sync.ts,projection.py | response loss先讀權威、ENDED不補交 | NOT_IMPLEMENTED |
| sequence export | services/export.py | ENDED/frozen map/source hash/first winner、未答原樣 | NOT_IMPLEMENTED |

## 實作後程序

1. 記錄baseline、code commit、三張puml hash、PNG hash、PlantUML/Java/Graphviz版本與完整CLI命令；保留exit code。
2. 從圖逐元素走到實際code與test，檢查責任、依賴、欄位、FK/unique與sequence先後。
3. 再從實際code反查圖：有沒有新增服務/實體/外部權限/訊息流或省略lock？有差異先釐清是圖落後還是code偏離需求。
4. 合法調整先更新spec/plan及圖、重新CLI PNG，人工開三張PNG看文字/箭頭/裁切；不得以PNG檔存在取代看圖。
5. 執行受影響權限/競態/匯出/重連回歸，由非作者reviewer簽名與日期。未對齊者列FAIL或BLOCKED。

圖是主要架構藍圖，不等於每個helper function要畫；應包含所有影響需求與安全不變條件的組件、實體與互動。新增技術表可以標technical，不能偷偷改業務結果。核對通過後才能在README說「圖碼一致已驗證」。
