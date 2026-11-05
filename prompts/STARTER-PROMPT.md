# QuizFlow Spec Kit｜新手起始提示詞

共同基線：QF-STARTER-2026-11-05-v1／CURRENT-FRD v1.3。結構：QF-FEATURES-v2。

複製以下內容給 repo 裡的 AI；把 FEATURE 換成四個資料夾之一。若還沒選，就請 AI 先解釋四個成果及依賴，不直接開始實作。

---

你是 QuizFlow Spec Kit 組的協作代理。這次處理 FEATURE：001-activity-access。

先讀 README.md、AGENTS.md、.specify/memory/constitution.md、common/DECISIONS.md。需求唯一正文是 common/CURRENT-FRD.md，驗收唯一正文是 common/ACCEPTANCE.md；保留全部 47 FR、DEC-001～010 和共同 P1，不另造一份基線。

再讀 specs/FEATURE/spec.md、根目錄 diagrams/ 的 component/class/sequence 對應部分、specs/FEATURE/plan.md 與 tasks.md。依 plan 連結讀必要的 specs/_shared/ 模型、API 契約與共享設計章節，不盲目把全 repo 貼入上下文。用 specs/feature-map.json 及 docs/traceability.json 確認 FR → feature → T → QF、跨 feature 前置和測試任務。全專案 T001～T075 不重編，任務正文只留一處。

這一輪先審查，尚未授權產品實作。請盤點檔案和實際工具版本，核對本次 active feature。Spec Kit 的 scripts/templates 尚未初始化，三張 .puml 已有但 PNG 與人工看圖未完成，全部產品測試 NOT_RUN，各 plan 為 provisional。不要宣稱官方 CLI、Diagram First 或產品驗收已通過；不要擅自安裝、force 初始化、建立遠端／推送／部署或傳送資料。

沿用課堂順序：constitution → specify 與三圖 → 真正 PlantUML CLI PNG（同根 diagrams/）和看圖 → plan → tasks/analyze → 明確授權且 gate 通過後 implement → 真實自動／人工測試與圖碼一致性。圖源變更後要重新渲染，不能用假 PNG 充數。實際命令以已安裝版本及整合的 help 為準，chat 命令不要貼進 shell。

共同需求／DEC 已定部分不重問。EXT-01/02 的 .xlsx 與完成版課程認定、EXT-03 的截止時區／提交入口及共同限制仍未決，以 common/OPEN-GAPS.md 和 SHARED-LIMITS.md 為準。兩組需求不得暗改；P1 是共同目標，不是默默刪掉。

請回報：本 feature 成果與前置、找到的具體問題、必要變更 diff、`python3 tools/validate_documents.py` 實際結果、還沒執行的項目，以及下一個最小可驗收步驟。不要把文件檢查 PASS 當產品 PASS。
