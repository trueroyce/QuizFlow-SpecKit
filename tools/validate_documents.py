#!/usr/bin/env python3
"""Read-only QuizFlow document checks, not product or official framework validation.
Default permits real work progress. --initial is only for first snapshot QA.
"""
from pathlib import Path
import argparse, csv, hashlib, json, re, sys
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--initial',action='store_true',help='Require the initial all-unchecked, all-NOT_RUN snapshot; do not use after implementation begins.')
p.add_argument('--peer',type=Path,help='Other QuizFlow repo root for byte-identical common snapshot checks.')
a=p.parse_args(); root=Path(__file__).resolve().parents[1]; checks=[]
def check(name,ok,detail=''):
 checks.append(ok);print(('PASS' if ok else 'FAIL')+': '+name+(' | '+detail if detail else ''))
def text(rel):return (root/rel).read_text(encoding='utf-8')
frd=text('common/CURRENT-FRD.md'); acceptance=text('common/ACCEPTANCE.md')
frlines=re.findall(r'^- (FR-M\d{2}-\d{2}.*?)$',frd,re.M)
frids=re.findall(r'^- (FR-M\d{2}-\d{2})',frd,re.M)
qf=set(re.findall(r'QF-(?:M\d{2}-\d{2}|S\d{2}|DEL\d{2})',acceptance))
check('47 unique v1.3 FR declarations',len(frlines)==47 and len(set(frids))==47)
check('62 shared acceptance IDs: 47 FR plus 15 supplementary',len(qf)==62 and {'QF-'+x[3:] for x in frids}<=qf)
decs=set(re.findall(r'\| (DEC-\d{3}) \|',text('common/DECISIONS.md')))
check('10 confirmed decisions',decs=={f'DEC-{n:03}' for n in range(1,11)})
manifest=json.loads(text('BASELINE-MANIFEST.json'))
files=manifest['common_files']
check('seven baseline file hashes match manifest',len(files)==7 and all((root/k).is_file() and hashlib.sha256((root/k).read_bytes()).hexdigest()==v for k,v in files.items()))
check('baseline version appears in starter prompt',manifest['baseline'] in text('prompts/STARTER-PROMPT.md'))
if a.peer:
 peer=a.peer.resolve()
 check('other repo common snapshot is byte-identical',peer.is_dir() and set(p.name for p in (peer/'common').glob('*.md'))==set(Path(k).name for k in files) and all((peer/k).is_file() and (root/k).read_bytes()==(peer/k).read_bytes() for k in files))
osrepo=(root/'openspec').exists()
if osrepo:
 trace=list(csv.DictReader((root/'quality/traceability.csv').open(encoding='utf-8')))
 tasks=text('openspec/changes/build-quizflow-v1/tasks.md'); taskids=re.findall(r'^- \[[ xX]\] (\d+\.\d+)\b',tasks,re.M)
 rows=list(csv.DictReader((root/'evidence/test-results.csv').open(encoding='utf-8')))
 check('47 unique trace rows match baseline',len(trace)==47 and {x['FR'] for x in trace}==set(frids))
 check('trace tasks and acceptance cases exist',all(x['task'] in taskids and x['acceptance_test'] in qf for x in trace))
 check('trace sources include stories',all('US-' in x['source'] for x in trace))
 specs=list((root/'openspec/changes/build-quizflow-v1/specs').glob('*/spec.md'))
 check('eight capability documents exist',len(specs)==8)
 check('each FR appears in its capability spec',all((root/x['spec_file']).is_file() and x['FR'] in text(x['spec_file']) for x in trace))
 check('OpenSpec requirements have scenario headings',all('## ADDED Requirements' in x.read_text() and '#### Scenario:' in x.read_text() for x in specs))
 check('47 requirement texts preserved semantically',len(req:=json.loads(text('quality/requirements.json')))==47 and all(any(line.startswith(x['id']) and line.split('：',1)[1]==x['text'] for line in frlines) for x in req))
 expected_rows=85
else:
 trace=json.loads(text('docs/traceability.json'))['items']
 tasks=text('specs/001-quizflow/tasks.md');taskids=re.findall(r'^- \[[ xX]\] (T\d{3})\b',tasks,re.M)
 rows=list(csv.DictReader((root/'docs/evidence/results.csv').open(encoding='utf-8')))
 check('47 exact FR declarations preserved in Spec Kit spec',re.findall(r'^- (FR-M\d{2}-\d{2}.*?)$',text('specs/001-quizflow/spec.md'),re.M)==frlines)
 check('47 unique trace rows match baseline',len(trace)==47 and {x['fr'] for x in trace}==set(frids))
 check('trace tasks, test tasks and acceptance cases exist',all(x['task'] in taskids and x['test_task'] in taskids and x['test'] in qf for x in trace))
 check('trace sources include stories',all('US-' in x['source_story'] for x in trace))
 check('75 unique task IDs retained',len(taskids)==75 and len(set(taskids))==75)
 const=text('.specify/memory/constitution.md')
 check('Diagram First appendix names QuizFlow and stages','原則 VII：QuizFlow' in const and 'XX' not in const and all(x in const for x in ['Specification Phase','Artifact Generation','Planning Phase','Implementation Phase']))
 check('seven subfeature specs exist',all((root/f'specs/001-quizflow/subfeatures/SF{n:02}.md').is_file() for n in range(1,8)))
 for n in ['component','class','sequence']:
  path=root/f'diagrams/{n}.puml'; t=path.read_text() if path.exists() else ''
  check(n+' PlantUML source delimiters',t.count('@startuml')==1 and t.count('@enduml')==1,'not syntax compilation or PNG inspection')
 expected_rows=82
ids=[x['test_id'] for x in rows]
check('planned ledger IDs are unique and retain required coverage',len(ids)>=expected_rows and len(set(ids))==len(ids) and qf<=set(ids))
check('ledger uses valid status values',all(x['status'] in {'NOT_RUN','PASS','FAIL','BLOCKED'} for x in rows))
invalid=[]
for x in rows:
 if x['status'] in {'PASS','FAIL'}:
  keys=['repo_commit','actual']+(['executed_at_timezone','executor','evidence_link'] if osrepo else ['executed_at','runner','artifact_paths'])
  if not all(x[k].strip() for k in keys): invalid.append(x['test_id'])
 if x['status']=='BLOCKED' and not (x.get('issue','').strip() or x.get('actual','').strip()): invalid.append(x['test_id'])
check('executed or blocked cases have required evidence fields',not invalid,','.join(invalid))
if a.initial:
 check('initial snapshot: all product cases NOT_RUN',all(x['status']=='NOT_RUN' for x in rows))
 check('initial snapshot: implementation tasks unchecked',not re.search(r'^- \[[xX]\]',tasks,re.M))
# Historical reports may refer to their original locations; do not treat them as live links.
broken=[];count=0
for path in root.rglob('*.md'):
 if 'import-history' in path.parts:continue
 for target in re.findall(r'\[[^\]]*\]\(([^)]+)\)',path.read_text(encoding='utf-8')):
  if re.match(r'^(?:https?://|mailto:|#)',target):continue
  target=target.split('#')[0]
  if target:
   count+=1
   if not (path.parent/target).exists():broken.append((str(path.relative_to(root)),target))
check('live local Markdown links resolve',not broken,json.dumps(broken,ensure_ascii=False) if broken else f'{count} links checked')
check('common limits explicitly remain proposals','PROPOSED' in text('docs/STATUS.md') and '尚待兩組' in text('common/SHARED-LIMITS.md'))
print('NOTE: No application, workbook, database, official framework CLI, PlantUML compilation, PNG visual, browser, remote Git or submission test is performed by this script.')
print(f'SUMMARY: {sum(checks)}/{len(checks)} document checks passed.')
sys.exit(0 if all(checks) else 1)
