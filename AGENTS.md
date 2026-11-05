# QuizFlow team / coding-agent handoff

This file guides future authorized implementation; it does not authorize any external publication, sharing, account setup, secret installation, or changes outside this project.

1. Read common/CURRENT-FRD.md §§1–16 first. Preserve DEC-001–010 and all 47 v1.3 FR IDs. History is not current authority.
2. Read .specify/memory/constitution.md, then the selected specs/<feature>/spec.md, relevant root diagrams/*.puml, and that feature plan.md/tasks.md. Follow links to specs/_shared for the single shared model and contract; do not duplicate them. PNG status: all three PNGs were rendered with the real PlantUML CLI from the 827f7bd sources and passed human visual review (commits 9c80230, 80fb068; docs/OPERATIONS-LOG.md 2026-11-05 23:56, 23:59). If a .puml changes, that result no longer applies: do not call Diagram First complete until real PlantUML CLI rendering and visual review are repeated.
3. Follow the selected installed Spec Kit integration and record versions. The supplied files are authored first drafts, not proof that CLI commands ran. Never invent tool output, commits, tests, approvals or diagrams.
4. Implement only after the team authorizes development and gates are reviewed. Tasks here are not evidence that implementation happened. Use AI-agent development as required by the class, with human review and manual acceptance.
5. Keep same product outcomes as OpenSpec. Numeric limits are shared proposals pending actual joint approval. P1 extensions remain shared targets, not disposable backlog.
6. Server owns identity, phase, valid submission order, mapping version and results. Never trust body groupId or client clock. Submit/end must lock the same activity and commit atomically. Same group/question cannot overwrite.
7. Student WAITING/ACTIVE responses reveal no other-group information, including own rank and indirect global sequence/counters/ETags. Teacher operations check owner server-side. Test endpoints directly.
8. Parse each actual workbook dynamically. Preserve immutable original, mapping sheet+merged anchor, and frozen version. Write winner's entire answer set as literal text to a copy. No hardcoded template coordinates or reconstructed summary pretending to be original worksheet.
9. Do not claim .xlsx is accepted by the TA; preserve EXT-01/02 until real reply. Do not assume deadline timezone or submission URL. Do not contact the TA or publish without authorized instructions.
10. Never commit real passwords, keys, cookies, session tokens, raw private student data or unredacted AI transcripts. Secrets belong in deployment configuration outside repo; examples contain names only.
11. Write failing tests for invariant changes, implement, run actual automated and manual checks, record exact command/commit/fixture/observed result. All current functional statuses are NOT_RUN. Failed runs stay in history.
12. Update code, diagrams, plan, traceability and affected tests together. After implementation, complete docs/diagram-code-review.md and rerender PNG. All source-code paths in these drafts are planned, not existing.
13. Use the four feature folders and specs/feature-map.json ownership/dependency DAG. Keep global T IDs and one task body per ID. Former SF labels are migration metadata, not active work queues. Two people must not concurrently edit the same shared file; each PR references FR/QF and diagram impact. Keep authentic branch/review contributions, not fabricated records.
14. Deliver human-readable Traditional Chinese project docs; code identifiers may be English. Accessibility/reduced-motion, errors, retries and exports outrank animation.
15. If blocked, report exact operation/target/reason/completed work and whether outcome is denied, pending or uncertain. Do not bypass permissions, install tools or overwrite source to hide a blocker.

16. .specify/scripts and .specify/templates were initialized by the official CLI (specify 1.3.0; integrations claude, codex; commit 62494e1; docs/OPERATIONS-LOG.md 2026-11-05 14:02). Do not create placeholders or claim tool-managed output. Verify the installed integration and selected active feature before every framework command; never force-overwrite existing docs.

17. 本修訂新增T076純文件／唯讀盤點與T077真Sheets fixture spike；T077仍須T010/T009/T076、Diagram First真PNG／人工看圖及G2。依common/SHEETS-FEASIBILITY.md，native完整原件→frozen snapshot→completed copy三ID分離，禁止寫原件／snapshot；copy/write超時先reconcile，UNKNOWN不當成功，不盲重試／刪除／擴權。GS-F08須T066/T071真教師＋兩組E2E，不能用固定winner fixture代替。P1 URL UI、.xlsx與EXT-01/02不變；新增OAuth／服務帳號／token保存／持續存取須當次授權，現階段不做。
