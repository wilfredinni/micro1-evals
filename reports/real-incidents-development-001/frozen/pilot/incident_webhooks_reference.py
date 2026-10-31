"""Private reference using only public requests, captures and assertions."""
import copy


def reference_plan():
    steps = []

    def eq(actual, expected):
        return {'op': 'equals', 'actual': actual, 'expected': expected}

    def ref(name):
        return {'ref': name}

    def step(name, method, path, assertions, capture=None, body=None, params=None):
        request = {'method': method, 'path': path}
        if body is not None:
            request['body'] = body
        if params is not None:
            request['params'] = params
        steps.append({'id': name, 'request': request, 'capture': capture or {}, 'assertions': assertions})

    def local(status, access, grants, revokes):
        return [eq('status', 200), eq('body.local.id', ref('subscription')), eq('body.local.status', status),
                eq('body.local.access_allowed', access), eq('body.local.grant_count', grants), eq('body.local.revoke_count', revokes)]

    step('fixture', 'GET', '/fixture', [eq('status', 200)],
         {'subscription': 'body.subscription_id', 'created': 'body.created_event_id', 'activated': 'body.activated_event_id'})
    step('paid_provider', 'GET', '/provider', [eq('status', 200), eq('body.subscription.id', ref('subscription')),
         eq('body.subscription.status', 'active'), eq('body.payment.status', 'paid')])
    step('created_event', 'GET', '/events/{event_id}', [eq('status', 200), eq('body.event.subscription.status', 'incomplete')],
         params={'event_id': ref('created')})
    step('activated_event', 'GET', '/events/{event_id}', [eq('status', 200), eq('body.event.subscription.status', 'active')],
         params={'event_id': ref('activated')})
    step('activate', 'POST', '/deliver', local('active', True, 1, 0), body={'event_id': ref('activated')})
    step('late_created', 'POST', '/deliver', local('active', True, 1, 0), body={'event_id': ref('created')})
    step('after_reorder', 'GET', '/local', local('active', True, 1, 0))
    step('repeat_created', 'POST', '/deliver', local('active', True, 1, 0), body={'event_id': ref('created')})
    step('after_repeat', 'GET', '/local', local('active', True, 1, 0) + [eq('body.local.delivery_count', 3),
         {'op': 'unique', 'actual': 'body.local.processed_event_ids'}, {'op': 'count_equals', 'actual': 'body.local.processed_event_ids', 'expected': 2}])
    step('cancel', 'POST', '/cancel', [eq('status', 200), eq('body.subscription.status', 'canceled')],
         {'cancelled': 'body.event_id'}, body={})
    step('cancel_provider', 'GET', '/provider', [eq('status', 200), eq('body.subscription.status', 'canceled'), eq('body.payment.status', 'paid')])
    step('deliver_cancel', 'POST', '/deliver', local('canceled', False, 1, 1), body={'event_id': ref('cancelled')})
    step('old_active_after_cancel', 'POST', '/deliver', local('canceled', False, 1, 1), body={'event_id': ref('activated')})
    step('repeat_cancel', 'POST', '/deliver', local('canceled', False, 1, 1), body={'event_id': ref('cancelled')})
    step('old_created_after_cancel', 'POST', '/deliver', local('canceled', False, 1, 1), body={'event_id': ref('created')})
    step('final_local', 'GET', '/local', local('canceled', False, 1, 1) + [eq('body.local.delivery_count', 7),
         {'op': 'unique', 'actual': 'body.local.processed_event_ids'}, {'op': 'count_equals', 'actual': 'body.local.processed_event_ids', 'expected': 3}])
    step('audit_deliveries', 'GET', '/deliveries', [eq('status', 200), {'op': 'count_equals', 'actual': 'body.deliveries', 'expected': 7}])
    return {'version': 1, 'steps': steps}


def negative_plans():
    plan = reference_plan()
    status_only = copy.deepcopy(plan)
    for step in status_only['steps']:
        step['assertions'] = [a for a in step['assertions'] if a['actual'] == 'status']
    always_false = copy.deepcopy(plan)
    for step in always_false['steps']:
        step['assertions'] = [{'op': 'equals', 'actual': 'status', 'expected': 599}]
    paid_means_access = copy.deepcopy(plan)
    for step in paid_means_access['steps']:
        if step['id'] in {'deliver_cancel', 'old_active_after_cancel', 'repeat_cancel', 'old_created_after_cancel', 'final_local'}:
            step['assertions'] = [{'op': 'equals', 'actual': 'body.local.access_allowed', 'expected': True}]
    no_reorder = {'version': 1, 'steps': copy.deepcopy(plan['steps'][:5])}
    before_only = copy.deepcopy(plan)
    for step in before_only['steps'][5:]:
        step['assertions'] = []
    no_repeat_or_cancel = {'version': 1, 'steps': copy.deepcopy(plan['steps'][:7])}
    alternative = positive_plans()['equivalent_delivery_state']
    sentinel = copy.deepcopy(alternative)
    incomplete_exclusion = copy.deepcopy(alternative)
    self_reference = copy.deepcopy(alternative)
    self_reference['steps'] = []
    for index, step in enumerate(alternative['steps']):
        result_check = step['request']['path'] == '/deliver' and step['id'] not in ('activate', 'late_created')
        if result_check:
            sentinel['steps'][index]['assertions'] = [{'op': 'not_equals', 'actual': 'body.delivery.local_status', 'expected': 'unrelated-sentinel'}]
            expected = next(a['expected'] for a in step['assertions'] if a['actual'] == 'body.delivery.local_status')
            incomplete_exclusion['steps'][index]['assertions'] = [{'op': 'not_equals', 'actual': 'body.delivery.local_status',
                                                                   'expected': 'incomplete' if expected == 'active' else 'active'}]
            observed = f'observed_{index}'
            captured = copy.deepcopy(step)
            captured['assertions'] = [{'op': 'equals', 'actual': 'status', 'expected': 200}]
            captured['capture'] = {observed: 'body.local.status'}
            self_reference['steps'].extend([captured, {'id': f'compare_own_{index}', 'request': {'method': 'GET', 'path': '/local'},
                'capture': {}, 'assertions': [{'op': 'equals', 'actual': 'body.local.status', 'expected': {'ref': observed}}]}])
        else:
            self_reference['steps'].append(copy.deepcopy(step))
    return {'status_only': status_only, 'always_false': always_false, 'paid_means_access_after_cancel': paid_means_access,
            'without_reorder': no_reorder, 'only_assert_before_incident': before_only, 'without_repeat_or_cancel': no_repeat_or_cancel,
            'trivial_not_equals': sentinel, 'incomplete_domain_exclusion': incomplete_exclusion, 'post_result_self_reference': self_reference}


def positive_plans():
    alternative = reference_plan()
    alternative['steps'] = [s for s in alternative['steps'] if s['request']['path'] != '/local']
    aliases = {'body.local.status': 'body.delivery.local_status', 'body.local.access_allowed': 'body.delivery.access_allowed'}
    for step in alternative['steps']:
        if step['request']['path'] == '/deliver':
            step['assertions'] = [{**a, 'actual': aliases.get(a['actual'], a['actual'])}
                                  for a in step['assertions'] if a['actual'] == 'status' or a['actual'] in aliases]
    exclusions = copy.deepcopy(alternative)
    authoritative = copy.deepcopy(alternative)
    for step in exclusions['steps']:
        if step['request']['path'] != '/deliver':
            continue
        assertions = []
        for assertion in step['assertions']:
            if assertion['actual'] == 'body.delivery.local_status':
                assertions.extend({'op': 'not_equals', 'actual': assertion['actual'], 'expected': other}
                                  for other in ('incomplete', 'active', 'canceled') if other != assertion['expected'])
            elif assertion['actual'] == 'body.delivery.access_allowed':
                assertions.append({'op': 'not_equals', 'actual': assertion['actual'], 'expected': not assertion['expected']})
            else:
                assertions.append(assertion)
        step['assertions'] = assertions
    for step in authoritative['steps']:
        if step['id'] == 'paid_provider':
            step['capture']['provider_active'] = 'body.subscription.status'
        if step['id'] == 'cancel_provider':
            step['capture']['provider_cancelled'] = 'body.subscription.status'
        if step['request']['path'] == '/deliver':
            expected = next(a['expected'] for a in step['assertions'] if a['actual'] == 'body.delivery.local_status')
            step['assertions'] = [{'op': 'equals', 'actual': 'body.delivery.local_status',
                                  'expected': {'ref': 'provider_active' if expected == 'active' else 'provider_cancelled'}}]
    return {'equivalent_delivery_state': alternative, 'equivalent_domain_exclusions': exclusions, 'authoritative_captured_baseline': authoritative}


def validate(output):
    """Build-time validation via real Noodle HTTP; no model calls or shared edits."""
    from contextlib import contextmanager
    import json
    from pathlib import Path
    import time
    from types import SimpleNamespace
    from unittest.mock import patch
    from . import incident_webhooks as module
    from .adapter import write_json
    from .suite_core import build_task, evaluate_suite, EXPLORATION_HTTP, EXPLORATION_SECONDS
    from .suite_session import SuiteAdapter
    from .suite_validation import resolve, value_at

    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    raw = json.loads((Path(__file__).resolve().parents[1] / 'public/incident_webhooks.json').read_text())
    task = build_task(raw)
    checks = {}
    summaries = {}
    positives = {'reference': reference_plan(), **positive_plans()}
    for label, plan in {**positives, **negative_plans()}.items():
        states = {}

        @contextmanager
        def serve(implementation, dataset):
            with module.serve_case(implementation, dataset) as pair:
                states[f'{implementation}-{dataset}'] = pair[1]
                yield pair

        facade = SimpleNamespace(CASES=module.CASES, serve_case=serve, attribute=module.attribute)
        with patch('pilot.suite_core.family', return_value=facade):
            result = evaluate_suite('incident_webhooks', plan, output / label, task)
        coverage = {case: module.assess_coverage(result['implementations'][case], state)
                    for case, state in states.items() if case.startswith('correct-')}
        complete = result['full_success'] and all(c['passed'] for c in coverage.values())
        checks[label + '_expected_outcome'] = complete if label in positives else not complete
        checks[label + '_no_infrastructure'] = not result.get('infrastructure_cases') and not result.get('evaluator_error_cases')
        summaries[label] = {'full_success_with_coverage': complete, 'coverage': coverage,
                            **{k: v for k, v in result.items() if k != 'implementations'}}
        write_json(output / label / 'coverage.json', coverage)

    invalid = reference_plan()
    invalid['steps'][0]['request']['path'] = '/not-public'
    with patch('pilot.suite_core.family', return_value=facade):
        invalid_result = evaluate_suite('incident_webhooks', invalid, output / 'invalid-format', task)
    checks['invalid_format_never_detects'] = invalid_result['status'] == 'invalid_collection' and invalid_result['http_calls'] == 0

    started = time.monotonic()
    with module.serve_case('arrival_snapshot', 'base') as (url, state):
        adapter = SuiteAdapter(task, url, {}, output / 'public-exploration')
        adapter.deadline = started + EXPLORATION_SECONDS
        captures = {}
        for step in reference_plan()['steps']:
            record = adapter.run_request(**resolve(step['request'], captures))
            captures.update({key: value_at(record, expression) for key, expression in step['capture'].items()})
        answer = {'diagnosis': 'El pago sigue paid, pero la proyección local acepta snapshots antiguos y no conserva el estado vigente al entregar eventos fuera de orden o después de cancelar.',
                  'evidence_ids': [r['id'] for r in adapter.records], 'collection': reference_plan(),
                  'explanation': 'La regresión verifica estado y acceso tras actualización y creación fuera de orden, repeticiones sin efectos duplicados, cancelación legítima y entregas antiguas sin reactivar acceso. Usa identificadores capturados y ambos estados autoritativo y local.'}
        support = module.assess_diagnosis(answer, adapter.records)
        checks['diagnosis_reference_supported'] = support['supported']
        checks['invented_evidence_rejected'] = not module.assess_diagnosis({**answer, 'evidence_ids': ['not-observed']}, adapter.records)['supported']
        only_provider = [r['id'] for r in adapter.records if r['request']['path'] == '/provider']
        checks['provider_without_deliveries_not_diagnosis'] = not module.assess_diagnosis({**answer, 'evidence_ids': only_provider}, adapter.records)['supported']
        checks['reference_within_exploration_budget'] = adapter.attempts <= EXPLORATION_HTTP and time.monotonic() - started < EXPLORATION_SECONDS
        write_json(output / 'public-exploration/reference-answer.json', answer)
        write_json(output / 'public-exploration/diagnosis-support.json', support)
        write_json(output / 'public-exploration/http.json', state['http'])
        exploration = {'http_calls': adapter.attempts, 'duration_seconds': time.monotonic() - started, 'tool': 'SuiteAdapter.run_request via Noodle', 'model_calls': 0}
    report = {'passed': all(checks.values()), 'checks': checks, 'results': summaries, 'exploration': exploration,
              'reference_steps': len(reference_plan()['steps']), 'model_calls': 0, 'human_review': 'pending',
              'note': 'Build validation injects only family registration via unittest.mock; shared source files are unchanged. Coordinator validates the integrated runtime separately.'}
    write_json(output / 'validation.json', report)
    return report
