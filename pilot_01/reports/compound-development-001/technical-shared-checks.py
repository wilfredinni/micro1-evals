from pathlib import Path
import contextlib,io,json,shutil,sys
from unittest.mock import patch
ROOT=Path('/Users/carlos_montecinos/micro1-evals');BASE=ROOT/'reports/compound-development-001';sys.path.insert(0,str(ROOT))
from pilot import calibration,codex_runner,review
from pilot.session import task_variants
OUT=BASE/'technical-evidence/shared';OUT.mkdir(parents=True,exist_ok=False)
checks=[]
for task in ['auth_cache','idempotent_jobs','live_pagination']:
 assert task_variants(task)==('A','B')
 for invalid in ['C','AB','',None,[],{}]:
  target=OUT/('invalid-'+task+'-'+str(len(checks)))
  try:codex_runner.run_codex(invalid,target,task_name=task)
  except ValueError:assert not target.exists()
  else:raise AssertionError((task,invalid))
  checks.append({'test':'reject_invalid_variant_before_startup','task':task,'variant':invalid,'passed':True})
 calls=[]
 def fake_run(variant,output,time_limit,task_name):
  calls.append((variant,task_name));output.mkdir();session=output/'session';session.mkdir()
  (session/'submission.json').write_text(json.dumps({'diagnosis':['request_error','server_error'] if variant=='A' else []}))
  result={'automatic':{'score':8,'max_score':8},'human_review':{'status':'pending','score':None,'max_score':2},'termination':{'status':'completed'}}
  (output/'attempt-result.json').write_text(json.dumps({'metadata':{'agent_duration_seconds':0,'attempt_duration_seconds':0},**result}))
  return result
 stream=io.StringIO()
 with patch.object(calibration,'run_codex',fake_run),contextlib.redirect_stdout(stream):
  assert calibration.calibrate(OUT/('mock-plan-'+task),repetitions=1,task_name=task)==0
 assert calls==[('A',task),('B',task)],calls
 manifest=json.loads((OUT/('mock-plan-'+task)/'manifest.json').read_text());assert [x['variant'] for x in manifest['order']]==['A','B']
 rendered=(OUT/('mock-plan-'+task)/'RESULTS.md').read_text();assert 'request_error, server_error' in rendered and 'Sin defectos observados' in rendered and 'Sin entrega' not in rendered
 checks.append({'test':'mocked_plan_and_array_rendering','task':task,'calls':calls,'model_calls':0,'passed':True})
for task in ['discount','idempotency','concurrency','pagination','authorization','async_jobs','cache_freshness']:assert task_variants(task)==('A','B','C')
# Renderer fixture has one real public HTTP record, plus explicitly private sentinel files.
batch=OUT/'partial-batch';evidence=batch/'partial/session/evidence';evidence.mkdir(parents=True)
source=BASE/'technical-evidence/positive-001/live_pagination-B/session'
real=next(json.loads(p.read_text()) for p in sorted((source/'evidence').glob('*.json')) if '.raw.' not in p.name and '.request.' not in p.name and 'response' in json.loads(p.read_text()))
(evidence/'observed.json').write_text(json.dumps(real));(evidence/'hidden.raw.json').write_text(json.dumps({'stdout':'PRIVATE_RAW_SENTINEL'}));(evidence/'hidden.partial.json').write_text(json.dumps({'stdout':'PRIVATE_PARTIAL_SENTINEL'}))
shutil.copyfile(source/'task.json',batch/'partial/session/task.json')
(batch/'results.json').write_text(json.dumps({'attempts':[{'id':'partial','termination':{'status':'budget_exhausted'}},{'id':'empty','termination':{'status':'startup_error'}}]}))
result=review.prepare_review(batch,OUT/'partial-review');assert result['attempts']==2
packet=json.loads((OUT/'partial-review/review-pending.json').read_text());html=(OUT/'partial-review/index.html').read_text()
assert real['id'] in html and 'PRIVATE_RAW_SENTINEL' not in html and 'PRIVATE_PARTIAL_SENTINEL' not in html
assert all(p['score'] is None and p['status']=='pending' and p['submission'] is None for p in packet['attempts'])
checks.append({'test':'partial_and_empty_reviews_keep_human_pending_hide_private_outputs','passed':True})
(OUT/'checks.json').write_text(json.dumps({'checks':checks,'passed':True,'model_calls':0},indent=2,ensure_ascii=False)+'\n');print(len(checks),'shared checks passed; model_calls=0')
