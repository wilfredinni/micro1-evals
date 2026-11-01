import copy, hashlib, importlib.util, json, pathlib, sys
ROOT=pathlib.Path('/Users/carlos_montecinos/micro1-evals')
OUT=ROOT/'reports/real-incidents-development-001/independent-review'
sys.path.insert(0,str(ROOT))
from pilot import suite_core
from pilot.adapter import write_json
ROOTS={
'incident_webhooks':pathlib.Path('/Users/carlos_montecinos/.codex/worktrees/4d4c/micro1-evals'),
'incident_approvals':pathlib.Path('/Users/carlos_montecinos/.codex/worktrees/d6d9/micro1-evals'),
'incident_storage':pathlib.Path('/Users/carlos_montecinos/.codex/worktrees/0230/micro1-evals')}
modules={}; refs={}; tasks={}; hashes={}
for name,root in ROOTS.items():
    for suffix,dest in [('',modules),('_reference',refs)]:
        path=root/'pilot'/f'{name}{suffix}.py'; module_name='pilot.'+name+suffix
        spec=importlib.util.spec_from_file_location(module_name,path); module=importlib.util.module_from_spec(spec)
        sys.modules[module_name]=module; spec.loader.exec_module(module); dest[name]=module
        hashes[str(path)]=hashlib.sha256(path.read_bytes()).hexdigest()
    public=root/'public'/f'{name}.json'; hashes[str(public)]=hashlib.sha256(public.read_bytes()).hexdigest()
    tasks[name]=suite_core.build_task(json.loads(public.read_text()))
for path in [ROOT/'pilot/suite_core.py',ROOT/'pilot/codex_runner.py']:
    hashes[str(path)]=hashlib.sha256(path.read_bytes()).hexdigest()
(OUT/'reviewed-hashes.json').write_text(json.dumps(hashes,indent=2))
probes=[]
for name in ROOTS:
    probes.append((name,'reference',refs[name].reference_plan()))
weak=refs['incident_approvals'].reference_plan()
for step in weak['steps'][10:]:
    step['assertions']=[]
weak['steps'][-2]['assertions']=[{'op':'not_equals','actual':'body.merged_content','expected':'__unrelated_sentinel__'}]
probes.append(('incident_approvals','no_legitimate_incorporation_check',weak))
equivalent=refs['incident_webhooks'].reference_plan()
for step in equivalent['steps']:
    if step['request']['path']=='/local': step['assertions']=[]
    if step['request']['path']=='/deliver':
        for a in step['assertions']:
            if a['actual']=='body.local.status': a['actual']='body.delivery.local_status'
            if a['actual']=='body.local.access_allowed': a['actual']='body.delivery.access_allowed'
probes.append(('incident_webhooks','equivalent_delivery_state',equivalent))
summary={}
for name,label,plan in probes:
    print('Running',name,label,flush=True)
    saved=OUT/'initial-probes'/name/label/'evaluation.json'
    result=json.loads(saved.read_text()) if saved.exists() else suite_core.evaluate_suite(name,plan,saved.parent,tasks[name])
    summary[name+'/'+label]={k:v for k,v in result.items() if k!='implementations'}
    summary[name+'/'+label]['coverage']={c:r.get('contract_coverage') for c,r in result['implementations'].items() if r['implementation']=='correct'}
    (OUT/'initial-probes-summary.json').write_text(json.dumps(summary,indent=2))
    print(name,label,'full_success=',result['full_success'],'coverage=',result.get('contract_coverage_passed'),'detect=',result['defects_detected'],flush=True)
