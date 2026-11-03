from pathlib import Path
from unittest.mock import patch
import sys,json,hashlib,traceback
sys.dont_write_bytecode=True
SRC=Path('/Users/carlos_montecinos/.codex/worktrees/eval-live-pagination/micro1-evals');sys.path.insert(0,str(SRC))
import pilot.resume_regression_evaluation as ev
OUT=Path('/Users/carlos_montecinos/micro1-evals/reports/resume-regression-development-001')
TARGET=OUT/'technical-evidence/final-targeted-001';TARGET.mkdir(parents=True,exist_ok=False)
files=['pilot/resume_regression.py','pilot/resume_regression_plan.py','pilot/resume_regression_evaluation.py','pilot/session.py','public/resume_regression.json']
hashes=lambda:{p:hashlib.sha256((SRC/p).read_bytes()).hexdigest() for p in files}
start=hashes();(TARGET/'source-hashes-start.json').write_text(json.dumps(start,indent=2)+'\n')
answer=json.loads((OUT/'technical-submission-v2.json').read_text())
events=[json.loads(s) for s in (OUT/'technical-evidence/exploration-001/transcript.jsonl').read_text().splitlines()];records=[e['result'] for e in events if 'id' in e['result']]
summary={}
try:
 path=TARGET/'normal';path.mkdir()
 result=ev.evaluate('A',None,records,records[0]['session_id'],answer,output=path)
 (path/'score.json').write_text(json.dumps(result,indent=2)+'\n');assert result['automatic']['score']==8
 summary['normal']={'automatic':result['automatic'],'http_calls':result['regression_evaluation']['http_calls']}
 print(json.dumps({'case':'normal',**summary['normal']}),flush=True)
 real=ev._control;calls=0
 def failure_after_http(url,expected):
  global calls
  calls+=1
  if calls==2: raise OSError('Reviewer injected after-control failure after real replay HTTP')
  return real(url,expected)
 path=TARGET/'after-control-failure';path.mkdir()
 with patch.object(ev,'_control',side_effect=failure_after_http):
  result=ev.evaluate('A',None,records,records[0]['session_id'],answer,output=path)
 (path/'score.json').write_text(json.dumps(result,indent=2)+'\n')
 assert result['status']=='infrastructure_error' and result['automatic']['score'] is None
 replay=json.loads((path/'regression-evaluation.json').read_text());failed=replay['replays']['base-buggy'];artifact=json.loads((path/'regression-replays/base-buggy/infrastructure-failure.json').read_text())
 assert replay['http_calls']==6 and len(artifact['partial_results'])==6 and (path/'regression-replays/checkpoint-01.json').exists()
 summary['after_control_failure']={'fault_injected':True,'prior_http_real':True,'status':result['status'],'score':result['automatic']['score'],'http_calls':replay['http_calls'],'partial_http_total':len(artifact['partial_http']['agent_and_control']),'upstream_http_reported':failed['analysis']['importer_upstream_http_calls'],'upstream_http_total_with_private_before_control':len(artifact['partial_http']['upstream']),'partial_results_retained':len(artifact['partial_results'])}
 calls=0
 def cancellation_after_http(url,expected):
  global calls
  calls+=1
  if calls==2: raise KeyboardInterrupt('Reviewer injected cancellation after real replay HTTP')
  return real(url,expected)
 path=TARGET/'manual-cancel'
 interrupted=False
 with patch.object(ev,'_control',side_effect=cancellation_after_http):
  try:ev.replay_regression(answer['regression'],path)
  except KeyboardInterrupt:interrupted=True
 artifact=json.loads((path/'interrupted-replay.json').read_text());assert interrupted and artifact['status']=='manual_interruption' and artifact['partial_replay']['http_calls']==6
 summary['manual_cancel']={'fault_injected':True,'prior_http_real':True,'propagated_keyboard_interrupt':interrupted,'status':artifact['status'],'partial_http_calls':artifact['partial_replay']['http_calls']}
 end=hashes();summary['sources_unchanged_during_run']=start==end;(TARGET/'source-hashes-end.json').write_text(json.dumps(end,indent=2)+'\n');assert start==end
 (OUT/'technical-final-targeted-001.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary),flush=True)
except BaseException:
 (TARGET/'reviewer-failure.txt').write_text(traceback.format_exc());(OUT/'technical-final-targeted-001.json').write_text(json.dumps(summary,indent=2)+'\n');raise
