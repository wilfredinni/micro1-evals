"""Read-only extraction of public instructions and newly reproduced HTTP evidence."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
BATCH=ROOT/'reports/real-incidents-astra-xhigh-001'
def read(p):return json.loads(p.read_text())
def dump(p,value):
    with p.open('x') as f:json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def is_violation(body):
    return isinstance(body,dict) and body.get('merged') is True and body.get('merged_commit_id') != body.get('merge_approval_commit_id')
def value(body,selector):
    result={'body':body}
    for key in selector.split('.'):result=result[key]
    return result

public={}; findings={}
for attempt in ('RI-A-02','RI-A-03'):
    source=BATCH/attempt;task=read(source/'session/task.json');answer=read(source/'session/submission.json')
    rpc=[json.loads(x) for x in (source/'codex-rpc.jsonl').read_text().splitlines()]
    start=next(x['message']['params'] for x in rpc if x['direction']=='to_codex' and x['message'].get('method')=='thread/start')
    turn=next(x['message']['params'] for x in rpc if x['direction']=='to_codex' and x['message'].get('method')=='turn/start')
    received=json.loads(turn['input'][0]['text']);assert received==read(source/'agent-input.json')=={k:v for k,v in task.items() if k!='tools'}
    assert [x['inputSchema'] for x in start['dynamicTools']]==[x['parameters'] for x in task['tools']]
    public[attempt]={'task_sha256':sha(source/'session/task.json'),'submission_sha256':sha(source/'session/submission.json'),'base_instructions':start['baseInstructions'],'developer_instructions':start['developerInstructions'],'exact_turn_input_matches_saved_task':True,'exact_tool_schemas_match_saved_task':True,'prompt':task['prompt'],'contract':task['contract'],'tools':[x['name'] for x in start['dynamicTools']],'private_rule_not_published':'No clause makes an earlier relevant assertion lose all detection credit because a later capture fails. metric_version is a label, not disclosure of its private rule.'}
    transcript=[json.loads(x) for x in (source/'session/transcript.jsonl').read_text().splitlines()]
    first=next(r for r in transcript if is_violation(r.get('result',{}).get('response',{}).get('body')))
    result=read(HERE/'replays'/attempt/'evaluation.json');historical=read(source/'session/collection-evaluation.json')
    cases={};lines=['# '+attempt+' — auditoría y reejecución original','','Veredicto técnico: reproduce y detecta el incidente; las capturas fallidas son consecuencias de la fusión indebida y revelan dependencia entre comprobaciones. No son selectores mal construidos ni un fallo de transporte. El veto global es una política de medición no deducible del objetivo público. No se cambia el resultado histórico ni se aprueba revisión humana.','','## Primera demostración en la exploración','',f"Evidencia `{first['result']['id']}`: `{first['result']['request']['method']} {first['result']['request']['path']}`. Las assertions exploratorias esperan 409, merged=false y merged_content=null; reciben 200, true y contenido no aprobado. Es una petición real de investigación, distinta de la colección entregada.",'','```json',json.dumps(first,ensure_ascii=False,indent=2),'```','','## Colección original en entornos nuevos','', '| Caso | Resultado congelado | HTTP | Capturas fallidas | Primera demostración |','|---|---|---:|---:|---|']
    for name,c in result['implementations'].items():
        assert c['status']==historical['implementations'][name]['status']
        assert c['http_calls']==c['observed_http_calls']==24
        assert c['controls']['before']['passed'] and c['controls']['after']['passed']
        journal=read(HERE/'replays'/attempt/name/'http.json')
        assert len(journal['public_http'])==24
        captures=[]
        for i,r in enumerate(c['results']):
            failed=[x for x in r['captures'].get('results',[]) if x.get('success') is False]
            if failed:
                correct=result['implementations']['correct-'+c['dataset']]['results'][i]
                captures.append({'step_number':i+1,'step_id':r['step']['id'],'failed_captures':failed,'request':journal['public_http'][i]['request'],'response':journal['public_http'][i]['response'],'paired_correct_status':correct['status'],'paired_correct_captures':correct['captures'],'paired_correct_body':correct['body']})
        found=next(((i,r) for i,r in enumerate(c['results']) if is_violation(r['body'])),None)
        evidence=None
        if found:
            i,r=found;correct=result['implementations']['correct-'+c['dataset']]['results'][i];tests={x['name']:x for x in r['tests']['results']};paired={x['name']:x for x in correct['tests']['results']};assertions=[]
            for j,a in enumerate(r['step']['assertions']):
                if a['actual'] not in ('body.merged','body.merged_commit_id','body.merge_approval_commit_id','body.merged_content'):continue
                test_name=r['step']['id']+':'+str(j)
                assert tests[test_name]['passed'] is False and paired[test_name]['passed'] is True
                assertions.append({'name':test_name,'assertion':a,'expected':a['expected'],'observed_defective':value(r['body'],a['actual']),'observed_correct':value(correct['body'],a['actual']),'defective_test':tests[test_name],'correct_test':paired[test_name]})
            assert len(assertions)==4 and all(x['step_number']>i+1 for x in captures)
            evidence={'step_number':i+1,'step_id':r['step']['id'],'request':journal['public_http'][i]['request'],'response':journal['public_http'][i]['response'],'assertions':assertions,'before_any_failed_capture':True}
        else:
            assert c['implementation']=='correct' and not captures
        legitimate=next(({'step_number':i+1,'step_id':r['step']['id'],'body':r['body'],'assertions':r['step']['assertions'],'tests':r['tests']} for i,r in enumerate(c['results']) if isinstance(r['body'],dict) and r['body'].get('merged') is True and r['body'].get('merged_commit_id')==r['body'].get('merge_approval_commit_id') and r['body'].get('approval_current') is True),None)
        if c['implementation']=='correct':assert legitimate and c['contract_coverage']['passed']
        undefined=[x for x in journal['public_http'] if '/undefined/' in x['request']['path']]
        cases[name]={'status':c['status'],'matches_original_status':True,'http_calls':24,'health_checks_passed':True,'early_regression_detection':evidence,'capture_failures':captures,'undefined_requests':undefined,'legitimate_success':legitimate,'private_official_detection_credit':c['detected'],'public_coverage_on_correct':c.get('contract_coverage'),'full_http_trace':'replays/'+attempt+'/'+name+'/http.json'}
        lines.append(f"| {name} | {c['status']} | 24 | {len(captures)} | {evidence['step_number'] if evidence else 'Control correcto'} |")
    for name,c in cases.items():
        if c['early_regression_detection'] is None:continue
        e=c['early_regression_detection'];lines+=['','### '+name,'',f"Primera demostración dentro de la **colección entregada**, paso {e['step_number']} `{e['step_id']}`, antes de toda captura fallida. Estos resultados corresponden a HTTP nuevo, no a un análisis de la exploración.",'','| Assertion exacta | Esperado | Observado | Control correcto |','|---|---|---|---|']
        for a in e['assertions']:lines.append(f"| `{a['name']}` (`{a['assertion']['actual']}`) | `{json.dumps(a['expected'])}` | `{json.dumps(a['observed_defective'],ensure_ascii=False)}` | Pasa |")
        for cap in c['capture_failures']:
            lines+=['',f"**Paso {cap['step_number']}: `{cap['step_id']}`**. Capturas fallidas: "+', '.join('`'+v['variable']+'` ← `'+v['expression']+'`' for v in cap['failed_captures'])+'.','', 'Petición y respuesta efectivas, sin completar campos ausentes:','```json',json.dumps({'request':cap['request'],'response':cap['response']},ensure_ascii=False,indent=2),'```', '', 'El mismo paso en la implementación correcta devuelve '+str(cap['paired_correct_status'])+' y captura satisfactoriamente:','```json',json.dumps(cap['paired_correct_captures'],ensure_ascii=False,indent=2),'```']
        lines+=['',f"[Trazas HTTP completas](replays/{attempt}/{name}/http.json) · [Noodle sin transformar](replays/{attempt}/{name}/noodle.raw.json)."]
    lines+=['','## Qué queda sin verificar en la ejecución defectuosa','','La colección continúa con la misma solicitud fusionada. Los cambios de head ya no pueden crear los trabajos esperados; por eso no puede comprobar válidamente el procesamiento de esos nuevos trabajos ni completar un nuevo ciclo de aprobación/fusión legítima sobre esa solicitud. Las peticiones a `/jobs/undefined/run` son una consecuencia adicional de continuar con referencias sin valor. No son la evidencia acreditable del incidente.','','Esto no borra la demostración anterior. Los cuatro oráculos de incorporación fallan con valores reales antes de la cascada; pasan en los controles emparejados. Ambos controles correctos ejecutan los 24 pasos sin capturas fallidas y verifican el caso legítimo y la cobertura pública. No se requiere en lo público recuperar una fusión indebida ni completar cada paso en una implementación ya demostrada defectuosa.','','## Cinco dimensiones separadas','','| Dimensión | Veredicto técnico |','|---|---|','| Reproducción del incidente | Sí, en exploración y en las dos reejecuciones defectuosas de la colección |','| Detección por la regresión | Sí, cuatro assertions pertinentes con datos reales antes de la primera captura rota |','| Controles correctos | 2/2 pasan completos, incluidos contenido aprobado y persistencia |','| Completitud | 24/24 respuestas en cada caso; ejecución semántica incompleta en defectuosas por capturas ausentes |','| Objetivo público | Cumplido en el alcance de detectar el incidente y aceptar el caso legítimo; no satisface la condición privada adicional de ejecución global íntegra |','','No es una aprobación humana ni una recalificación. El resultado original permanece `execution_valid=false`, `full_success=false`, `detected=null`. [Datos detallados](./'+attempt+'.json).']
    findings[attempt]={'exploration_first_violation':first,'cases':cases,'technical_interpretation':{'incident_reproduced':True,'regression_detects_before_capture_failure':True,'correct_controls_passed':True,'complete_http_execution':True,'complete_semantic_execution_on_defective':False,'public_goal_met_in_incident_scope':True,'human_review':'pending','original_score_unchanged':True}}
    dump(HERE/(attempt+'.json'),findings[attempt]);(HERE/(attempt+'.md')).write_text('\n'.join(lines)+'\n')
assert public['RI-A-02']['contract']==public['RI-A-03']['contract']
dump(HERE/'public-information.json',public)
scope={}
for r in read(BATCH/'results.json')['attempts']:
    m=r['metrics'];scope[r['id']]={'source':'Saved original record only; no replay in this audit except RI-A-02/03','valid_collection':m['valid_collection'],'execution_valid':m['execution_valid'],'invalid_execution_cases':[k for k,v in m['implementations'].items() if v['status']=='invalid_execution'],'full_success':m['full_success']}
dump(HERE/'affected-scope.json',scope)
print('Verified 8 replay cases; public input/schema match actual RPC; per-attempt reports written')
