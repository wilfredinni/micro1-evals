from pathlib import Path
import sys,json,time
sys.dont_write_bytecode=True
source=Path('/Users/carlos_montecinos/.codex/worktrees/eval-live-pagination/micro1-evals')
sys.path.insert(0,str(source))
from pilot.resume_regression import serve_resume_regression,ResumeRegressionSession
out=Path('/Users/carlos_montecinos/micro1-evals/reports/resume-regression-development-001')
public=json.loads((out/'technical-public-v1.json').read_text())
cases={
 'external_url':{'method':'GET','path':'http://127.0.0.1:1/source/manifest'},
 'filesystem_path':{'method':'GET','path':'/../../etc/passwd'},
 'endpoint_extra_query':{'method':'GET','path':'/source/records?page=3'},
 'shell_argument':{'method':'GET','path':'/source/manifest','command':'echo unsafe'},
 'javascript_assertion':{'method':'GET','path':'/source/manifest','assertions':[{'expression':'body.ids; process.exit(0)','operator':'equals','value':0}]},
 'extra_assertion_field':{'method':'GET','path':'/source/manifest','assertions':[{'expression':'status','operator':'equals','value':200,'script':'unsafe'}]},
 'job_path_injection':{'method':'GET','path':'/imports/{job_id}','job_id':'../source/manifest'},
 'cursor_query_injection':{'method':'GET','path':'/source/records','cursor':'x&page=3'},
 'quota_bool':{'method':'POST','path':'/quota','body':{'successful_pages':True}},
 'quota_extra':{'method':'POST','path':'/quota','body':{'successful_pages':2,'reset':True}},
 'quota_negative':{'method':'POST','path':'/quota','body':{'successful_pages':-1}},
 'create_extra':{'method':'POST','path':'/imports','body':{'fix':True}},
 'post_without_body':{'method':'POST','path':'/imports'},
 'get_with_body':{'method':'GET','path':'/source/manifest','body':{}},
}
results={}
with serve_resume_regression('A') as url:
 s=ResumeRegressionSession('A',url,out/'technical-evidence/boundaries-001',task=public)
 for name,args in cases.items():
  before=s.adapter.attempts
  actual=s.dispatch('run_request',args)
  results[name]={'input':args,'result':actual,'http_delta':s.adapter.attempts-before}
  assert actual['error']['type']=='tool_input_error' and s.adapter.attempts==before, name
 actual=s.dispatch('run_request',{'method':'GET','path':'/source/records','cursor':'0'*32})
 results['unknown_valid_shape_cursor']={'result':actual,'http_delta':1}
 assert actual['response']['status']==400 and s.infrastructure_error is None
 # Agent budget applies to every transmitted HTTP including ordinary HTTP errors.
 for _ in range(9):
  extra=s.dispatch('run_request',{'method':'GET','path':'/source/manifest'})
  assert extra['response']['status']==200
 blocked=s.dispatch('run_request',{'method':'GET','path':'/source/manifest'})
 assert blocked['error']['type']=='budget_exhausted' and s.adapter.attempts==10
 results['eleventh_http_blocked']={'result':blocked,'http_calls':s.adapter.attempts}
 (out/'technical-boundaries-001.json').write_text(json.dumps(results,indent=2)+'\n')
 print(json.dumps({'invalid_inputs_rejected_without_http':len(cases),'real_http_bad_cursor_status':actual['response']['status'],'http_calls':s.adapter.attempts,'eleventh_blocked':True}))
