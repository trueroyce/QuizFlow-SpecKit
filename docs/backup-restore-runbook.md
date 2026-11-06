# 工作簿儲存與備份還原規格（T009）

本文件是演練規格。`backend/tests/integration/test_storage.py` 已自動驗證儲存層的備份還原核對；完整的資料庫加工作簿演練尚未執行，狀態 NOT_RUN。

## 儲存策略

- **位置：** 由環境變數 `QUIZFLOW_WORKBOOK_DIR` 指定，放在 repo 外的持久化資料夾。服務啟動時檢查可寫，失敗就拒絕提供服務，不改用其他位置。
- **命名：** 檔案以內容的 SHA-256 命名（`<前兩碼>/<完整 hash>`）。儲存鍵只接受 64 位小寫十六進位，不能跳出資料夾。
- **不可變：** 寫入後設為唯讀，相同內容共用一個檔案，既有檔案不會被覆寫。
- **寫入：** 先寫暫存檔並 fsync，再 atomic rename。失敗時不留半成品，既有來源不受影響。
- **讀取：** 每次比對資料庫記錄的 hash。遺失或不符時回報錯誤，不重新建立，也不用其他內容替代。
- **秘密與學生資料：** 工作簿資料夾、資料庫備份與金鑰都不進 repo；金鑰備份另外保管，不和工作簿放在一起。

## 備份

1. 確認沒有進行中的活動（`ACTIVE`）；有的話先延後。
2. 同時備份資料庫（`pg_dump`）與整個工作簿資料夾，兩者要配對標記同一時間點。
3. 金鑰（`QUIZFLOW_SECRET_KEY`）用受控方式另外備份，不放進 repo 或證據資料夾。
4. 用下面的還原步驟確認備份可讀。

## 還原演練

1. 在另一個資料夾與另一個資料庫還原，不覆寫現行資料。
2. 從 `workbooks` 表取得 `immutable_storage_key` 與 `original_hash`，呼叫 `WorkbookStore.verify_all` 核對。結果必須是空清單；有缺漏或損壞就停止，不能用新檔案替代。
3. 以同版程式查詢 `WAITING`、`ACTIVE`、`ENDED` 活動，核對筆數、凍結映射與 `accepted_event_seq`；已結束活動不得算出不同的勝者。
4. 記錄實際命令、時間、版本與結果到 `docs/evidence/`，失敗紀錄也要保留。

## 對應的故障

| 故障 | 行為 | 驗證 |
|---|---|---|
| 來源遺失 | `SourceMissing`，匯出不可用 | `test_missing_source_is_reported_not_recreated` |
| 來源被改 | `SourceHashMismatch` | `test_changed_source_is_rejected` |
| 磁碟滿或寫入失敗 | `StorageUnavailable`，無半成品 | `test_disk_full_leaves_no_partial_file_and_keeps_existing_sources` |
| 路徑穿越 | `InvalidStorageKey` | `test_keys_cannot_escape_the_volume` |
| 還原後缺檔 | `verify_all` 列出該鍵 | `test_restored_copy_reads_back_and_detects_damage` |
