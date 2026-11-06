"""Record real test runs in docs/evidence/results.csv and mirror the status to traceability.

Usage, from the repo root, after committing the code under test:
  python backend/scripts/record_results.py --junit <file> --evidence-dir docs/evidence/feature-001 --ids QF-M01-01 ...

A case is PASS only if at least one test is marked with its ID and every such test passed.
The commit is read from git. Nothing here is typed in by hand.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import subprocess
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNNER = "Claude Opus 5.5（自動化測試，未含人工驗收；人工驗收見 T071）"


def collect(junit_files: list[Path]) -> dict[str, list[tuple[str, bool]]]:
    results: dict[str, list[tuple[str, bool]]] = {}
    for junit in junit_files:
        for case in ET.parse(junit).getroot().iter("testcase"):
            passed = case.find("failure") is None and case.find("error") is None and case.find("skipped") is None
            ids = {prop.get("value") for prop in case.iter("property") if prop.get("name") == "qf"}
            ids.update(re.findall(r"\[((?:QF|SK|GS)-[A-Z0-9-]+)\]", case.get("name") or ""))
            for test_id in ids:
                results.setdefault(test_id, []).append((case.get("name"), passed))
    return results


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--junit", nargs="+", required=True, type=Path)
    parser.add_argument("--evidence-dir", required=True, type=Path)
    parser.add_argument("--ids", nargs="+", required=True)
    parser.add_argument("--fixture-hashes", default="")
    parser.add_argument("--extra-evidence", nargs="*", default=[])
    args = parser.parse_args()

    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    results = collect(args.junit)
    executed = datetime.now().astimezone().isoformat(timespec="seconds")

    evidence_dir = ROOT / args.evidence_dir
    evidence_dir.mkdir(parents=True, exist_ok=True)
    report = evidence_dir / "automated-results.txt"
    lines = [f"commit: {commit}", f"executed_at: {executed}", f"runner: {RUNNER}", ""]
    for test_id in sorted(results):
        lines.append(test_id)
        lines.extend(f"  {'PASS' if ok else 'FAIL'} {name}" for name, ok in results[test_id])
    report.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    artifact = ";".join([report.relative_to(ROOT).as_posix(), *args.extra_evidence])

    ledger = ROOT / "docs/evidence/results.csv"
    with ledger.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = reader.fieldnames
        rows = list(reader)

    statuses = {}
    wanted = set(args.ids)
    for row in rows:
        test_id = row["test_id"]
        if test_id not in wanted:
            continue
        tests = results.get(test_id)
        if not tests:
            raise SystemExit(f"{test_id}: no test in the junit report carries this ID")
        status = "PASS" if all(ok for _, ok in tests) else "FAIL"
        statuses[test_id] = status
        passed = sum(ok for _, ok in tests)
        row.update(
            repo_commit=commit,
            executed_at=executed,
            runner=RUNNER,
            fixture_hashes=args.fixture_hashes,
            actual=f"自動測試 {passed}/{len(tests)} 通過：" + "；".join(name for name, _ in tests),
            artifact_paths=artifact,
            status=status,
        )
    missing = wanted - set(statuses)
    if missing:
        raise SystemExit(f"not in ledger: {sorted(missing)}")
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    ledger.write_bytes(buffer.getvalue().encode("utf-8"))

    trace_path = ROOT / "docs/traceability.json"
    trace = json.loads(trace_path.read_text(encoding="utf-8"))
    entries = trace if isinstance(trace, list) else next(v for v in trace.values() if isinstance(v, list))
    for entry in entries:
        if entry["test"] in statuses:
            entry["status"] = statuses[entry["test"]]
    original_end = "\n" if trace_path.read_text(encoding="utf-8").endswith("\n") else ""
    trace_path.write_bytes((json.dumps(trace, ensure_ascii=False, indent=2) + original_end).encode("utf-8"))

    summary = {s: sum(1 for v in statuses.values() if v == s) for s in sorted(set(statuses.values()))}
    print(f"commit {commit[:7]} recorded {summary}")
    for test_id, status in statuses.items():
        if status != "PASS":
            print("NOT PASS:", test_id)


if __name__ == "__main__":
    main()
