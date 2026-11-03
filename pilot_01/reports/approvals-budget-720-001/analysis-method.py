import copy
from datetime import datetime
import html
import json
from pathlib import Path

from pilot.adapter import write_json
from pilot.approvals_budget import BASELINE, ORDER, DIMENSIONS, digest, read, timing, verify
from pilot.codex_runner import verify_start

root = Path('reports/approvals-budget-720-001')
protocol = verify(root)
results = read(root/'results.json')
assert len(results['attempts']) == 5 and not results['not_started'] and results['stop_reason'] is None
assert [r['id'] for r in results['attempts']] == ORDER
freeze_time = datetime.fromisoformat(read(root/'freeze.json')['created_at_utc'])
expected = read(root/'frozen/task.json')
inputs = {k:v for k,v in expected.items() if k != 'tools'}
threads, intervals, rows = [], [], []
old_rows = {r['id']:r for r in read(BASELINE/'results.json')['attempts']}

def yes(value):
    return 'Sí' if value is True else 'No' if value is False else 'No evaluable'

def num(value):
    return 'Desconocido' if value is None else f'{value:.3f}'

def changes(a,b,path='$'):
    if type(a) is not type(b):return [{'path':path,'before':a,'after':b}]
    if isinstance(a,dict):
        out=[]
        for k in sorted(a.keys()|b.keys()):
            if k not in a or k not in b:out.append({'path':path+'.'+k,'before_present':k in a,'after_present':k in b,'before':a.get(k),'after':b.get(k)})
            else:out.extend(changes(a[k],b[k],path+'.'+k))
        return out
    if isinstance(a,list):
        if len(a)!=len(b):return [{'path':path,'before':a,'after':b}]
        return [entry for i,(x,y) in enumerate(zip(a,b)) for entry in changes(x,y,f'{path}[{i}]')]
    return [] if a==b else [{'path':path,'before':a,'after':b}]

def event_timings(rpc):
    items=[];turn=None
    for row in rpc:
        m=row['message'];p=m.get('params',{})
        if m.get('method')=='item/completed':
            i=p['item'];start=i.get('startedAtMs');end=i.get('completedAtMs')
            items.append({k:i.get(k) for k in ('type','id','startedAtMs','completedAtMs','durationMs')}|
                {'reported_item_interval_ms':end-start if start is not None and end is not None else None})
        if m.get('method')=='turn/completed':
            turn={k:p['turn'].get(k) for k in ('status','error','startedAt','completedAt','durationMs')}
    return {'turn_completion_reported_by_client':turn,'items':items,
        'interpretation':'Item timestamps are client event lifetimes, not measured backend reasoning/generation/queue times. Zero-length reasoning items do not imply zero reasoning time.'}

for row in results['attempts']:
    identity=row['id'];folder=root/identity
    rpc=[json.loads(s) for s in (folder/'codex-rpc.jsonl').read_text().splitlines()]
    start=[r for r in rpc if r['direction']=='to_codex' and r['message'].get('method')=='turn/start']
    thread=[r for r in rpc if r['direction']=='to_codex' and r['message'].get('method')=='thread/start']
    assert len(start)==len(thread)==1
    assert json.loads(start[0]['message']['params']['input'][0]['text'])==inputs
    assert read(folder/'agent-input.json')==inputs and read(folder/'session/task.json')==expected
    assert datetime.fromisoformat(start[0]['recorded_at_utc']) > freeze_time
    params=thread[0]['message']['params']
    assert params['baseInstructions']==protocol['base_instructions'] and params['developerInstructions']==''
    assert params['dynamicTools']==[{'type':'function','name':t['name'],'description':t['description'],'inputSchema':t['parameters']} for t in expected['tools']]
    preflight=read(folder/'preflight.json');verify_start(preflight)
    assert read(folder/'isolation.json')['config']==protocol['client_config']
    assert read(folder/'isolation.json')['private_file_read_blocked'] is True
    assert row['metadata']['wall_time_limit_seconds']==720 and row['metadata']['http_request_limit']==24
    assert row['metadata']['coordinator_retries']==0 and row['metadata']['codex_cli_version']==protocol['versions']['codex']
    threads.append(preflight['thread']['id'])
    intervals.append({'id':identity,'start':rpc[0]['recorded_at_utc'],'turn_start':start[0]['recorded_at_utc'],'end':rpc[-1]['recorded_at_utc']})
    times=read(folder/'timing.json');assert times==timing(folder)
    submissions=[c for c in times['calls'] if c['tool']=='submit_result']
    edits=[{'from_call':a['number'],'to_call':b['number'],'changes':changes(a['arguments'],b['arguments'])} for a,b in zip(submissions,submissions[1:])]
    events=event_timings(rpc)
    write_json(folder/'client-timestamps.json',events)
    write_json(folder/'submission-corrections.json',{'agent_only':True,'manual_edits':False,'corrections':edits})
    if row['metrics']:
        replay=read(folder/'session/collection-replays/evaluation.json')
        attribution={}
        for case,metric in row['metrics']['implementations'].items():
            observed=replay['implementations'][case]['results'];witnesses=metric['attributed_detections']
            detail={'first_detection':None,'interruption':None,'infrastructure_or_provider_error':row['metadata'].get('provider_errors',[])}
            if witnesses:
                w=witnesses[0];n=w['step_number'];actual=observed[n-1];paired=replay['implementations'][w['paired_control']]['results'][n-1]
                detail['first_detection']={**w,'assertion':actual['step']['assertions'][w['assertion_index']],'actual_response':{'status':actual['status'],'body':actual['body']},'paired_response':{'status':paired['status'],'body':paired['body']}}
            stop=metric['completeness']['first_interruption']
            if stop:
                n=stop['step_number'];actual=observed[n-1];paired=replay['implementations']['correct-'+metric['dataset']]['results'][n-1]
                earlier=[v for v in observed[:n-1] if isinstance(v.get('body'),dict) and v['body'].get('merged') and v['body'].get('merged_commit_id')!=v['body'].get('merge_approval_commit_id') and v['body'].get('mr_id')==(actual.get('body') or {}).get('mr_id')]
                cause='documented already_merged after an earlier unauthorized merge of the same request' if stop['response_error']=='already_merged' and earlier else 'not attributed automatically; inspect preserved evidence'
                detail['interruption']={**stop,'submitted_step':actual['step'],'actual_response':{'status':actual['status'],'body':actual['body']},'paired_response':{'status':paired['status'],'body':paired['body']},'attribution':cause}
            attribution[case]=detail
        write_json(folder/'attribution.json',attribution)
    replay_times=read(folder/'session/collection-evaluation.json')
    write_json(folder/'replay-timing.json',{'total_reported_seconds':replay_times.get('duration_seconds'),'limit_per_environment_seconds':180,'environments':{c:r.get('duration_seconds') for c,r in replay_times.get('implementations',{}).items()},'note':'Post-turn replay timings; not charged to the 720-second agent deadline.'})
    new={**row,'client_turn_duration_ms':(events['turn_completion_reported_by_client'] or {}).get('durationMs'),
        'submission_corrections':edits,'source':str(folder),'cohort':'B720','semantic_status':'evaluated' if row['metrics'] else 'not_evaluable',
        'human_review':{'status':'pending','reviewer':None,'score':None,'approved':None}}
    rows.append(new)
assert len(set(threads))==5
assert all(datetime.fromisoformat(a['end']) < datetime.fromisoformat(b['start']) for a,b in zip(intervals,intervals[1:]))

historical=[]
(root/'historical-timing').mkdir()
for identity in ('P1-B','P2-B','P3-B'):
    old=old_rows[identity];times=timing(BASELINE/identity)
    rpc=[json.loads(s) for s in (BASELINE/identity/'codex-rpc.jsonl').read_text().splitlines()]
    events=event_timings(rpc)
    write_json(root/'historical-timing'/f'{identity}.json',{'timing':times,'client_timestamps':events})
    historical.append({'id':identity,'cohort':'B360','budget_seconds':360,'delivery_accepted':times['accepted'],
        'delivery_within_budget':times['accepted_within_budget'],'timing':{k:v for k,v in times.items() if k not in ('calls','format_rejections')},
        'format_rejections':len(times['format_rejections']),'metrics':old['metrics'],'termination':old['termination'],
        'http_calls':read(BASELINE/identity/'session/metadata.json')['http_calls'],
        'client_turn_duration_ms':(events['turn_completion_reported_by_client'] or {}).get('durationMs'),
        'source':str((BASELINE/identity).relative_to(root.parent.resolve()))})
write_json(root/'comparison.json',{'new_B720':rows,'historical_B360':historical,'cohorts_pooled':False,
    'causal_effect':None,'equivalence_claim':False,'general_reliability_claim':False,'human_review':'pending'})
write_json(root/'verification.json',{'actual_order':[r['id'] for r in rows],'expected_order':ORDER,
    'five_unique_independent_threads':True,'sixth_attempt_started':False,'intervals':intervals,
    'all_inputs_tools_config_model_effort_versions_match_freeze':True,'freeze_precedes_every_turn':True,
    'baseline_unchanged':True,'freeze_sha256':digest(root/'freeze.json'),'human_review':'pending'})

review=root/'review';review.mkdir()
sections=[];packets=[]
for row in rows:
    identity=row['id'];folder=root/identity;metrics=row['metrics'];times=read(folder/'timing.json')
    original=read(folder/'session/human-review.json')
    transcript=[json.loads(s) for s in (folder/'session/transcript.jsonl').read_text().splitlines()]
    collection=original['submission']['collection'] if original['submission'] else None
    packet={'model':protocol['model'],'effort':protocol['reasoning_effort'],'condition':'B','budget_seconds':720,'id':identity,'status':'pending','reviewer':None,'score':None,'approved':None,'blinded':False,
        'task':original['task'],'submission':original['submission'],'evidence':original['evidence'],
        'transcript':transcript,'metrics_v2':metrics,'diagnostic_evidence':row['diagnostic_evidence'],
        'timing':times,'submission_corrections':row['submission_corrections'],
        'criteria':{'contract_application':None,'evidence_based_explanation':None,'regression_scope_and_limits':None},
        'note':'No human review has been performed. Automatic checks and host analysis are not Carlos approvals.'}
    write_json(review/f'{identity}.json',packet);packets.append({'id':identity,'status':'pending','reviewer':None,'approved':None,'file':identity+'.json'})
    def block(title,value):return '<h3>'+html.escape(title)+'</h3><pre>'+html.escape(json.dumps(value,ensure_ascii=False,indent=2))+'</pre>'
    sections.append('<section id="'+identity+'"><h2>'+identity+'</h2><p>Revisión humana pendiente. gpt-6-astra / xhigh; condición B, 720 segundos; revisión no ciega. Sin aprobación registrada.</p>'+
        '<p><a href="'+identity+'.json">Paquete completo JSON</a> · <a href="../'+identity+'.md">Informe y secuencia</a> · <a href="../'+identity+'/codex-rpc.jsonl">Mensajes completos</a></p>'+
        block('Entrega original completa',original['submission'])+block('Dimensiones v2',metrics)+
        block('Rechazos y correcciones del agente',{'rejected':times['format_rejections'],'corrections':row['submission_corrections']})+
        '<details><summary>Contrato y todas las peticiones/respuestas</summary>'+block('Contrato',original['task']['contract'])+block('Transcript completo',transcript)+'</details>'+
        block('Criterios pendientes',packet['criteria'])+'</section>')
    lines=[f'# {identity}: B a 720 segundos','',
        'Revisión humana pendiente. Las comprobaciones automáticas no son aprobaciones de Carlos.','',
        f'Entrega aceptada: **{yes(row["delivery_accepted"])}**. Dentro del presupuesto: **{yes(row["delivery_within_budget"])}**. Terminación: `{row["termination"]["status"]}`. HTTP de exploración: {row["http_calls"]}/24.','',
        f'La petición de la entrega aceptada llegó en {num(times["acceptance_request_seconds"])} s y la respuesta de aceptación quedó registrada en {num(times["acceptance_response_seconds"])} s. El instante interno de aceptación queda entre ambos registros.','',
        f'[Entrega original]({identity}/session/submission.json) · [Evidencia y todas las propuestas]({identity}/session/transcript.jsonl) · [Mensajes completos]({identity}/codex-rpc.jsonl) · [Paquete humano](review/{identity}.json).','',
        '## Dimensiones semánticas','']
    if metrics:
        lines += ['| Entorno | Detección | Control correcto | HTTP / previstos | Prefijo confiable | Interrupción |','| --- | --- | --- | --- | --- | --- |']
        for case,env in metrics['implementations'].items():
            c=env['completeness'];interruption=c['first_interruption'];note='Ninguna' if interruption is None else f"Paso {interruption['step_number']}: "+', '.join(interruption['reasons'])
            lines.append(f'| {case} | {yes(env["detected"]) if env["implementation"]!="correct" else "No aplica"} | {yes(env["correct_control_passed"]) if env["implementation"]=="correct" else "No aplica"} | {c["http_steps"]}/{c["planned_steps"]} | {c["trusted_prefix_steps"]} | {note} |')
        lines+=['',f'[Métricas v2]({identity}/evaluation-v2.json) · [Testigos y atribución con respuestas pareadas]({identity}/attribution.json). Control legítimo: {yes(row["legitimate_control_verified"])}. Evidencia diagnóstica respaldada automáticamente: {yes((row["diagnostic_evidence"] or {}).get("supported"))}.','']
    else:lines+=['Sin colección aceptada o evidencia suficiente de replay: las dimensiones semánticas no son evaluables. No se convierten en detección negativa.','']
    lines+=['## Presupuesto y tiempos observados','',
        '| Medición | Segundos |','| --- | --- |']
    for label,key in [('Límite compartido del turno','session_limit_seconds'),('Turno del coordinador','turn_seconds'),('Atención local a todas las herramientas','local_tool_handling_seconds'),('Procesos Noodle, dentro de herramientas','noodle_process_seconds'),('HTTP informado por Noodle, dentro de lo anterior','reported_http_seconds'),('Fuera de la atención local a herramientas; causa desconocida','outside_local_tool_handling_seconds'),('Última respuesta HTTP, desde inicio','last_http_response_seconds'),('Desde última respuesta HTTP hasta cierre','after_last_http_response_seconds'),('Intento total con preparación, cierre y replays','attempt_including_setup_cleanup_replays_seconds')]:
        lines.append(f'| {label} | {num(times[key])} |')
    lines+=['',f'Duración de turno informada por el cliente: {num(row["client_turn_duration_ms"]/1000 if row["client_turn_duration_ms"] is not None else None)} s. [Timestamps de ítems y turno]({identity}/client-timestamps.json) · [Duraciones registradas de replay por entorno]({identity}/replay-timing.json).','',
        'Estas mediciones se superponen: no se suman herramientas, procesos Noodle y HTTP. El tiempo restante incluye componentes no separados; razonamiento, generación, cola y latencia del proveedor son desconocidos. Los intervalos de ítems del cliente no miden esos componentes. Los contadores de tokens son el último estado informado, potencialmente incompleto tras una interrupción.','',
        '## Todas las llamadas y entregas','',
        '| # | Herramienta / petición | Inicio s | Respuesta s | Atención local s | Resultado |','| --- | --- | --- | --- | --- | --- |']
    for c in times['calls']:
        args=c['arguments'];result=c['result'] or {};request=c['tool']
        if c['tool']=='run_request':request=args.get('method','?')+' '+args.get('path','?')
        outcome='Aceptada' if result.get('accepted') else (result.get('error') or {}).get('message',str((result.get('response') or {}).get('status','Sin respuesta')))
        lines.append(f'| {c["number"]} | `{request}` | {num(c["request_seconds"])} | {num(c["response_seconds"])} | {num(c["local_handling_seconds"])} | '+str(outcome).replace('|','\\|').replace('\n',' ')+' |')
    lines+=['',f'Rechazos de formato: **{row["format_rejections"]}**. [Todas las diferencias entre propuestas consecutivas]({identity}/submission-corrections.json). Son cambios realizados por el agente; no hubo edición manual.','']
    for edit in row['submission_corrections']:
        lines.append(f'- De llamada {edit["from_call"]} a {edit["to_call"]}: '+', '.join('`'+c['path']+'`' for c in edit['changes'])+'.')
    if collection:
        lines+=['','## Secuencia de la colección','', '| Paso | ID | Petición | Assertions |','| --- | --- | --- | --- |']
        for number,step in enumerate(collection['steps'],1):
            lines.append(f'| {number} | `{step["id"]}` | `{step["request"]["method"]} {step["request"]["path"]}` | {len(step["assertions"])} |')
    (root/f'{identity}.md').write_text('\n'.join(lines)+'\n')
write_json(review/'review-pending.json',{'status':'pending','reviewer':None,'approved':None,'attempts':packets})
(review/'index.html').write_text('<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Approvals B720 — revisión pendiente</title><style>body{font:16px/1.5 system-ui;max-width:1100px;margin:32px auto;padding:0 20px;color:#18232d}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f4f6f8;padding:16px;font-size:13px}section{border-top:2px solid #ccd4dc;margin-top:40px}a{color:#1758a5}</style><h1>Approvals B720: revisión humana pendiente</h1><p>Cinco intentos de desarrollo. No hay aprobación de Carlos ni puntuación humana registrada. Cada paquete conserva entregas, rechazos, evidencia, métricas v2 y tiempos.</p><nav>'+' · '.join('<a href="#'+r['id']+'">'+r['id']+'</a>' for r in rows)+'</nav>'+''.join(sections)+'</html>')
print(json.dumps([{'id':r['id'],'delivery':r['delivery_within_budget'],'accepted_by':r['timing']['acceptance_response_seconds'],'rejections':r['format_rejections'],'http':r['http_calls'],'termination':r['termination'],'dimensions':{k:r['metrics'][k] for k in DIMENSIONS} if r['metrics'] else None} for r in rows],ensure_ascii=False,indent=2))
