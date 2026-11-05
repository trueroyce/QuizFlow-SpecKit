#!/usr/bin/env python3
"""Read-only QuizFlow document checks, not product or official framework validation.
Default permits real work progress. --initial validates the current revised
unimplemented snapshot (SHEETS-FEASIBILITY-r1), not a hard-coded 75-task past state.
"""
from pathlib import Path
import argparse, csv, hashlib, json, re, sys
from datetime import datetime
from urllib.parse import urlparse
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--initial',action='store_true',help='Require the current revised unimplemented snapshot: original T001-T075 plus T076/T077, all unchecked and all cases NOT_RUN; do not use after implementation begins.')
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
required_common={f'common/{name}.md' for name in ['ACCEPTANCE','BASELINE','CURRENT-FRD','DECISIONS','OPEN-GAPS','SHARED-LIMITS','SOURCE-INDEX','SHEETS-FEASIBILITY']}
check('required common files and exact manifest hashes match',required_common<=set(files) and set(files)=={k.relative_to(root).as_posix() for k in (root/'common').glob('*.md')} and all((root/k).is_file() and hashlib.sha256((root/k).read_bytes()).hexdigest()==v for k,v in files.items()))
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
 check('OpenSpec implementation gate permits later explicit instruction','until an explicit implementation instruction is received' in text('openspec/config.yaml') and 'do not implement, create repositories' not in text('openspec/config.yaml'))
 expected_rows=85
else:
 trace=json.loads(text('docs/traceability.json'))['items']
 fmap=json.loads(text('specs/feature-map.json')); features=fmap['features']; featureids=[f['id'] for f in features]
 required_features={'001-activity-access','002-guided-notes','003-live-quiz','004-results-export'}
 check('four baseline feature folders retained with unique IDs',required_features<=set(featureids) and len(featureids)==len(set(featureids)))
 check('each feature owns spec plan and tasks',all(all((root/f"specs/{f['id']}/{name}.md").is_file() for name in ['spec','plan','tasks']) for f in features))
 taskfiles=[f"specs/{f['id']}/tasks.md" for f in features]+['specs/_shared/tasks.md']
 tasks='\n'.join(text(k) for k in taskfiles);taskids=re.findall(r'^- \[[ xX]\] (T\d{3})\b',tasks,re.M)
 taskowner={};taskfile={};declareddeps={}
 for f in features+[{'id':'_shared','task_ids':fmap['shared_tasks']}]:
  rel=f"specs/{f['id']}/tasks.md"; body=text(rel)
  actual=re.findall(r'^- \[[ xX]\] (T\d{3})\b',body,re.M)
  check(f"{f['id']} task ownership matches declarations",actual==f['task_ids'])
  for t in actual:taskowner[t]=f['id'];taskfile[t]=rel
  for line in body.splitlines():
   match=re.match(r'^- \[[ xX]\] (T\d{3})\b.*?依賴：([^。]+)。',line)
   if match:declareddeps[match[1]]=[] if match[2]=='none' else match[2].split(',')
 rows=list(csv.DictReader((root/'docs/evidence/results.csv').open(encoding='utf-8')))
 owned=[fr for f in features for fr in f['fr_ids']]
 check('47 FR have exactly one feature owner',len(owned)==47 and len(set(owned))==47 and set(owned)==set(frids))
 check('feature spec FR scope matches machine mapping',all(re.findall(r'^- (FR-M\d{2}-\d{2})$',text(f"specs/{f['id']}/spec.md"),re.M)==f['fr_ids'] for f in features))
 check('canonical FR body stays only in common, no copied feature body',all(not re.search(r'^- FR-M\d{2}-\d{2}(?: \[P[01]\])?：',text(f"specs/{f['id']}/spec.md"),re.M) for f in features))
 check('47 unique trace rows match baseline',len(trace)==47 and {x['fr'] for x in trace}==set(frids))
 owners={fr:f['id'] for f in features for fr in f['fr_ids']}
 check('trace FR feature implementation task and paths agree',all(x.get('feature')==owners.get(x['fr'])==taskowner.get(x['task']) and x.get('spec_file')==f"specs/{x.get('feature')}/spec.md" and x.get('tasks_file')==taskfile.get(x['task']) for x in trace))
 check('trace tasks test tasks and QF IDs exist',all(x['task'] in taskids and x['test_task'] in taskids and x['test']=='QF-'+x['fr'][3:] and x['test'] in qf for x in trace))
 check('trace sources include stories',all('US-' in x['source_story'] for x in trace))
 check('original 75 task IDs retained and all task IDs unique',{f'T{n:03}' for n in range(1,76)}<=set(taskids) and len(set(taskids))==len(taskids))
 revised_tasks={f'T{n:03}' for n in range(1,78)}
 check('Sheets revision retains original and new task IDs',revised_tasks<=set(taskids) and fmap.get('revision')=='SHEETS-FEASIBILITY-r1')
 original_task_labels={'T001': 'FOUNDATION', 'T002': 'FOUNDATION', 'T003': 'FOUNDATION', 'T004': 'FOUNDATION', 'T005': 'FOUNDATION', 'T006': 'FOUNDATION', 'T007': 'FOUNDATION', 'T008': 'FOUNDATION', 'T009': 'FOUNDATION', 'T010': 'FOUNDATION', 'T011': None, 'T012': 'P0（含FR內明示P1條件時另測）', 'T013': 'P0（含FR內明示P1條件時另測）', 'T014': 'P0（含FR內明示P1條件時另測）', 'T015': 'P0（含FR內明示P1條件時另測）', 'T016': 'P0（含FR內明示P1條件時另測）', 'T017': 'P0（含FR內明示P1條件時另測）', 'T018': 'P0（含FR內明示P1條件時另測）', 'T019': 'P0（含FR內明示P1條件時另測）', 'T020': None, 'T021': 'P0（含FR內明示P1條件時另測）', 'T022': 'P0（含FR內明示P1條件時另測）', 'T023': 'P0（含FR內明示P1條件時另測）', 'T024': 'P0（含FR內明示P1條件時另測）', 'T025': 'P0（含FR內明示P1條件時另測）', 'T026': 'P0（含FR內明示P1條件時另測）', 'T027': 'P0（含FR內明示P1條件時另測）', 'T028': 'P0（含FR內明示P1條件時另測）', 'T029': 'P0（含FR內明示P1條件時另測）', 'T030': 'P0（含FR內明示P1條件時另測）', 'T031': None, 'T032': 'P0（含FR內明示P1條件時另測）', 'T033': 'P0（含FR內明示P1條件時另測）', 'T034': 'P1', 'T035': 'P0（含FR內明示P1條件時另測）', 'T036': 'P0（含FR內明示P1條件時另測）', 'T037': 'P0（含FR內明示P1條件時另測）', 'T038': 'P0（含FR內明示P1條件時另測）', 'T039': None, 'T040': 'P0（含FR內明示P1條件時另測）', 'T041': 'P0（含FR內明示P1條件時另測）', 'T042': 'P0（含FR內明示P1條件時另測）', 'T043': 'P0（含FR內明示P1條件時另測）', 'T044': 'P0（含FR內明示P1條件時另測）', 'T045': None, 'T046': 'P0（含FR內明示P1條件時另測）', 'T047': 'P0（含FR內明示P1條件時另測）', 'T048': 'P0（含FR內明示P1條件時另測）', 'T049': 'P0（含FR內明示P1條件時另測）', 'T050': 'P0（含FR內明示P1條件時另測）', 'T051': None, 'T052': 'P0（含FR內明示P1條件時另測）', 'T053': 'P0（含FR內明示P1條件時另測）', 'T054': 'P0（含FR內明示P1條件時另測）', 'T055': 'P0（含FR內明示P1條件時另測）', 'T056': 'P0（含FR內明示P1條件時另測）', 'T057': None, 'T058': 'P0（含FR內明示P1條件時另測）', 'T059': 'P0（含FR內明示P1條件時另測）', 'T060': 'P0（含FR內明示P1條件時另測）', 'T061': 'P0（含FR內明示P1條件時另測）', 'T062': 'P1', 'T063': 'P1', 'T064': 'P1', 'T065': None, 'T066': 'P1', 'T067': 'SECURITY', 'T068': 'RACE', 'T069': 'RECOVERY', 'T070': 'LIMITS', 'T071': 'MANUAL', 'T072': 'DIAGRAM', 'T073': 'PARITY', 'T074': 'DELIVERY', 'T075': 'RELEASE'}
 actual_task_labels={m.group(1):m.group(2) for m in re.finditer(r'^- \[[ xX]\] (T\d{3})(?: \[([^\]]+)\])?',tasks,re.M)}
 check('original T001-T075 labels preserve their semantic stage',all(actual_task_labels.get(t)==label for t,label in original_task_labels.items()))
 # No hidden second task body outside the declared task documents.
 extra=[]
 for file in (root/'specs').rglob('*.md'):
  if file.relative_to(root).as_posix() not in taskfiles and re.search(r'^- \[[ xX]\] T\d{3}\b',file.read_text(),re.M):extra.append(str(file.relative_to(root)))
 check('task bodies have one authoritative location',not extra,','.join(extra))
 deps=fmap['task_dependencies']; gates=fmap['gates'];nodes=set(taskids)|set(gates)
 check('every task dependency is declared and matches Markdown',set(deps)==set(taskids) and deps==declareddeps)
 check('all dependency and gate references exist',not(set(taskids)&set(gates)) and all(len(v)==len(set(v)) and set(v)<=nodes for v in deps.values()) and all(v and len(v)==len(set(v)) and set(v)<=set(taskids) for v in gates.values()))
 def acyclic(graph):
  visiting=set();done=set()
  def visit(n):
   if n in visiting:return False
   if n in done:return True
   if n not in graph:return False
   visiting.add(n)
   if not all(visit(d) for d in graph[n]):return False
   visiting.remove(n);done.add(n);return True
  return all(visit(n) for n in graph)
 graph={**deps,**gates}
 check('expanded task and milestone dependency graph is acyclic',acyclic(graph))
 fg={f['id']:f['depends_on'] for f in features}
 check('feature production integration graph is valid and acyclic',all(set(v)<=set(featureids) for v in fg.values()) and acyclic(fg))
 def prior(f):
  found=set();todo=list(fg.get(f,[]))
  while todo:
   x=todo.pop()
   if x in found:continue
   found.add(x);todo.extend(fg.get(x,[]))
  return found
 def task_prereqs(t):
  found=set();todo=list(graph.get(t,[]))
  while todo:
   x=todo.pop()
   if x in found:continue
   found.add(x);todo.extend(graph.get(x,[]))
  return found
 # The dependency map is editable data, not authority to remove the class gates.
 # Keep these semantic requirements outside feature-map.json so coordinated edits
 # to the map and Markdown cannot silently bypass Diagram First or plan review.
 preparation_tasks={'T001','T002','T003','T006','T008','T010'}
 planning_prerequisites={'T001','T002','T003','T006','T008'}
 check('T010 preserves baseline PNG tool fixture and limit prerequisites',planning_prerequisites<=task_prereqs('T010'))
 # Original task semantics are fixed: a new tag cannot exempt an existing
 # implementation ID. New shared document/preparation tasks can explicitly opt
 # out of product gates, but must agree in map and Markdown and depend on T001.
 original_tasks={f'T{n:03}' for n in range(1,76)}
 stage_metadata=fmap.get('task_stages',{})
 stage_tags={m.group(1):m.group(2) for m in re.finditer(r'^- \[[ xX]\] (T\d{3}) \[(PREPARATION|DOCUMENTATION)\]',tasks,re.M)}
 fr_execution_tasks={x[k] for x in trace for k in ['task','test_task']}
 valid_preparation={t for t,stage in stage_metadata.items() if t in taskids and t not in original_tasks and stage in {'PREPARATION','DOCUMENTATION'} and stage_tags.get(t)==stage and taskowner.get(t)=='_shared' and t not in fr_execution_tasks and 'T001' in task_prereqs(t)}
 check('new preparation tasks are explicit while original execution IDs cannot be relabeled',stage_metadata==stage_tags and set(stage_metadata)==valid_preparation)
 check('T076 remains shared document/read-only preparation, not product evidence',taskowner.get('T076')=='_shared' and stage_metadata.get('T076')=='PREPARATION' and deps.get('T076')==['T001'] and not any('T076' in ts for ts in fmap['supplementary_acceptance_tasks'].values()))
 check('T077 remains shared execution behind T010 T009 T076',taskowner.get('T077')=='_shared' and {'T010','T009','T076'}<=set(deps.get('T077',[])) and 'T077' not in stage_metadata and 'T077' not in stage_tags)
 check('T065 keeps feature 002 and F002_P0 plus Sheets spike prerequisite',taskowner.get('T065')=='002-guided-notes' and {'F002_P0','T077'}<=set(deps.get('T065',[])))
 check('GS-F08 retains both real integration and manual E2E task coverage',{'T066','T071'}<=set(fmap['supplementary_acceptance_tasks'].get('GS-F08',[])) and all(any(re.match(r'^- \[ \] '+t+r'\b|^- \[[xX]\] '+t+r'\b',line) and 'GS-F08' in line for line in text('specs/_shared/tasks.md').splitlines()) for t in ['T066','T071']))

 phase_bypasses={t:sorted((planning_prerequisites|{'T010'})-task_prereqs(t)) for t in set(taskids)-preparation_tasks-valid_preparation if not (planning_prerequisites|{'T010'})<=task_prereqs(t)}
 check('implementation and downstream tasks retain Diagram First and G2 ancestry',not phase_bypasses,json.dumps(phase_bypasses,sort_keys=True))
 incompatible=[]
 for t,owner in taskowner.items():
  if owner=='_shared':continue
  allowed=prior(owner)|{owner,'_shared'}
  for d in task_prereqs(t):
   if d in taskowner and taskowner[d] not in allowed:incompatible.append(f'{t}->{d}')
 check('cross-feature task dependencies respect feature order',not incompatible,','.join(incompatible))
 check('cross-feature test task ownership is explicit and valid',all(taskowner.get(x['test_task']) in prior(x['feature'])|{x['feature'],'_shared'} for x in trace))
 check('FR implementation tasks retain their exact FR and QF references',all(any(re.match(r'^- \[[ xX]\] '+x['task']+r'\b',line) and x['fr'] in line and x['test'] in line for line in text(x['tasks_file']).splitlines()) for x in trace))
 if a.initial:
  check('revised unimplemented snapshot has exactly its 77 task IDs and four features',set(taskids)==revised_tasks and len(taskids)==len(revised_tasks) and len(features)==4)
  check('p22 scripts templates honestly remain uninitialized',not(root/'.specify/scripts').exists() and not(root/'.specify/templates').exists() and '尚未初始化' in text('README.md'))
 const=text('.specify/memory/constitution.md')
 check('Diagram First appendix names QuizFlow and stages','原則 VII：QuizFlow' in const and 'XX' not in const and all(x in const for x in ['Specification Phase','Artifact Generation','Planning Phase','Implementation Phase']))
 for n in ['component','class','sequence']:
  path=root/f'diagrams/{n}.puml'; t=path.read_text() if path.exists() else ''
  check(n+' PlantUML source delimiters',t.count('@startuml')==1 and t.count('@enduml')==1,'not syntax compilation or PNG inspection')
 status_docs=[text('docs/manual-acceptance.md'),text('docs/diagram-code-review.md')]+[text(f"specs/{f['id']}/spec.md") for f in features]
 check('acceptance docs use the four ledger statuses',all('NOT_IMPLEMENTED' not in d and 'NOT_RUN' in d and 'BLOCKED' in d for d in status_docs))
 check('plan aligns T003 inventory and T004 lockfiles','T003盤點並提案Python/JS/DB版本' in text('specs/_shared/plan.md') and 'T004在G2核准後依實際安裝版本產生lockfiles' in text('specs/_shared/plan.md') and bool(re.search(r'^- \[[ xX]\] T004 .*lockfiles',tasks,re.M)))
 check('obsolete monolithic feature tree removed',not(root/'specs/001-quizflow').exists())
 def pure_shared_pointer(path,canonical):
  # Only a title and one relative Markdown link are allowed. Any other body,
  # including copied requirements after a valid link, is a second source.
  lines=[line.strip() for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]
  if len(lines)!=2 or not re.fullmatch(r'# [^\r\n]+',lines[0]):return False
  match=re.fullmatch(r'\[[^\]\r\n]+\]\(([^)\s]+)\)',lines[1])
  if not match:return False
  parsed=urlparse(match[1])
  if parsed.scheme or parsed.netloc or parsed.query or parsed.fragment or Path(parsed.path).is_absolute():return False
  return (path.parent/parsed.path).resolve()==canonical.resolve()
 shared_docs_ok=True;bad_shared_docs=[]
 for name,rel in [('data-model.md','specs/_shared/data-model.md'),('api-contract.md','specs/_shared/contracts/api-contract.md')]:
  canonical=root/rel
  if not canonical.is_file():shared_docs_ok=False;bad_shared_docs.append(rel+' missing');continue
  allowed={root/f"specs/{f['id']}/"/('contracts/'+name if name=='api-contract.md' else name) for f in features}
  for path in (root/'specs').rglob(name):
   if path==canonical:continue
   if path not in allowed or not pure_shared_pointer(path,canonical):
    shared_docs_ok=False;bad_shared_docs.append(str(path.relative_to(root)))
 check('single canonical model and API body, optional feature files are pure pointers',shared_docs_ok,','.join(bad_shared_docs))
 # Static invariant clauses only: they reject known document regressions, not runtime bugs.
 integrity_model=text('specs/_shared/data-model.md')
 check('source fingerprint contract includes every answer-target original value type and formula','SOURCE_FINGERPRINT：來源canonical fingerprint包含全部tabs所有格的值／型別／公式，包括所有答案目標格的原值；不以mapping targets遮罩排除任何來源格。' in integrity_model)
 check('completed comparison exempts only actual written winner cells and protects unanswered targets','COMPLETED_DIFF：完成版比較只豁免本次真正有winner且實際寫入的cells；未作答格不豁免且須與snapshot一致，不得豁免所有mapping targets。' in integrity_model)
 check('runtime machine verification stays separate from GS-F04 GS-F08 human acceptance','RUNTIME_VERIFIED：每次匯出COMPLETE／verified由機器讀回核對決定；GS-F04／GS-F08人工驗收另行記錄，不是每次匯出runtime人工gate。' in integrity_model)

 supplementary=fmap['supplementary_acceptance_tasks']
 check('all ledger cases map to existing tasks',set(supplementary)|{x['test'] for x in trace}=={r['test_id'] for r in rows} and not(set(supplementary)&{x['test'] for x in trace}) and all(ts and set(ts)<=set(taskids) for ts in supplementary.values()))
 required_sk={'SK-AUTH01','SK-PRIV01','SK-RACE01','SK-RACE02','SK-RACE03','SK-IDEM01','SK-FMT01','SK-URL01','SK-URL02','SK-URL03','SK-REC01','SK-REC02','SK-REC03','SK-FAIL01','SK-FAIL02','SK-FAIL03','SK-FAIL04','SK-FAIL05','SK-UX01','SK-PERF01'}
 required_gs={f'GS-F{n:02}' for n in range(1,9)}
 check('original SK cases and all eight GS cases remain in ledger and task mapping',required_sk|required_gs<=set(supplementary) and required_sk|required_gs<={r['test_id'] for r in rows})
 expected_rows=90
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
 if {'node_modules','.venv','venv'}&set(path.relative_to(root).parts):continue
 for target in re.findall(r'\[[^\]]*\]\(([^)]+)\)',path.read_text(encoding='utf-8')):
  if re.match(r'^(?:https?://|mailto:|#)',target):continue
  target=target.split('#')[0]
  if target:
   count+=1
   if not (path.parent/target).exists():broken.append((str(path.relative_to(root)),target))
check('live local Markdown links resolve',not broken,json.dumps(broken,ensure_ascii=False) if broken else f'{count} links checked')
# Shared limits may advance after real joint approval; do not freeze draft wording.
limits=text('common/SHARED-LIMITS.md')
match=re.search(r'^- 共同限制：(PROPOSED|APPROVED)(?:[，。\s]|$)',text('docs/STATUS.md'),re.M)
limits_status=match.group(1) if match else None
check('shared limits use a supported status',limits_status in {'PROPOSED','APPROVED'})
def has_approval_record():
 if 'APPROVED' not in limits:return False
 for line in limits.splitlines():
  if not line.startswith('|'):continue
  cells=[c.strip() for c in line.strip('|').split('|')]
  if len(cells)!=5 or any(not c for c in cells):continue
  if any(re.search(r'未指派|未確認|待核|未核|草案|^-+$',c) for c in cells[:4]):continue
  try:
   stamp=datetime.fromisoformat(cells[3].replace('Z','+00:00'))
   if stamp.tzinfo is None:continue
  except ValueError:continue
  links=re.findall(r'\[[^\]]+\]\(([^)]+)\)',cells[4])
  for link in links:
   parsed=urlparse(link)
   if parsed.scheme=='https' and parsed.netloc:return True
   if not parsed.scheme and (root/'common'/link.split('#')[0]).is_file():return True
 return False
check('approved limits include joint review metadata and evidence link',limits_status!='APPROVED' or has_approval_record(),'document fields only; human review must verify evidence authenticity')
if a.initial:
 check('initial snapshot: shared limits remain proposed',limits_status=='PROPOSED' and '尚待兩組' in limits)
print('NOTE: No application, workbook, database, official framework CLI, PlantUML compilation, PNG visual, browser, remote Git or submission test is performed by this script.')
print(f'SUMMARY: {sum(checks)}/{len(checks)} document checks passed.')
sys.exit(0 if all(checks) else 1)
