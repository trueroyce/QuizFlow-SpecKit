# Research / Decision Notes

**日期：2026-11-04。** 以下為方案選擇，不是工具已安裝或實測結果。課堂PDF允許自行選框架；方案不更動共同業務規則。

| 選擇 | 理由 | 未採方案/代價 |
|---|---|---|
| Python/FastAPI＋PostgreSQL | 可清楚分離工作簿處理、資料契約與交易 | 純前端/localStorage無法提供權威併發和授權；本機memory會丟已接受資料 |
| 每活動row lock | 讓submit與end可驗證地有同一順序 | 只鎖question不能獨自處理活動end；小型教室可接受序列化代價，仍須負載測試 |
| Scoped poll snapshots | 權限投影集中、重連恢復簡單 | 廣播所有payload再UI隱藏會洩漏；SSE/WS可日後加入但需相同scope |
| Immutable source＋mapping version | 原件安全，結果可重現 | 隨匯出重新解析會偏移；ACTIVE換map破壞舊答案語意 |
| openpyxl adapter先做相容性spike | Python生態成熟，能處理儲存格/合併/樣式 | 未承諾所有圖形/物件保真；必要時換adapter，不掩飾限制 |
| raw answer保存、輸出literal | 讓答案可追溯並防公式/HTML執行 | trim只用於非空驗證，不改學生原答案 |
| P0先做xlsx，原生Sheets延後（2026-11-06使用者決定） | 不需Google授權就能完成P0並展示完整流程；助教回覆前不投入可能用不到的權限工作 | 先做T077會卡在授權與帳號；此順序與共同文件不同，待組長決定，也不代表課程接受xlsx |
| xlsx讀寫隔離在單一內部模組＋架構測試（2026-11-06） | 日後可接SheetsAdapter而不改其他模組；靠測試強制而非慣例 | 寫入constitution會牽動兩組共同審查與升版，所以放plan；獨立元件會改圖，不採用 |

## 外部與工程待決

EXT-01/02：xlsx與副本是否符合課程原Guided Notes要求。EXT-03：期限時區與表單。ENG-05：共同數值限制的實際團隊簽核。P1 OAuth權限路線尚未建立，不暗示直接URL已可用。PlantUML CLI渲染與人工看圖已完成（commit 9c80230、80fb068）；G1待T010人工核准。

## Spec Kit版本相容性查核

官方模板保留constitution、spec、plan、tasks；本包採 `.specify/memory/constitution.md` 與 `specs/<feature>/` 的四個 feature 資料夾，跨功能模型與契約只在 `specs/_shared/`。任務依故事組織並使用可驗證路徑。命令流程在代理chat中執行，非terminal shell；課堂採 dotted notation `/speckit.specify`，實際拼法與功能以選定版本／integration 的 help 為準，不能假設所有環境相同。本包未模擬安裝狀態，不偽造`.specify/feature.json`或CLI執行日誌。正式開發先用工具初始化並確認active feature，再帶入這些草案。[官方命令對照](https://github.github.io/spec-kit/integrations/cli.html)

目前官方quickstart包含clarify、checklist、analyze與implement/converge循環；依團隊實際版本使用。課堂強制Diagram First仍優先加在specify與plan之間，不能因工具一般範本未寫而省略。[官方quickstart](https://github.github.io/spec-kit/quickstart.html)

## 主要參考（2026-11-04讀取）

- [官方Spec Kit repository](https://github.com/github/spec-kit)
- [constitution模板](https://raw.githubusercontent.com/github/spec-kit/main/templates/constitution-template.md)
- [spec模板](https://raw.githubusercontent.com/github/spec-kit/main/templates/spec-template.md)
- [plan模板](https://raw.githubusercontent.com/github/spec-kit/main/templates/plan-template.md)
- [tasks模板](https://raw.githubusercontent.com/github/spec-kit/main/templates/tasks-template.md)
- [PostgreSQL列鎖文件](https://www.postgresql.org/docs/current/explicit-locking.html)
- [openpyxl讀寫與保真限制](https://openpyxl.readthedocs.io/en/stable/tutorial.html)
- [PlantUML CLI](https://plantuml.com/command-line)

以上連結提供工具結構及技術依據，47條需求來自本專題使用者提供來源。未從工具網站推定課程允許xlsx，亦未從計畫推定工程測試通過。

## Sheets可行性前移（2026-11-05修訂，未實測）

[共同計畫](../../common/SHEETS-FEASIBILITY.md)把原生Sheets整檔copy、frozen snapshot與安全寫回風險放到T077，不把URL教師UI升P0。T076只文件／唯讀盤點；T077保留三圖CLI PNG／人工看圖與G2，GS-F01～08全NOT_RUN。原件與snapshot禁止回填，completed copy從同一snapshot取得；Google原生不等同xlsx bytes或openpyxl round-trip，兩路各自驗證。.xlsx與EXT-01/02保留。
