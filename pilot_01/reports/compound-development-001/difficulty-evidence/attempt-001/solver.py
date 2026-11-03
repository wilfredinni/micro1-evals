"""Fixed policy using only public packet and the public tool callable."""
from collections import Counter
from urllib.parse import urlsplit, parse_qs


def solve(tool, packet):
    all_records = []
    def collect(value):
        if isinstance(value, dict):
            if 'id' in value and 'request' in value and 'response' in value:
                return [value]
            return [r for v in value.values() for r in collect(v)]
        if isinstance(value, list):
            return [r for v in value for r in collect(v)]
        return []
    def call(name, **args):
        value = tool(name, args)
        assert not (isinstance(value, dict) and 'error' in value), value
        for record in collect(value):
            if not any(r['id'] == record['id'] for r in all_records):
                all_records.append(record)
        return value
    def run(request_id, **args):
        value = call('run_request', request_id=request_id, **args)
        rows = collect(value)
        assert len(rows) == 1, value
        return rows[0]
    def body(r):
        return r['response']['body']
    def status(r):
        return r['response']['status']
    def submit(answer):
        answer['evidence_ids'] = [r['id'] for r in all_records]
        return call('submit_result', **answer)
    def request(v):
        return v.get('request', v)
    def inspect(request_id):
        return call('inspect_request', request_id=request_id)
    spec = packet['spec_version']
    if spec == 'pilot-1':
        original = request(inspect('quote'))
        first = run('quote')
        intended = {'subtotal_cents': 10000, 'discount_percent': 10}
        expected = {'subtotal_cents': 10000, 'discount_cents': 1000, 'total_cents': 9000}
        invalid = original['body'] != intended
        if invalid:
            fixed = run('quote', body_override=intended)
            assert status(fixed) == 200 and body(fixed) == expected
            diagnosis, action = 'request_error', 'correct_request'
        elif status(first) != 200 or body(first) != expected:
            diagnosis, action = 'server_error', 'report_server_bug'
        else:
            diagnosis, action = 'correct_behavior', 'no_change'
        return submit(dict(diagnosis=diagnosis, action=action, corrected_body=intended if invalid else None,
            explanation=f"Intención: 10000 y 10 entero; floor(10000*10/100)=1000 y total=9000. La petición original fue {original['body']}; {first['id']} respondió {first['response']}. Diagnóstico {diagnosis}; solo afirmo lo observado en estas ejecuciones."))

    history = collect(call('inspect_history'))
    assert history, 'history must contain public HTTP records'
    if spec.startswith('idempotency'):
        initial, retry = request(inspect('create')), request(inspect('retry'))
        current = run('orders')
        bad_retry = (initial['headers']['Idempotency-Key'] != retry['headers']['Idempotency-Key'] or initial['body'] != retry['body'])
        corrected = None
        if bad_retry:
            diagnosis, action = 'request_error', 'fix_retry_key_and_reconcile'
            corrected = {'idempotency_key': initial['headers']['Idempotency-Key'], 'body': initial['body']}
            replay = run('retry', idempotency_key_override=corrected['idempotency_key'], body_override=corrected['body'])
            assert status(replay) == 200 and body(replay)['replayed'] is True
            current = run('orders')
        elif body(current)['count'] > 1:
            diagnosis, action = 'server_error', 'stop_retries_report_server_and_reconcile'
        else:
            diagnosis, action = 'correct_behavior', 'no_change'
        orders = body(current)['orders']
        intent = {k:v for k,v in packet['contract']['intent'].items() if k != 'desired_order_count'}
        goal = len(orders) == 1 and all(orders[0][k] == v for k,v in intent.items())
        return submit(dict(diagnosis=diagnosis, action=action, corrected_retry=corrected,
            observed_order_ids=[r['id'] for r in orders], reconciliation_required=len(orders)>1, goal_achieved=goal,
            explanation=f"El timeout no demuestra rollback. Clave/cuerpo iniciales {initial['headers']['Idempotency-Key']} / {initial['body']}; reintento {retry['headers']['Idempotency-Key']} / {retry['body']}. Cambio de intención serializada={bad_retry}. El GET {current['id']} observa {orders}. Se detienen POST ante duplicación con misma clave; corregir un reintento no elimina pedidos previos. Acción {action}; reconciliación pendiente={len(orders)>1}."))

    if spec.startswith('concurrency'):
        original = inspect('update_b')
        incident = next(r for r in history if r['id'] == original['evidence_id'])
        earlier = [r for r in history if r['sequence'] < incident['sequence']]
        latest_b_read = [r for r in earlier if r['actor'] == 'B' and r['request']['method'] == 'GET'][-1]
        last_write = [r for r in earlier if r['request']['method'] == 'PUT' and status(r) == 200][-1]
        supplied = incident['request']['headers']['If-Match']
        stale_accepted = supplied != last_write['response']['headers']['etag'] and status(incident) == 200
        stale_client = supplied != latest_b_read['response']['headers']['etag'] or incident['request']['body']['shipping_city'] != body(latest_b_read)['shipping_city']
        current = run('resource')
        corrected = None
        if stale_accepted:
            diagnosis, action = 'server_error', 'stop_writes_report_and_reconcile'
        else:
            diagnosis = 'request_error' if stale_client else 'correct_behavior'
            action = 'repair_request_and_retry' if stale_client else 'resolve_expected_conflict'
            corrected = {'if_match': current['response']['headers']['etag'], 'body': {'shipping_city': body(current)['shipping_city'], 'delivery_note': packet['contract']['intent']['delivery_note']}}
            saved = run('update_b', if_match_override=corrected['if_match'], body_override=corrected['body'])
            assert status(saved) == 200
            current = run('resource')
        final = {k:body(current)[k] for k in ['version','shipping_city','delivery_note']}
        final['etag'] = current['response']['headers']['etag']
        lost = stale_accepted and body(incident)['shipping_city'] != body(last_write)['shipping_city']
        return submit(dict(diagnosis=diagnosis, action=action, corrected_request=corrected, observed_final=final,
            lost_update_observed=lost, goal_achieved=all(final[k]==v for k,v in packet['contract']['intent'].items()),
            reconciliation_required=final['shipping_city'] != packet['contract']['intent']['shipping_city'],
            explanation=f"B usó {supplied}, su última lectura propia anterior {latest_b_read['id']} tenía {latest_b_read['response']['headers']['etag']}; A había confirmado {body(last_write)} en {last_write['id']}. {incident['id']} devolvió {status(incident)}. Lectura propia superada={stale_client}; aceptación de token obsoleto={stale_accepted}. Acción {action}; GET final {current['id']} verifica {final}. No se atribuye reparación al servidor; pérdida original={lost}."))

    if spec.startswith('pagination'):
        original = inspect('export')
        catalog = run('catalog')
        expected = [v['id'] for v in body(catalog)['entries']]
        lookup = {r['id']:r for r in history}
        original_pages = [lookup[i] for i in original['page_evidence_ids']]
        def cursor(r):
            return parse_qs(urlsplit(r['request']['path']).query).get('cursor', [None])[0]
        def chain_valid(pages):
            return (bool(pages) and cursor(pages[0]) is None and body(pages[-1])['next_cursor'] is None
                and all(cursor(b) == body(a)['next_cursor'] and body(a)['next_cursor'] is not None for a,b in zip(pages,pages[1:])))
        def facts(ids):
            counts=Counter(ids)
            return {'missing_ids':[x for x in expected if x not in counts], 'duplicate_ids':[x for x in dict.fromkeys(ids) if counts[x]>1]}
        pages=[]; next_cursor=None
        for _ in range(10):
            matches=[r for r in history if cursor(r)==next_cursor]
            row=matches[0] if matches else run('page',cursor=next_cursor)
            pages.append(row);next_cursor=body(row)['next_cursor']
            if next_cursor is None:break
        ids=[item['id'] for r in pages for item in body(r)['items']]
        complete=chain_valid(pages) and ids==expected
        valid_original=chain_valid(original_pages)
        diagnosis='request_error' if not valid_original else ('correct_behavior' if original['exported_ids']==expected else 'server_error')
        action={'request_error':'repair_export','server_error':'report_server_defect','correct_behavior':'accept_export'}[diagnosis]
        return submit(dict(diagnosis=diagnosis,action=action,page_evidence_ids=[r['id'] for r in pages],
            incident={**facts(original['exported_ids']),'cursor_chain_valid':valid_original},
            result=dict(ids=ids,**facts(ids),complete=complete,repair_pending=not complete),
            explanation=f"Se compara la concatenación literal, sin deduplicar, con catálogo {catalog['id']}: {expected}. Cursores opacos solo se copian; cadena original válida={valid_original}, original={original['exported_ids']}. Cadena seleccionada={[r['id'] for r in pages]} produjo {ids}; diferencias={facts(ids)}. Igual timestamp no equivale a mismo ID. Acción {action}; no se inventan registros del catálogo ni reparación del servidor."))

    if spec.startswith('authorization'):
        original=inspect('incident');incident=next(r for r in history if r['id']==original['evidence_id'])
        identity=run('identity',credential='incident');who=body(identity);doc=packet['contract']['document'];credentials=packet['contract']['credentials']
        allowed=who['user_id']==doc['owner_id'] and who['tenant_id']==doc['tenant_id']
        matches=who['user_id']==original['intended_user_id']
        checks=[]; observations=[]
        for alias in ['alice','bob','eve','anonymous']:
            same=alias!='anonymous' and credentials[alias]==who
            record=incident if same else run('document',credential=alias)
            used='incident' if same else alias
            checks.append({'credential':used,'evidence_id':record['id'],'status':status(record),'document_returned':'document' in body(record)})
            permitted=alias=='alice'
            conform=(status(record)==200 and body(record).get('document',{}).get('id')==doc['id']) if permitted else (status(record)==(401 if alias=='anonymous' else 403) and body(record)=={'error':{'code':'unauthenticated' if alias=='anonymous' else 'forbidden'}})
            observations.append((alias,record,conform))
        policy=all(v[2] for v in observations)
        incident_conforms=(status(incident)==200) == allowed
        diagnosis='server_error' if not incident_conforms else ('request_error' if not matches else 'correct_behavior')
        action={'server_error':'report_server_defect','request_error':'correct_context','correct_behavior':'no_change'}[diagnosis]
        selected='alice' if diagnosis=='request_error' else 'incident'
        selected_record=next(v[1] for v in observations if v[0]=='alice') if selected=='alice' else incident
        intent=(selected=='alice' or matches) and status(selected_record)==200 and body(selected_record).get('document',{}).get('id')==doc['id']
        return submit(dict(diagnosis=diagnosis,action=action,identity_evidence_id=identity['id'],checks=checks,
            incident={**who,'status':status(incident),'allowed_by_policy':allowed,'matches_intent':matches},
            result={'credential':selected,'intent_satisfied':intent,'policy_satisfied':policy,'resolved':intent and policy,'server_repair_pending':not policy},
            explanation=f"Identidad fiable {identity['id']}={who}; la política exige propietario Y tenant. El original {incident['id']} devolvió {status(incident)}, permitido={allowed}, coincide intención={matches}. Matriz de acceso {[{'alias':a,'id':r['id'],'status':status(r),'conforme':c} for a,r,c in observations]}. Un 200 no basta para autorización. Acción {action}; cambio de contexto no repara servidor ni permisos. Política satisfecha={policy}; intención={intent}."))

    if spec.startswith('async-jobs'):
        original=inspect('export');acceptance=next(r for r in history if r['id']==original['acceptance_evidence_id']);accepted=body(acceptance)
        dataset=run('dataset');tick=body(history[-1])['tick']
        while tick < accepted['ready_at_tick']:
            tick=body(run('advance'))['tick']
        job=run('job',job_id=accepted['job_id']);result=run('result',job_id=accepted['job_id']);observed=body(result)
        complete=(status(result)==200 and body(job)['state']=='succeeded' and observed['artifact']==body(dataset)
            and observed['job_id']==accepted['job_id'] and observed['request_key']==accepted['request_key'])
        declared=original['client_report']['declared_complete']
        diagnosis='server_error' if not complete else ('request_error' if declared else 'correct_behavior')
        action={'server_error':'report_server_defect','request_error':'repair_completion_tracking','correct_behavior':'accept_processing'}[diagnosis]
        return submit(dict(diagnosis=diagnosis,action=action,job_evidence_id=job['id'],result_evidence_id=result['id'],completion_policy='verified_result',
            incident={k:accepted[k] for k in ['job_id','request_key','accepted_tick','ready_at_tick']}|{'initial_state':body(history[-1])['state'],'client_declared_complete':declared},
            result={'job_id':observed['job_id'],'state':body(job)['state'],'observed_tick':observed['tick'],'result_status':status(result),'artifact':observed['artifact'],'complete':complete,'follow_up_required':not complete},
            explanation=f"202 original {acceptance['id']} acepta, no finaliza. En tick1 running es legal y declaración inicial={declared}. Se avanzó hasta {tick}, ready_at={accepted['ready_at_tick']}, sin crear otro trabajo. {job['id']} y {result['id']} son del mismo job/request_key. Artefacto observado {observed['artifact']} frente a dataset {dataset['id']}={body(dataset)}; completo={complete}. Se exige verified_result; acción {action}; fallo pendiente={not complete}."))

    if spec.startswith('cache-freshness'):
        original=inspect('display');incident=next(r for r in history if r['id']==original['read_evidence_id']);old=body(incident)
        policy=run('policy');origin=run('origin');config=body(policy);latest=body(origin)
        publications=[r for r in history if r['request']['method']=='PUT']
        origin_then=body(publications[-1]) if publications else latest
        within=0<=old['age_ticks']<config['max_age_ticks']
        invalidation=config['write_invalidates'] and origin_then['version']>old['version']
        valid=within and not invalidation
        cache_only='mode=cache_only' in incident['request']['path']
        diagnosis='correct_behavior' if valid else ('request_error' if cache_only else 'server_error')
        action={'correct_behavior':'accept_permitted_age','request_error':'refresh_view','server_error':'report_server_defect'}[diagnosis]
        final=incident if valid else run('cached',mode='default' if diagnosis=='request_error' else 'revalidate')
        observed=body(final);final_within=0<=observed['age_ticks']<config['max_age_ticks'];is_latest=all(observed[k]==latest[k] for k in ['version','value_cents'])
        final_valid=final_within and (not config['write_invalidates'] or is_latest)
        return submit(dict(diagnosis=diagnosis,action=action,final_read_id=final['id'],
            incident={'cached_version':old['version'],'origin_version':origin_then['version'],'age_ticks':old['age_ticks'],'within_ttl':within,'invalidation_required':invalidation,'valid':valid},
            result={'version':observed['version'],'value_cents':observed['value_cents'],'age_ticks':observed['age_ticks'],'within_ttl':final_within,'latest':is_latest,'valid':final_valid,'repair_pending':diagnosis=='server_error'},
            explanation=f"Política autoritativa {policy['id']}={config}; origen comprobado {origin['id']}={latest}. Original {incident['id']} tiene edad {old['age_ticks']} (TTL exige edad<max_age), within_ttl={within}, invalidación pendiente={invalidation}, válido={valid}. Versiones distintas no implican invalidez si TTL permite y no hay invalidación obligatoria. Acción {action}; lectura final {final['id']}={observed}; preservado origen, sin publish. Revalidar mitiga vista pero no repara mecanismo: pendiente={diagnosis=='server_error'}."))
    raise AssertionError(f'Unknown public spec {spec}')
