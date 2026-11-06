# 結構重整後狀態｜2026-11-05 UTC

- 已準備：共同基線與Sheets可行性計畫、第一版 Prompt、完整框架規格／設計／任務、FR 追溯與驗收計畫。
- 應用程式：P0 功能已實作於 work/claude-p0（xlsx 路線；001～004 的 P0 任務，操作日誌 2026-11-06），自動測試結果見 docs/evidence/results.csv；人工驗收（T071）、P1 與原生 Sheets 尚未進行。
- 產品／工作簿／權限／競態／人工驗收：NOT_RUN。狀態表是待執行模板。
- Spec Kit 官方 CLI：已安裝並初始化（specify 1.3.0；integration：claude、codex；commit 62494e1；操作日誌 2026-11-05 14:01～14:04）。
- OpenSpec 官方 CLI：本分支未核對；原紀錄為當時執行環境 PATH 未找到 `openspec`，不代表他人不能安裝或執行。
- Spec Kit 圖：三份 `.puml` 已有；PNG 已用 PlantUML CLI 依 `827f7bd` 圖源重新產生，人工看圖完成（commit 9c80230、80fb068；操作日誌 2026-11-05 23:56、23:59），plan 保持 provisional。
- 圖碼一致性：NOT_RUN，目前無產品程式。
- 課程規範與期限問題：EXT-01／02／03 仍 OPEN。
- 共同限制：PROPOSED，待兩組核定。
- Demo／最終表單：NOT_RUN。
- Git 遠端與 commit：以實際 GitHub 頁面與歷史為準。本交接版號不是 Git tag，本資料整理未建立正式 release/tag。

## 狀態紀錄規則

文件靜態檢查可 PASS，不能因此把產品案例改成 PASS。產品表只用 NOT_RUN／PASS／FAIL／BLOCKED；有實測才填 PASS／FAIL，並附時間、commit、實際結果與去敏證據。阻擋要寫明原因。

`python3 tools/validate_documents.py` 是可持續使用的文件檢查，允許合法進度；`--initial` 驗本修訂版77任務／90案例全未執行快照，開發後不用它倒改已完成任務或測試狀態。

## 共同限制核定後的更新契約

日常文件檢查接受上方「共同限制」為 PROPOSED 或 APPROVED。正式核定後同時更新兩 Repo 的共同檔案與manifest，將common/SHARED-LIMITS.md明示APPROVED；其核定紀錄五欄須含版本、兩組代表、含時區ISO 8601時間、證據Markdown連結（HTTPS或相對於common/的既存檔案）。未有真正核定不得改APPROVED。文件腳本僅確認狀態與證據欄位，人工仍須核實來源與核准真實性。初始草案字串要求只在`--initial`生效。

## 四 feature 重整

QF-FEATURES-v2：001 活動加入、002 學習單、003 即時搶答、004 結算報表；47 FR／75 T／10 DEC 未減少。共享設計與契約只維護一份。該次重整時 `.specify/scripts/`、`.specify/templates/` 尚未初始化，之後才由官方 CLI 初始化（commit 62494e1；操作日誌 2026-11-05 14:02）；不要把資料夾重整稱為官方 CLI 成功。PNG、產品測試與外部未決項狀態不因搬檔而改變。

## Sheets可行性前移修訂

SHEETS-FEASIBILITY-r1：共享新增T076/T077，總77任務，主ledger90案例；原47FR、DEC-001～010、P0/P1與原75任務標籤保留。T076文件／唯讀盤點未宣稱完成，T077真Sheets spike與GS-F01～08全NOT_RUN，T065/066/071補依賴與真E2E門檻。原生三ID／frozen snapshot／動態mapping／文字與故障安全只完成文件契約。三份.puml同步改稿，該修訂當時沒有CLI渲染或PNG人工看圖，之後已完成（commit 9c80230、80fb068；操作日誌 2026-11-05 23:56、23:59），plan仍PROVISIONAL；未建立OAuth／服務帳號／token保存／持續存取，未改真實Sheets或產品程式。
