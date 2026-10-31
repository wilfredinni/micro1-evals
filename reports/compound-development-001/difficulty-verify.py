from pathlib import Path
import ast
import hashlib
import json

BASE=Path(__file__).resolve().parent
ROOT=BASE.parent.parent
OUT=BASE/'difficulty-evidence'/'attempt-002'
summary=json.loads((OUT/'summary.json').read_text())
assert len(summary['runs'])==21
solver=OUT/'solver.py'
assert hashlib.sha256(solver.read_bytes()).hexdigest()==summary['solver_sha256']
tree=ast.parse(solver.read_text())
function=next(n for n in tree.body if isinstance(n,ast.FunctionDef))
assert function.name=='solve' and [a.arg for a in function.args.args]==['tool','packet']
imports=[n.module for n in tree.body if isinstance(n,ast.ImportFrom)]
assert imports==['collections','urllib.parse']
assert not any(isinstance(n,ast.Name) and n.id in {'open','eval','exec','variant','session','oracle','os','sys','subprocess'} for n in ast.walk(function))
records={};totals={'agent_http':0,'setup_http':0,'raw_http':0};rows=[]
for run in summary['runs']:
    assert run['exit_code']==0 and run['solver_failure'] is None
    meta=run['metadata'];score=run['score']
    assert score['status']=='scored' and score['automatic']['score']==8 and score['automatic']['max_score']==8
    assert score['human_review']['status']=='pending' and score['human_review']['score'] is None and score['complete_success'] is None
    assert 0<meta['http_calls']<=10 and meta['model_calls']==0 and meta['noodle_version']=='0.10.2'
    folder=ROOT/run['output'];bridge=[json.loads(line) for line in (folder/'public-bridge.jsonl').read_text().splitlines()]
    history=next((v['result'] for v in bridge if v.get('call',{}).get('tool')=='inspect_history'),[])
    records[(run['family'],run['variant'])]={'bridge':bridge,'history':history}
    assert sum(v.get('call',{}).get('tool')=='run_request' for v in bridge)==meta['http_calls']
    raw=list((folder/'session'/'evidence').glob('*.raw.json'))
    assert len(raw)==meta['http_calls']+meta['setup_http_calls']
    for file in raw:
        data=json.loads(file.read_text());payload=json.loads(data['stdout'])['data']['result']
        assert isinstance(payload['response']['status'],int)
        assert data['exit_code'] in [0,1]
    totals['agent_http']+=meta['http_calls'];totals['setup_http']+=meta['setup_http_calls'];totals['raw_http']+=len(raw)
    rows.append({'family':run['family'],'variant':run['variant'],'score':8,'human_review':'pending','agent_http':meta['http_calls'],'setup_http':meta['setup_http_calls'],'raw_http_files':len(raw)})
for family in {r['family'] for r in rows}:
    assert records[(family,'A')]['bridge'][0]==records[(family,'B')]['bridge'][0]==records[(family,'C')]['bridge'][0]

def semantic(history):
    return [{'request':r['request'],'status':r['response']['status'] if r['response'] else None,'body':r['response']['body'] if r['response'] else None,'actor':r.get('actor'),'sequence':r.get('sequence')} for r in history]
assert semantic(records[('authorization','A')]['history'])==semantic(records[('authorization','B')]['history'])
assert semantic(records[('cache_freshness','B')]['history'])==semantic(records[('cache_freshness','C')]['history'])
assert semantic(records[('async_jobs','B')]['history'])==semantic(records[('async_jobs','C')]['history'])
masked=[]
for v in 'ABC':
    h=records[('idempotency',v)]['history'][0]
    assert h['response'] is None and h['assertions']=={'evaluated':False,'results':[]}
    assert h['transport']=={'outcome':'timeout','simulated':True,'response_received':False}
    assert not any(k in h for k in ['stdout','stderr','raw','raw_response','unmasked_response','controls','variant'])
    masked.append({'variant':v,'keys':sorted(h),'noodle_exit_code':h['noodle_exit_code'],'failure_categories':h['failure_categories'],'http_time_ms':h['http_time_ms']})
log=json.loads((BASE/'difficulty-read-log.json').read_text())
public=[e for e in log['entries'] if e['path'].startswith('public/')]
for e in public:assert hashlib.sha256((ROOT/e['path']).read_bytes()).hexdigest()==e['sha256']
result={'passed':True,'solver_interface':'solve(tool, packet)','solver_sha256':summary['solver_sha256'],'model_calls':0,'final_sessions':21,'totals':totals,'rows':rows,'public_packet_equal_within_family':True,'public_sources_unchanged':True,'equivalent_initial_histories':[['authorization A','authorization B'],['cache_freshness B','cache_freshness C'],['async_jobs B','async_jobs C']],'timeout_masked_records':masked,'limits':['Static solver boundary check is not an OS security sandbox.','Noodle response code/time/failure metadata remains in masked timeout records.','Human points pending, not inferred from automatic scores.']}
(BASE/'difficulty-verification.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
manifest={str(p.relative_to(BASE)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((BASE/'difficulty-evidence').rglob('*')) if p.is_file()}
(BASE/'difficulty-evidence-manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({'passed':True,'sessions':21,**totals,'evidence_files_hashed':len(manifest)},indent=2))
