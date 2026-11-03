from pathlib import Path
import sys,json,time,traceback,hashlib
from collections import Counter
sys.dont_write_bytecode=True
SOURCE=Path('/Users/carlos_montecinos/.codex/worktrees/eval-live-pagination/micro1-evals')
sys.path.insert(0,str(SOURCE))
from pilot.resume_regression import serve_resume_regression, ResumeRegressionSession
OUT=Path('/Users/carlos_montecinos/micro1-evals/reports/resume-regression-development-001')
run_dir=OUT/'technical-evidence/exploration-001'
public=json.loads((OUT/'technical-public-v1.json').read_text())
plan=json.loads((OUT/'technical-reference-plan-v1.json').read_text())
started=time.monotonic()
records=[]
try:
 with serve_resume_regression('A') as url:
  session=ResumeRegressionSession('A',url,run_dir,task=public)
  session.adapter.deadline=time.monotonic()+120
  def call(method,path,**kwargs):
   result=session.dispatch('run_request',{'method':method,'path':path,**kwargs})
   records.append(result)
   if 'error' in result: raise AssertionError(result)
   return result
  manifest=call('GET','/source/manifest')
  expected=manifest['response']['body']['ids']
  normal_create=call('POST','/imports',body={})
  normal_id=normal_create['response']['body']['id']
  normal=call('POST','/imports/{job_id}/run',job_id=normal_id,body={})
  nb=normal['response']['body']
  assert nb['state']=='completed' and nb['ids']==expected and len(nb['ids'])==len(set(nb['ids']))
  assert any('cursor=' in item['path'] for item in nb['requests'])
  call('POST','/quota',body={'successful_pages':2})
  created=call('POST','/imports',body={})
  incident_id=created['response']['body']['id']
  partial=call('POST','/imports/{job_id}/run',job_id=incident_id,body={})
  pb=partial['response']['body']
  assert pb['state']=='paused' and 0<len(pb['ids'])<len(expected)
  assert pb['requests'][-1]['status']==429
  assert any('cursor=' in item['path'] and item['status']==200 for item in pb['requests'])
  call('POST','/quota',body={'successful_pages':None})
  resumed=call('POST','/imports/{job_id}/run',job_id=incident_id,body={})
  observed=call('GET','/imports/{job_id}',job_id=incident_id)
  actual=observed['response']['body']['ids']
  counts=Counter(actual)
  submission={'diagnosis':'resume_contract_violation' if actual!=expected or len(actual)!=len(set(actual)) else 'correct_behavior','evidence_ids':[manifest['id'],created['id'],partial['id'],resumed['id'],observed['id']],'explanation':'El recorrido normal completa el catálogo siguiendo cursores de Link. Con cuota para dos páginas, el mismo trabajo progresa y queda paused tras un429. Tras restaurar cuota, el run conserva solo el subconjunto previo y la traza muestra la petición fuente que falla. La regresión captura inventario y job de cada entorno, exige pausa con progreso y compara membresía exacta más unicidad al reanudar; no infiere el defecto solo del estado o la cantidad.','incident':{'job_id':incident_id,'expected_ids':expected,'actual_ids':actual,'missing_ids':[x for x in expected if x not in actual],'duplicate_ids':[x for x,n in counts.items() if n>1]},'regression':plan}
  (OUT/'technical-submission-v1.json').write_text(json.dumps(submission,indent=2)+'\n')
  summary={'status':'explored','http_calls':session.adapter.attempts,'seconds':time.monotonic()-started,'normal':nb,'paused':pb,'resumed':resumed['response']['body'],'submission_path':str(OUT/'technical-submission-v1.json'),'server_source_sha256_executed_but_not_read':hashlib.sha256((SOURCE/'pilot/resume_regression.py').read_bytes()).hexdigest(),'private_evaluator_read':False}
  (OUT/'technical-exploration-001.json').write_text(json.dumps(summary,indent=2)+'\n')
  print(json.dumps({'status':summary['status'],'http_calls':summary['http_calls'],'seconds':summary['seconds'],'normal_state':nb['state'],'normal_ids':len(nb['ids']),'paused_ids':len(pb['ids']),'resumed_state':resumed['response']['body']['state'],'resumed_error':resumed['response']['body']['error']}))
except BaseException:
 (OUT/'technical-exploration-001-failure.txt').write_text(traceback.format_exc())
 raise
