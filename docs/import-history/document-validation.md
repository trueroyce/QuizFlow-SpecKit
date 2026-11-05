# Document validation（本次文件檢查）

**範圍僅文件，不是程式/資料庫/PlantUML解析/PNG/瀏覽器/範本測試。**

2026-11-04：執行 `python tools/validate_documents.py`。最後結果見下列紀錄；來源FR逐字比對、ID與文件存在性檢查。初次檢查發現README所連本報告尚未建立，建立後重跑，不將初次失敗隱藏。

- 47條現行FR逐字保留且順序一致。
- 47條trace rows各有存在的test task與implementation task。
- 75個唯一T編號，實作checkbox全未勾。
- 7份SF子功能、3份.puml來源、憲法附錄四階段及實際原則編號俱全。
- 82份驗收ledger全NOT_RUN，涵蓋47FR＋15共同補充＋20額外品質案。
- DEC-001～010完整，v1.3補充規則與未解外部答覆保留。
- local Markdown links檢查，沒有把預定程式路徑偽裝成已存在檔案。

另做人工文件邏輯review，已指出並修正sequence中重播與ENDED判斷順序，保持與plan/API一致；未執行任何真併發測試。另外修正G2核准先於程式任務、projection使用read-only REPEATABLE READ、requestId scope一致及子功能task標籤。再依跨組review補join/end同鎖、兩種交錯驗收與共同10次/60秒加入限流提案。CSV所有不可信文字欄安全前綴及還原規則已與OpenSpec草案對齊。

**仍未通過：** PlantUML CLI語法/PNG渲染/看圖、使用實際範本、實作/自動測試/人工驗收、共同限制正式核定、TA認定、GitHub/tag/影片/提交。此文件檢查不能關閉任何上述gate。

完整輸出保存在 `document-validation-output.txt`。讀取最終輸出再判定，不以此摘要取代結果。

## 最後跨組審查

2026-11-04 最後文件審查確認join/end修正涵蓋plan、API、data model、manual cases與三張圖；共同限流提案已與OpenSpec一致。重新執行15項文件檢查全部通過，未發現待修的高／中等文件缺陷。這仍不是程式、PlantUML編譯或正式驗收的成功證據。
