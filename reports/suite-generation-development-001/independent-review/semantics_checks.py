from pathlib import Path
import copy,json,sys
sys.path.insert(0,str(Path.cwd()))
from pilot.suite_core import family,run_plan,validate_plan
from pilot.suite_session import SuiteSession
from pilot.session import public_task
from pilot.suite_auth_cache_reference import reference_plan as auth
from pilot.suite_jobs_reference import reference_plan as jobs
from pilot.adapter import ToolError
out=Path(__file__).parent/'semantics-http-001';out.mkdir(exist_ok=False)
def eq(a,e,op='equals'):return {'op':op,'actual':a,'expected':e}
def ref(n):return {'ref':n}
a=auth()['steps'];j=jobs()['steps']
cases={}
p=copy.deepcopy([a[0],a[8],a[7]])
p[1]['request']['body']['value']='$undefined_ref';p[1]['assertions']=[eq('body.document.value','$undefined_ref')];p[1]['capture']={}
p[2]['assertions']=[eq('body.document.value','$undefined_ref')]
cases['literal_dollar']=('suite_auth_cache',p,'passed')
p=copy.deepcopy([a[0],a[8]]);p[1]['request']['body']['value']='10';p[1]['capture']={};p[1]['assertions']=[eq('body.document.value',3,'gt')]
cases['numeric_operator_string']=('suite_auth_cache',p,'assertion_failed')
p=copy.deepcopy([a[0]]);p[0]['assertions']=[eq('body.max_age_ticks','2')]
cases['typed_equals']=('suite_auth_cache',p,'assertion_failed')
p=copy.deepcopy([j[0],j[1],j[5],j[5]]);p[2]['id']='capture_null';p[2]['capture']={'pending_artifact':'body.artifact'};p[3]['id']='compare_null';p[3]['assertions']=[eq('body.artifact',ref('pending_artifact')),eq('body.artifact',None)];p[3]['capture']={}
cases['existing_null_capture']=('suite_jobs',p,'passed')
p=copy.deepcopy([j[0],j[1],j[5]]);p[2]['capture']={'missing_child':'body.artifact.format'};p[2]['assertions']=[]
cases['missing_capture']=('suite_jobs',p,'invalid_execution')
summary={}
for label,(name,steps,expected) in cases.items():
 task=public_task(name)
 with family(name).serve_case('correct','base') as (url,state):
  result=run_plan(task,{'version':1,'steps':steps},url,out/label)
  (out/label/'http.json').write_text(json.dumps(state['http'],indent=2)+'\n')
  summary[label]={'expected':expected,'actual':result['status'],'passed':result['status']==expected,'http_calls':len(state['http'])}
  print(label,json.dumps(summary[label]),flush=True)
with family('suite_auth_cache').serve_case('correct','base') as (url,state):
 session=SuiteSession('suite_auth_cache','A',url,out/'public-errors')
 before=len(state['http'])
 malformed=session.dispatch('run_request',{'method':'POST','path':'/clock','body':{'ticks':'2'}})
 missing=session.dispatch('run_request',{'method':'GET','path':'/origin/{document_id}','params':{'document_id':'doc-river'}})
 plan={'version':1,'steps':copy.deepcopy([a[0]])};bad=copy.deepcopy(plan);bad['steps'][0]['assertions'][0]=json.dumps(bad['steps'][0]['assertions'][0])
 rejected=session.dispatch('submit_result',{'collection':bad,'explanation':'review input error'})
 accepted=session.dispatch('submit_result',{'collection':plan,'explanation':'review valid resubmission'})
 summary['public_errors']={'malformed':malformed,'missing':missing,'rejected':rejected,'accepted':accepted,'http_calls_after_setup':len(state['http'])-before,'private_metrics_returned':'metrics' in accepted}
 (out/'public-errors'/'http.json').write_text(json.dumps(state['http'],indent=2)+'\n')
(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary['public_errors']),flush=True)
