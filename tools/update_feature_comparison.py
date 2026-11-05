#!/usr/bin/env python3
"""Generate the same cross-repository report from two immutable Git commits.

Python standard library only. No network, commits, pushes, or product tests.
See docs/FEATURE-COMPARISON-GUIDE.md before --refresh.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
from collections import Counter
from datetime import datetime
from pathlib import Path
from urllib.parse import quote, urlparse

REPORT = 'docs/FEATURE-COMPARISON.md'
REPORTING_PATHS = [REPORT, 'docs/feature-comparison-sources.json', 'docs/FEATURE-COMPARISON-GUIDE.md', 'tools/update_feature_comparison.py', 'tools/test_feature_comparison.py', 'README.md', 'docs/PARITY.md', 'docs/handoff/parity-and-rubric.md', 'docs/FEATURE-COMPARISON-VALIDATION.md', 'docs/verification/SHA256SUMS.txt', 'SHA256SUMS.txt']
LOCK = 'docs/feature-comparison-sources.json'
REPOS = {'openspec': 'trueroyce/QuizFlow-OpenSpec', 'speckit': 'trueroyce/QuizFlow-SpecKit'}
TRACE = {'openspec': 'docs/traceability.csv', 'speckit': 'docs/traceability.json'}
LEDGER = {'openspec': 'docs/evidence/test-results.csv', 'speckit': 'docs/evidence/results.csv'}
STATUSES = {'NOT_RUN', 'PASS', 'FAIL', 'BLOCKED'}
FR_IDS = {f'FR-M{m:02}-{n:02}' for m, count in enumerate([8, 10, 7, 5, 5, 5, 7], 1) for n in range(1, count + 1)}
QF_IDS = {x.replace('FR-', 'QF-') for x in FR_IDS} | {f'QF-S{n:02}' for n in range(1, 11)} | {f'QF-DEL{n:02}' for n in range(1, 6)}
GS_IDS = {f'GS-F{n:02}' for n in range(1, 9)}


def git(root, *args):
    p = subprocess.run(['git', '-C', str(root), *args], capture_output=True)
    if p.returncode:
        raise ValueError(p.stderr.decode('utf-8', 'replace').strip())
    return p.stdout.decode('utf-8')


class Snapshot:
    def __init__(self, root, kind, sha):
        if not re.fullmatch(r'[0-9a-f]{40}', sha):
            raise ValueError(f'{kind}: source must be a full 40-character commit SHA')
        self.root, self.kind, self.sha = Path(root), kind, sha
        actual = git(root, 'rev-parse', f'{sha}^{{commit}}').strip()
        if actual != sha:
            raise ValueError(f'{kind}: commit cannot be resolved exactly')
        self.paths = set(git(root, 'ls-tree', '-r', '--name-only', sha).splitlines())
        self.cache = {}
        self.links = {}

    def read(self, path):
        if path not in self.paths:
            raise ValueError(f'{self.kind}@{self.sha[:8]}: missing {path}')
        if path not in self.cache:
            self.cache[path] = git(self.root, 'show', f'{self.sha}:{path}')
        return self.cache[path]

    def link(self, path, label):
        key = ('os' if self.kind == 'openspec' else 'sk') + '-' + hashlib.sha256(path.encode()).hexdigest()[:12]
        self.links[key] = path
        return f'[{cell(label)}][{key}]'


def cell(value):
    return str(value or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('|', '&#124;').replace('\n', '<br>')


def rows_csv(text):
    rows = list(csv.DictReader(io.StringIO(text)))
    if any(None in r or any(v is None for v in r.values()) for r in rows):
        raise ValueError('Malformed CSV row or missing column')
    return rows


def keyed(rows, key, label, issues):
    result = {}
    for row in rows:
        ident = row.get(key, '')
        if not ident:
            issues.append(f'{label}：缺少 {key}')
        elif ident in result:
            issues.append(f'{label}：重複 ID {ident}')
        else:
            result[ident] = row
    return result


def require_ids(actual, expected, label, issues):
    if missing := expected - set(actual):
        issues.append(f'{label}：缺少 {", ".join(sorted(missing))}')
    if extra := set(actual) - expected:
        issues.append(f'{label}：未納入目前 v1.3 schema 的 ID {", ".join(sorted(extra))}')


def parse_common(source, issues):
    matches = re.findall(r'^- (FR-M\d{2}-\d{2})(?: \[P[01]\])?：(.+)$', source.read('common/CURRENT-FRD.md'), re.M)
    fr = dict(matches)
    if len(matches) != len(fr):
        issues.append(f'{source.kind} 共同 FR：重複需求 ID')
    qf, gs = {}, {}
    for line in source.read('common/ACCEPTANCE.md').splitlines():
        cols = [x.strip() for x in line.split('|')[1:-1]]
        if len(cols) == 3 and (m := re.search(r'QF-(?:M\d{2}-\d{2}|S\d{2}|DEL\d{2})', cols[0])):
            if m[0] in qf:
                issues.append(f'共同驗收：重複 ID {m[0]}')
            qf[m[0]] = cols[2]
    for line in source.read('common/SHEETS-FEASIBILITY.md').splitlines():
        cols = [x.strip() for x in line.split('|')[1:-1]]
        if len(cols) == 3 and re.fullmatch(r'GS-F\d{2}', cols[0]):
            if cols[0] in gs:
                issues.append(f'共同 Sheets：重複 ID {cols[0]}')
            gs[cols[0]] = cols[1]
    require_ids(fr, FR_IDS, '共同 FR', issues)
    require_ids(qf, QF_IDS, '共同 QF', issues)
    require_ids(gs, GS_IDS, '共同 GS', issues)
    return fr, qf, gs


def evidence_issues(source, row, issues):
    ident, status = row.get('test_id'), row.get('status')
    prefix = f'{source.kind}/{ident}'
    if status not in STATUSES:
        issues.append(f'{prefix}：非法或缺少狀態 {status!r}')
        return
    sk = source.kind == 'speckit'
    timestamp = row.get('executed_at' if sk else 'executed_at_timezone', '')
    runner = row.get('runner' if sk else 'executor', '')
    evidence = row.get('artifact_paths' if sk else 'evidence_link', '')
    fixture = row.get('fixture_hashes' if sk else 'fixture_hash', '')
    if status in {'PASS', 'FAIL'}:
        for label, value in [('repo_commit', row.get('repo_commit')), ('時間', timestamp), ('執行人', runner), ('actual', row.get('actual')), ('證據', evidence), ('fixture／指紋', fixture)]:
            if not value or not value.strip():
                issues.append(f'{prefix}：{status} 缺少 {label}')
        if row.get('repo_commit') and not re.fullmatch(r'[0-9a-f]{40}', row['repo_commit']):
            issues.append(f'{prefix}：測試 commit 不是完整 SHA')
        if timestamp:
            try:
                if datetime.fromisoformat(timestamp.replace('Z', '+00:00')).tzinfo is None:
                    raise ValueError('timezone missing')
            except ValueError:
                issues.append(f'{prefix}：執行時間缺時區或非 ISO 8601')
        # Prefer repo-root-relative paths; allow evidence beside the existing ledger.
        for ref in [x.strip() for x in evidence.split(';') if x.strip()]:
            if ref.startswith('https://'):
                if not urlparse(ref).netloc:
                    issues.append(f'{prefix}：證據 URL 無效')
            elif not (ref in source.paths or str(Path(LEDGER[source.kind]).parent / ref) in source.paths):
                issues.append(f'{prefix}：證據檔不存在或格式不支援：{ref}')
    if status == 'BLOCKED' and not (row.get('issue', '').strip() or row.get('actual', '').strip()):
        issues.append(f'{prefix}：BLOCKED 缺少原因')
    if status == 'NOT_RUN' and (any(row.get(k, '').strip() for k in ['repo_commit', 'actual']) or timestamp):
        issues.append(f'{prefix}：NOT_RUN 卻含實測欄位，請核對是否未更新狀態')


def mentioned_qf(text):
    """Read existing compact task references such as QF-M01-02/08, not prose meaning."""
    found = set()
    for match in re.finditer(r'(QF-(?:M\d{2}-|S|DEL|H|P1-URL))(\d{2})((?:[/／]\d{2})*)(?:[～–](\d{2}))?', text):
        prefix, first, suffix, last = match.groups()
        found.add(prefix + first)
        found.update(prefix + x for x in re.findall(r'\d{2}', suffix))
        if last:
            found.update(prefix + f'{n:02}' for n in range(int(first), int(last) + 1))
    return found


def os_location(source, row, issues):
    change, capability, task = (row.get(k, '') for k in ['change', 'capability', 'task'])
    candidates = [p for p in source.paths if p == f'openspec/changes/{change}/tasks.md' or (p.startswith('openspec/changes/archive/') and p.endswith(f'-{change}/tasks.md'))]
    if len(candidates) != 1:
        issues.append(f'openspec/{row.get("FR")}：change 任務位置缺少或不唯一')
        return 'MISSING'
    task_path = candidates[0]
    spec_path = f'openspec/specs/{capability}/spec.md'
    if spec_path not in source.paths:
        spec_path = str(Path(task_path).parent / 'specs' / capability / 'spec.md')
    if spec_path not in source.paths or row['FR'] not in source.read(spec_path):
        issues.append(f'openspec/{row["FR"]}：規格路徑／FR 無法定位')
    task_line = re.search(r'^- \[[ xX]\] ' + re.escape(task) + r'\s.*$', source.read(task_path), re.M)
    if not task_line:
        issues.append(f'openspec/{row["FR"]}：任務 {task} 無法定位')
    elif row.get('acceptance_test') not in mentioned_qf(task_line[0]):
        issues.append(f'openspec/{row["FR"]}：任務 {task} 正文未綁定對應 QF')
    return source.link(spec_path, capability) + ' / ' + source.link(task_path, f'{change}:{task}')


def sk_location(source, row, fmap, issues):
    fr = row.get('fr', '')
    owners = [f for f in fmap['features'] if fr in f.get('fr_ids', [])]
    if len(owners) != 1 or row.get('feature') != owners[0]['id']:
        issues.append(f'speckit/{fr}：feature owner 缺少、重複或與追溯不一致')
    spec_path, task_path = row.get('spec_file', ''), row.get('tasks_file', '')
    if spec_path not in source.paths or fr not in source.read(spec_path):
        issues.append(f'speckit/{fr}：規格路徑／FR 無法定位')
    task_line = re.search(r'^- \[[ xX]\] ' + re.escape(row.get('task', '')) + r'\s.*$', source.read(task_path), re.M) if task_path in source.paths else None
    if not task_line:
        issues.append(f'speckit/{fr}：實作任務無法定位')
    elif fr not in re.findall(r'FR-M\d{2}-\d{2}', task_line[0]) or row.get('test') not in mentioned_qf(task_line[0]):
        issues.append(f'speckit/{fr}：實作任務正文未綁定對應 FR／QF')
    if row.get('test_task') not in fmap.get('task_dependencies', {}).get(row.get('task'), []):
        issues.append(f'speckit/{fr}：測試任務不在實作任務的明列依賴')
    task_files = [f'specs/{f["id"]}/tasks.md' for f in fmap['features']] + ['specs/_shared/tasks.md']
    test_lines = [line for path in task_files if path in source.paths for line in source.read(path).splitlines() if re.match(r'^- \[[ xX]\] ' + re.escape(row.get('test_task', '')) + r'\s', line)]
    qf_module = row.get('test', '').rsplit('-', 1)[0] + '-xx'
    if len(test_lines) != 1 or not (row.get('test') in mentioned_qf(test_lines[0]) or qf_module in test_lines[0]):
        issues.append(f'speckit/{fr}：測試任務正文未綁定該 QF／模組')
    task_ids = {t for f in fmap['features'] for t in f['task_ids']} | set(fmap['shared_tasks'])
    if row.get('test_task') not in task_ids:
        issues.append(f'speckit/{fr}：測試任務不存在')
    return source.link(spec_path, row.get('feature', 'MISSING')) + ' / ' + source.link(task_path, row.get('task', 'MISSING')) + f'；測試 {cell(row.get("test_task"))}'


def result_cell(source, row):
    if not row:
        return '**MISSING**'
    status = row.get('status') or 'MISSING'
    out = source.link(LEDGER[source.kind], status)
    field = 'artifact_paths' if source.kind == 'speckit' else 'evidence_link'
    refs = [x.strip() for x in row.get(field, '').split(';') if x.strip()]
    for n, ref in enumerate(refs, 1):
        if ref.startswith('https://') and urlparse(ref).netloc:
            out += f' · [證據{n}]({quote(ref, safe=":/?=&%#")})'
        else:
            path = ref if ref in source.paths else str(Path(LEDGER[source.kind]).parent / ref)
            out += ' · ' + (source.link(path, f'證據{n}') if path in source.paths else '證據路徑待修正')
    if row.get('repo_commit'):
        out += f' · 實測 {cell(row["repo_commit"][:12])}'
    return out


def comparison_note(left, right):
    a, b = left.get('status'), right.get('status')
    if not a or not b:
        return '缺少案例'
    if a != b:
        return '進度／結果不同，需核對'
    if a == 'PASS':
        return '雙方記錄 PASS；仍須同 fixture／限制與語意覆核'
    if a == 'NOT_RUN':
        return '尚未驗證功能一致'
    return '依失敗／阻擋證據處理，不代表一致通過'


def build_report(os, sk):
    issues = []
    os.links, sk.links = {}, {}
    common_a = {p: hashlib.sha256(os.read(p).encode()).hexdigest() for p in os.paths if p.startswith('common/') and p.endswith('.md')}
    common_b = {p: hashlib.sha256(sk.read(p).encode()).hexdigest() for p in sk.paths if p.startswith('common/') and p.endswith('.md')}
    if common_a != common_b:
        issues.append('雙 Repo common/ 檔名或內容不同；必須先審查共同基線差異')
    fr_text, qf, gs = parse_common(os, issues)
    for source in [os, sk]:
        if not source.read('common/CURRENT-FRD.md').startswith('# CURRENT-FRD v1.3\n'):
            issues.append(f'{source.kind}：產生器目前只支援 v1.3 schema，需審查需求版本')
    priorities = {m[1]: ('P1' if m[2] == 'P1' or '（P1）' in m[3] else 'P0') for m in re.finditer(r'^- (FR-M\d{2}-\d{2})(?: \[(P[01])\])?：(.+)$', os.read('common/CURRENT-FRD.md'), re.M)}
    parse_common(sk, issues)
    traces = {
        'openspec': keyed(rows_csv(os.read(TRACE['openspec'])), 'FR', 'OpenSpec traceability', issues),
        'speckit': keyed(json.loads(sk.read(TRACE['speckit']))['items'], 'fr', 'Spec Kit traceability', issues),
    }
    ledgers = {s.kind: keyed(rows_csv(s.read(LEDGER[s.kind])), 'test_id', f'{s.kind} ledger', issues) for s in [os, sk]}
    fmap = json.loads(sk.read('specs/feature-map.json'))
    for s in [os, sk]:
        require_ids(traces[s.kind], FR_IDS, f'{s.kind} FR 追溯', issues)
        if missing := (QF_IDS | GS_IDS) - ledgers[s.kind].keys():
            issues.append(f'{s.kind} ledger：缺少共同案例 {", ".join(sorted(missing))}')
        for row in ledgers[s.kind].values():
            evidence_issues(s, row, issues)
    locations = {}
    for fr in sorted(FR_IDS):
        test = fr.replace('FR-', 'QF-')
        for s in [os, sk]:
            t = traces[s.kind].get(fr)
            if not t:
                locations[s.kind, fr] = 'MISSING'
                continue
            if s.kind == 'openspec' and t.get('priority') != priorities.get(fr):
                issues.append(f'openspec/{fr}：priority 與共同 FRD 不一致')
            ledger_expected = ledgers[s.kind].get(test, {}).get('expected', '').strip()
            if ledger_expected and ledger_expected != qf.get(test):
                issues.append(f'{s.kind}/{test}：ledger expected 與共同驗收文字不同，需人工核對')
            actual_id = t.get('acceptance_test' if s.kind == 'openspec' else 'test')
            if actual_id != test:
                issues.append(f'{s.kind}/{fr}：QF 對應錯誤 {actual_id}')
            if t.get('product_test_status' if s.kind == 'openspec' else 'status') != ledgers[s.kind].get(test, {}).get('status'):
                issues.append(f'{s.kind}/{fr}：traceability 與 ledger 狀態不一致；報告採 ledger')
            expected = t.get('oracle' if s.kind == 'openspec' else 'expected', '')
            if expected != qf.get(test):
                issues.append(f'{s.kind}/{fr}：追溯 oracle 與共同驗收文字不同，需人工核對')
            locations[s.kind, fr] = os_location(s, t, issues) if s.kind == 'openspec' else sk_location(s, t, fmap, issues)
    for test in sorted(QF_IDS | GS_IDS):
        a, b = ledgers['openspec'].get(test, {}), ledgers['speckit'].get(test, {})
        if a.get('status') == b.get('status') == 'PASS':
            fa, fb = a.get('fixture_hash', '').strip(), b.get('fixture_hashes', '').strip()
            if not fa or not fb or fa != fb:
                issues.append(f'{test}：雙方 PASS 的 fixture／指紋不同或缺少，不能宣稱同輸入一致')
    shared = set(ledgers['openspec']) & set(ledgers['speckit'])
    extra_shared = shared - (QF_IDS | GS_IDS)
    if extra_shared:
        issues.append('雙組新增非標準共同案例，已完整列出，待審查共同契約：' + ', '.join(sorted(extra_shared)))
    oracle_notes = []
    for source in [os, sk]:
        for test in sorted((QF_IDS | GS_IDS) - {x.replace('FR-', 'QF-') for x in FR_IDS}):
            expected = ledgers[source.kind].get(test, {}).get('expected', '').strip()
            canonical = {**qf, **gs}.get(test, '')
            if expected and expected != canonical:
                oracle_notes.append((source.kind, test, expected, canonical))
    lines = ['# QuizFlow 雙 Repo 功能對照', '',
        '<!-- GENERATED: tools/update_feature_comparison.py. Do not edit report cells by hand. -->', '',
        '這份表供兩組對齊功能、追蹤證據及撰寫期末報告。需求正文仍在 common/；本表由既有追溯與測試紀錄產生，不建立另一份手工狀態。', '',
        '## 版本與閱讀方式', '',
        '- 需求採 v1.3 schema；交接／工程修訂以 ' + os.link('common/BASELINE.md', '固定來源 BASELINE') + ' 為準。',
        f'- OpenSpec 輸入：[{os.sha}](https://github.com/{REPOS["openspec"]}/commit/{os.sha})。',
        f'- Spec Kit 輸入：[{sk.sha}](https://github.com/{REPOS["speckit"]}/commit/{sk.sha})。',
        '- 上述是產生本報告的來源 commit，不是收錄本報告的輸出 commit；輸出版本以 Git 歷史為準。固定來源由 feature-comparison-sources.json 記錄。',
        '- NOT_RUN＝未執行；PASS／FAIL＝ledger 記錄的實測結果；BLOCKED＝已記錄阻擋。缺少列顯示 MISSING 並列警告，不改造成 NOT_RUN 或 PASS。',
        '- 文件、任務勾選、CLI、PNG、產品與人工驗收分開。兩邊 PASS 也要覆核相同 fixture、共同限制及業務結果，才可判定功能一致。',
        '- OpenSpec capability 與 Spec Kit feature 分法不同，按 FR 對齊。共同 P1：題組、CSV、摘要、可略過揭曉、URL 匯入；URL 與 GS 不新增 FR。',
        '- 競態比較唯一性、不可覆寫及結束屏障，不要求兩次獨立競態由同一組勝出。輸出工作簿比較語意與格式，不要求檔案位元組相同。',
        '- 維護與重產步驟：[操作指南](FEATURE-COMPARISON-GUIDE.md)。', '',
        '## 本次資料檢查', '',
        f'- Oracle 人工覆核提醒：{len(oracle_notes)} 筆補充案例 expected 文字不同，完整差異見下方專節；此處不自動判斷語意等價。',
        f'- 共同基線：{"八檔逐位元相同" if common_a == common_b and len(common_a) == 8 else "請見警告與雜湊"}。',
        f'- FR：OpenSpec {len(traces["openspec"])}、Spec Kit {len(traces["speckit"])}；共同契約為 47 FR、62 QF、8 GS。',
        f'- Ledger：OpenSpec {len(ledgers["openspec"])} 例、Spec Kit {len(ledgers["speckit"])} 例；相同 ID 交集 {len(shared)} 例。補充測試拆法不同，不能用總數評比功能完成度。']
    for s in [os, sk]:
        counts = Counter(r.get('status') or 'MISSING' for r in ledgers[s.kind].values())
        lines.append(f'- {s.kind} ledger 狀態：' + '、'.join(f'{k} {v}' for k, v in sorted(counts.items())) + '。')
    lines += ['', '### 警告', '']
    lines += [f'- {cell(x)}' for x in sorted(set(issues))] if issues else ['- 未偵測到結構／狀態／證據欄位矛盾。此結果只屬文件檢查，不是產品測試通過或證據內容已人工核實。']
    lines += ['', '## 47 條 FR 對照', '', '| FR／優先級 | 共同功能 | OpenSpec 定位 | Spec Kit 定位 | QF | OpenSpec 結果／證據 | Spec Kit 結果／證據 | 對齊結論 |', '|---|---|---|---|---|---|---|---|']
    for fr in sorted(FR_IDS):
        test = fr.replace('FR-', 'QF-')
        a, b = ledgers['openspec'].get(test, {}), ledgers['speckit'].get(test, {})
        priority = priorities.get(fr) or 'MISSING'
        if priority == 'MISSING':
            issues.append(f'openspec/{fr}：缺少 priority')
        lines.append('| ' + ' | '.join([f'{fr} / {priority}', cell(fr_text.get(fr, 'MISSING')), locations.get(('openspec', fr), 'MISSING'), locations.get(('speckit', fr), 'MISSING'), test, result_cell(os, a), result_cell(sk, b), comparison_note(a, b)]) + ' |')
    lines += ['', '## 補充共同驗收：QF-S、QF-DEL 與 GS', '',
        '連結指向各來源的正式驗收與追溯。QF-DEL02／03 分別由 OpenSpec／Spec Kit 提供工具流程證據，另一組是跨組查核，不要求複製另一框架產物。GS-F08 必須完整產品教師＋至少兩組 E2E，固定 winner spike 不能代替。', '',
        '| 案例 | 共同驗收條件 | OpenSpec 追溯 | Spec Kit 任務 | OpenSpec 結果／證據 | Spec Kit 結果／證據 | 對齊結論 |', '|---|---|---|---|---|---|---|']
    all_tasks = {t for f in fmap['features'] for t in f['task_ids']} | set(fmap['shared_tasks'])
    for test in sorted((QF_IDS - {x.replace('FR-', 'QF-') for x in FR_IDS}) | GS_IDS):
        tasks = fmap.get('supplementary_acceptance_tasks', {}).get(test, [])
        if not tasks or not set(tasks) <= all_tasks:
            issues.append(f'speckit/{test}：補充案例缺少有效任務')
        a, b = ledgers['openspec'].get(test, {}), ledgers['speckit'].get(test, {})
        lines.append('| ' + ' | '.join([test, cell({**qf, **gs}.get(test, 'MISSING')), os.link('docs/TRACEABILITY.md', '共同／工程追溯'), sk.link('specs/feature-map.json', ', '.join(tasks) or 'MISSING'), result_cell(os, a), result_cell(sk, b), comparison_note(a, b)]) + ' |')
    lines += ['', '## 各組補充案例，全部保留', '',
        '這些是各組不同的驗證拆分，不能默認一對一等價，也不能因另一組沒有同名 ID 就刪除。URL 的 QF-P1-URL01～03 與 SK-URL01～03 可先比較對應情境，仍需人工覆核 oracle。', '']
    for s, other in [(os, sk), (sk, os)]:
        lines += [f'### {s.kind}', '', '| 案例 | 結果／證據 | 原始驗收／追溯 |', '|---|---|---|']
        for test in sorted(set(ledgers[s.kind]) - set(ledgers[other.kind])):
            path = 'docs/HIGH-RISK-TESTS.md' if s.kind == 'openspec' and test.startswith('QF-H') else ('docs/ACCEPTANCE.md' if s.kind == 'openspec' else 'docs/manual-acceptance.md')
            lines.append(f'| {cell(test)} | {result_cell(s, ledgers[s.kind][test])} | {s.link(path, "原始案例")} |')
    if extra_shared:
        lines += ['', '## 新增的非標準共同案例', '', '兩組都有此 ID，但不在目前 62 QF／8 GS 契約內；保留原資料並待人工決定範圍，不能從報告省略。', '', '| 案例 | OpenSpec expected | Spec Kit expected | OpenSpec 結果／證據 | Spec Kit 結果／證據 |', '|---|---|---|---|---|']
        for test in sorted(extra_shared):
            a, b = ledgers['openspec'][test], ledgers['speckit'][test]
            lines.append('| ' + ' | '.join([cell(test), cell(a.get('expected', '')), cell(b.get('expected', '')), result_cell(os, a), result_cell(sk, b)]) + ' |')
    lines += ['', '## Oracle 文字差異：待人工覆核', '',
        f'共有 {len(oracle_notes)} 筆補充案例的 ledger expected 與共同驗收原文不同，以下逐筆保留原文。這包含文件指引及合理摘要，也可能包含矛盾；程式不判斷語意是否等價，不能因結構檢查無警告就認定 oracle 一致。這些提醒不自動改 PASS／FAIL，也不阻擋保留現有草稿。正式驗收前必須逐項對照完整共同條件。', '',
        '| 組別／案例 | ledger 原 expected | 共同 oracle | 處理 |', '|---|---|---|---|']
    for kind, test, expected, canonical in oracle_notes:
        lines.append('| ' + ' | '.join([kind + '/' + test, cell(expected), cell(canonical), '文字不同，待人工覆核；不自動認定等價或相反']) + ' |')
    if not oracle_notes:
        lines.append('| 無 | 無文字差異 | 仍須實測與人工核實 | 不表示功能通過 |')
    lines += ['', '## 共同來源 SHA-256', '', '| 檔案 | OpenSpec | Spec Kit |', '|---|---|---|']
    for path in sorted(set(common_a) | set(common_b)):
        lines.append(f'| {path} | {common_a.get(path, "MISSING")} | {common_b.get(path, "MISSING")} |')
    lines += ['', '## 期末報告引用與維護', '',
        '報告引用本表時，記錄上方兩個來源 commit、實際 Demo／驗收證據及尚未完成的項目。需求或共同限制改動先由兩組確認，再更新 common/ 與原追溯；只更新一邊不可宣稱已對齊。', '',
        '修改產品或證據後先完成各組來源提交，再依操作指南重產並同步此表。保留失敗及重測紀錄，不把 expected 複製成 actual。共同限制核定、EXT-01／02／03、CLI、Spec Kit PNG／人工看圖與 Demo 仍以各自原始證據為準。', '']
    # Rebuild the warning section after every validation has run, including supplementary mappings.
    start, end = lines.index('### 警告') + 2, lines.index('## 47 條 FR 對照') - 1
    lines[start:end] = [f'- {cell(x)}' for x in sorted(set(issues))] if issues else ['- 未偵測到結構／狀態／證據欄位矛盾。此結果只屬文件檢查，不是產品測試通過或證據內容已人工核實。']
    for source in [os, sk]:
        for key, path in sorted(source.links.items()):
            lines.append(f'[{key}]: https://github.com/{REPOS[source.kind]}/blob/{source.sha}/{quote(path, safe="/")}')
    lines.append('')
    return '\n'.join(lines), sorted(set(issues))


def detect_kind(root):
    top = Path(git(root, 'rev-parse', '--show-toplevel').strip()).resolve()
    if top != root.resolve():
        raise ValueError(f'{root}: must be the repository root, not a parent repository subdirectory')
    if (root / 'openspec').is_dir():
        return 'openspec'
    if (root / '.specify').is_dir():
        return 'speckit'
    raise ValueError(f'{root}: unrecognized QuizFlow repository')


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--peer', type=Path, required=True, help='Sibling QuizFlow repository root')
    p.add_argument('--check', action='store_true', help='Check both locked reports without writing')
    p.add_argument('--refresh', action='store_true', help='Use both local HEAD commits, update source lock and reports')
    a = p.parse_args(argv)
    if a.check and a.refresh:
        p.error('--check and --refresh are mutually exclusive')
    root = Path(__file__).resolve().parents[1]
    roots = {detect_kind(root): root, detect_kind(a.peer): a.peer.resolve()}
    if set(roots) != set(REPOS):
        raise ValueError('--peer must be the other QuizFlow implementation')
    if a.refresh or a.check:
        for kind, r in roots.items():
            dirty = git(r, 'status', '--porcelain', '--', '.', *[':!' + path for path in REPORTING_PATHS]).strip()
            if dirty:
                raise ValueError(f'{kind}: commit source changes before reporting:\n{dirty}')
    if a.refresh:
        lock = {'schema_version': 1, 'sources': {k: {'repository': REPOS[k], 'commit': git(r, 'rev-parse', 'HEAD').strip()} for k, r in sorted(roots.items())}}
    else:
        lock = json.loads((root / LOCK).read_text())
        peer_lock = a.peer / LOCK
        if peer_lock.exists() and json.loads(peer_lock.read_text()) != lock:
            raise ValueError('Two source locks differ; reconcile the commit pair before regenerating')
    if lock.get('schema_version') != 1 or set(lock.get('sources', {})) != set(REPOS):
        raise ValueError('Invalid source-lock schema')
    snapshots = {}
    for kind, r in roots.items():
        entry = lock['sources'][kind]
        if entry.get('repository') != REPOS[kind]:
            raise ValueError(f'{kind}: unexpected source repository')
        snapshots[kind] = Snapshot(r, kind, entry['commit'])
    report, issues = build_report(snapshots['openspec'], snapshots['speckit'])
    if a.check:
        for kind, source in snapshots.items():
            changed = git(roots[kind], 'diff', '--name-only', source.sha, 'HEAD', '--', '.', *[':!' + p for p in REPORTING_PATHS]).strip()
            if changed:
                raise ValueError(f'{kind}: source inputs changed since the locked commit; run --refresh after source review:\n{changed}')
        stale = [str(r / REPORT) for r in roots.values() if not (r / REPORT).exists() or (r / REPORT).read_text() != report]
        if stale:
            raise ValueError('Missing or stale generated report: ' + ', '.join(stale))
        if not all((r / LOCK).exists() for r in roots.values()):
            raise ValueError('Both repositories must contain the source lock')
    else:
        lock_text = json.dumps(lock, ensure_ascii=False, indent=2, sort_keys=True) + '\n'
        for r in roots.values():
            (r / REPORT).write_text(report, encoding='utf-8')
            (r / LOCK).write_text(lock_text, encoding='utf-8')
    print(f'{"CHECKED" if a.check else "GENERATED"}: schema 47 FR / 62 QF / 8 GS; {len(issues)} warning(s). Oracle text review reminders are in the report. No product tests ran.')
    for issue in issues:
        print('WARNING: ' + issue)
    return 1 if issues else 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (ValueError, KeyError, OSError, json.JSONDecodeError) as error:
        raise SystemExit('ERROR: ' + str(error))
