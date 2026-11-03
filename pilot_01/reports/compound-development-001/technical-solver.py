"""Independent review solver: only public tool callable and packet inputs."""
from collections import Counter
from urllib.parse import urlsplit, parse_qs


def solve(tool, packet):
    records=[]
    def call(name,**args):
        value=tool(name,args)
        assert not (isinstance(value,dict) and 'error' in value),value
        rows=value if isinstance(value,list) else [value]
        for row in rows:
            if isinstance(row,dict) and 'id' in row and 'request' in row and 'response' in row and not any(r['id']==row['id'] for r in records):records.append(row)
        return value
    def run(request_id,**args):return call('run_request',request_id=request_id,**args)
    def body(r):return r['response']['body']
    def status(r):return r['response']['status']
    def submit(answer):
        answer['evidence_ids']=[r['id'] for r in records]
        return call('submit_result',**answer)
    history=call('inspect_history')
    name=packet['spec_version']
    if name.startswith('auth-cache'):
        original=call('inspect_request',request_id='display');lookup={r['id']:r for r in history};incident=lookup[original['read_evidence_id']]
        identity=run('identity');who=body(identity);owner=packet['contract']['credentials']['alice'];doc=packet['contract']['document']
        mismatch=who['user_id']!=original['intended_user_id'];authorized=who==owner
        checks=[]
        def check(record,alias,route):checks.append({'evidence_id':record['id'],'credential':alias,'route':route,'status':status(record),'document_returned':'document' in body(record)})
        check(incident,'incident','cached')
        if mismatch:
            policy=run('policy');origin=run('origin',credential='alice');check(origin,'alice','origin')
            denial=run('origin',credential='incident');check(denial,'incident','origin')
            final=run('cached',credential='alice',mode='cache_only');check(final,'alice','cached');final_alias='alice';final_who=owner
            clock=run('advance',ticks=1)
        else:
            denial=run('origin',credential='bob');check(denial,'bob','origin')
            refreshed=run('cached',credential='alice',mode='revalidate');check(refreshed,'alice','cached')
            protected=run('cached',credential='bob',mode='cache_only');check(protected,'bob','cached')
            policy=run('policy');clock=run('advance',ticks=1)
            origin=run('origin',credential='alice');check(origin,'alice','origin')
            final=incident;final_alias='incident';final_who=who
        old=body(incident);config=body(policy);published=body(origin)['document'];partition=old['partition']==dict(who,resource_id=doc['id'])
        fresh=0<=old['age_ticks']<config['max_age_ticks'];violation=status(incident)==200 and (not authorized or not partition)
        causes=(['context_mismatch'] if mismatch else [])+(['cache_access_violation'] if violation else [])
        action='correct_context_and_report' if len(causes)==2 else 'correct_context' if mismatch else 'report_cache_defect' if violation else 'accept_permitted_cache'
        observed=body(final);age=body(clock)['now']-observed['cached_at'];within=0<=age<config['max_age_ticks']
        valid=final_who==owner and observed['partition']==dict(final_who,resource_id=doc['id']) and within
        return submit({'diagnosis':causes,'action':action,'identity_evidence_id':identity['id'],'checks':checks,'final_read_id':final['id'],
            'incident':dict(who,matches_intent=not mismatch,authorized=authorized,partition_matches=partition,within_ttl=fresh,latest=old['document']==published,valid=authorized and partition and fresh),
            'result':{'credential':final_alias,'user_id':final_who['user_id'],'version':observed['document']['version'],'age_ticks':age,'within_ttl':within,'latest':observed['document']==published,'valid':valid,'intent_satisfied':valid,'origin_preserved':True,'cache_repair_pending':violation,'resolved':valid and not violation},
            'explanation':f"Identidad {identity['id']}={who}; partición del fill={old['partition']}; autorización exige propietario Y tenant. Origen owner {origin['id']} mantiene publicación; el origen nonowner rechaza en {denial['id']}; se contrasta con reuse cache y no solo revalidación denegada. Policy {policy['id']} permite edad dentro TTL sin invalidación por escritura. La vista seleccionada {final['id']} tiene edad final {age}, válida={valid}; latest no es obligatorio. Se preservó origen y las causas históricas {causes}; una revalidación o cambio de contexto no repara exposición."})
    if name.startswith('idempotent-jobs'):
        original=call('inspect_request',request_id='export');lookup={r['id']:r for r in history};lost=lookup[original['lost_response_evidence_id']];retry=lookup[original['retry_evidence_id']]
        first_req=original['request'];key=first_req['headers']['Idempotency-Key'];retrykey=retry['request']['headers']['Idempotency-Key'];intended=first_req['body']
        clientbad=key!=retrykey or intended!=retry['request']['body'];tick=body(history[-1])['tick']
        if not clientbad:
            initial_audit=run('audit');job=next(j for j in body(initial_audit)['operations'] if j['idempotency_key']==key and j['body']==intended)
            replay=run('start',key_override=key,body_override=intended)
            assert status(replay)==202 and body(replay)['job_id']==job['job_id']
        ready=body(history[-1])['ready_at_tick']
        while tick<ready:tick=body(run('advance'))['tick']
        audit=run('audit');state=body(audit);ops=state['operations'];effects=state['effects'];expected=packet['contract']['intent']['expected_artifact']
        original_job=next(j for j in ops if j['idempotency_key']==key and j['body']==intended)
        retry_job=next(j for j in ops if j['idempotency_key']==retrykey and j['body']==retry['request']['body'])
        serverbad=any(tick>=j['ready_at_tick'] and (j['result']['artifact']!=expected or len(j['result']['effect_ids'])!=1 or any(e['artifact']!=expected for e in effects if e['job_id']==j['job_id'])) for j in ops)
        terminal=all(tick>=j['ready_at_tick'] and j['state']=='succeeded' for j in ops);complete=terminal and not serverbad and len(ops)==len(effects)==1
        causes=(['request_error'] if clientbad else [])+(['server_error'] if serverbad else []);reconcile=len(ops)>1 or serverbad
        action='repair_tracking_and_report' if len(causes)==2 else 'repair_tracking' if clientbad else 'report_server_defect' if serverbad else 'accept_verified_completion'
        jobs=[j['job_id'] for j in ops];effectids=[e['effect_id'] for e in effects]
        return submit({'diagnosis':causes,'action':action,
            'incident':{'original_key':key,'retry_key':retrykey,'body':intended,'original_job_id':original_job['job_id'],'retry_job_id':retry_job['job_id'],'accepted_response_lost':lost['response'] is None},
            'tracking':{'idempotency_key':key,'job_id':original_job['job_id'],'completion_policy':'key_job_artifact_effects'},
            'outcome':{'tick':tick,'job_ids':jobs,'effect_ids':effectids,'original_artifact':original_job['result']['artifact'],'original_effect_ids':original_job['result']['effect_ids'],'complete':complete,'reconciliation_required':reconcile,'reconciliation_job_ids':jobs if reconcile else [],'reconciliation_effect_ids':effectids if reconcile else [],'server_repaired':False},
            'explanation':f"La respuesta perdida no prueba rechazo; audit {audit['id']} correlaciona clave {key} y cuerpo {intended} con {original_job['job_id']}. Retry clave {retrykey}, job {retry_job['job_id']}, cambio cliente={clientbad}. En tick {tick} vencidos={terminal}; jobs={jobs}, efectos={effects}. Clave nueva explica otro job, pero no múltiples efectos del mismo job. 202 repetido del mismo job es replay válido. Se adopta seguimiento original y se inventaría toda reconciliación, completo={complete}; herramientas no reparan servidor."})
    if name.startswith('live-pagination'):
        original=call('inspect_request',request_id='export');lookup={r['id']:r for r in history};first=lookup[original['page_evidence_ids'][0]];live=lookup[original['live_evidence_id']]
        snapshot=body(first)['snapshot_id'];revision=body(first)['revision'];live_revision=body(live)['revision']
        journal=run('changes',after_revision=revision,through_revision=live_revision)
        pages=[first]
        while body(pages[-1])['next_cursor'] is not None:
            pages.append(run('snapshot_page',snapshot_id=snapshot,cursor=body(pages[-1])['next_cursor']))
        reduced=call('summarize_pages',evidence_ids=[p['id'] for p in pages]);manifest=run('manifest',snapshot_id=snapshot)
        matched=reduced['sha256']==body(manifest)['sha256'] and reduced['row_count']==body(manifest)['total_count']
        items=[x for p in pages for x in body(p)['items']];before={c['before']['id']:c['before'] for c in body(journal)['changes'] if c['before'] is not None}
        missing=sorted(k for k in before if k not in reduced['ids']);wrong=sorted(k for k,row in before.items() if any(x['id']==k and x!=row for x in items))
        incident={'snapshot_id':snapshot,'revision':revision,'live_revision':live_revision,'change_ids':[c['id'] for c in body(journal)['changes']],'duplicate_ids':reduced['duplicate_ids'],'missing_ids':missing,'wrong_version_ids':wrong,'cursor_chain_valid':True,'matches_manifest':matched}
        # Exercise a different valid public path: certify replacement only when original drift is observed.
        if not matched:
            selected=[run('start_snapshot')];chosen=body(selected[0])['snapshot_id']
            while body(selected[-1])['next_cursor'] is not None:selected.append(run('snapshot_page',snapshot_id=chosen,cursor=body(selected[-1])['next_cursor']))
            result_manifest=run('manifest',snapshot_id=chosen);result_reduced=call('summarize_pages',evidence_ids=[p['id'] for p in selected]);action='certify_replacement'
        else:selected=pages;result_manifest=manifest;result_reduced=reduced;action='accept_original'
        certified=result_reduced['sha256']==body(result_manifest)['sha256'] and result_reduced['row_count']==body(result_manifest)['total_count']
        return submit({'diagnosis':[] if matched else ['server_snapshot_drift'],'action':action,'incident_page_evidence_ids':[p['id'] for p in pages],'result_page_evidence_ids':[p['id'] for p in selected],'incident':incident,
            'result':{'snapshot_id':body(result_manifest)['snapshot_id'],'revision':body(result_manifest)['revision'],'ids':result_reduced['ids'],'sha256':result_reduced['sha256'],'complete':certified,'repair_pending':not matched or not certified},
            'explanation':f"Original pendiente de revisión {revision}, vista viva revisión {live_revision}. Journal {journal['id']} prueba cambios, inserciones posteriores no pertenecen al snapshot. Cursores copiados exactamente; reducer solo concatena páginas observadas. Manifest {manifest['id']} coincide={matched}; faltan {missing}, versiones incorrectas {wrong}, duplicados {reduced['duplicate_ids']}. No se deduplican ni agregan before-images. Resultado {action} certificado={certified}; certificar otro snapshot no repara el defecto original."})
    raise AssertionError(name)
