# Evidence folder

results.csv目前所有測試NOT_RUN；沒有repo commit、執行者、實測log或影片。將真正證據存到每案子目錄，使用fixture而非真學生資料；去除密碼/金鑰/cookie。不要把預期結果複製到actual當成測試。

一次測試建議包含：command.txt（命令/版本）、result.txt（exitcode/實際觀察）、去敏request-response、畫面、DB assertion、來源/輸出hash、人工xlsx比較；失敗與retest都保留。PNG渲染成功只證明圖像產生，不能證明業務功能通過。

## Sheets修訂

主ledger保留原82案例並新增GS-F01～08，合計90例，全部NOT_RUN。T076唯讀盤點僅背景，GS-F01～07用gate後T077真產品測試身分fixture驗證，GS-F08必須T066/T071教師＋兩組的真實產品E2E；固定winner fixture不能取代。唯讀來源可見不等於native複製／寫入已成功。

native證據需三個分離ID（originalId／snapshotId／completedId）、operationId、mapping version、worksheet identity對照、canonical structure fingerprint版本與非目標比較、所有tabs讀回及人工畫面；不得以.xlsx SHA代表native原件。記清copy/write成功、失敗或UNKNOWN及後續reconcile，保留失敗，不自動刪除副本／擴權。任何OAuth、服務帳號、token保存與持續存取需當次明確授權，本輪沒有執行。

## 完整指紋與差異範圍補強（產品仍NOT_RUN）

來源canonical fingerprint必須包含全部tabs所有格的值、型別、公式與必要格式，包括所有答案目標格原值及空白狀態。完成版證據另記由本次真winner完整parts推導的expected_write_set與實際寫入／讀回的written_cells，兩者必須相等。只有實際寫入的winner格可在答案值／型別／公式依預期文字規則不同；未作答mapping targets不能豁免，全部必要格式亦不能豁免。

GS-F04／GS-F08的人工開啟Sheets比對是驗收案例證據；runtime COMPLETE／verified只表示每次匯出機器讀回核對通過，二者分開。不要將人工驗收變成每次匯出的人工gate，也不要把runtime verified直接填成GS-F04或GS-F08 PASS。
