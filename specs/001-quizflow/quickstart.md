# Quickstart：開始開發前與實作後驗證

**不是「現在可啟動app」的說明。此包無應用程式程式碼，尚無package scripts、依賴lockfiles或DB migrations。** 以下區分現在可做的文件檢查與之後要落實的runbook。

## 現在可做

- 閱讀README指定順序，檢查47FR與P1同OpenSpec，確認shared limits。
- 用已安裝Python執行 `python tools/validate_documents.py`：僅文件ID/存在性/狀態檢查，不跑app，不證明PlantUML語法或功能。
- 開啟diagrams三份來源、閱讀diagram-render-log。缺PlantUML時先處理工具許可與環境，不下載或安裝繞過限制。

## Spec Kit正式初始化（團隊操作，尚未執行）

先選定與課程相容的官方版本及代理integration，安裝行為需當前環境許可；本包不替你安裝。官方提供版本固定的來源/套件路線，安裝後用`specify version`確認實際版本，並記在docs/evidence/toolchain.txt。[官方安裝說明](https://github.github.io/spec-kit/installation.html)

在新且備份過的工作目錄初始化，避免直接`--force`覆蓋這份草案。以實際integration生成其命令/skills後，將本包文件帶入、讓constitution/specify/clarify按來源審核。命令拼法見prompts/speckit-workflow.md。若工具使用feature state，確認active feature實際指到001-quizflow，不靠git branch名稱猜測。

## Diagram First命令（有已授權可用jar之後）

```bash
java -jar /path/to/plantuml.jar "./diagrams/*.puml"
```

執行工作目錄為專案root，預期同目錄得到component.png、class.png、sequence.png。記版本、命令、exitcode、source/image hashes；人工開圖確認不含錯誤圖/裁切/重疊。未成功前G1仍BLOCKED，plan只能provisional。這段是待執行命令，不是已執行log。

## 未來app runbook必須由實作補齊

T003–T009應產出真實且在乾淨環境驗證的下列資料，不得把猜測命令當完成：
1. 語言/套件/DB版本、install lockfile指令、環境變數名稱與安全設定方法。
2. 持久化DB與source volumes、migration指令、teacher verifier與加密key的repo外配置。
3. 後端/前端啟動與同origin proxy、health/readiness URL、停機/重啟/backup/restore。
4. Unit、integration（真PostgreSQL）、contract、E2E、lint/typecheck與workbook comparison命令。
5. 四個隔離browser contexts建立T/A1/A2/B1，匯入fixture並完整人工驗收。
6. 失敗時如何找去敏logs/correlationId、保留證據、不誤刪資料或重開ENDED。

把實際成功命令加入README並再次從乾淨狀態走過，才可宣稱可重現啟動。本包不虛構port、測試exitcode、綠燈或部署網址。
