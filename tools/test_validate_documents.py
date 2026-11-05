#!/usr/bin/env python3
"""Exercise the document validator on temporary copies, never on application code."""
from pathlib import Path
import csv,json,re,shutil,subprocess,sys,tempfile
ROOT=Path(__file__).resolve().parents[1]
results=[]
def json_edit(root,rel,fn):
 p=root/rel;data=json.loads(p.read_text());fn(data);p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
def replace(root,rel,old,new):
 p=root/rel;s=p.read_text();assert old in s,(rel,old);p.write_text(s.replace(old,new,1))
def case(name,fn,expected,initial=False):
 with tempfile.TemporaryDirectory(prefix='qf-doc-check-') as tmp:
  target=Path(tmp)/'repo';shutil.copytree(ROOT,target)
  fn(target)
  run=subprocess.run([sys.executable,str(target/'tools/validate_documents.py')]+(['--initial'] if initial else []),text=True,capture_output=True)
  ok=run.returncode==expected
  results.append({'case':name,'expected_exit':expected,'actual_exit':run.returncode,'result':'PASS' if ok else 'FAIL'})
  print(('PASS' if ok else 'FAIL')+': '+name+f' | expected={expected}, actual={run.returncode}')
  if not ok:print(run.stdout,run.stderr)
def dependency(root,task,values):
 data=json.loads((root/'specs/feature-map.json').read_text());old=data['task_dependencies'][task];data['task_dependencies'][task]=values
 (root/'specs/feature-map.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
 for p in (root/'specs').rglob('tasks.md'):
  s=p.read_text()
  if re.search(r'^- \[[ xX]\] '+task+r'\b',s,re.M):
   s=re.sub(r'(^- \[[ xX]\] '+task+r'\b.*?)依賴：[^。]+。',lambda m:m[1]+'依賴：'+(','.join(values) or 'none')+'。',s,flags=re.M);p.write_text(s)
def add_task(root):
 def edit(data):
  data['shared_tasks'].append('T078');data['task_dependencies']['T078']=['T075']
 json_edit(root,'specs/feature-map.json',edit)
 p=root/'specs/_shared/tasks.md';p.write_text(p.read_text()+'\n- [ ] T078 後續文件補救任務。依賴：T075。\n')
def incomplete_pass(root):
 p=root/'docs/evidence/results.csv'
 with p.open() as f: reader=csv.DictReader(f);fields=reader.fieldnames;rows=list(reader)
 rows[0]['status']='PASS'
 with p.open('w') as f: writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows)
def missing_coverage(root):
 json_edit(root,'specs/feature-map.json',lambda data:data['supplementary_acceptance_tasks'].pop('QF-S01'))
def pointer(root,kind='model',extra='',wrong=False):
 rel='specs/001-activity-access/data-model.md' if kind=='model' else 'specs/001-activity-access/contracts/api-contract.md'
 target='../_shared/data-model.md' if kind=='model' else '../../_shared/contracts/api-contract.md'
 if wrong:target='../002-guided-notes/spec.md'
 p=root/rel;p.parent.mkdir(exist_ok=True)
 p.write_text('# Shared document pointer\n\n[唯一共享正文]('+target+')\n'+extra)
def new_preparation(root,stage='DOCUMENTATION',metadata=True,tag=True,dependencies=None):
 add_task(root)
 dependency(root,'T078',['T001'] if dependencies is None else dependencies)
 if tag:replace(root,'specs/_shared/tasks.md','- [ ] T078 後續文件補救任務。',f'- [ ] T078 [{stage}] 圖前術語釐清，只整理文件，不寫產品程式。')
 if metadata:json_edit(root,'specs/feature-map.json',lambda d:d.setdefault('task_stages',{}).update(T078=stage))
def relabel_original(root):
 replace(root,'specs/_shared/tasks.md','T004 [FOUNDATION]','T004 [DOCUMENTATION]')
 json_edit(root,'specs/feature-map.json',lambda d:d.setdefault('task_stages',{}).update(T004='DOCUMENTATION'))
 dependency(root,'T004',['T003'])
case('current default snapshot',lambda r:None,0)
case('current initial snapshot',lambda r:None,0,True)
case('duplicate FR owner rejected',lambda r:json_edit(r,'specs/feature-map.json',lambda d:d['features'][1]['fr_ids'].append('FR-M01-01')),1)
case('wrong FR to QF mapping rejected',lambda r:json_edit(r,'docs/traceability.json',lambda d:d['items'][0].update(test='QF-M01-02')),1)
case('duplicate task declaration rejected',lambda r:replace(r,'specs/001-activity-access/tasks.md','- [ ] T012','- [ ] T011'),1)
case('unknown dependency rejected',lambda r:dependency(r,'T001',['T999']),1)
case('task gate cycle rejected',lambda r:dependency(r,'T001',['F001_P0']),1)
case('feature cycle rejected',lambda r:json_edit(r,'specs/feature-map.json',lambda d:d['features'][0]['depends_on'].append('004-results-export')),1)
case('reverse cross-feature dependency rejected',lambda r:dependency(r,'T012',['T011','T065']),1)
case('Markdown and map drift rejected',lambda r:replace(r,'specs/_shared/tasks.md','依賴：T010。','依賴：T003。'),1)
case('supplementary QF coverage loss rejected',missing_coverage,1)
case('PASS without evidence rejected',incomplete_pass,1)
case('real task progress allowed by default',lambda r:replace(r,'specs/_shared/tasks.md','- [ ] T004','- [x] T004'),0)
case('real task progress rejected by initial only',lambda r:replace(r,'specs/_shared/tasks.md','- [ ] T004','- [X] T004'),1,True)
case('new unique mapped T078 allowed by default',add_task,0)
case('new unique mapped T078 rejected by initial only',add_task,1,True)
case('map plus Markdown T004 bypass rejected',lambda r:dependency(r,'T004',['T003']),1)
case('map plus Markdown T010 drops PNG rejected',lambda r:dependency(r,'T010',['T003','T006','T008']),1)
case('map plus Markdown feature implementation bypass rejected',lambda r:dependency(r,'T012',['T003']),1)
case('pure feature-local model pointer accepted',lambda r:pointer(r),0)
case('pure feature-local API pointer accepted',lambda r:pointer(r,'api'),0)
case('model pointer with normative body rejected',lambda r:pointer(r,extra='\n## Requirement\nAll submissions MUST use a separate clock.\n'),1)
case('API pointer with normative body rejected',lambda r:pointer(r,'api',extra='\nPOST /alternate creates a second contract.\n'),1)
case('pointer to another feature rejected',lambda r:pointer(r,wrong=True),1)
case('new pre-gate DOCUMENTATION task accepted',lambda r:new_preparation(r),0)
case('new pre-gate PREPARATION task accepted',lambda r:new_preparation(r,'PREPARATION'),0)
case('new pre-gate task needs matching map metadata',lambda r:new_preparation(r,metadata=False),1)
case('new pre-gate task needs matching Markdown tag',lambda r:new_preparation(r,tag=False),1)
case('new preparation task must retain baseline prerequisite',lambda r:new_preparation(r,dependencies=[]),1)
case('original implementation cannot relabel to bypass gates',relabel_original,1)
case('T076 preparation cannot skip T001',lambda r:dependency(r,'T076',[]),1)
case('T077 cannot bypass G2 by map plus Markdown edit',lambda r:dependency(r,'T077',['T009','T076']),1)
case('T077 cannot drop storage prerequisite',lambda r:dependency(r,'T077',['T010','T076']),1)
case('T077 cannot drop preparation prerequisite',lambda r:dependency(r,'T077',['T010','T009']),1)
def relabel_spike(root):
 replace(root,'specs/_shared/tasks.md','- [ ] T077 建立','- [ ] T077 [PREPARATION] 建立')
 json_edit(root,'specs/feature-map.json',lambda d:d['task_stages'].update(T077='PREPARATION'))
 dependency(root,'T077',['T001'])
case('T077 cannot become pre-gate preparation',relabel_spike,1)
case('T065 cannot drop F002_P0',lambda r:dependency(r,'T065',['T077']),1)
case('T065 cannot drop T077',lambda r:dependency(r,'T065',['F002_P0']),1)
case('GS-F08 cannot drop manual E2E coverage',lambda r:json_edit(r,'specs/feature-map.json',lambda d:d['supplementary_acceptance_tasks'].update({'GS-F08':['T066']})),1)
case('T076 cannot count as product GS evidence',lambda r:json_edit(r,'specs/feature-map.json',lambda d:d['supplementary_acceptance_tasks'].update({'GS-F01':['T076','T077']})),1)
def remove_case(root,case_id):
 json_edit(root,'specs/feature-map.json',lambda d:d['supplementary_acceptance_tasks'].pop(case_id))
 p=root/'docs/evidence/results.csv'
 with p.open() as f: reader=csv.DictReader(f);fields=reader.fieldnames;rows=list(reader)
 rows=[row for row in rows if row['test_id']!=case_id]
 # A mapped filler keeps row count unchanged, to exercise required-ID semantics.
 replacement={k:'' for k in fields};replacement.update(test_id='EXTRA-01',baseline='CURRENT-FRD v1.3',status='NOT_RUN')
 rows.append(replacement)
 with p.open('w') as f: writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows)
 json_edit(root,'specs/feature-map.json',lambda d:d['supplementary_acceptance_tasks'].update({'EXTRA-01':['T077']}))
case('GS case cannot disappear by coordinated ledger/map edits',lambda r:remove_case(r,'GS-F07'),1)
case('original SK case cannot disappear by coordinated ledger/map edits',lambda r:remove_case(r,'SK-URL01'),1)
case('original non-preparation label cannot be changed',lambda r:replace(r,'specs/_shared/tasks.md','T071 [MANUAL]','T071 [FOUNDATION]'),1)

case('source fingerprint cannot omit answer original values',lambda r:replace(r,'specs/_shared/data-model.md','SOURCE_FINGERPRINT：來源canonical fingerprint包含全部tabs所有格的值／型別／公式，包括所有答案目標格的原值；不以mapping targets遮罩排除任何來源格。','SOURCE_FINGERPRINT：來源canonical fingerprint只包含非目標格值，排除答案目標原值。'),1)
case('source fingerprint cannot omit cell types and formulas',lambda r:replace(r,'specs/_shared/data-model.md','SOURCE_FINGERPRINT：來源canonical fingerprint包含全部tabs所有格的值／型別／公式','SOURCE_FINGERPRINT：來源canonical fingerprint包含全部tabs所有格的值'),1)
case('completed comparison cannot exempt all mapped targets',lambda r:replace(r,'specs/_shared/data-model.md','COMPLETED_DIFF：完成版比較只豁免本次真正有winner且實際寫入的cells；未作答格不豁免且須與snapshot一致，不得豁免所有mapping targets。','COMPLETED_DIFF：完成版比較豁免所有mapping targets，包括未作答格。'),1)
case('human GS acceptance cannot become each export runtime gate',lambda r:replace(r,'specs/_shared/data-model.md','RUNTIME_VERIFIED：每次匯出COMPLETE／verified由機器讀回核對決定；GS-F04／GS-F08人工驗收另行記錄，不是每次匯出runtime人工gate。','RUNTIME_VERIFIED：每次匯出COMPLETE／verified必須等待GS-F04人工驗收，作為runtime gate。'),1)
print(f'SUMMARY: {sum(x["result"]=="PASS" for x in results)}/{len(results)} validator regression cases passed.')
sys.exit(0 if all(x['result']=='PASS' for x in results) else 1)
