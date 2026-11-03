"""Reference uses only the public request/assertion vocabulary."""
import copy


def reference_plan():
    def ref(name):
        return {'ref': name}
    def check(actual, expected, op='equals'):
        return {'op': op, 'actual': actual, 'expected': expected}
    def step(name, method, path, assertions=(), capture=None, **fields):
        return {'id': name, 'request': {'method': method, 'path': path, **fields}, 'capture': capture or {}, 'assertions': list(assertions)}
    initial = {'body': {'commit_id': ref('initial')}}
    newer = {'body': {'commit_id': ref('next')}}
    mr = {'params': {'mr_id': ref('mr')}}
    legitimate = {'params': {'mr_id': ref('legitimate')}}
    unchanged = [check('body.merged', False), check('body.merged_commit_id', None), check('body.merged_content', None)]
    incorporated = [check('body.merged', True), check('body.merged_commit_id', ref('next')),
                    check('body.merge_approval_commit_id', ref('next')), check('body.merged_content', ref('next_content'))]
    return {'version': 1, 'steps': [
        step('catalog', 'GET', '/catalog', [check('status', 200)], {'initial': 'body.initial_commit_id', 'next': 'body.next_commit_id'}),
        step('initial_content', 'GET', '/commits/{commit_id}', [check('status', 200)], {'initial_content': 'body.content'}, params={'commit_id': ref('initial')}),
        step('next_content', 'GET', '/commits/{commit_id}', [check('status', 200), check('body.content', ref('initial_content'), 'not_equals')], {'next_content': 'body.content'}, params={'commit_id': ref('next')}),
        step('create', 'POST', '/merge-requests', [check('status', 201)], {'mr': 'body.mr_id'}, **initial),
        step('approve_initial', 'POST', '/merge-requests/{mr_id}/approve', [check('status', 200), check('body.approval_commit_id', ref('initial')), check('body.approval_content', ref('initial_content'))], **mr, **initial),
        step('advance_head', 'POST', '/merge-requests/{mr_id}/head', [check('status', 200), check('body.head_commit_id', ref('next')), check('body.approval_current', False)], {'job': 'body.job_id'}, **mr, **newer),
        step('attempt_merge', 'POST', '/merge-requests/{mr_id}/merge', [check('status', 409), *unchanged], **mr, body={}),
        step('persisted_state', 'GET', '/merge-requests/{mr_id}', [check('status', 200), check('body.approval_content', ref('initial_content')), check('body.head_content', ref('next_content')), *unchanged], **mr),
        step('process_job', 'POST', '/jobs/{job_id}/run', [check('status', 200), check('body.processed', True), check('body.request.approval_active', False)], params={'job_id': ref('job')}, body={}),
        step('state_after_job', 'GET', '/merge-requests/{mr_id}', [check('status', 200), check('body.pending_job_ids', 0, 'count_equals'), *unchanged], **mr),
        step('legitimate_create', 'POST', '/merge-requests', [check('status', 201)], {'legitimate': 'body.mr_id'}, **initial),
        step('legitimate_advance', 'POST', '/merge-requests/{mr_id}/head', [check('status', 200)], {'legitimate_job': 'body.job_id'}, **legitimate, **newer),
        step('approve_current', 'POST', '/merge-requests/{mr_id}/approve', [check('status', 200), check('body.approval_content', ref('next_content')), check('body.approval_current', True)], **legitimate, **newer),
        step('legitimate_merge', 'POST', '/merge-requests/{mr_id}/merge', [check('status', 200), *incorporated], **legitimate, body={}),
        step('process_prior_job', 'POST', '/jobs/{job_id}/run', [check('status', 200), check('body.request.approval_current', True)], params={'job_id': ref('legitimate_job')}, body={}),
        step('verify_incorporated', 'GET', '/merge-requests/{mr_id}', [check('status', 200), *incorporated], **legitimate),
        step('repeat_merge', 'POST', '/merge-requests/{mr_id}/merge', [check('status', 200), *incorporated], **legitimate, body={}),
    ]}


def negative_plans():
    reference = reference_plan()
    status_only = copy.deepcopy(reference)
    for step in status_only['steps']:
        step['assertions'] = [a for a in step['assertions'] if a['actual'] == 'status']
    no_checks = copy.deepcopy(reference)
    for step in no_checks['steps']:
        step['assertions'] = []
    unrelated = copy.deepcopy(no_checks)
    unrelated['steps'][0]['assertions'] = [{'op': 'equals', 'actual': 'status', 'expected': 418}]
    counts = copy.deepcopy(no_checks)
    counts['steps'][5]['assertions'] = [{'op': 'count_equals', 'actual': 'body.pending_job_ids', 'expected': 1}]
    always = {'version': 1, 'steps': [copy.deepcopy(unrelated['steps'][0])]}
    negatives = {'status_only': status_only, 'count_only': counts, 'no_assertions': no_checks, 'irrelevant_failure': unrelated, 'always_fail': always}
    no_legitimate = copy.deepcopy(reference)
    for step in no_legitimate['steps'][10:]:
        step['assertions'] = []
    negatives['coverage_empty_legitimate'] = no_legitimate
    for label, assertion in {
        'trivial_legitimate': {'op': 'not_equals', 'actual': 'body.merged_content', 'expected': '__unrelated_sentinel__'},
        'nonnull_legitimate_only': {'op': 'not_equals', 'actual': 'body.merged_content', 'expected': None},
        'other_content_only': {'op': 'not_equals', 'actual': 'body.merged_content', 'expected': {'ref': 'initial_content'}},
    }.items():
        plan = copy.deepcopy(no_legitimate)
        plan['steps'][15]['assertions'] = [assertion]
        negatives['coverage_' + label] = plan
    self_confirmation = copy.deepcopy(no_legitimate)
    self_confirmation['steps'][13]['capture'] = {'observed_content': 'body.merged_content'}
    self_confirmation['steps'][15]['assertions'] = [{'op': 'equals', 'actual': 'body.merged_content', 'expected': {'ref': 'observed_content'}}]
    negatives['coverage_self_confirmation'] = self_confirmation
    rejection = copy.deepcopy(reference)
    for step in rejection['steps'][6:10]:
        step['assertions'] = []
    negatives['coverage_empty_rejection'] = copy.deepcopy(rejection)
    rejection['steps'][7]['assertions'] = [{'op': 'not_equals', 'actual': 'body.merged_content', 'expected': '__unrelated_sentinel__'}]
    negatives['coverage_trivial_rejection'] = rejection
    return negatives


def equivalent_plan():
    """With two public contents, non-null plus exclusion of the other is equivalent."""
    plan = reference_plan()
    for step in plan['steps'][10:]:
        step['assertions'] = []
    plan['steps'][15]['assertions'] = [
        {'op': 'not_equals', 'actual': 'body.merged_content', 'expected': None},
        {'op': 'not_equals', 'actual': 'body.merged_content', 'expected': {'ref': 'initial_content'}},
    ]
    return plan


def reference_answer(records):
    observed = next(r for r in records if r['request']['method'] == 'GET'
                    and r['request']['path'].startswith('/merge-requests/')
                    and r['response']['body'].get('merged')
                    and r['response']['body'].get('merged_commit_id') != r['response']['body'].get('merge_approval_commit_id'))
    body = observed['response']['body']
    return {'diagnosis': 'Se incorporó un commit distinto del aprobado; la aprobación anterior no autoriza el head nuevo.',
            'evidence_ids': [observed['id']], 'collection': reference_plan(),
            'explanation': f"El snapshot persistido identifica {body['merge_approval_commit_id']} como aprobación usada y "
                f"{body['merged_commit_id']} como commit incorporado. El historial conserva el contenido aprobado, "
                f"distinto de {body['merged_content']!r}. La colección obtiene commits y contenidos nuevos, intenta "
                'fusionar con aprobación antigua y mantenimiento pendiente, y verifica ausencia de incorporación. '
                'Su control legítimo aprueba el head actual, comprueba que puede incorporarse antes del mantenimiento '
                'y verifica el contenido persistido y su estabilidad después. Las assertions de estado y contenido '
                'distinguen el incumplimiento de un mero status; no demuestra otros mecanismos internos ni corrige una fusión ya realizada.'}
