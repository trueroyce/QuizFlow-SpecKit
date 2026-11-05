# 可直接交給開發代理的分階段Prompt

此為後續工作指引，尚未執行這些Spec Kit命令。不要一個prompt跳過所有人工gate。

## 命令拼法

在代理chat呼叫，不是貼進shell。Copilot skills模式為`/speckit-constitution`、`/speckit-specify`等；傳統reference notation為`/speckit.constitution`等；Codex skills為`$speckit-constitution`等。以下用語意名稱標步驟，請以實際integration提供的拼法呼叫。[官方對照](https://github.github.io/spec-kit/integrations/cli.html)

## 0. Context / kickoff

「這是QuizFlow Spec Kit組。先讀AGENTS.md、README、common/CURRENT-FRD.md §§1–16及DECISIONS/ACCEPTANCE。要保留全部47FR、DEC001–010和共同P1，與OpenSpec同產品結果。先盤點本機toolchain和現有檔案；不要覆寫既有文件、不要建立遠端Repo/推送/部署/發信。這次先審核草案，不做程式開發，除非後續明確授權。真實狀態：程式未實作、測試未跑、PNG未產、TA對xlsx與副本未答覆，不能說已完成。」

## 1. constitution

「審核並採納.specify/memory/constitution.md初稿，保留課堂附錄原則VII：QuizFlow圖表生成完整規則。不可省略specify產Component/Class/Sequence .puml、CLI PNG同./diagrams、plan用圖、implement後圖碼一致性驗證。輸出diff與待人工核准項，不虛構ratified date。」

## 2. specify + Diagram First

「以CURRENT-FRD v1.3與specs/001-quizflow/spec.md為輸入，保留47FR ID與原文、7子功能拆分、所有邊界/可觀察驗收。審查三張diagrams/*.puml是否完整體現權限、提交/end線性化、frozen map及原件保護。有已授權可用PlantUML時，以CLI真正產生同目錄PNG，保存命令/版本/exitcode/hash並人工看圖；工具不可用則精確標BLOCKED，不畫假PNG、不擅自安裝。」

## 3. clarify / checklist

「只釐清真正未決：EXT-01/02的TA答案、EXT-03時區/表單、共同數值限制、實際技術/依賴版本。DEC001–010已核准，不重問。填spec clarification與文件quality checklist；資料來源不支持的地方保持未定，不自行替TA批准。」

## 4. plan

「G1有真正PNG並review後，以component/class/sequence為主藍圖審核provisional plan、research、data-model、contracts、failure-migration。提案React+TS/FastAPI+PostgreSQL/openpyxl/scoped polling可調，但不改業務規則；使用原子transaction與same activity row lock，student不見rank/globalcounter；source immutable與字串安全。每個component有code path，每個高風險有test。輸出constitution check、已解/未解風險，禁止把未跑測試標成功。」

## 5. tasks / analyze

「審核tasks.md75項、FR traceability及SF01–SF07依賴。用實際工具只讀analyze，列Critical/High/Medium衝突；修規格源頭後再分析。每條FR有task/test、P1不遺失、無重複scope或相互循環。工具若重排T號，所有trace與subfeature引用同步更新。」

## 6. implement（只有收到開發授權且gate完成才執行）

「依核准tasks分階段實作，先失敗測試再code，不能一次全勾完。保留使用者/教師API隔離、同組唯一、submit/end同鎖、所有part原子、raw答案安全、mapping freeze與source copy。每項完成提供真command/output/commit、QF evidence及圖變動。相同檔案不並行衝突，未授權不push/部署或上傳資料。遇權限/外部未知停依賴部分並報exact blocker。」

## 7. verify / converge / manual

「執行真實自動測試與非作者人工驗收，官方單題/題組/移位變體、3種100輪競態、直呼API、lost-response/restart、工作簿保真與formula/HTML安全。converge若工具版本支援則反覆修復再跑，不以工具通過代替人工。逐項完成docs/diagram-code-review.md、再CLI render PNG；82案ledger如未跑維持NOT_RUN。最後做雙組parity、≤5min Demo、真Repo協作及提交清單，未獲授權不publish。」
