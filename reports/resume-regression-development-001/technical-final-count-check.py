from pathlib import Path
from unittest.mock import patch
import sys,json,hashlib
sys.dont_write_bytecode=True
src=Path('/Users/carlos_montecinos/.codex/worktrees/eval-live-pagination/micro1-evals');sys.path.insert(0,str(src))
import pilot.resume_regression_evaluation as ev
out=Path('/Users/carlos_montecinos/micro1-evals/reports/resume-regression-development-001')
target=out/'technical-evidence/final-count-check-001';target.mkdir(parents=True,exist_ok=False)
p=src/'pilot/resume_regression_evaluation.py';before=hashlib.sha256(p.read_bytes()).hexdigest()
answer=json.loads((out/'technical-submission-v2.json').read_text())
events=[json.loads(s) for s in (out/'technical-evidence/exploration-001/transcript.jsonl').read_text().splitlines()];records=[e['result'] for e in events if 'id' in e['result']]
real=ev._control;calls=0
def fail(url,expected):
 global calls
 calls+=1
 if calls==2:raise OSError('Reviewer injected after-control failure for HTTP accounting verification')
 return real(url,expected)
with patch.object(ev,'_control',side_effect=fail):
 result=ev.evaluate('A',None,records,records[0]['session_id'],answer,output=target)
(target/'score.json').write_text(json.dumps(result,indent=2)+'\n')
r=json.loads((target/'regression-evaluation.json').read_text());case=r['replays']['base-buggy'];failure=json.loads((target/'regression-replays/base-buggy/infrastructure-failure.json').read_text())
assert result['automatic']['score'] is None and result['status']=='infrastructure_error'
assert r['http_calls']==6 and case['analysis']['agent_http_calls']==6
assert case['analysis']['importer_upstream_http_calls']==5
assert len(failure['partial_http']['agent_and_control'])==7 and len(failure['partial_http']['upstream'])==6
assert before==hashlib.sha256(p.read_bytes()).hexdigest()
summary={'passed':True,'evaluator_sha256':before,'real_plan_http':6,'plan_upstream_http':5,'private_before_control_http':1,'private_before_control_upstream_http':1,'score':None,'status':'infrastructure_error','partial_results':len(failure['partial_results']),'fault_injected_after_real_http':True,'source_hash_unchanged':True}
(out/'technical-final-count-check-001.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary))
