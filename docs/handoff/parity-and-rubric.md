# 雙組一致性與評分證據

此表對應使用者提供NCU SE6005課堂PDF，**不是預測分數或保證高分**。P0完成比多做花俏P1重要，文件、程式與影片一致才算交付。

| 評分/要求 | 本組要交的可驗證內容 | 目前 |
|---|---|---|
| 文件30% | constitution/spec/plan/tasks、三種puml與CLI PNG、需求追溯/子功能拆分 | 草案已備；PNG缺件 |
| 程式25% | 全核心、非硬編碼回填、權限/併發/錯誤處理、實際自動+人工測試 | 未實作 |
| Demo20% | ≤5分鐘、教師+至少2學生組、完整流程、講解清楚、YouTube可開 | 未錄 |
| 組別評量15% | 分工、貢獻證據、實作方法與心得、AI對話紀錄 | 模板已備；實際紀錄待填 |
| 額外功能 | 題組、CSV、後續組仍參與、摘要、揭曉、URL | 共同目標；未實作 |
| GitHub協作加分 | 真實branch/PR/review/issue，非補造紀錄 | Repo已建立；PR/review證據待補 |
| SpecKit子功能拆分加分 | 四個 feature（見 specs/feature-map.json）各自範圍、前置、任務、獨立驗收 | 已有草案文件；未實作 |
| 上台報告5%～20% | 自願小組申請且名額規則；逾期不能報名 | 未報名，不擅自承諾 |

## 雙組核對面向與更新入口

逐條功能、固定來源版本與實測證據改由[共同功能對照](../FEATURE-COMPARISON.md)產生，[更新指南](../FEATURE-COMPARISON-GUIDE.md)說明如何隨變更版控。以下保留2026-11-05交接快照及核對面向，不維護第二份即時產品狀態。

| 項目 | OpenSpec | Spec Kit | 判定 |
|---|---|---|---|
| CURRENT-FRD v1.3 hash/tag | 共同文件hash已核對；tag未建 | 共同文件hash已核對；tag未建 | 文件同版；固定SHA與hash見共同功能對照 |
| DEC-001～010 | 以共同基線 | 保留原決策 | 共同文件一致；不重開既定DEC |
| 47FR逐條 | 以相同QF資料驗證 | docs/traceability.md | NOT_RUN |
| 題組/CSV/摘要/動畫/URL | 保留同目標 | 保留同目標 | 未實作 |
| 群組/答案/檔案/session限制 | shared-limits proposal | 同一proposal | 待實際兩組核定 |
| submit/end/空白/replay語意 | 同權威結果 | 同權威結果 | NOT_RUN |
| 單題6/6、題組4/6、移位變體 | 同一輸入hash | 同一輸入hash | NOT_RUN |
| 原件保留、text-safe輸出 | 同結果 | 同結果 | NOT_RUN |
| 功能/文件/影片一致 | reviewer待填 | reviewer待填 | NOT_RUN |

不得用兩份不同輸入、不同限制、不同P1說「功能一樣」。任何差異記共同變更：日期、FR/QF、原因、兩組owner、已同步檔案、回歸結果。沒有實作的extra標未實作，不能因文件有寫就勾。

## 兩人協作節奏（建議）

每次一個子功能branch，PR帶需求/圖差異/測試/畫面；另一人review語意、權限與手動操作。避免兩人同改models/contracts，指定當次owner。AI負責產出程式，人負責需求、review、人工驗證及用量管理；不虛構人手寫程式。每次記代理工具、模型、任務、prompt/回答、人工修改決策與大致用量，敏感資料先去除。小任務先用足夠的模型，複雜競態才升級，呼應課堂用量提醒。
