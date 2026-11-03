from pathlib import Path
import datetime,hashlib,importlib.util,json,os,subprocess,sys,traceback
BASE=Path(__file__).resolve().parent
attempt=sys.argv[1];OUT=BASE/'technical-evidence'/attempt;OUT.mkdir(parents=True,exist_ok=False)
TMP=OUT/'runs'/'tmp-technical-review';TMP.mkdir(parents=True)
frozen=OUT/'solver.py';frozen.write_bytes((BASE/'technical-solver.py').read_bytes())
spec=importlib.util.spec_from_file_location('technical_solver',frozen);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
roots={'auth_cache':'eval-auth-cache','idempotent_jobs':'eval-idempotent-jobs','live_pagination':'eval-live-pagination'}
rows=[]
for family,worktree in roots.items():
 for variant in 'AB':
  root=Path('/Users/carlos_montecinos/.codex/worktrees')/worktree/'micro1-evals';folder=OUT/(family+'-'+variant);folder.mkdir()
  with (folder/'stderr.txt').open('w') as stderr,(folder/'public-bridge.jsonl').open('w') as log:
   process=subprocess.Popen([sys.executable,'-m','pilot','session','--task',family,'--variant',variant,'--output',str(folder/'session')],cwd=root,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','TMPDIR':str(TMP)},stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=stderr,text=True)
   failure=None
   try:
    packet=json.loads(process.stdout.readline())['task'];log.write(json.dumps({'packet':packet},ensure_ascii=False)+'\n');log.flush()
    def tool(name,args):
     request={'tool':name,'arguments':args};process.stdin.write(json.dumps(request,ensure_ascii=False)+'\n');process.stdin.flush();result=json.loads(process.stdout.readline());log.write(json.dumps({'call':request,'result':result},ensure_ascii=False)+'\n');log.flush();return result
    result=module.solve(tool,packet);assert result=={'accepted':True},result
   except Exception:
    failure=traceback.format_exc();(folder/'failure.txt').write_text(failure)
   finally:
    process.stdin.close();process.stdin=None;remaining,_=process.communicate(timeout=30);(folder/'remaining-stdout.txt').write_text(remaining)
   rows.append({'family':family,'variant':variant,'source_root':str(root),'exit_code':process.returncode,'failure':failure,'folder':str(folder)})
   print(family,variant,'OK' if failure is None else failure.strip().splitlines()[-1],flush=True)
for row in rows:
 for name in ['score','metadata']:
  p=Path(row['folder'])/'session'/(name+'.json')
  if p.exists():row[name]=json.loads(p.read_text())
result={'solver_sha256':hashlib.sha256(frozen.read_bytes()).hexdigest(),'created_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'model_calls':0,'runs':rows}
(OUT/'summary.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
print(json.dumps([{'family':r['family'],'variant':r['variant'],'automatic':r.get('score',{}).get('automatic'),'http':r.get('metadata',{}).get('http_calls'),'failure':r['failure']} for r in rows],indent=2))
