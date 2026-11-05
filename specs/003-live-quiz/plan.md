# 003-live-quiz｜實作計畫

狀態：G1／G2 由使用者以 SpecKit 組代表身分先行核准（2026-11-06），組長於 PR review 複核。根目錄三張 .puml 已有，CLI PNG 與人工看圖已完成（commit 9c80230、80fb068）。

## 由圖到責任

先讀 [component](../../diagrams/component.puml)、[class](../../diagrams/class.puml)、[sequence](../../diagrams/sequence.puml) 對應部分。三圖為全系統共享藍圖，更新由一位整合者合併，不能各 feature 複製一份。

- 元件：SubmissionService、ProjectionService、ActivityService start/end、TeacherUI、StudentUI。
- 資料：Activity、Submission、SubmissionAnswer、scoped snapshot。實體、欄位與唯一約束只維護於 [共享資料模型](../_shared/data-model.md)。
- 共用契約只維護於 [API 契約](../_shared/contracts/api-contract.md)，不在這裡重新定義 payload。
- 技術細節：只需擴讀 [共享設計](../_shared/plan.md) 的「提交與結束的線性化契約、Snapshot與重連」；工具與選型風險查 [research](../_shared/research.md)。
- 預定程式：backend/app/services/submission.py；projection.py；activity.py；frontend/src/state/sync.ts；TeacherPage.tsx；StudentPage.tsx；AnswerForm.tsx。以上路徑尚無產品程式。
- 預定測試：backend/tests/integration/test_submission.py；test_sync.py；tests/e2e/teacher.spec.ts；student.spec.ts。先寫失敗測試，再依 [tasks](tasks.md) 實作。

## Clarify 決定落實

完整問答在 [spec](spec.md)；標「待核定」者是本線立場，待兩組代表核定並告知 OpenSpec 組。對照總表在 [共享設計](../_shared/plan.md) 的「Clarify決定落實」。

- SubmissionService：答案 1～2000 code points（待核定）。
- ProjectionService：WAITING 只回階段與本組，不回傳題目（待核定）；ACTIVE 才回題號，同號跨工作表時加工作表名稱（待核定）；API 契約已更新。
- AnswerForm：按一次就送出，送出中停用按鈕並顯示傳送狀態，Enter 只換行（待核定）；組員先送出時轉唯讀，提示「組員已送出」，未送出草稿可複製但不能送出（待核定）。
- TeacherPage：FR-M05-02 的同步狀態為活動階段、連線狀態、最後更新時間。
- 測試：直接呼叫 API 驗證 WAITING 無題目；`test_sync.py` 記錄本機 p95 目標 ≤2 秒的實測值（待核定）。

## 驗證與整合

Given 已授權 A1/A2/B1 與確認映射，When 同組、跨組及 submit/end 競態、遺失回覆和重連發生，Then 每組每題最多一筆、順位唯一、結束後無新增，學生在 WAITING/ACTIVE 永遠看不到他組資訊。

風險優先：同組競態、跨組續答、非法答案占位、requestId 衝突、ENDED replay、慢回應覆蓋、global counter/ETag 洩漏、題組非原子。

任務依賴 gate 的展開見 [feature map](../feature-map.json)；它是待達成的前置清單，不是完成證明。跨 feature 以共享契約和 fixture 起步；同檔案不平行改，API／模型／三圖由指定整合者 review。全系統測試、人工驗收與交付任務只在 [共享 tasks](../_shared/tasks.md)。
