# 分階段使用 Spec Kit

先用 [起始提示詞](STARTER-PROMPT.md) 指定一個 feature。這份是流程指引，不是已執行的命令紀錄。

## 工具與 active feature

本分支已初始化 `.specify/scripts/`／`.specify/templates/`（commit 62494e1；操作日誌 2026-11-05 14:02）。其他工作副本先依 [quickstart](../specs/_shared/quickstart.md) 盤點與備份，依實際版本確認命令拼法、active feature／branch 切換和產物位置。課堂使用 `/speckit.constitution` 等寫法；實際整合可能採 slash command 或 skill，不能預設每套工具一致，更不能將 chat 命令當 shell 指令。不要自動用 force 覆蓋四個 feature。

## 1. constitution

審查 `.specify/memory/constitution.md`，保留原則 VII 的 Specification Phase、Artifact Generation、Planning Phase、Implementation Phase。全域只一份，不為各 feature 複製。

## 2. specify → diagrams → clarify

只處理指定 feature 的 `spec.md`，需求正文仍引用 common/CURRENT-FRD.md。保留自己的 FR 所有權、故事、獨立 fixture 與跨 feature 契約。審查根 diagrams/ 三圖的相關責任及錯誤／競態路徑。

已授權可用 PlantUML CLI 時真正產三張同目錄 PNG，記命令／版本／退出碼／hash 並人工看圖。缺件即標 BLOCKED；不擅自安裝。只釐清 EXT-01～03、共同限制及技術選擇，不重開已確認 DEC。

## 3. plan

圖／PNG gate 通過後，使用圖作主要藍圖審查本 feature plan。共用模型、交易、DTO、mapping 和匯出安全細節只維護於 specs/_shared/，本 feature 以連結使用；未過 gate 的既有 plan 保持 provisional。

## 4. tasks → analyze

審查當前 tasks.md 和依賴所需 shared tasks。用 `specs/feature-map.json` 展開 gate／task DAG；47 FR 各一個 owner，77 T 各一份正文（原75項保留，新增T076/T077），QF 和 test task 均存在。新增補救任務使用新全域 ID 並同步 map，不把其他 feature 的 tasks 覆寫掉。

先執行 `python3 tools/validate_documents.py`；已初始化的官方 analyze 另外記真實輸出。機器檢查不能代替人工 spec/圖 review。

## 5. implement

只有明確開發授權且適用 gate 完成才開始。每次取依賴已滿足的小任務，先失敗測試再 code；同檔不並行修改。002 的 writer 以固定 winner fixture 獨立驗；004 才把 003 真實有效提交接入完成版。所有共用安全語意遵照唯一契約，不自行複製／猜測。

## 6. verify → code/diagram review → delivery

實際自動測試與人工驗收寫 docs/evidence/results.csv；未跑維持 NOT_RUN。重新核對三圖與程式、CLI 渲染 PNG 並人工看圖，完成 shared tasks 的跨功能安全／競態／復原／雙組 parity。Demo 與提交依交付清單執行，不虛構工具、review、影片或提交成功。

## 本輪Sheets工程驗證前移

讀common/SHEETS-FEASIBILITY.md。原T001～T075不重編／改標籤；新增共享T076 [PREPARATION]只文件／唯讀盤點且依T001，T077真fixture spike依T010/T009/T076且不准標PREPARATION。T077仍須Diagram First、三張真CLI PNG／人工看圖與G2；目前只修文件，禁止操作真實Sheets、OAuth／服務帳號／token保存／持續存取或產品實作。T065保留002 owner及F002_P0並加T077，URL UI仍P1。

完整native原件→frozen snapshot→completed copy三ID分離；mapping含worksheet identity、canonical merge anchor、question-part ID、version與canonical structure fingerprint，不假定copy後sheetId相同。RAW或stringValue與最小field mask，全部tabs讀回。copy/write非原子，timeout先查結果，UNKNOWN不宣稱成功，不盲重試／自動刪除／擴權。GS-F01～08都NOT_RUN，T066/T071的GS-F08須真教師＋兩組產品E2E，固定winner fixture不能替代；.xlsx及EXT-01/02保留，47FR與DEC-010不變。

`--initial`驗本修訂版77任務、90例未實作快照；不再硬限75，也不允許已勾選任務或假PASS。完成產品實作後用日常模式保留真實進度。
