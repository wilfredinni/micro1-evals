"""Private wrapper: session parameters and scores never enter solve(tool, packet)."""
from pathlib import Path
import datetime
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import traceback

BASE=Path(__file__).resolve().parent
ROOT=BASE.parent.parent
attempt=sys.argv[1]
OUT=BASE/'difficulty-evidence'/attempt
OUT.mkdir(parents=True,exist_ok=False)
TMP=OUT/'runs'/'tmp-difficulty-review'
TMP.mkdir(parents=True)
source=BASE/'difficulty-solver.py'
frozen=OUT/'solver.py';frozen.write_bytes(source.read_bytes())
spec=importlib.util.spec_from_file_location('difficulty_public_solver',frozen)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
summary=[]
for family in ['discount','idempotency','concurrency','pagination','authorization','async_jobs','cache_freshness']:
    for variant in ['A','B','C']:
        name=family+'-'+variant
        folder=OUT/name;folder.mkdir()
        env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','TMPDIR':str(TMP)}
        with (folder/'stderr.txt').open('w') as stderr, (folder/'public-bridge.jsonl').open('w') as log:
            process=subprocess.Popen([sys.executable,'-m','pilot','session','--task',family,'--variant',variant,'--output',str(folder/'session')],cwd=ROOT,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=stderr,text=True)
            started=datetime.datetime.now(datetime.timezone.utc).isoformat()
            failure=None
            try:
                line=process.stdout.readline();packet=json.loads(line)['task']
                log.write(json.dumps({'packet':packet},ensure_ascii=False)+'\n');log.flush()
                def public_tool(name,arguments):
                    call={'tool':name,'arguments':arguments}
                    process.stdin.write(json.dumps(call,ensure_ascii=False)+'\n');process.stdin.flush()
                    response=process.stdout.readline()
                    value=json.loads(response)
                    log.write(json.dumps({'call':call,'result':value},ensure_ascii=False)+'\n');log.flush()
                    return value
                accepted=module.solve(public_tool,packet)
                assert accepted.get('accepted') is True,accepted
            except Exception:
                failure=traceback.format_exc()
                (folder/'failure.txt').write_text(failure)
            finally:
                process.stdin.close();process.stdin=None
                remaining,_=process.communicate(timeout=30)
                (folder/'remaining-stdout.txt').write_text(remaining)
            summary.append({'family':family,'variant':variant,'started_at':started,'exit_code':process.returncode,'solver_failure':failure,'output':str(folder.relative_to(ROOT))})
            print(name,'OK' if failure is None else failure.strip().splitlines()[-1],flush=True)
# Scores are read only after all runs have ended; the solver gets no feedback.
for row in summary:
    folder=ROOT/row['output']/'session'
    for key,file in [('score','score.json'),('metadata','metadata.json')]:
        if (folder/file).exists():row[key]=json.loads((folder/file).read_text())
report={'attempt':attempt,'solver_sha256':hashlib.sha256(frozen.read_bytes()).hexdigest(),'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'python':sys.version,'noodle':subprocess.check_output(['noodle','--version'],text=True).strip(),'model_calls':0,'runs':summary}
(OUT/'summary.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
print(json.dumps([{'family':r['family'],'variant':r['variant'],'failure':bool(r['solver_failure']),'score':r.get('score',{}).get('automatic'),'http':r.get('metadata',{}).get('http_calls')} for r in summary],ensure_ascii=False,indent=2))
