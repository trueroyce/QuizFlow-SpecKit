# Failure / Migration / Recovery Plan

**全部為預定行為，尚未注入故障或演練。** 每次故障驗證同時查client訊息、DB不變條件及source hash。

| 故障 | 使用者看見 | 資料處理 | 必要驗證 |
|---|---|---|---|
| 匯入檔損毀/超限/ZIP bomb | 明確原因，沒有「匯入成功」 | 不建立可確認map，清理未完成暫存 | QF-M02-10、SK-FAIL01 |
| 無題號/多表歧義 | 解析警告、校正/重匯入選項 | 不猜第一sheet，不讓start | QF-S05/M02-05/06 |
| 兩頁同改mapping | 一頁成功，另一頁revision衝突 | 不last-write-wins覆蓋 | SK-FAIL02 |
| DB在提交前失效 | 服務暫時不可用/未知 | 沒有確認前不顯示accepted | SK-FAIL03 |
| DB commit後回覆丟失 | 本組結果未知，開始同步 | 既有一筆保留；同requestId回同receipt | QF-M04-04 |
| 提交或end鎖timeout | 重試/同步提示，不猜勝負 | rollback或已commit須重查 | SK-FAIL04 |
| server重啟 | 重連中，恢復權威狀態 | DB/source/session/key持久化；不自動重開 | SK-REC01 |
| source檔遺失/hash不符 | 匯出不可用 | 不用新建摘要表替代，不改結果 | SK-REC02 |
| export寫檔磁碟滿 | 匯出失敗可重試 | 不暴露半成品、不覆寫source | SK-FAIL05 |
| 不支援形狀/物件保真 | 明示限制/停止不安全匯出 | 不宣稱完全保真 | QF-S07、SK-FMT01 |
| browser離線/背景分頁 | 離線或狀態未知 | 本地文字不自動排隊進ENDED | QF-M04-03/05 |
| 解密key遺失 | 教師分發資訊不可讀、指示修復 | 不新生key假裝成功；既有提交仍保留 | SK-REC03 |
| URL無權限/重導內網 | 匯入失敗，説明權限 | 不改分享、不請求任意內網 | SK-URL02/03 |

## Migration流程

1. 確認沒有進行中的活動；若有，延後破壞性schema改動。明列target migration與相容版本。
2. 備份DB、immutable workbook目錄、source hash索引、必要secret的受控備份（不可放repo/evidence）。驗證backup可讀。
3. 在複本執行migration，核對record counts、unique/FK、原件hash、已接受順序、frozen map與ENDED狀態。
4. 正式執行以transaction及migration版本鎖防雙跑；失敗不得半套schema繼續serve。
5. 以同版app對既有WAITING/ACTIVE/ENDED fixture查詢，對已完成活動只讀比對；不重算成不同勝者。
6. rollback策略先評估migration可逆性。不可逆就用經驗證backup回復，先停止寫入；不能默默丟棄backup之後已接受提交。若無安全回復法，停機、保留證據、人工處理。

歷史不完整資料沒有可靠accepted順序或映射時，標LEGACY_UNVERIFIED並隔離，保留原資料；不可用timestamp自行補出聲稱公平的排名。這是失敗模式設計，不擴充產品的第四個活動phase。

## Observability

結構化log：correlationId、operation、activityId（內部受控）、結果code、latency、retry/lock等待；禁止password、cookie、authorization、raw answer、OAuth token、可識別學生資料。匿名group UUID也只限必要除錯。權威evidence可使用已去敏識別與event_seq，但學生endpoint永不提供。

服務ready需DB連通、schema相容、source目錄可讀寫及key存在；不把health endpoint洩漏設定。debug與真實資料分開。修復每次必須保存實際failed→fixed→retested紀錄，不能改原失敗證據為Pass。

## 原生Sheets故障分支（GS-F06／07，NOT_RUN）

僅對專用、可復原且授權的測試副本注入來源變動、snapshot改動、權限撤銷或回覆遺失，不修改官方原表。403/404／無讀取、copy或目的寫入權限時停止；429有界退避；copy或write逾時先查operationId與已知ID及真實讀回。無法判斷副本是否建立或寫入是否完成就保持UNKNOWN，不回成功、不盲重複copy、不自動刪除或擴權。查明可安全接續才使用同一frozen mapping與snapshot重試；snapshot指紋改變或mapping stale則拒絕，不能回退到可變原件猜格位。
