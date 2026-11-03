from pathlib import Path
import copy,importlib,json,sys,traceback
BASE=Path(__file__).resolve().parent;family=sys.argv[1];root=Path(sys.argv[2]);sys.path.insert(0,str(root))
module=importlib.import_module('pilot.'+family);ev=importlib.import_module('pilot.'+family+'_evaluation')
class_name,serve_name={'auth_cache':('AuthCacheSession','serve_auth_cache'),'idempotent_jobs':('IdempotentJobsSession','serve_idempotent_jobs'),'live_pagination':('LivePaginationSession','serve_live_pagination')}[family]
Session=getattr(module,class_name);serve=getattr(module,serve_name)
OUT=BASE/'technical-evidence'/('boundaries-'+family);OUT.mkdir(parents=True,exist_ok=False)
answer=json.loads((BASE/'technical-evidence/positive-001'/(family+'-A')/'session/submission.json').read_text());cases=[]
values=[None,False,True,0,1.5,'',[],{},['unexpected'],{'unexpected':True}]
paths=[[]]
def walk(value,path):
 if isinstance(value,dict):
  for key,v in value.items():paths.append(path+[key]);walk(v,path+[key])
 elif isinstance(value,list) and value:
  paths.append(path+[0]);walk(value[0],path+[0])
walk(answer,[])
for path in paths:
 for value in values:
  candidate=copy.deepcopy(answer)
  if path:
   parent=candidate
   for key in path[:-1]:parent=parent[key]
   parent[path[-1]]=value
  else:candidate=value
  try:ev.validate_submission(candidate);outcome='schema_accepted'
  except Exception as exc:
   if type(exc).__name__!='ToolError':
    (OUT/'failure.json').write_text(json.dumps({'path':path,'value':value,'traceback':traceback.format_exc()},indent=2));raise
   outcome='tool_error'
  cases.append({'path':path,'value':value,'outcome':outcome})
with serve('A') as url:
 session=Session('A',url,OUT/'session')
 assert not session.infrastructure_error,session.infrastructure_error
 calls=[([],{}),(None,{}),('run_request',[]),('run_request',None),('nonexistent',{})]
 for value in values:
  calls.append(('run_request',{'request_id':value}))
  calls.append(('inspect_request',{'request_id':value}))
 if family=='auth_cache':
  for value in values:calls.extend([('run_request',{'request_id':'cached','credential':value}),('run_request',{'request_id':'cached','mode':value}),('run_request',{'request_id':'advance','ticks':value})])
 elif family=='idempotent_jobs':
  for value in values:calls.extend([('run_request',{'request_id':'job','job_id':value}),('run_request',{'request_id':'start','key_override':value,'body_override':[]})])
 else:
  for value in values:calls.extend([('run_request',{'request_id':'snapshot_page','snapshot_id':value}),('summarize_pages',{'evidence_ids':value})])
 results=[]
 try:
  for tool,args in calls:
   result=session.dispatch(tool,args)
   results.append({'tool':tool,'arguments':args,'result':result})
   if session.termination:break
 finally:report=session.finish()
 assert report['status']!='infrastructure_error',report
(OUT/'result.json').write_text(json.dumps({'schema_cases':cases,'dispatch_cases':results,'final_report':report},indent=2,ensure_ascii=False)+'\n')
print(family,len(cases),'schema mutations;',len(results),'dispatch calls; no unexpected crashes')
