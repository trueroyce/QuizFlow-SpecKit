# 多 feature 重整檢查｜2026-11-05 UTC

範圍：QF-FEATURES-v2 的規格結構、追溯與文件驗證器，不是產品驗收。

## 實際執行

- `python3 tools/validate_documents.py --initial --peer ../quizflow-openspec`：退出 0，52/52 檢查通過。[完整輸出](docs/evidence/document-checks.txt)
- `python3 tools/validate_documents.py --peer ../quizflow-openspec`：日常模式亦退出 0，47/47 檢查通過，允許有證據的後續進度。
- `python3 tools/test_validate_documents.py`：退出 0，30/30 驗證器回歸通過。[完整輸出](docs/evidence/validator-regression.txt)
- `sha256sum -c SHA256SUMS.txt`：最終檔案快照重新產生後檢查，全部相符。

## 保留與結構

- common/ 七檔 byte-identical，與遷移前和另一組完全相同；47 FR、10 DEC、62 共同驗收未改。
- 4 個 feature 各有 spec／plan／tasks：47 FR 各一個 owner、75 T 各一份正文；20 項共用任務獨立維護。
- 47 條 FR 的故事／實作／測試／QF 追溯，以及額外 35 個 QF/SK 案例，全部可定位到存在的任務；82 列產品 ledger 逐位元保留、全為 NOT_RUN。
- feature、task 與 gate 展開均無循環；跨 feature 依賴、跨 feature 測試 scaffold 和 Markdown／JSON 依賴相符。
- 全域憲章和三份 .puml 原檔逐位元保留；共享模型與 API 契約各一份；舊 specs/001-quizflow 活躍目錄已移除。
- 有效本地 Markdown 連結均可解析。完整遷移理由見 [FEATURE-MIGRATION](docs/FEATURE-MIGRATION.md)。

## 回歸注入範圍

在臨時複本測試：同步改 map＋Markdown 的 T004→T003、T010 移除 PNG、單一 feature 任務繞過 gate 均拒絕。純 feature-local model/API 指標允許；附加規範正文或改指另一 feature 拒絕。另測重複 FR owner、錯 QF 對應、重複 T、不存在的依賴、task/gate 循環、feature 循環、反向跨 feature 依賴、Markdown／map 分歧、補充 QF 遺失、無證據 PASS 均拒絕。合法勾選進度與新增且完整映射的 T076 在日常模式允許，在 --initial 模式拒絕。

另驗新 T076 純文件／準備工作：map 與 Markdown 同時明示階段且依賴 T001 時允許先做；缺任一聲明、未依賴基線，或把原有 T004 改標文件來繞過 gate 都拒絕。

所有錯誤與合成進度都只存在臨時複本，沒有改動本 repo 的真實產品狀態。

## 未完成、不在本次驗證範圍

- `.specify/scripts/` 和 `.specify/templates/` 尚未初始化，沒有安裝或執行 Spec Kit 官方 CLI。
- 根 diagrams/ 只有三份 .puml；PlantUML CLI 編譯、PNG 與人工看圖仍未完成。plan 保持 PROVISIONAL。
- 尚無產品程式；資料庫、API、工作簿、自動測試、瀏覽器與人工產品驗收皆 NOT_RUN。
- EXT-01/02/03 仍 OPEN，數值限制仍 PROPOSED；不得把文件驗證當助教認可或共同簽核。
- 本次只修改 staging，未更新 Notion／GitHub、未建立 branch／tag、未部署或送出表單。外部發布需後續審查與既有授權流程。
