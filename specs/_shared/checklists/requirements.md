# Requirements Quality Checklist

本表是待人工review的文件品質gate，不是功能測試通過表。作者準備完整內容但不能代簽reviewer。

- [ ] common 中 47 條 v1.3 FR 逐字與來源一致；四個 feature 的所有權、task/test/QF 映射完整且無重複。
- [ ] DEC-001～010無重新開啟、取消或暗改。
- [ ] P0結果可讀與P1動畫、P0單題與P1題組清楚分開。
- [ ] 題組/CSV/摘要/揭曉/URL仍為共同P1目標，兩組沒有暗自縮減。
- [ ] .xlsx/完成版的EXT-01/02未被冒稱接受，截止時區未假定。
- [ ] 身分、首次有效、submit/end、重連、mapping freeze、原件保護都可驗證。
- [ ] 三張puml與真正CLI PNG俱全，實際看過，plan以圖為藍圖。
- [ ] shared-limits由兩組真實成員核定，QF-S10邊界案例有來源。
- [ ] 四個 feature、共享 task、依賴無環、FR/T/QF、精確 code/test 路徑可定位。
- [ ] spec/plan/tasks/contracts/diagrams內部一致，無實作或測試的假完成敘述。
- [ ] 交付對照PDF包括雙Repo、YouTube、AI對話、方法心得、分工與表單。

reviewer/date/結論：使用者以 SpecKit 組代表身分先行核准（2026-11-06），組長於 PR review 複核。上方勾選由 reviewer 本人填寫，作者未代勾。「shared-limits由兩組真實成員核定」目前不成立，屬例外 EX-001（`docs/OPERATIONS-LOG.md` 第 9 節）。PNG與人工看圖已完成（commit 9c80230、80fb068）。
