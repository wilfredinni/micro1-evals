from pathlib import Path
import copy, json, sys
sys.path.insert(0, str(Path.cwd()))
from pilot.suite_core import evaluate_suite
from pilot.suite_auth_cache_reference import reference_plan as auth
from pilot.suite_jobs_reference import reference_plan as jobs

out = Path(__file__).parent / 'adversarial-http-001'
out.mkdir(exist_ok=False)
def eq(a,e,op='equals'): return {'op':op,'actual':a,'expected':e}
def step(i,m,p,a=None,c=None,**fields): return {'id':i,'request':{'method':m,'path':p,**fields},'capture':c or {},'assertions':a or []}
def ref(n): return {'ref':n}
checks={}
checks['pagination_paused_unique']=('suite_pagination',{'version':1,'steps':[
 step('quota','POST','/quota',body={'successful_pages':2}),
 step('create','POST','/imports',c={'job':'body.id'},body={'scope':'main'}),
 step('pause','POST','/imports/{job_id}/run',[{'op':'unique','actual':'body.ids'}],params={'job_id':ref('job')},body={})]})
j=jobs()['steps']
checks['jobs_ledger_effects_count']=('suite_jobs',{'version':1,'steps':[
 copy.deepcopy(j[0]),copy.deepcopy(j[1]),step('advance','POST','/clock',body={'steps':ref('duration')}),
 step('ledger','GET','/ledger',[eq('body.effects',1,'count_equals')])]})
checks['jobs_whole_artifact_conflict']=('suite_jobs',{'version':1,'steps':[
 copy.deepcopy(j[0]),copy.deepcopy(j[1]),step('advance','POST','/clock',body={'steps':ref('duration')}),
 step('original','GET','/jobs/{job_id}/result',c={'original_artifact':'body.artifact'},params={'job_id':ref('job')}),copy.deepcopy(j[3]),
 step('after','GET','/jobs/{job_id}/result',[eq('body.artifact',ref('original_artifact'))],params={'job_id':ref('job')})]})
a=auth()['steps']
b=copy.deepcopy(a[3]); b['assertions']=[eq('body.cache_status','miss')]
w=copy.deepcopy(a[2]); w['assertions']=[]
checks['auth_first_resource_miss']=('suite_auth_cache',{'version':1,'steps':[copy.deepcopy(a[0]),w,b]})
f=copy.deepcopy(a[0]); f['assertions']=[eq('body.document',None,'not_equals')]
checks['missing_selector_not_equals']=('suite_auth_cache',{'version':1,'steps':[f]})
summaries={}
for label,(name,plan) in checks.items():
 result=evaluate_suite(name,plan,out/label)
 summary={k:v for k,v in result.items() if k!='implementations'}
 summary['cases']={k:{'status':v['status'],'detected':v['detected'],'failures':[t for r in v['results'] for t in r['tests'].get('results',[]) if not t['passed']]} for k,v in result['implementations'].items()}
 summaries[label]=summary
 print(label,json.dumps({'correct_passed':summary['correct_controls_passed'],'detected':summary['defects_detected'],'cases':{k:v['status'] for k,v in summary['cases'].items()}},ensure_ascii=False),flush=True)
(out/'summary.json').write_text(json.dumps(summaries,indent=2,ensure_ascii=False)+'\n')
