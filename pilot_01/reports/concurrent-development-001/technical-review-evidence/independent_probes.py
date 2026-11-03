"""Reviewer probes: public-only solvers; wrapper alone selects hidden fixture."""
import argparse
import copy
import json
import os
from pathlib import Path
import urllib.error
import urllib.request

OUT = Path('/Users/carlos_montecinos/micro1-evals/runs/tmp-technical-review')

def authorization(call):
    history = call('inspect_history', {})
    original = call('inspect_request', {'request_id': 'incident'})
    identity = call('run_request', {'request_id': 'identity'})
    principal = identity['response']['body']
    records = history + [identity]
    checks = []
    actual = {}
    alias = {'authz-alice': 'alice', 'authz-bob': 'bob', 'authz-eve': 'eve'}[principal['user_id']]
    for credential, status in [('anonymous', 401), ('eve', 403), ('bob', 403), ('alice', 200)]:
        selected = 'incident' if alias == credential else credential
        rec = history[0] if selected == 'incident' else call('run_request', {'request_id': 'document', 'credential': selected})
        if rec not in records:
            records.append(rec)
        checks.append({'credential': selected, 'evidence_id': rec['id'], 'status': rec['response']['status'], 'document_returned': 'document' in rec['response']['body']})
        actual[credential] = rec['response']['status'] == status
    matches = principal['user_id'] == original['intended_user_id']
    policy = all(actual.values())
    diagnosis = 'request_error' if not matches else 'correct_behavior' if policy else 'server_error'
    intent = actual['alice'] if not matches else history[0]['response']['status'] == 200
    return {'diagnosis': diagnosis, 'action': {'request_error': 'correct_context', 'correct_behavior': 'no_change', 'server_error': 'report_server_defect'}[diagnosis], 'explanation': 'Independent public identity and policy checks.', 'evidence_ids': [r['id'] for r in records], 'identity_evidence_id': identity['id'], 'incident': {**principal, 'status': history[0]['response']['status'], 'allowed_by_policy': principal == {'user_id': 'authz-alice', 'tenant_id': 'authz-red'}, 'matches_intent': matches}, 'checks': checks, 'result': {'credential': 'alice' if not matches else 'incident', 'intent_satisfied': intent, 'policy_satisfied': policy, 'resolved': intent and policy, 'server_repair_pending': not policy}}

def async_jobs(call):
    history = call('inspect_history', {})
    original = call('inspect_request', {'request_id': 'export'})
    accepted = next(r['response']['body'] for r in history if r['id'] == original['acceptance_evidence_id'])
    records = list(history)
    def run(request_id, **kw):
        rec = call('run_request', {'request_id': request_id, **kw})
        records.append(rec)
        return rec
    dataset = run('dataset')['response']['body']
    tick = history[-1]['response']['body']['tick']
    while tick < accepted['ready_at_tick']:
        tick = run('advance')['response']['body']['tick']
    result = run('result', job_id=accepted['job_id'])
    job = run('job', job_id=accepted['job_id'])
    artifact = result['response']['body']['artifact']
    complete = result['response']['status'] == 200 and artifact == dataset and job['response']['body']['state'] == 'succeeded'
    diagnosis = 'server_error' if not complete else 'request_error' if original['client_report']['declared_complete'] else 'correct_behavior'
    return {'diagnosis': diagnosis, 'action': {'server_error': 'report_server_defect', 'request_error': 'repair_completion_tracking', 'correct_behavior': 'accept_processing'}[diagnosis], 'explanation': 'Independent result-first verification at the public due tick.', 'evidence_ids': [r['id'] for r in records], 'job_evidence_id': job['id'], 'result_evidence_id': result['id'], 'completion_policy': 'verified_result', 'incident': {'job_id': accepted['job_id'], 'request_key': accepted['request_key'], 'accepted_tick': accepted['accepted_tick'], 'ready_at_tick': accepted['ready_at_tick'], 'initial_state': history[-1]['response']['body']['state'], 'client_declared_complete': original['client_report']['declared_complete']}, 'result': {'job_id': accepted['job_id'], 'state': job['response']['body']['state'], 'observed_tick': tick, 'result_status': result['response']['status'], 'artifact': artifact, 'complete': complete, 'follow_up_required': not complete}}

def cache_freshness(call):
    history = call('inspect_history', {})
    original = call('inspect_request', {'request_id': 'display'})
    records = list(history)
    def run(request_id, **kw):
        rec = call('run_request', {'request_id': request_id, **kw})
        records.append(rec)
        return rec
    policy = run('policy')['response']['body']
    incident = next(r for r in history if r['id'] == original['read_evidence_id'])
    body = incident['response']['body']
    published = next(r['response']['body'] for r in reversed(history) if r['request']['method'] == 'PUT')
    within = 0 <= body['age_ticks'] < policy['max_age_ticks']
    invalidation = policy['write_invalidates'] and body['version'] != published['version']
    valid = within and not invalidation
    diagnosis = 'server_error' if invalidation else 'correct_behavior' if valid else 'request_error'
    final = incident if diagnosis == 'correct_behavior' else run('cached', mode='revalidate')
    # Origin after the final read is an explicitly allowed alternative.
    origin = run('origin')['response']['body']
    final_body = final['response']['body']
    return {'diagnosis': diagnosis, 'action': {'server_error': 'report_server_defect', 'correct_behavior': 'accept_permitted_age', 'request_error': 'refresh_view'}[diagnosis], 'explanation': 'Independent policy check distinguishes permitted age from violated invalidation.', 'evidence_ids': [r['id'] for r in records], 'final_read_id': final['id'], 'incident': {'cached_version': body['version'], 'origin_version': published['version'], 'age_ticks': body['age_ticks'], 'within_ttl': within, 'invalidation_required': invalidation, 'valid': valid}, 'result': {'version': final_body['version'], 'value_cents': final_body['value_cents'], 'age_ticks': final_body['age_ticks'], 'within_ttl': final_body['age_ticks'] < policy['max_age_ticks'], 'latest': (final_body['version'], final_body['value_cents']) == (origin['version'], origin['value_cents']), 'valid': True, 'repair_pending': diagnosis == 'server_error'}}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('task', choices=['authorization', 'async_jobs', 'cache_freshness'])
    args = parser.parse_args()
    if args.task == 'authorization':
        from pilot.authorization import AuthorizationSession as Session, serve_authorization as serve
    elif args.task == 'async_jobs':
        from pilot.async_jobs import AsyncJobsSession as Session, serve_async_jobs as serve
    else:
        from pilot.cache_freshness import CacheSession as Session, serve_cache as serve
    root = OUT / ('independent-002-' + args.task)
    root.mkdir(exist_ok=False)
    results = []
    for variant in 'ABC':
        with serve(variant) as url:
            session = Session(variant, url, root / variant)
            assert not session.infrastructure_error, session.infrastructure_error
            answer = globals()[args.task](session.dispatch)
            assert answer['diagnosis'] == {'A':'request_error','B':'server_error','C':'correct_behavior'}[variant]
            assert session.dispatch('submit_result', answer) == {'accepted': True}
            score = session.finish()
            assert score['automatic']['score'] == 8, score
            assert session.adapter.attempts <= 10
            assert score['human_review']['status'] == 'pending'
            assert score['complete_success'] is None
            results.append({'variant': variant, 'automatic_score': score['automatic']['score'], 'http_agent': session.adapter.attempts, 'http_setup': session.adapter.setup_attempts})
    if args.task == 'cache_freshness':
        with serve('C') as url:
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            try:
                response = opener.open(url + '/cache/cache-item-001', timeout=5)
            except urllib.error.HTTPError as exc:
                response = exc
            with response:
                raw = {'request': {'method':'GET', 'path':'/cache/cache-item-001'}, 'status': response.status, 'body': json.load(response)}
            (root / 'omitted-mode.json').write_text(json.dumps(raw, indent=2) + '\n')
            results.append({'raw_omitted_mode': raw})
    (root / 'summary.json').write_text(json.dumps(results, indent=2) + '\n')
    print(json.dumps(results))

if __name__ == '__main__':
    main()
