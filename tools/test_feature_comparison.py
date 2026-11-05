#!/usr/bin/env python3
"""Regression tests for the reporting tool. These never run product tests.

Run: python3 tools/test_feature_comparison.py --peer ../QuizFlow-SpecKit
Tests mutate in-memory overlays or temporary Git clones, not source worktrees.
"""
import argparse
import copy
import csv
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
import update_feature_comparison as report


class Overlay:
    link = report.Snapshot.link

    def __init__(self, source):
        self.kind, self.sha = source.kind, source.sha
        # Product fixtures may include PNG/XLSX/binary files. Only text used by the
        # report needs materializing; retain every path for evidence existence checks.
        self.files = {p: source.read(p) for p in source.paths if Path(p).suffix in {'.md', '.json', '.csv'}}
        self.paths = set(source.paths)
        self.links = {}

    def read(self, path):
        return self.files[path]

    def csv_change(self, path, fn):
        rows = report.rows_csv(self.files[path])
        fn(rows)
        out = io.StringIO(newline='')
        writer = csv.DictWriter(out, fieldnames=rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
        self.files[path] = out.getvalue()

    def json_change(self, path, fn):
        obj = json.loads(self.files[path])
        fn(obj)
        self.files[path] = json.dumps(obj, ensure_ascii=False)

    def normalize_progress(self):
        """Synthetic test preconditions only; never write to a source repository."""
        def reset(rows):
            for row in rows:
                row['status'] = 'NOT_RUN'
                for key in ['repo_commit', 'executed_at', 'executed_at_timezone', 'runner', 'executor', 'fixture_hash', 'fixture_hashes', 'actual', 'artifact_paths', 'evidence_link']:
                    if key in row:
                        row[key] = ''
        self.csv_change(report.LEDGER[self.kind], reset)
        if self.kind == 'openspec':
            self.csv_change(report.TRACE[self.kind], lambda rows: [row.update(product_test_status='NOT_RUN') for row in rows])
        else:
            self.json_change(report.TRACE[self.kind], lambda obj: [row.update(status='NOT_RUN') for row in obj['items']])


class ComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[1]
        roots = {report.detect_kind(root): root, report.detect_kind(PEER): PEER}
        lock = json.loads((root / report.LOCK).read_text())
        cls.sources = {kind: report.Snapshot(path, kind, lock['sources'][kind]['commit']) for kind, path in roots.items()}
        cls.roots = roots
        cls.originals = {kind: Overlay(source) for kind, source in cls.sources.items()}

    def setUp(self):
        self.os, self.sk = copy.deepcopy(self.originals['openspec']), copy.deepcopy(self.originals['speckit'])
        self.os.normalize_progress()
        self.sk.normalize_progress()

    def build(self):
        return report.build_report(self.os, self.sk)

    def assert_warning(self, phrase):
        md, issues = self.build()
        self.assertTrue(any(phrase in i for i in issues), (phrase, issues))
        self.assertIn(phrase, md)
        return md

    def test_baseline_counts_and_fine_grained_owners(self):
        md, issues = self.build()
        self.assertEqual(issues, [])
        self.assertEqual(len(re.findall(r'^\| FR-M', md, re.M)), 47)
        self.assertEqual(len(re.findall(r'^\| QF-(?:S|DEL)', md, re.M)), 15)
        self.assertEqual(len(re.findall(r'^\| GS-F', md, re.M)), 8)
        for fr in ['FR-M05-04', 'FR-M06-05']:
            row = next(x for x in md.splitlines() if x.startswith('| ' + fr))
            self.assertIn('004-results-export', row)
        for source in [self.os, self.sk]:
            self.assertIn('NOT_RUN ' + str(len(report.rows_csv(source.read(report.LEDGER[source.kind])))), md)
        self.assertIn('相同 ID 交集 70', md)
        self.assertIn('| QF-P1-URL03 |', md)
        self.assertIn('| SK-URL03 |', md)

    def test_byte_reproducible_and_no_main_links(self):
        first, issues = self.build()
        second, _ = self.build()
        self.assertEqual(first, second)
        self.assertNotIn('/blob/main/', first)
        self.assertNotIn('/blob/HEAD/', first)
        self.assertNotIn('GENERATED_AT', first)

    def test_every_reference_resolves(self):
        md, _ = self.build()
        refs = set(re.findall(r'\]\[((?:os|sk)-[0-9a-f]+)\]', md))
        definitions = dict(re.findall(r'^\[((?:os|sk)-[0-9a-f]+)\]: (.+)$', md, re.M))
        self.assertEqual(refs, set(definitions))
        for source in [self.os, self.sk]:
            self.assertTrue(set(source.links.values()) <= source.paths)

    def test_missing_ledger_row_not_silently_not_run(self):
        self.sk.csv_change(report.LEDGER['speckit'], lambda rows: rows.pop(0))
        md = self.assert_warning('缺少共同案例 QF-M01-01')
        self.assertIn('**MISSING**', md)

    def test_duplicate_ledger(self):
        self.os.csv_change(report.LEDGER['openspec'], lambda rows: rows.append(dict(rows[0])))
        self.assert_warning('重複 ID QF-M01-01')

    def test_missing_fr(self):
        self.sk.json_change(report.TRACE['speckit'], lambda obj: obj['items'].pop(0))
        self.assert_warning('FR 追溯：缺少 FR-M01-01')

    def test_trace_ledger_disagreement(self):
        self.sk.json_change(report.TRACE['speckit'], lambda obj: obj['items'][0].update(status='PASS'))
        md = self.assert_warning('traceability 與 ledger 狀態不一致')
        row = next(x for x in md.splitlines() if x.startswith('| FR-M01-01'))
        self.assertNotIn('[PASS]', row)

    def test_pass_requires_evidence(self):
        self.os.csv_change(report.LEDGER['openspec'], lambda rows: rows[0].update(status='PASS'))
        self.assert_warning('PASS 缺少 actual')

    def test_invalid_status(self):
        self.os.csv_change(report.LEDGER['openspec'], lambda rows: rows[0].update(status='DOCUMENT_PASS'))
        self.assert_warning('非法或缺少狀態')

    def test_blocked_requires_reason(self):
        self.sk.csv_change(report.LEDGER['speckit'], lambda rows: rows[0].update(status='BLOCKED'))
        self.assert_warning('BLOCKED 缺少原因')

    def test_timezone_and_missing_evidence_path(self):
        self.os.csv_change(report.LEDGER['openspec'], lambda rows: rows[0].update(status='FAIL', repo_commit='abc', actual='wrong', executed_at_timezone='2026-11-05T08:00:00', executor='tester', fixture_hash='sha256:fixture', evidence_link='missing.log'))
        _, issues = self.build()
        self.assertTrue(any('缺時區' in i for i in issues))
        self.assertTrue(any('不是完整 SHA' in i for i in issues))
        self.assertTrue(any('證據檔不存在' in i for i in issues))

    def test_common_drift(self):
        self.sk.files['common/DECISIONS.md'] += '\nChanged decision\n'
        self.assert_warning('common/ 檔名或內容不同')

    def test_priority_and_oracle_conflict(self):
        self.os.csv_change(report.TRACE['openspec'], lambda rows: rows[0].update(priority='P1', oracle='different'))
        _, issues = self.build()
        self.assertTrue(any('priority 與共同 FRD 不一致' in i for i in issues))
        self.assertTrue(any('追溯 oracle' in i for i in issues))

    def test_expected_conflict(self):
        self.sk.csv_change(report.LEDGER['speckit'], lambda rows: rows[0].update(expected='different'))
        self.assert_warning('ledger expected 與共同驗收文字不同')

    def test_misassigned_feature_owner(self):
        self.sk.json_change(report.TRACE['speckit'], lambda obj: next(x for x in obj['items'] if x['fr'] == 'FR-M05-04').update(feature='003-live-quiz'))
        self.assert_warning('feature owner 缺少、重複或與追溯不一致')

    def test_missing_supplementary_task(self):
        self.sk.json_change('specs/feature-map.json', lambda obj: obj['supplementary_acceptance_tasks']['GS-F08'].append('T999'))
        self.assert_warning('補充案例缺少有效任務')

    def test_archive_and_synced_spec_resolution(self):
        prefix = 'openspec/changes/build-quizflow-v1/'
        for path in list(self.os.paths):
            if path.startswith(prefix):
                archived = path.replace(prefix, 'openspec/changes/archive/2026-11-30-build-quizflow-v1/')
                if path in self.os.files:
                    self.os.files[archived] = self.os.files.pop(path)
                self.os.paths.remove(path)
                self.os.paths.add(archived)
        md, issues = self.build()
        self.assertEqual(issues, [])
        self.assertIn('/archive/2026-11-30-build-quizflow-v1/', md)

    def test_both_pass_different_fixtures_warn(self):
        self.os.csv_change(report.LEDGER['openspec'], lambda rows: rows[0].update(status='PASS', repo_commit=self.os.sha, executed_at_timezone='2026-11-05T08:00:00Z', executor='tester', actual='observed', fixture_hash='sha256:a', evidence_link='https://example.com/os-log'))
        self.sk.csv_change(report.LEDGER['speckit'], lambda rows: rows[0].update(status='PASS', repo_commit=self.sk.sha, executed_at='2026-11-05T08:00:00Z', runner='tester', actual='observed', fixture_hashes='sha256:b', artifact_paths='https://example.com/sk-log'))
        self.assert_warning('fixture／指紋不同或缺少')

    def test_extra_case_preserved(self):
        self.sk.csv_change(report.LEDGER['speckit'], lambda rows: rows.append(dict(rows[-1], test_id='SK-NEW01')))
        md, issues = self.build()
        self.assertIn('| SK-NEW01 |', md)

    def test_cli_check_read_only_and_identical_reports(self):
        before = {kind: report.git(root, 'status', '--porcelain') for kind, root in self.roots.items()}
        root = self.roots['openspec']
        result = subprocess.run([sys.executable, str(root / 'tools/update_feature_comparison.py'), '--peer', str(self.roots['speckit']), '--check'], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        for kind, path in self.roots.items():
            self.assertEqual(report.git(path, 'status', '--porcelain'), before[kind])
        self.assertEqual((root / report.REPORT).read_bytes(), (self.roots['speckit'] / report.REPORT).read_bytes())

    def test_misbound_existing_os_task(self):
        self.os.csv_change(report.TRACE['openspec'], lambda rows: rows[0].update(task='8.6'))
        self.assert_warning('正文未綁定對應 QF')

    def test_misbound_existing_sk_tasks(self):
        self.sk.json_change(report.TRACE['speckit'], lambda obj: obj['items'][0].update(task='T019', test_task='T077'))
        _, issues = self.build()
        self.assertTrue(any('實作任務正文未綁定對應 FR／QF' in i for i in issues))
        self.assertTrue(any('測試任務不在實作任務的明列依賴' in i for i in issues))
        self.assertTrue(any('測試任務正文未綁定該 QF／模組' in i for i in issues))

    def test_duplicate_common_fr_never_silently_collapsed(self):
        for source in [self.os, self.sk]:
            source.files['common/CURRENT-FRD.md'] += '\n- FR-M01-01：duplicate\n'
        self.assert_warning('共同 FR：重複需求 ID')

    def test_shared_nonstandard_case_retained(self):
        for source in [self.os, self.sk]:
            source.csv_change(report.LEDGER[source.kind], lambda rows: rows.append(dict(rows[-1], test_id='TEAM-NEW01', expected='New team case')))
        md = self.assert_warning('雙組新增非標準共同案例')
        self.assertIn('| TEAM-NEW01 |', md)
        self.assertIn('New team case', md)

    def test_supplementary_oracle_changes_are_visible_not_auto_judged(self):
        replacements = {'QF-S01': 'Allow empty answers to take first place', 'GS-F08': 'Only fixed winner fixture; no product E2E'}
        self.sk.csv_change(report.LEDGER['speckit'], lambda rows: [row.update(expected=replacements[row['test_id']]) for row in rows if row['test_id'] in replacements])
        md, _ = self.build()
        for text in replacements.values():
            self.assertIn(text, md)
        self.assertIn('文字不同，待人工覆核；不自動認定等價或相反', md)
        self.assertIn('Oracle 人工覆核提醒', md)

    def test_duplicate_common_qf_and_gs(self):
        self.os.files['common/ACCEPTANCE.md'] += '\n| QF-S01 | source | duplicate |\n'
        self.os.files['common/SHEETS-FEASIBILITY.md'] += '\n| GS-F01 | duplicate | NOT_RUN |\n'
        _, issues = self.build()
        self.assertTrue(any('共同驗收：重複 ID QF-S01' in i for i in issues))
        self.assertTrue(any('共同 Sheets：重複 ID GS-F01' in i for i in issues))

    def test_binary_file_and_stale_source_detection(self):
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            copies = {}
            for kind, source_root in self.roots.items():
                dest = Path(tmp) / kind
                shutil.copytree(source_root, dest)
                copies[kind] = dest
            root = copies['openspec']
            (root / 'audit-only.bin').write_bytes(bytes([0, 255, 254, 128]))
            cmd = [sys.executable, str(root / 'tools/update_feature_comparison.py'), '--peer', str(copies['speckit'])]
            dirty = subprocess.run(cmd + ['--check'], capture_output=True, text=True)
            self.assertNotEqual(dirty.returncode, 0)
            self.assertIn('commit source changes', dirty.stderr)
            report.git(root, 'add', 'audit-only.bin')
            report.git(root, '-c', 'user.name=Local regression', '-c', 'user.email=regression@example.invalid', 'commit', '-m', 'Local regression fixture only')
            stale = subprocess.run(cmd + ['--check'], capture_output=True, text=True)
            self.assertNotEqual(stale.returncode, 0)
            self.assertIn('source inputs changed', stale.stderr)
            refreshed = subprocess.run(cmd + ['--refresh'], capture_output=True, text=True)
            self.assertEqual(refreshed.returncode, 0, refreshed.stderr)
            sha = report.git(root, 'rev-parse', 'HEAD').strip()
            overlay = Overlay(report.Snapshot(root, 'openspec', sha))
            self.assertIn('audit-only.bin', overlay.paths)
            self.assertNotIn('audit-only.bin', overlay.files)
            _, issues = report.build_report(overlay, self.sk)
            self.assertEqual(issues, [])

    def test_report_only_commit_with_checksums_has_no_refresh_loop(self):
        import hashlib
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            copies = {}
            for kind, source_root in self.roots.items():
                dest = Path(tmp) / kind
                shutil.copytree(source_root, dest)
                copies[kind] = dest
                checksum = dest / ('docs/verification/SHA256SUMS.txt' if kind == 'openspec' else 'SHA256SUMS.txt')
                paths = [line.split('  ', 1)[1] for line in checksum.read_text().splitlines()]
                checksum.write_text(''.join(hashlib.sha256((dest / path).read_bytes()).hexdigest() + '  ' + path + '\n' for path in paths))
                existing = [path for path in report.REPORTING_PATHS if (dest / path).is_file()]
                report.git(dest, 'add', '--', *existing)
                report.git(dest, '-c', 'user.name=Local regression', '-c', 'user.email=regression@example.invalid', 'commit', '-m', 'Local report-only regression')
            result = subprocess.run([sys.executable, str(copies['openspec'] / 'tools/update_feature_comparison.py'), '--peer', str(copies['speckit']), '--check'], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_valid_pass_progress_is_preserved(self):
        self.os.csv_change(report.LEDGER['openspec'], lambda rows: rows[0].update(status='PASS', repo_commit=self.os.sha, executed_at_timezone='2026-11-05T08:00:00Z', executor='synthetic tester', actual='synthetic observed result', fixture_hash='sha256:synthetic-fixture', evidence_link='https://example.com/synthetic-evidence'))
        self.os.csv_change(report.TRACE['openspec'], lambda rows: rows[0].update(product_test_status='PASS'))
        md, issues = self.build()
        self.assertEqual(issues, [])
        row = next(x for x in md.splitlines() if x.startswith('| FR-M01-01'))
        self.assertIn('[PASS]', row)
        self.assertIn('進度／結果不同，需核對', row)

    def test_wrong_peer_and_stale_report_fail(self):
        root = self.roots['openspec']
        result = subprocess.run([sys.executable, str(root / 'tools/update_feature_comparison.py'), '--peer', str(root), '--check'], capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('other QuizFlow', result.stderr)
        with tempfile.TemporaryDirectory() as tmp:
            copies = {}
            import shutil
            for kind, source_root in self.roots.items():
                dest = Path(tmp) / kind
                shutil.copytree(source_root, dest)
                copies[kind] = dest
            (copies['speckit'] / report.REPORT).write_text('stale')
            result = subprocess.run([sys.executable, str(copies['openspec'] / 'tools/update_feature_comparison.py'), '--peer', str(copies['speckit']), '--check'], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('stale generated report', result.stderr)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--peer', required=True, type=Path)
    args, rest = parser.parse_known_args()
    PEER = args.peer.resolve()
    unittest.main(argv=[sys.argv[0], *rest])
