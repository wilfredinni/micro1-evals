from pathlib import Path
import copy,importlib,importlib.util,json,sys
BASE=Path(__file__).resolve().parent;family=sys.argv[1];root=Path(sys.argv[2]);sys.path.insert(0,str(root))
module=importlib.import_module('pilot.'+family)
loader=importlib.util.spec_from_file_location('review_solver',BASE/'technical-solver.py');solver=importlib.util.module_from_spec(loader);loader.loader.exec_module(solver)
OUT=BASE/'technical-evidence'/('side-effects-'+family);OUT.mkdir(parents=True,exist_ok=False)
class_name,serve_name,variant={'auth_cache':('AuthCacheSession','serve_auth_cache','A'),'idempotent_jobs':('IdempotentJobsSession','serve_idempotent_jobs','B')}[family]
with getattr(module,serve_name)(variant) as url:
 session=getattr(module,class_name)(variant,url,OUT/'session');events=[];side=[]
 def tool(name,args):
  if name=='submit_result':
   if family=='auth_cache':
    preserved=next(r['response']['body']['document']['content'] for r in session.adapter.records if r['request']['method']=='PUT')
    for content in ['SYNTHETIC temporary overwritten content',preserved]:
     side.append(session.dispatch('run_request',{'request_id':'publish','credential':'alice','content':content}))
    # This did not change the observed old cached view but publication version advanced twice.
    assert all(r['response']['status']==200 for r in side)
   else:
    side.append(session.dispatch('run_request',{'request_id':'start','key_override':'review-another-intention-key','body_override':args['incident']['body']}))
    assert side[-1]['response']['status']==202
   # Cite the actual mutations, so failure is substantive, not missing citations.
   args=copy.deepcopy(args);args['evidence_ids'] += [r['id'] for r in side]
  result=session.dispatch(name,args);events.append({'tool':name,'arguments':args,'result':result});return result
 solver.solve(tool,session.task)
 report=session.finish();assert report['status']=='scored' and report['automatic']['score']<8,report
 assert report['human_review']['score'] is None and report['human_review']['status']=='pending'
 (OUT/'checks.json').write_text(json.dumps({'substantive_mutations':side,'score':report,'http_calls':session.adapter.attempts},indent=2,ensure_ascii=False)+'\n')
 (OUT/'public-bridge.jsonl').write_text('\n'.join(json.dumps(v,ensure_ascii=False) for v in events)+'\n')
 print(family,'negative real mutation rejected:',report['automatic']['score'],'of8;',session.adapter.attempts,'HTTP')
