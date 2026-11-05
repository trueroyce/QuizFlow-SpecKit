# Evidence folder

results.csv目前所有測試NOT_RUN；沒有repo commit、執行者、實測log或影片。將真正證據存到每案子目錄，使用fixture而非真學生資料；去除密碼/金鑰/cookie。不要把預期結果複製到actual當成測試。

一次測試建議包含：command.txt（命令/版本）、result.txt（exitcode/實際觀察）、去敏request-response、畫面、DB assertion、來源/輸出hash、人工xlsx比較；失敗與retest都保留。PNG渲染成功只證明圖像產生，不能證明業務功能通過。
