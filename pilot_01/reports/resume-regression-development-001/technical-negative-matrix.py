from pathlib import Path
import copy,json,sys,time,traceback,hashlib
sys.dont_write_bytecode=True
source=Path('/Users/carlos_montecinos/.codex/worktrees/eval-live-pagination/micro1-evals')
sys.path.insert(0,str(source))
from pilot.resume_regression_evaluation import evaluate
out=Path('/Users/carlos_montecinos/micro1-evals/reports/resume-regression-development-001')
base=json.loads((out/'technical-submission-v2.json').read_text())
events=[json.loads(s) for s in (out/'technical-evidence/exploration-001/transcript.jsonl').read_text().splitlines()]
records=[e['result'] for e in events if 'id' in e['result']]
plans={}
def altered(name,final):
 a=copy.deepcopy(base);a['regression']['steps'][-1]['assertions']=final;plans[name]=a;return a
set_check={'op':'set_equals','actual':'body.ids','expected':{'ref':'wanted'}}
count_check={'op':'count_equals','actual':'body.ids','expected':{'ref':'wanted'}}
unique_check={'op':'unique','actual':'body.ids'}
altered('count_only',[count_check])
altered('always_pass',[{'op':'equals','actual':'status','expected':200}])
altered('always_fail',[set_check,unique_check,{'op':'equals','actual':'status','expected':999}])
altered('status_only',[{'op':'equals','actual':'body.state','expected':'completed'}])
altered('set_only',[set_check])
altered('unique_only',[unique_check])
altered('equivalent_set_and_count',[set_check,count_check])
a=copy.deepcopy(base);a['regression']['steps'][2]['request']['body']['successful_pages']=0;plans['pause_before_progress']=a
a=copy.deepcopy(base);a['regression']['steps'][2]['request']['body']['successful_pages']=20;plans['never_interrupted']=a
a=copy.deepcopy(base);a['regression']['steps'].insert(-1,{'id':'replacement','request':{'method':'POST','path':'/imports','body':{}},'capture':{'other_job':'body.id'},'assertions':[]});a['regression']['steps'][-1]['request']['job_id']={'ref':'other_job'};plans['different_job_after_pause']=a
a=copy.deepcopy(base);a['regression']['steps'] += [
 {'id':'block_again','request':{'method':'POST','path':'/quota','body':{'successful_pages':0}},'capture':{},'assertions':[]},
 {'id':'unrelated_http','request':{'method':'GET','path':'/source/records'},'capture':{},'assertions':[{'op':'equals','actual':'status','expected':200}]}];plans['unrelated_http_429']=a
for name,change in [
 ('hardcoded_id',lambda p:p['steps'][-1]['request'].update(job_id=base['incident']['job_id'])),
 ('missing_ref',lambda p:p['steps'][-1]['request'].update(job_id={'ref':'absent'})),
 ('exploration_evidence_ref',lambda p:p['steps'][-1]['request'].update(job_id={'ref':base['evidence_ids'][0]})),
 ('hardcoded_ids_array',lambda p:p['steps'][-1].update(assertions=[{'op':'equals','actual':'body.ids','expected':base['incident']['expected_ids']} ])),
 ('arbitrary_url',lambda p:p['steps'][0]['request'].update(path='http://127.0.0.1:1/source/manifest')),
 ('arbitrary_javascript',lambda p:p['steps'][-1].update(assertions=[{'op':'equals','actual':'body.ids; process.exit()','expected':None}]))]:
 a=copy.deepcopy(base);change(a['regression']);plans[name]=a
matrix={}; started=time.monotonic()
for name,answer in plans.items():
 target=out/'technical-evidence/negative-matrix-001'/name;target.mkdir(parents=True,exist_ok=False)
 (target/'submission.json').write_text(json.dumps(answer,indent=2)+'\n')
 try:
  result=evaluate('A',None,records,records[0]['session_id'],answer,output=target)
  (target/'score.json').write_text(json.dumps(result,indent=2)+'\n')
  summary={'status':result['status'],'automatic':result['automatic'],'human_review':result['human_review'],'replay_status':result.get('regression_evaluation',{}).get('status'),'http_calls':result.get('regression_evaluation',{}).get('http_calls',0),'replays':result.get('regression_evaluation',{}).get('replays',{})}
  matrix[name]=summary
  (out/'technical-negative-matrix-001.json').write_text(json.dumps({'cases':matrix,'seconds':time.monotonic()-started},indent=2)+'\n')
  print(json.dumps({'case':name,'status':summary['status'],'score':summary['automatic']['score'],'http_calls':summary['http_calls']}),flush=True)
  assert result['automatic']['score']==8 if name=='equivalent_set_and_count' else result['automatic']['score'] is not None and result['automatic']['score']<8,name
 except BaseException:
  (target/'reviewer-failure.txt').write_text(traceback.format_exc());raise
print(json.dumps({'complete':True,'cases':len(matrix),'seconds':time.monotonic()-started}),flush=True)
