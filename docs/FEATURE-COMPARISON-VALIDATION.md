# 功能對照報告工具驗證｜2026-11-05 UTC

範圍：共同 Markdown 對照、固定來源鎖、重產工具、回歸測試、README／PARITY 入口與交付 hash。這是文件工具驗證，沒有執行產品、Google Sheets、官方 OpenSpec／Spec Kit CLI、PlantUML PNG、人工驗收或課程提交。

## 固定來源

- OpenSpec：d748da9d2de3d60b4015ab1428146d243dea4213。
- Spec Kit：6bb7042d0d90579683878d4994549300b61b04a9。
- 兩個來源的所有檔案 Git blob、完整 tree 與 commit SHA 均已核對。這兩個 SHA 是輸入，不是本次報告的輸出 commit；發布版本由 Git 歷史記錄。
- common/ 八檔未改，47 FR、62 QF、8 GS、既有產品 ledger 與任務狀態未改。兩份產生報告、來源鎖、工具、回歸測試及操作指南相同。

## 實際命令與結果

命令在各 Repo 根目錄執行，--peer 改成當地另一個 Repo 路徑。

| 命令 | OpenSpec | Spec Kit |
|---|---|---|
| python3 tools/update_feature_comparison.py --peer ../另一個Repo --check | 退出0 | 退出0 |
| python3 tools/test_feature_comparison.py --peer ../另一個Repo -v | 30/30 通過 | 30/30 通過 |
| python3 tools/validate_documents.py --peer ../另一個Repo | 23/23 通過 | 57/57 通過 |
| python3 tools/validate_documents.py --initial --peer ../另一個Repo | 27/27 通過 | 62/62 通過 |
| 原文件檢查器回歸 | tools/test_document_validation.py：31/31 | tools/test_validate_documents.py：46/46 |

--initial 只因這兩個來源仍是未實作快照而執行，不要求後續開發維持未完成狀態。

30 項回歸包含：47 FR 細粒度 owner、完整共同與特有案例、重複／缺少 ID、非法狀態、ledger／traceability 不一致、缺測試證據、時間時區、fixture 不同、錯誤 priority／oracle、FR/QF 與實作／測試任務錯配、Archive 後定位、共同新增非標準案例仍完整呈現、有效 PASS 進度保留與記憶體測試前置標準化、無關二進位 fixture、未提交或過期來源拒絕、兩份輸出相同、--check 不寫入，以及只提交報告與 SHA256SUMS 後不會要求無限更新來源版本。反例使用記憶體或臨時 Git 副本，不變更真正來源。

## 必須保留的驗證限制

- 基線沒有結構／欄位矛盾，但有 23 筆補充案例 oracle 文字覆核提醒：15 筆舊文件指引與 8 筆 GS 摘要。報表保留各筆 ledger expected 與共同原文，不能用退出0宣稱語意相同。
- 程式檢查 ID、位置、原文差異與必要欄位，不判斷任意自然語言的等價／相反，也不證明外部證據網址內容真實。
- OpenSpec 93 與 Spec Kit 90 項產品／工程案例仍全部 NOT_RUN。沒有產品通過或雙實作一致的結論。
- GitHub 發布與兩個 Repo 的檔案更新不是跨 Repo 原子交易；兩邊都讀回核對後才能宣稱同步完成。
