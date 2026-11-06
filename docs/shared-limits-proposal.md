# 共同限制入口

唯一現行共同提案見 [common/SHARED-LIMITS.md](../common/SHARED-LIMITS.md)。狀態仍為 PROPOSED，未獲兩組正式核定，不是課程規定或新的 DEC。此路徑保留供舊連結相容，請勿在此複製第二套數值。

## Spec Kit 特有同步提案

poll 1 秒、重連退避 1/2/4/8 秒、最後一次成功同步超過 3 秒顯示狀態未知，仍屬未實測技術提案。只有不改變使用者加入／提交契約的實作參數可獨立調校；共同限流值不得單組改動。

## T008：邊界測試設計與本線立場（2026-11-06）

**狀態：未核定，QF-S10 維持 pending。** SpecKit 代表為使用者，OpenSpec 代表待組長協調指派（例外 EX-001，`docs/OPERATIONS-LOG.md` 第 9 節）。數值只以 common/SHARED-LIMITS.md 為準，這裡不複製；該文件未定、由本線先提出的細節寫在各 feature spec 的 Clarifications，也列在操作日誌第 5 節。

| 限制 | 邊界案例的來源 | 預定測試位置 |
|---|---|---|
| 組數 | SHARED-LIMITS「邊界驗證」欄 | `backend/tests/integration/test_identity.py`、`tests/e2e/limits-and-latency.spec.ts` |
| 單一小題答案長度 | SHARED-LIMITS「邊界驗證」欄 | `backend/tests/integration/test_submission.py` |
| .xlsx 壓縮與展開大小 | SHARED-LIMITS「邊界驗證」欄；測試時動態產生，不把大檔放進 repo | `backend/tests/integration/test_mapping.py` |
| 題目與答案格數 | SHARED-LIMITS「邊界驗證」欄；測試時動態產生 | `backend/tests/integration/test_mapping.py` |
| 組別密碼 | SHARED-LIMITS「邊界驗證」欄；字集與輸入正規化見 001 spec | `backend/tests/integration/test_identity.py` |
| 工作階段期限 | SHARED-LIMITS「邊界驗證」欄；以可注入時鐘測試，不用等待 | `backend/tests/integration/test_identity.py` |
| 加入失敗限制 | common/SHARED-LIMITS.md「提案之外的未定細項」的第 9／10／11 次與退避邊界 | `backend/tests/integration/test_identity.py` |
| 資料保留與重啟 | SHARED-LIMITS「邊界驗證」欄 | `backend/tests/integration/test_recovery.py` |
| 本機同步 | SHARED-LIMITS「邊界驗證」欄 | `tests/e2e/limits-and-latency.spec.ts` |

