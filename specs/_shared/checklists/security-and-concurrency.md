# Security / Concurrency Review Checklist

文件review與runtime verification分開記錄；下列都尚未驗收。

- [ ] 每個teacher API驗owning teacher，匿名/member/他活動teacher無副作用。
- [ ] group scope從server session來，body.groupId不能越權。
- [ ] WAITING/ACTIVE無他組答案/進度/rank及間接global counters/ETag。
- [ ] cookie/CSRF/Origin/rate limit、server-side expiry與logout實際測試。
- [ ] secrets/logs/repo/AI紀錄/影片都已掃描並人工檢查。
- [ ] 所有submit/end/mapping lifecycle paths同Activity鎖順序。
- [ ] join密碼hash交易外驗證，與end同Activity鎖重查phase/group/verifier並原子插session；兩種先後都驗。
- [ ] DB unique/FK守住同group同q唯一與跨活動一致。
- [ ] requestId replay相同payload不重插、不同payload衝突；ENDED重播不新接受。
- [ ] trim字元集合與codepoint長度兩組一致；raw valid文字保留。
- [ ] all-parts atomic、無invalid占順位、rank每題推導、無client time裁決。
- [ ] response loss、offline、restart、DB failure有實測證據。
- [ ] XLSX/CSV/HTML文字安全、ZIP限制、SSRF/重導/權限不足都檢查。
- [ ] source hash/保真/重複匯出/檔案故障不會靜默成功。
- [ ] submit/end競態每種100輪且查DB，不只看UI。

實際證據寫docs/evidence/results.csv，不以此checklist勾選替代runtime結果。
