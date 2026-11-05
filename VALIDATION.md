# Sheets前移文件驗證｜2026-11-05 UTC

範圍：SHEETS-FEASIBILITY-r1的文件契約、任務與證據映射、三份圖源及文件驗證器。不是產品、真實Sheets、官方CLI或PNG驗收。

## 實際執行

- `python3 tools/validate_documents.py --initial --peer ../openspec`：退出0，62/62文件檢查通過。[完整輸出](docs/evidence/document-checks.txt)
- `python3 tools/validate_documents.py --peer ../openspec`：退出0，57/57文件檢查通過。[日常模式輸出](docs/evidence/document-checks-default.txt)
- `python3 tools/test_validate_documents.py`：退出0，46/46驗證器回歸通過。[完整輸出](docs/evidence/validator-regression.txt)
- 本次完整指紋／差異遮罩修正後，SHA256SUMS已重新計算並核對73/73檔，不沿用舊hash。manifest收錄共同八檔與77任務／90列案例。

首次peer檢查因本輪新建的日常log尚未寫出，遇到一個本地連結缺檔（58/59）；產生日常log後重跑修復。[首次輸出](docs/evidence/document-checks-first-attempt.txt)保留，不把失敗隱去。

## 保留與新增

- 47FR、DEC-001～010與P0/P1保留；FR正文和DEC原文未改。兩組common/八檔byte-identical，新增Sheets工程附錄並補來源／未決說明。
- 原T001～T075 ID、標籤及FR所有權保留；新增共享T076 [PREPARATION]依T001，只文件／唯讀盤點。T077真Sheets spike依T010/T009/T076，未標PREPARATION，保有Diagram First與G2 ancestry。
- T065仍owner002，保留F002_P0並加T077；T066/T071包含GS-F08真教師＋兩組E2E，固定winner fixture不能代替。
- 主ledger原82案例逐位元保留，追加GS-F01～08後90例，全部NOT_RUN；T076／助理唯讀不是GS-F01產品證據。
- 更新shared plan／data-model／API、feature002 spec／plan、三圖源、Prompt／README／人工驗收／故障與證據文件。完整native snapshot及completed copy三ID分離，禁止寫原件／snapshot；動態mapping、最小文字寫入與UNKNOWN先reconcile契約一致。
- .xlsx保留，EXT-01/02/03仍OPEN；Sheets教師URL UI仍P1，沒有改計分或提交順位規則。

## 回歸注入

保留原30案的重複FR/T、錯追溯、依賴不存在／循環、feature循環、反向依賴、Markdown/map分歧、T004/T010/feature繞PNG或G2、雙份模型/API、缺證據PASS等拒絕檢查。合法新任務測試改用未占用T078；日常允許完整映射，--initial只接受本修訂77必要ID且全未執行。

另12案驗證T076不能省T001或充當GS產品證據；T077不可漏T010/T009/T076或改PREPARATION；T065不可漏F002_P0/T077；GS-F08不可省人工E2E；GS與原SK案例不可協同刪ledger/map再用別案湊數；原任務其他標籤亦不得改。

獨立審查再加4案：拒絕來源指紋省略答案原值、遺漏值型別／公式、完成版豁免全部mapping targets，以及把GS-F04人工驗收誤設為每次匯出runtime gate。這些僅檢查共享資料模型的規範條款，不能證明產品程式已實現。

所有故障注入僅在臨時文件複本，不是產品／真實Google故障測試。原始必要ID、重複／循環、stage/gate與Diagram First檢查沒有放寬。

## 尚未執行

官方Spec Kit CLI、真實Sheets copy/write／OAuth、產品程式與測試、三張PlantUML CLI PNG及人工看圖均未執行；plan仍PROVISIONAL。本輪未修改遠端、Notion、官方工作表、憑證、分享權限或產品程式，未建立新持續存取。來源唯讀READ_ONLY_REVIEWED只屬來源紀錄，不是產品ledger狀態。

雙組整合者已在上述修正後重跑initial peer 62/62、default peer 57/57與回歸46/46；最終checksum已重算核對。原90列產品案例仍NOT_RUN。
