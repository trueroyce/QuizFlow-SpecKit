# 例外與權限回歸（2026-11-22）

本次是開發端自動化 Verification，不是獨立人工 V&V 或完整安全稽核。
基底：`a721d2002952258fde7623d4f5b651e45f4f50ae`；測試檔隨本 PR 提交。

## 範圍與追溯

新增 `backend/tests/integration/test_permission_edges.py`，延伸 T011／T015 的 FR-M01-04／QF-M01-04 教師權限邊界，覆蓋 QF-B02／B03／B04／B05／B06／B07／B08 的教師 API。

- 三個階段：WAITING、ACTIVE、ENDED，以合法教師 API 建立／開始／結束。
- 五種身分：匿名、學生、其他擁有者、登出後重送舊 cookie、閒置 9 小時的教師。
- 十一個端點：加入連結、投影、課後回顧、匯出預估、CSV、模式、判分、公布、下一輪、封存、還原封存。
- 15 個參數化案例，合計 165 次拒絕請求；其他擁有者必須 404，其餘 401。錯誤回應不可包含組別密碼。
- 每次請求後比較所有業務資料表的完整列內容（排除登入／session／限流 bookkeeping），確認拒絕請求沒有修改資料。每個案例另驗證合法教師可取得加入連結，防止不存在的路由冒充權限成功。

使用既有 TestClient、合成 Excel 與真正 PostgreSQL；每個案例有自己的資料庫。沒有連線真實 Google、使用課堂資料或修改運行中服務。

## 重跑方式

完成既有 backend 環境設定，PostgreSQL 的 `initdb`／`pg_ctl` 放在 PATH；在 backend 目錄執行：

```sh
uv run pytest tests/integration/test_permission_edges.py -q
uv run pytest tests/integration/test_permission_edges.py tests/integration/test_identity.py tests/integration/test_correctness.py tests/integration/test_rounds.py -q
```

本機實測使用 `.venv/Scripts/python.exe -m pytest`（相同虛擬環境）、Python 3.11.17、PostgreSQL 18.7；設定 PYTHONUTF8=1，TEMP／TMP 使用可寫入的 ASCII 目錄。
pytest 會自動收錄新增檔案，不需另改測試清單。

## 執行紀錄

- 初次 sandbox 執行出現 `Failed to set cwd to temp dir` 並未產生測試結果，已中止；不列為產品失敗或通過。
- 授權暫存寫入後第一版（尚未加入逾時）12 passed，140.54 秒。
- 完整本輪四檔回歸：**91 passed，0 failed／0 skipped，393.67 秒**，包括新增 15 個矩陣案例與既有身份、正確性判分、多輪測試。既有 Starlette 的 httpx deprecation warning 共 1 次，屬依賴提醒。
- 回歸涵蓋錯誤密碼、登入期限、跨活動、未公布／未判完、判分與公布競態、舊輪提交與輪次資料隔離。本次未發現需要修改產品程式的缺陷。

本次只新增測試及追溯，沒有改產品行為、API 或模型；圖的權限邊界維持原設計，不需重新產圖。
未執行全套 frontend、真 Google、實體手機與教室驗收，不擴寫既有驗收矩陣為全產品 PASS。
