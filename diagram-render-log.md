> 歷史紀錄：下列為原包 2026-11-04 的工具與權限狀況，不是本次安裝授權判定。本次環境檢查見 [STATUS](docs/STATUS.md) 與 [VALIDATION](VALIDATION.md)。未產生任何 PNG。

# QuizFlow diagram generation and rendering record

- Status: **DRAFT SOURCES READY; PLANTUML CLI PNG GATE BLOCKED**.
- Source files created: 2026-11-04, approximately 09:07 UTC, during specify-stage blueprint preparation and before provisional plan drafting.
- Last environment check: 2026-11-04T09:07:28Z.
- Baseline: CURRENT-FRD v1.3 sections 1–16; course assignment appendix, “SpecKit 組的 Diagram First Development 文本範本”.
- Scope: logical design only. No implementation, database migration, integration test, load test, concurrency test or acceptance test was executed.

## Artifacts

| Source | Required rendered artifact | Current result |
| --- | --- | --- |
| `diagrams/component.puml` | `diagrams/component.png` | Not generated; blocked |
| `diagrams/class.puml` | `diagrams/class.png` | Not generated; blocked |
| `diagrams/sequence.puml` | `diagrams/sequence.png` | Not generated; blocked |

No placeholder, manually drawn, differently rendered or fabricated PNG is supplied as PlantUML CLI output.

## Exact blocker and action status

Required action: run official PlantUML CLI locally to convert these three `.puml` sources to matching PNG files in the same directory.

Available prerequisites:

- `/usr/bin/java`: OpenJDK 21.0.13, build 21.0.13+9-1-deb13u2-Debian.
- `/usr/bin/dot`: Graphviz 2.42.4.

Missing prerequisite: no PlantUML executable or JAR found in the inspected filesystem. Earlier checks covered `/usr` and `/opt`; this stage also checked `/usr/share/java`, `/workspace`, `/tmp` and `/home/agent`, with no PlantUML found.

Official PlantUML/GitHub/Maven download hosts are outside the current shell network allowlist. Installing/running a newly obtained renderer has not been authorized. No download, installation, network bypass or renderer execution was attempted. This is a missing-tool/authorization blocker, not a failed CLI render and not a claimed access denial. No installation is authorized for this task.

An authorized environment with the official PlantUML CLI is needed before this gate can pass. A provisional plan may refer to these source blueprints but must not claim that the course's Diagram First artifact gate has passed.

## Reproducible next step (NOT EXECUTED)

From the repository root, after an official renderer is available through an authorized setup:

```sh
java -jar /authorized/path/plantuml.jar -version
java -jar /authorized/path/plantuml.jar -tpng "./diagrams/*.puml"
```

This is the course appendix's `java -jar plantuml.jar "./diagrams/*.puml"` command with an explicit PNG output type and explicit authorized JAR path. Do not add `-o` pointing elsewhere: PNGs must remain beside their `.puml` files.

Then record the actual PlantUML version, command, UTC timestamp, exit code and diagnostics; verify each PNG is nonempty and valid; visually inspect all three images for syntax errors, clipping, legibility and agreement with the FRD. Fix and rerender as necessary. Save final image hashes and evidence. Only then mark the PNG gate passed and finalize/review the plan against the rendered blueprints.

## Checks actually performed

- Read baseline sections 1–16 and the assignment appendix.
- Created actual PlantUML source files, not pseudocode placeholders.
- Checked that all sources decode as UTF-8 and contain one balanced `@startuml` / `@enduml` pair and balanced legend delimiters.
- Manually reviewed scoped projections, immutable sources, canonical merged anchors, frozen mapping, all-part atomic submissions, uniqueness, end serialization and safe answer-text export.
- These are source-level checks only. PlantUML parser validation and rendered-image visual QA remain **not executed**.

## Source SHA-256 after consistency review (2026-11-04 09:34 UTC)

Source reviews added metadata-leak exclusions, teacher-only encrypted credential display, ExportArtifact cache/audit, Submission.payload_hash and MappingVersion.status. Authenticated request replay occurs before ACTIVE validation: an identical stored request/payload returns the original safe receipt even after ENDED; a changed payload returns REQUEST_ID_CONFLICT. The replay key is UNIQUE(activity_id, group_id, request_id), excluding question. The canonical hash includes questionId, mappingVersionId and the partId-sorted exact raw answer text set, so an ID reused for another question/version conflicts. Only genuinely new requests can proceed to ACTIVE validation and atomic insertion. No new acceptance can occur after ENDED.

Join/end race review added AuthService-owned activity locking: expensive password verification occurs before the transaction, then phase/group/current password version are rechecked under the same lock as end before MemberSession insertion. No new member identity is issued if end commits first (FR-M01-07 / QF-S04). Join does not increment event_seq.

Multi-statement projection reads explicitly use proposed read-only REPEATABLE READ snapshots. These remain draft blueprints; no renderer was installed or run, and the Diagram First PNG gate remains blocked.

```text
c6ead6b722e30d1397941dbef2e7c284da382804e2d201f66308b4b397944114  diagrams/class.puml
893d7d5ac51b13c2b2ee02d1ceb10b9fdd4ffcb5b5d4233f399e9b57fadcca92  diagrams/component.puml
026603e2f346438e322585e976c7937d098e3fca1f327ddce51ba142c22b6322  diagrams/sequence.puml
```

## Design caveats retained

- Polling is a proposed mechanism, not a class requirement or completed runtime.
- Service boxes denote logical responsibilities, not mandated independently deployed microservices.
- A global per-activity `event_seq` serializes accepted submissions and the end event; ranks are derived independently for each question. This is not network-arrival FIFO.
- Waiting/active members cannot retrieve other groups' answers, progress or ranks. Ended, previously authorized members can view final results; new answering identities are not issued after ending.
- P0 single questions and P1 grouped questions use the same submission model; grouped answers are accepted atomically with one winning group.
- Workbook copies preserve original non-answer content and supported layout; student answers are text values, not formulas. Unsupported workbook features must be reported.
- `.xlsx` intermediate workflow acceptance remains unresolved (EXT-01). Diagram preparation does not settle this external requirement.

## SHEETS-FEASIBILITY-r1圖源修訂

2026-11-05：component/class/sequence新增原生Sheets整份snapshot／completed copy、三ID／worksheet identity／canonical fingerprint、最小文字寫入與非原子UNKNOWN/reconcile路徑。只有.puml來源修改；CLI渲染、PNG與人工看圖本輪未執行，仍BLOCKED，所有plan保持PROVISIONAL。不可沿用舊圖檢查作本修訂已通過證據。

### 指紋與輸出差異遮罩修正

2026-11-05獨立審查後：三份圖源補完整來源所有格值／型別／公式（含答案原值）、實際winner write set及未作答格保護，並分開runtime機器verified與GS-F04/08人工驗收。只有來源文件修正，未執行PlantUML CLI、PNG或人工看圖，plan仍PROVISIONAL。
