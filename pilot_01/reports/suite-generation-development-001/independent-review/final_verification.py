from pathlib import Path
import copy,hashlib,importlib,json
from pilot.suite_core import evaluate_suite,FAMILIES
from pilot.session import public_task
base=Path('reports/suite-generation-development-001/independent-review');out=base/'final-http-001';out.mkdir(exist_ok=False)
paths=[*Path('pilot').glob('suite_*.py'),Path('pilot/adapter.py'),Path('pilot/session.py'),Path('pilot/codex_runner.py'),Path('pilot/__main__.py'),*Path('public').glob('suite_*.json'),*Path('tests').glob('test_suite_*.py'),Path('SUITE-GENERATION.md'),Path('rubrics/suite_generation.json')]
hashes=lambda:{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
pre=hashes();summary={}
checks=[('pagination_paused_unique','suite_pagination',base/'adversarial-http-001/pagination_paused_unique/correct-base/submitted-collection.json',['boundary_identity']),('pagination_request_unique','suite_pagination',base/'unique-object-http-001/correct-base/submitted-collection.json',['resume_restart']),('pagination_resumed_state','suite_pagination',base/'resume-budget-state-http-001/correct-base/submitted-collection.json',['resume_restart'])]
for label,name,path,expected in checks:
 plan=json.loads(path.read_text());r=evaluate_suite(name,plan,out/label)
 summary[label]={k:v for k,v in r.items() if k!='implementations'}
 assert r['execution_valid'] and r['correct_controls_passed'] and r['defects_detected']==expected,(label,r['defects_detected'])
 print(label,r['defects_detected'],'0FP',flush=True)
for name in FAMILIES:
 plan=importlib.import_module('pilot.'+name+'_reference').reference_plan()
 r=evaluate_suite(name,plan,out/('reference-'+name))
 summary['reference-'+name]={k:v for k,v in r.items() if k!='implementations'}
 assert r['full_success'] and not r['false_positive_cases'],name
 print(name,'reference full_success',r['http_calls'],flush=True)
negative=json.loads((base/'unique-object-http-001/correct-base/submitted-collection.json').read_text())
negative['steps'][-1]['assertions']=[{'op':'equals','actual':'body.state','expected':'impossible_state'}]
r=evaluate_suite('suite_pagination',negative,out/'unrelated-failure')
summary['unrelated-failure']={k:v for k,v in r.items() if k!='implementations'}
assert r['defects_detected']==[] and len(r['false_positive_cases'])==2
print('unrelated failure','no detections;2FP',flush=True)
post=hashes();(out/'summary.json').write_text(json.dumps({'checks':summary,'source_before':pre,'source_after':post,'sources_unchanged':pre==post,'model_calls':0},indent=2)+'\n')
print('sources_unchanged',pre==post,flush=True)
