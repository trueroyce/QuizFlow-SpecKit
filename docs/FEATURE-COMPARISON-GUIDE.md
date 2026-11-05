# 功能對照表：組員使用與更新

日常閱讀 [FEATURE-COMPARISON.md](FEATURE-COMPARISON.md)。它把同一條 FR 在兩個 Repo 的規格、任務與測試結果放在一起，期末報告可直接引用所列 commit 與證據。不要手改表格儲存格。

## 哪份資料由誰維護

| 資料 | 原始位置 | 規則 |
|---|---|---|
| 需求、DEC、共同限制、QF、GS | 兩 Repo 相同的 common/ | 共同規則變更先由兩組確認，再同步兩份與既有 manifest |
| OpenSpec FR／change／capability／task | docs/traceability.csv | 沿用唯一 FR 矩陣，保留 change 歷史，不為新報告重編 ID |
| Spec Kit FR／feature／task | docs/traceability.json、specs/feature-map.json | 每條 FR 一個 owner；M05-04、M06-05 在 004-results-export |
| OpenSpec 產品測試結果 | docs/evidence/test-results.csv | 本組產品狀態來源 |
| Spec Kit 產品測試結果 | docs/evidence/results.csv | 本組產品狀態來源 |
| 跨組報告 | docs/FEATURE-COMPARISON.md | 由上面資料產生，兩份輸出完全相同 |
| 報告來源版本 | docs/feature-comparison-sources.json | 兩個完整 Git SHA；由 --refresh 更新，不手填輸出 commit |

既有 traceability 也有狀態欄時，將其視為 ledger 的鏡像，一併更新。產生器遇到不同步會列警告並回傳非零退出碼，報告仍以 ledger 為準。原來的 PARITY／評分文件保留比較方法，不再維護第二份即時產品狀態。

所有 PASS／FAIL 都需完整測試 commit、含時區 ISO 8601 時間、執行人、fixture hash／canonical fingerprint、actual 及證據。證據欄採 HTTPS URL 或相對 Repo 根目錄的檔案路徑；多項用分號分隔，亦接受相對 ledger 目錄的既存檔案。不要在該欄放 Markdown 格式連結。BLOCKED 要寫具體原因；尚未嘗試保留 NOT_RUN。

## 更新一次報告，只需三步

兩個 Repo 都先放在本機，例如 QuizFlow-OpenSpec 與 QuizFlow-SpecKit 是相鄰資料夾。需要 Python 3 與 Git，不需安裝套件或連 GitHub API。

1. 先同步並審查兩組實際最新分支，保留組員修改。完成必要測試與原資料更新，先各自提交來源變更。共同規則需同步兩邊 common/ 與 manifest；不要只改報告。未提交的來源變更會被拒絕，避免漏讀。
2. 在 OpenSpec 根目錄執行下列命令。程式只讀兩邊本機 HEAD 的固定 Git 物件，然後更新兩份報告與來源鎖。它不 fetch、不建立 commit、不 push、不操作 Sheets，也不執行產品測試。

```sh
python3 tools/update_feature_comparison.py --peer ../QuizFlow-SpecKit --refresh
python3 tools/update_feature_comparison.py --peer ../QuizFlow-SpecKit --check
python3 tools/validate_documents.py --peer ../QuizFlow-SpecKit
```

3. 到 Spec Kit 根目錄跑其日常文件檢查，review 差異、更新各 Repo 既有 SHA256SUMS 後，將報告／來源鎖等交付變更各自提交。hash 清單不可列入自己。只有兩邊都成功同步並讀回核對，才說「對照表已更新」。中途只成功一邊就記錄同步未完成，不能強制覆蓋另一組的新工作。

```sh
python3 tools/validate_documents.py --peer ../QuizFlow-OpenSpec
python3 tools/update_feature_comparison.py --peer ../QuizFlow-OpenSpec --check
```

也可從 Spec Kit 發起 --refresh，--peer 換成另一個 Repo 即可。兩份程式與測試必須同版；工具修訂先在一處完成並測試，再同步另一份，不分開維護兩套邏輯。

## 重產舊快照與檢查

不加 --refresh 時，程式從 JSON 內固定的來源 commit 重產，忽略之後的報告提交，因此不會發生「報告要填自己的 commit」的循環。來源物件須存在本機 Git 歷史；缺少時先取得原來源，不可改用 main 冒充。從任一 Repo 執行：

```sh
python3 tools/update_feature_comparison.py --peer ../另一個Repo
```

--check 不寫檔，會比對兩份報告與來源鎖，並檢查來源提交之後是否已有非報告內容變更。若有就先審查來源，再 --refresh。為了審查純報告提交，README、舊 PARITY 入口、本報告工具／指南／驗證紀錄與純交付 SHA256SUMS 不列為來源變更；其餘修改會要求更新來源鎖。

歷史重產的結果是歷史快照，不代表目前 HEAD 或部署版本。真正引用時保留表頭兩個完整 SHA；輸出報告的 commit 由 Git 自己記錄，不寫進來源鎖。

## 工具的檢查範圍

- v1.3 的 47 FR／62 QF／8 GS、兩組 ledger 缺列及重複 ID。
- common/ 檔名與內容一致；FR 到規格、任務與 owner 可定位。
- priority／oracle、ledger 與 traceability 狀態差異、未填實測資料與失效的本地證據路徑。
- 共同案例雙方 PASS 時，fixture／指紋欄不同會列警告。兩組目前都未實作，不能因文件無警告而填功能一致。
- OpenSpec Archive 後仍從原 change 找任務，規格優先找已 Sync 的主規格。
- 23 個 OpenSpec 與 20 個 Spec Kit 原有特有案例全部保留，不假定它們逐條等價；新增特有案例也保留。

警告時仍輸出可審查報告，但退出碼為 1；無法讀來源或報告過期時直接報錯，不改寫原來源。報表另逐筆展示補充案例 ledger expected 與共同 oracle 的文字差異，包含原文件指引與合理摘要；這些是人工覆核提醒，不自動判斷等價／相反，不作致命欄位錯誤。不能因退出碼為零就跳過這些語意覆核。CLI 不能證明外部證據連結可開、內容真實、測試涵蓋所有分支、兩邊實際結果等價，仍須人工核實。兩個輸出檔的寫入與 GitHub 發布都不是跨 Repo 原子交易，失敗時先查現況再處理。

此工具不決定需求、更改產品狀態、取得授權、關閉 EXT、代替官方 CLI／PNG／人工驗收或提交課程。更換需求版本／FR schema 時須審查產生器與測試，不能直接沿用 v1.3 的數量假設。

## 維護工具的人才需要跑

```sh
python3 tools/test_feature_comparison.py --peer ../另一個Repo -v
```

回歸測試先在記憶體副本標準化測試狀態，再做合成正反例；另保留真實報告的唯讀 --check。它可接受來源已有實測進度，不要求把真實 PASS 倒改 NOT_RUN。測試修改記憶體資料或臨時副本，不修改來源工作樹、不執行產品測試。原 tools/validate_documents.py --peer 繼續負責既有共同文件／manifest 檢查；開發開始後不要為通過 --initial 而倒改完成狀態。
