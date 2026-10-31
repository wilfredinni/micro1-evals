from pathlib import Path
from collections import Counter
import copy,json,sys,time,hashlib,traceback,datetime
sys.dont_write_bytecode=True
SRC=Path('/Users/carlos_montecinos/.codex/worktrees/eval-live-pagination/micro1-evals')
sys.path.insert(0,str(SRC))
from pilot.resume_regression import _serve_case,serve_resume_regression,ResumeRegressionSession,http_json
from pilot.resume_regression_plan import run_plan
from pilot.resume_regression_evaluation import evaluate
OUT=Path('/Users/carlos_montecinos/micro1-evals/reports/resume-regression-development-001')
TARGET=OUT/'technical-evidence/final-smoke-001';TARGET.mkdir(parents=True,exist_ok=False)
files=['pilot/resume_regression.py','pilot/resume_regression_plan.py','pilot/resume_regression_evaluation.py','pilot/session.py','public/resume_regression.json']
hashes=lambda:{p:hashlib.sha256((SRC/p).read_bytes()).hexdigest() for p in files}
start_hashes=hashes();(TARGET/'source-hashes-start.json').write_text(json.dumps(start_hashes,indent=2)+'\n')
base=json.loads((OUT/'technical-submission-v2.json').read_text())
events=[json.loads(s) for s in (OUT/'technical-evidence/exploration-001/transcript.jsonl').read_text().splitlines()]
records=[e['result'] for e in events if 'id' in e['result']]
summary={'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scores':{},'baselines':{},'deadline':{}}
def save(): (OUT/'technical-final-smoke-001.json').write_text(json.dumps(summary,indent=2)+'\n')
variants={'original':copy.deepcopy(base),'expected_source_429':copy.deepcopy(base),'unrelated_source_429':copy.deepcopy(base),'set_and_imported_count':copy.deepcopy(base)}
for name in ('expected_source_429','unrelated_source_429'):
 variants[name]['regression']['steps'] += [
 {'id':'block_again','request':{'method':'POST','path':'/quota','body':{'successful_pages':0}},'capture':{},'assertions':[]},
 {'id':'check_quota','request':{'method':'GET','path':'/source/records'},'capture':{},'assertions':[{'op':'equals','actual':'status','expected':429 if name=='expected_source_429' else 200}]}]
p=variants['set_and_imported_count']['regression'];p['steps'][0]['capture']['wanted_count']='body.total_count';p['steps'][-1]['assertions']=[{'op':'set_equals','actual':'body.ids','expected':{'ref':'wanted'}},{'op':'equals','actual':'body.imported_count','expected':{'ref':'wanted_count'}}]
try:
 for name,answer in variants.items():
  path=TARGET/name;path.mkdir()
  (path/'submission.json').write_text(json.dumps(answer,indent=2)+'\n')
  result=evaluate('A',None,records,records[0]['session_id'],answer,output=path)
  (path/'score.json').write_text(json.dumps(result,indent=2)+'\n')
  summary['scores'][name]={'status':result['status'],'automatic':result['automatic'],'human_review':result['human_review'],'http_calls':result['regression_evaluation']['http_calls']}
  assert result['automatic']['score']==8 if name!='unrelated_source_429' else result['automatic']['score']<8
  save();print(json.dumps({'score_case':name,**summary['scores'][name]}),flush=True)
 baseline={'version':1,'steps':copy.deepcopy(base['regression']['steps'][:2])+[copy.deepcopy(base['regression']['steps'][-1])]}
 for impl in ('buggy','fixed'):
  for dataset in ('base','remapped'):
   with _serve_case(impl,dataset) as (url,state):
    report=run_plan(baseline,url,TARGET/f'normal-{impl}-{dataset}')
    assert report['status']=='passed' and report['http_calls']==3
    calls=state['agent_http'];body=calls[-1]['response'];assert body['state']=='completed'
    assert body['ids']==[x['id'] for x in state['rows']] and len(body['ids'])==len(set(body['ids']))
    assert all('cursor=' in r['path'] for r in body['requests'][1:])
    (TARGET/f'normal-{impl}-{dataset}'/'http.json').write_text(json.dumps({'agent':calls,'upstream':state['upstream_http']},indent=2)+'\n')
    summary['baselines'][f'{impl}-{dataset}']={'passed':True,'http_calls':3,'ids':body['ids']}
 save()
 with _serve_case() as (url,state):
  failure=run_plan(base['regression'],url,TARGET/'missing-noodle',noodle='/definitely-not-present/noodle')
  assert failure['status']=='infrastructure_error' and not state['agent_http']
  summary['missing_noodle']={'status':failure['status'],'http_calls':len(state['agent_http'])};save()
 with serve_resume_regression('A') as url:
  session=ResumeRegressionSession('A',url,TARGET/'deadline-session',task=json.loads((SRC/'public/resume_regression.json').read_text()))
  session.adapter.deadline=time.monotonic()+120
  captured={};observed=[]
  for step in base['regression']['steps']:
   request=copy.deepcopy(step['request'])
   for key in ('job_id','cursor'):
    if key in request: request[key]=captured[request[key]['ref']]
   r=session.dispatch('run_request',request);assert 'error' not in r;observed.append(r)
   for key,expr in step['capture'].items():
    value=r['response']['status'] if expr=='status' else r['response']['body']
    if expr!='status':
     for component in expr.split('.')[1:]:value=value[component]
    captured[key]=value
  actual=observed[-1]['response']['body']['ids'];expected=captured['wanted'];counts=Counter(actual)
  answer=copy.deepcopy(base);answer['evidence_ids']=[r['id'] for r in observed];answer['incident']={'job_id':captured['job'],'expected_ids':expected,'actual_ids':actual,'missing_ids':[x for x in expected if x not in actual],'duplicate_ids':[x for x,n in counts.items() if n>1]}
  acknowledgement=session.dispatch('submit_result',answer)
  assert acknowledgement=={'accepted':True} and not (session.output/'regression-replays').exists()
  session.adapter.deadline=time.monotonic()-1
  final=session.finish()
  metadata=json.loads((session.output/'metadata.json').read_text())
  assert final['automatic']['score']==8 and final['human_review']['status']=='pending'
  assert metadata['duration_seconds']==metadata['exploration_duration_seconds']<metadata['session_including_evaluation_seconds']
  assert session.adapter.attempts==6 and final['regression_evaluation']['http_calls']==42
  _,_,after=http_json(url,'GET',f"/imports/{captured['job']}")
  assert after['ids']==actual and after['state']=='failed'
  (TARGET/'deadline-session/post-evaluation-original-job.json').write_text(json.dumps(after,indent=2)+'\n')
  summary['deadline']={'acknowledgement':acknowledgement,'replays_present_before_finish':False,'expired_deadline_forced_after_submit':True,'actual_120_second_wait_performed':False,'exploration_http':6,'replay_http':42,'exploration_seconds':metadata['exploration_duration_seconds'],'session_seconds':metadata['session_including_evaluation_seconds'],'automatic_score':final['automatic']['score'],'original_job_still_failed':True,'post_evaluation_readback_http':1};save()
 end_hashes=hashes();(TARGET/'source-hashes-end.json').write_text(json.dumps(end_hashes,indent=2)+'\n');summary['sources_unchanged_during_run']=start_hashes==end_hashes;save();assert start_hashes==end_hashes
 print(json.dumps({'complete':True,'sources_unchanged':True,'deadline':summary['deadline']}),flush=True)
except BaseException:
 (TARGET/'reviewer-failure.txt').write_text(traceback.format_exc());save();raise
