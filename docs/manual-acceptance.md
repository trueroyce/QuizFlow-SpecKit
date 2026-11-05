# 人工驗收計畫：同一套證據交給兩組

**所有案例狀態：NOT_RUN。** 詳細47案例在 `common/ACCEPTANCE.md`，本文件補執行方式與證據，不用「看起來正常」替代。

## 測試起點

教師T、A組兩名A1/A2、B組B1，四個隔離browser contexts。N=2。每案使用全新活動/受控fixture，記source hash、mapping version、repo commit、環境、執行者與時區。UI照片去除群組密碼、cookie、管理憑證。競態使用程式同步屏障並核對DB，不靠手點先後判勝負。

官方來源（本包未下載實測）：
- [單題範本](https://docs.google.com/spreadsheets/d/12uh5xhIx2wXFMy42KU8lN7rLFQ8GDugt9zfAFEvu-1E/edit)
- [題組＋單題範本](https://docs.google.com/spreadsheets/d/1PXXwWiBKJNpPkLRoJLMzZWsAh4Jzn2bThHTeRAiq3Hg/edit)

## 手動完整路徑（P0）

1. T登入、建2組，核對恰2組與獨立加入資訊；A1/A2同組、B1另一組，錯密碼不成功。遮蔽加入資訊再錄影。
2. T上傳單題6/6來源；顯示題號/來源表/候選anchor。刻意改錯一格，確認衝突/非答案目標不能確認；改正後確認。
3. WAITING從A1直接API送出完整答案，不產生提交。沒有mapping時從T直呼start也拒。
4. T開始，A/B均看到全部題號。A1答第1題、B1答第2題，兩題各自第一名；教師看到內容和順位，學生仍只見本組。
5. A1/A2競爭同一未答題，DB恰一筆；B1再答該題取得下一名。重送不同答案不覆寫，空白被拒後可修正。
6. 關網或丟棄成功response，UI顯示未知；恢復後讀原receipt，沒有第二筆。A組新成員ACTIVE加入承接已答。
7. T按end後先取消，仍ACTIVE；再確認ENDED。舊頁送出拒絕。既有成員重連可看結果，新訪客不核發新作答session。
8. 結果逐題A/B順位正確，未答題無winner。學生ENDED後可查完整公開結果；教師控制權仍不開放。
9. 下載xlsx完成版，以原來源與confirmed map逐格核對。原件hash不變、只有有winner的mapped targets填入、未答保持原樣、非目標公式/值/必要版面不變。
10. 再匯出一次比較語意，重啟服務後再查結果一致。來源檔遺失/磁碟滿的故障案明示失敗，不交空白摘要表冒充完成版。

## P1完整路徑

用題組範本確認4題/6格；少一part全筆拒絕，完整時同一winner提供全部parts。CSV逐列核對含所有有效組別、順位與winner；所有文字欄（題號/小題label/組名/答案）採同一安全前綴；原leading apostrophe加倍，解碼僅去一個規定前綴，可還原且不執行公式。摘要win_count與participated_question_count用手算驗證，不能寫答對率。動畫關閉或skip不影響閱讀/匯出。Sheets URL合法授權來源同一preview流程；權限不足明示，禁止暗改分享。

## 15項共同補充與交付

QF-M01-07/QF-S04追加join-vs-end雙方向屏障：hash先驗完成再暫停，分別讓join或end先持Activity鎖；join先commit產既有session，end先commit不得插session或發cookie，核對DB。

QF-S01～S10及QF-DEL01～DEL05照`common/ACCEPTANCE.md`逐條執行。尤其QF-S10必須有兩組實際核定限制；QF-DEL03需要真正CLI PNG及implement後圖碼紀錄，本包目前無法Pass。QF-DEL05不能用未知時區宣布準時。

## 追加高風險案例（不改47FR編號）

| ID | 操作 | 預期/必要證據 |
|---|---|---|
| SK-AUTH01 | 所有teacher API用匿名/member/別活動teacher/owner直呼 | 前三者無副作用，owner成功；去敏request/response |
| SK-PRIV01 | A不動，B在ACTIVE連續答；比A snapshot payload/ETag | 除正常本組/phase變動外不洩漏B進度，無global seq/rank/count |
| SK-RACE01 | 同組同題兩請求同步100輪 | 每輪恰1有效submission與完整answers |
| SK-RACE02 | 多組同題100輪，含延遲第一名之後送出 | 每題rank1唯一、後續rank保留、無invalid占位 |
| SK-RACE03 | submit/end競態100輪 | accepted_event_seq均小於ended_event_seq；ENDED後無新增 |
| SK-IDEM01 | 同requestId相同/不同payload，含提交後ENDED重播 | 同payload原receipt，不同payload409；不重新接受 |
| SK-FMT01 | 比來源/輸出所有sheets、值/公式/merge/必要styles | 非目標不變；unsupported明示；不靠binary相等唯一判據 |
| SK-URL01 | 合法授權Sheets URL | 取得快照並可校正；無額外權限變更 |
| SK-URL02 | 無權限Sheets | 清楚失敗，不能假匯入成功 |
| SK-URL03 | 非Google host/內網/redirect/奇怪scheme | 拒絕，無SSRF連線與secret外洩 |
| SK-REC01 | 三phase重啟DB/app，讀原session/submit/map | 不丟資料、不重新開啟ENDED、不重置首次提交 |
| SK-REC02 | source暫時移走或hash變動後匯出 | 匯出失敗，不造摘要表或新source |
| SK-REC03 | 缺解密key啟動 | readiness失敗/明確錯誤，不生成替代key覆蓋 |
| SK-FAIL01 | 毀損/ZIP bomb/超限xlsx | 有限資源內拒絕，無可用mapping |
| SK-FAIL02 | 兩teacher頁同revision校正 | 只有一版更新，第二頁409並需重讀 |
| SK-FAIL03 | DB不可用提交 | 不顯示confirmed，恢復後核對有無接受 |
| SK-FAIL04 | 人工鎖住Activity造成timeout | 不亂給順位，rollback/reconcile無重複 |
| SK-FAIL05 | export磁碟滿 | 無partial artifact download；source不變 |
| SK-UX01 | 320/375/768px、keyboard、reduced motion | 按鈕可用、字可讀、焦點/錯誤可達、動畫不阻擋 |
| SK-PERF01 | 共同規模至少100次phase/group事件 | 保存原始latency及p95，健康本機≤2秒目標；非保證 |

## 證據與狀態

`evidence/results.csv`是空白執行ledger，不是報告。每案填baseline、commit、runner、UTC time+當地tz、fixture hashes、步驟、expected/actual、artifact paths、status、issue。驗收status只允許NOT_RUN/PASS/FAIL/BLOCKED。功能未實作或P1未啟用且尚未執行測試時，status保持NOT_RUN，並在issue或actual寫明「未實作／未啟用」；已排定執行但被缺件阻擋時可標BLOCKED並記錄原因。實作進度與驗收status分開，沒有實際執行證據不可標PASS。failure保留歷史，修復另列retest，不抹除原結果。

自動測試記命令/exit code/原始log，人工驗收記畫面與實際開啟xlsx比較。兩組用相同input與可見結果，不要求內部框架或API路徑相同。範本真實內容未檢視前不得說已支援。

## GS-F01～08 原生Sheets必跑證據

完整規則見[共同Sheets計畫](../common/SHEETS-FEASIBILITY.md)。本次八案全部NOT_RUN，不把文件／唯讀來源檢查／xlsx能力當native copy/write已通過。

1. GS-F01以產品受控測試身分讀官方兩來源並核對完整snapshot、所有tabs、merge、來源ID及可讀／可copy／目的可寫權限；T076／助理唯讀盤點不替代此測試。未取得副本寫入或OAuth授權就不做相依動作。
2. GS-F02單題6/6、題組4/6，加移位、多tab與merge變體；G5/G6/G8/G9是小題標記不可覆寫，H5/H6/H8/H9與G11/G13只作fixture oracle並須實際merge核對。不得在產品寫死座標。
3. GS-F03驗整份native original→frozen snapshot→completed copy，三ID分離、原件與snapshot不變；GS-F04逐tab比非目標值／公式／merge／必要格式，禁止只copy一tab或重建摘要表。
4. GS-F05驗RAW或stringValue及最小field mask，含=,+,-,@、apostrophe、TAB、前後空白與換行；原文是文字而非公式。
5. GS-F06驗權限不足、撤銷、429與timeout；GS-F07驗來源凍結、source改動與copy/write不確定結果。先查結果、不盲重試、不自動刪除副本或擴權；UNKNOWN不宣稱成功。
6. GS-F08由非模組作者，以教師T、A1/A2同組及B1另一組，從真實產品UI／API匯入到確認、開始、真實有效提交、結束、結果、完成副本，逐題核對真winner及全parts，讀回全部tabs並人工檢視。T077固定winner fixture只驗adapter，不能替代T066/T071這項E2E。

native證據記originalId／snapshotId／completedId、mapping version、worksheet identity對照、canonical structure fingerprint的版本與範圍、operationId及去敏讀回差異。Google原生不是xlsx SHA；xlsx仍另記binary hash。三張PNG／人工看圖未跑，plan保持provisional；新OAuth／服務帳號／token保存／持續存取須當次授權，現階段不做。.xlsx fallback不能關閉EXT-01/02。

故障／來源變動注入僅限另建且已授權的專用可復原測試副本，不能修改官方原表；修改授權、撤銷或持續存取的動作仍須適用當次授權。

### GS-F03／04／07差異遮罩反例（全部NOT_RUN）

在已授權專用測試副本修改一個mapping答案格的原值／型別／公式，即使沒有winner，完整snapshot fingerprint也必須偵測差異。完成版對未作答mapped target注入差異必須拒絕；不得以「在mapping內」為由略過。另測有winner卻少寫一part、額外寫另一格或只改已寫格格式，均不能verified。保存expected_write_set／written_cells及全部tabs比較證據。

每次匯出runtime由機器比較決定COMPLETE／verified；GS-F04／GS-F08需另外人工開啟Sheets檢查才可標該驗收案例PASS，但人工步驟不是每次產品匯出的runtime gate。
