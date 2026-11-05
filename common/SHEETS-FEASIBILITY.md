# Google Sheets 原生路徑可行性｜工程驗證附錄

文件修訂：SHEETS-FEASIBILITY-r1（2026-11-05 UTC）。需求仍為CURRENT-FRD v1.3；47 FR、DEC-001～010及原P0/P1範圍不變。本附錄不是第48條FR或新業務DEC。

**現況：GS-F01～GS-F08全部NOT_RUN。** 已有來源唯讀檢視不代表QuizFlow產品的OAuth、複製、寫入、格式保真或端到端通過。這次只整理設計、任務與驗收，沒有修改原表、建立副本、設定OAuth或保存憑證。

## 1. 為何前移，而不改功能分級

Google Sheets網址直接匯入仍為共同P1功能，但認證、來源凍結、動態映射與原生完成版副本的工程可行性，應在主要功能擴展前完成最小真實spike，不等到晚期URL UI才發現不可行。保留.xlsx作本機fallback；fallback可用不代表EXT-01／02已獲課程認可。

DEC-010的原件保護不變。完成版須保留原工作簿與原題填空位置，不是另造答案摘要表。作業原文沒有明定相同spreadsheet ID；這既不構成更新原件的授權，也不代表助教已接受任何副本形式。EXT-01／02與本附錄ENG-06分開追蹤及關閉。提交順位、勝出者與計分規則不在本次變更範圍。

## 2. 最小原生資料路徑

1. **讀真實來源**：以受控測試身分及明確選定的官方樣本，確認來源可讀、是否可完整複製、目的位置與輸出權限。URL的gid只是入口，不表示可以忽略其他tabs；無權限不當空表成功。
2. **完整副本並凍結**：從整個原生工作簿建立專用來源快照，確認snapshotId不等於originalId。不能只複製一張tab。讀回所有tabs、結構及必要內容，建立canonical結構指紋；一旦確認，活動使用此快照，不再跟隨原件改動。
3. **動態映射及人工確認**：在快照上解析題號、小題、標記、答案候選和合併區間。映射保存worksheet identity、question/part ID、canonical merge anchor、merge range、mapping version與source fingerprint。人工校正只接受合法答案目標，拒絕題目文字、標記、公式、越界、缺漏與重疊；不寫入快照。
4. **另建完成版**：結束後從同一凍結來源快照建立completedId，不是此刻重新copy可能已變動的originalId。originalId、snapshotId、completedId分開保存且兩個副本ID互異；寫入guard禁止originalId及snapshotId。
5. **重新核對目標再寫入**：重新讀取完成版metadata與tabs、合併區間並對應確認映射，不假設copy後sheetId必然不變。核對來源／映射指紋及最終winner資料，僅在completedId的合法答案主格寫入該題同一勝出submission的全部答案；無有效提交題目保持原樣。
6. **讀回與公開成功**：執行runtime機器驗證：讀回答案值／型別、未寫入格的原值／公式及必要格式，核對本次實際寫入集合及預期答案；機器檢查通過才標verified並提供成功完成版連結，未知或失敗不得當完成。GS-F04／GS-F08另需實際Google Sheets開啟的人工驗收證據，不是每次匯出都必須先由人看表；runtime verified不自動代表人工驗收PASS。

原生Google檔案用明定欄位、排序、正規化規則的canonical結構指紋（可對canonical JSON計SHA-256），不是宣稱Google檔本身有.xlsx位元組hash。來源指紋須涵蓋所有tabs的每格原值、值型別、公式及必要結構／格式，包含所有答案目標格的原值，不得只算非答案格。先由最終winner與凍結mapping推導expected_write_set E，並核對實際written_cells W必須等於E（無winner時兩者皆空）；不能藉由少寫、錯寫或擴大豁免集合通過。完成版比較僅豁免W內本次有winner且實際寫入的格之userEnteredValue差異，這些格仍須逐一與預期答案及字串型別核對，必要格式仍不豁免；其他格（包括未作答的合法答案目標格）必須與snapshot一致，不能把全部mapping targets都排除。二進位.xlsx另存檔案SHA-256。快照自身任一答案目標原值被外部修改、mapping stale或無法確認對應時停止，不猜格位。

## 3. 權限、文字與重試安全

- 教師登入與Google檔案授權分開。現有助理／連接器讀得到，不代表QuizFlow自製應用已取得存取。
- 新增OAuth grant、服務帳號、保存token或其他持續存取／擴權均須取得當次授權；本文件與待辦不授權執行。不要把秘密放Repo、影片或日誌。
- 優先評估Google建議的per-file drive.file與使用者選檔流程，但其是否適用任意既有URL仍須實測。不得為省事要求公開原表、擴大分享或取得不必要範圍；scopes不能限制單一tab。
- 先核對複製目的資料夾及繼承權限，不主動改共享。原件與來源快照皆不作答案寫入目標。
- 答案以userEnteredValue.stringValue，或values API的valueInputOption=RAW寫入；不用USER_ENTERED。=、+、-、@開頭、前導零、Unicode及換行仍須讀回為原文字串，不變成公式／日期。
- 使用最小field mask，只改合法目標userEnteredValue，不連帶清除格式、驗證或其他欄位；不得以清空整表後重建取代保真。
- copy與write是不同外部操作，不假設跨API原子。輸出紀錄至少區分pending／verified／failed／unknown，保存操作識別與已知副本ID。
- copy或write逾時／回覆遺失先查證實際結果再決定重試。只有能證明前次未執行或可安全補償才重試；無法辨識已建立副本就保持unknown交人工處理，不盲目建立重複成功輸出。
- 失敗副本不得標成功；不自動永久刪除、移入Trash或改共享。清理按使用者授權另行處理。429採有界退避並保留未知狀態，不將重試耗盡當驗收成功。

## 4. 官方樣本與獨立oracle

來源見[SOURCE-INDEX](SOURCE-INDEX.md)。題數及下列候選座標只供測試者核對樣本，不可成為通用解析器常數；仍須在當次fixture確認工作表、合併範圍及左上主格。

- 官方單題：6題／6答案格；目前樣本候選G5、G7、G9、G11、G13、G15，須以當次結構及合併區間核對。
- 官方題組：4題／6答案格。前兩題各兩小題，候選H5/H6、H8/H9，後兩題候選G11/G13。**G5/G6/G8/G9是（1）（2）小題標記，不是答案格，不得覆寫。**需按標記、相鄰內容與合併格辨識，題組全部答案來自同一勝出組。
- 未見變體至少含移列／移欄／改tab名稱、多tab同題號、非主格選取與重疊映射。由非解析器產生的人工oracle核對；歧義須提示校正或拒絕，不能照舊A1寫入。

所有來源／快照變動及故障注入只在專用可復原測試副本進行，不修改官方原表、不擴權，也不刪除真實資料。

## 5. 工程驗收GS-F01～GS-F08

以下8案是工程附錄，不改既有47 FR與62 QF案例編號。早期spike可用固定合成winner驗證GS-F01～07；這不等於GS-F08或完整產品驗收。每案內所有必測分支有實證才PASS；部分完成應記錄分支與剩餘NOT_RUN／BLOCKED。

| ID | 驗證／oracle | 初始狀態 |
|---|---|---|
| GS-F01 | 以產品受控測試身分實際讀兩官方來源，核對來源選取、可讀／可複製／目的可寫權限與完整snapshot；保存時間、ID／去敏連結、支援限制。不以助理唯讀結果替代產品執行。 | NOT_RUN |
| GS-F02 | 官方單題6/6、題組4/6及未知動態變體；保存人工expected mapping、實際mapping、merge anchor與衝突拒絕。不得覆寫題組小題標記，不拆題組成6題。 | NOT_RUN |
| GS-F03 | 從凍結snapshot另建完成版，只填合法winner目標、無提交不動；original與snapshot前後不變，三ID及寫入guard可證明；外部改未作答答案格亦須被來源指紋或完成版比較偵測，不得豁免。 | NOT_RUN |
| GS-F04 | 所有tabs、除本次實際寫入winner cells外的值與公式（含未作答答案格）、merges、行高列寬、字型／填色／邊框／對齊／必要版面與驗證逐項比較，驗收時實際在Google Sheets開啟人工覆核（不是每次匯出的runtime gate）；不支援物件明示或阻擋。 | NOT_RUN |
| GS-F05 | =1+1、+1、-1、@樣貌、前導零、Unicode、多行、長答案等以RAW／stringValue讀回為原文字串，無公式／HTML執行或型別轉換。 | NOT_RUN |
| GS-F06 | 來源不可讀／不可copy、輸出不可寫、授權撤銷／過期、403/404/429／逾時，均可理解失敗；無空表假成功、原件誤寫、公開或擴權。 | NOT_RUN |
| GS-F07 | 原件確認後變動、snapshot被改、mapping stale、copy成功但回覆遺失、write成功但回覆遺失；先查再重試，無錯位、重複成功輸出或unknown冒充verified。 | NOT_RUN |
| GS-F08 | 完整產品教師＋至少兩組學生，經匯入、預覽／校正、確認、真實作答、結束，到取得原生完成版並讀回；最終winner來自正式活動，不以固定fixture或手工寫入取代。題組產品分支依共同P1完成狀態如實記錄。 | NOT_RUN |

## 6. 證據與關閉條件

每案保存repo commit、實際命令／操作、含時區時間、執行人與帳號角色（不含憑證）、original/snapshot/completed識別或受控去敏連結、canonical fingerprint／.xlsx hash、mapping version、人工oracle、讀回／差異結果、人工覆核者、限制及狀態。現有ledger可用fixture_hash欄存指紋與型別，完整紀錄由evidence_link指向去敏文件，不塞秘密。

來源唯讀檢視可另標READ_ONLY_REVIEWED，它不是產品ledger合法PASS替代值。產品ledger只用NOT_RUN／PASS／FAIL／BLOCKED，真正因授權或環境無法執行才記具體BLOCKED，不把尚未嘗試偽稱工具失敗。

ENG-06在GS-F01～08都有實際證據且限制如實處理後才可結案。早期spike完成僅降低部分工程風險，GS-F08仍等待完整產品。EXT-01／02僅由課程原始答覆／正式公告關閉，技術成功不能代替課程認可。課程截止時區不能由工作表America/Los_Angeles等設定推論。

## 7. 官方技術參照

- [Sheets API scopes](https://developers.google.com/workspace/sheets/api/scopes)
- [Drive files.copy](https://developers.google.com/workspace/drive/api/reference/rest/v3/files/copy)
- [ValueInputOption：RAW](https://developers.google.com/workspace/sheets/api/reference/rest/v4/ValueInputOption)

以上是設計依據，不是已執行上述API的證據。
