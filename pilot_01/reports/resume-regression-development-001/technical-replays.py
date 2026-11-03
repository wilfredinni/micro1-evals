from pathlib import Path
import copy,json,sys,time,hashlib,traceback
sys.dont_write_bytecode=True
SOURCE=Path('/Users/carlos_montecinos/.codex/worktrees/eval-live-pagination/micro1-evals')
sys.path.insert(0,str(SOURCE))
from pilot.resume_regression_evaluation import replay_regression,evaluate
from pilot.resume_regression_plan import run_plan,validate_plan
from pilot.resume_regression import _serve_case
from pilot.adapter import ToolError
OUT=Path('/Users/carlos_montecinos/micro1-evals/reports/resume-regression-development-001')
base=json.loads((OUT/'technical-reference-plan-v1.json').read_text())
mode=sys.argv[1]
name=sys.argv[2]
target=OUT/'technical-evidence'/name
if mode=='capture_error':
 plan={'version':1,'steps':[
  {'id':'lock','request':{'method':'POST','path':'/quota','body':{'successful_pages':0}},'capture':{},'assertions':[]},
  {'id':'source','request':{'method':'GET','path':'/source/records'},'capture':{'cursor':'body.next_cursor'},'assertions':[]},
  {'id':'continue','request':{'method':'GET','path':'/source/records','cursor':{'ref':'cursor'}},'capture':{},'assertions':[]}]}
 with _serve_case() as (url,state):
  result=run_plan(plan,url,target)
  (target/'http.json').write_text(json.dumps(state['agent_http'],indent=2)+'\n')
 print(json.dumps({'status':result['status'],'reason':result.get('reason'),'actual_http':len(state['agent_http']),'reported_http':result['http_calls']}))
elif mode=='reference':
 result=replay_regression(base,target)
 print(json.dumps({'status':result['status'],'http_calls':result['http_calls'],'seconds':result['duration_seconds'],'cases':{k:{'status':v['status'],'analysis':v['analysis']} for k,v in result['replays'].items()}}))
elif mode=='scores':
 transcript=[json.loads(line) for line in (OUT/'technical-evidence/exploration-001/transcript.jsonl').read_text().splitlines()]
 records=[event['result'] for event in transcript if 'id' in event['result']]
 answer=json.loads((OUT/'technical-submission-v1.json').read_text())
 if name.endswith('v2'):
  restoration=next(r for r in records if r['request']['path']=='/quota' and r['request']['body']=={'successful_pages':None})
  answer['evidence_ids'].append(restoration['id'])
  (OUT/'technical-submission-v2.json').write_text(json.dumps(answer,indent=2)+'\n')
 target.mkdir(parents=True,exist_ok=False)
 result=evaluate('A',None,records,records[0]['session_id'],answer,output=target)
 (target/'score.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({'status':result['status'],'automatic':result['automatic'],'checks':result.get('checks')}))
else:
 raise ValueError(mode)
