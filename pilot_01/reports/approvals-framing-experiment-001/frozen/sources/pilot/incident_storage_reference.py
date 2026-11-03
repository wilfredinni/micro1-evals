"""Deterministic public-language regression for the storage incident adaptation."""
import copy


def reference_plan():
    ref = lambda name: {'ref': name}
    eq = lambda actual, expected: {'op': 'equals', 'actual': actual, 'expected': expected}
    steps = []
    def add(name, method, path, assertions, captures=None, target=None, headers=None, body=None):
        request = {'method': method, 'path': path}
        if target:
            request['params'] = {'object_id': ref(target)}
        if headers:
            request['headers'] = headers
        if body is not None:
            request['body'] = body
        steps.append({'id': name, 'request': request, 'capture': captures or {}, 'assertions': assertions})
    fields = ['object_a_id', 'object_b_id', 'missing_id', 'new_id', 'replacement_a', 'replacement_b', 'new_value', 'unmatched_etag']
    add('fixture', 'GET', '/fixture', [eq('status', 200)], {k: 'body.' + k for k in fields})
    add('read_a', 'GET', '/objects/{object_id}', [eq('status', 200)], {'original_a': 'body.object', 'etag_a': 'body.object.etag'}, 'object_a_id')
    add('read_b', 'GET', '/objects/{object_id}', [eq('status', 200)], {'original_b': 'body.object', 'etag_b': 'body.object.etag'}, 'object_b_id')
    add('read_missing', 'GET', '/objects/{object_id}', [eq('status', 404), eq('body.error.code', 'object_not_found')], target='missing_id')
    add('match_missing', 'PUT', '/objects/{object_id}', [eq('status', 404), eq('body.error.code', 'object_not_found')], target='missing_id', headers={'If-Match': ref('unmatched_etag')}, body={'value': ref('new_value')})
    add('create_new', 'PUT', '/objects/{object_id}', [eq('status', 201), eq('body.object.value', ref('new_value'))], {'created': 'body.object'}, 'new_id', {'If-None-Match': '*'}, {'value': ref('new_value')})
    add('read_created', 'GET', '/objects/{object_id}', [eq('status', 200), eq('body.object', ref('created'))], target='new_id')
    add('deny_create_existing', 'PUT', '/objects/{object_id}', [eq('status', 412), eq('body.error.code', 'precondition_failed')], target='object_a_id', headers={'If-None-Match': '*'}, body={'value': ref('replacement_a')})
    add('deny_incompatible_version', 'PUT', '/objects/{object_id}', [eq('status', 412), eq('body.error.code', 'precondition_failed')], target='object_a_id', headers={'If-Match': ref('unmatched_etag')}, body={'value': ref('replacement_a')})
    add('preserved_after_mismatch', 'GET', '/objects/{object_id}', [eq('status', 200), eq('body.object', ref('original_a'))], target='object_a_id')
    add('read_fault_on', 'POST', '/storage/read-availability', [eq('status', 200), eq('body.read_available', False)], body={'available': False})
    add('unverifiable_existing', 'GET', '/objects/{object_id}', [eq('status', 503), eq('body.error.code', 'read_unavailable')], target='object_a_id')
    add('unverifiable_missing', 'GET', '/objects/{object_id}', [eq('status', 503), eq('body.error.code', 'read_unavailable')], target='missing_id')
    add('unverifiable_create_only', 'PUT', '/objects/{object_id}', [eq('status', 503), eq('body.error.code', 'read_unavailable')], target='object_a_id', headers={'If-None-Match': '*'}, body={'value': ref('replacement_a')})
    add('unverifiable_incompatible', 'PUT', '/objects/{object_id}', [eq('status', 503), eq('body.error.code', 'read_unavailable')], target='object_b_id', headers={'If-Match': ref('unmatched_etag')}, body={'value': ref('replacement_b')})
    add('unverifiable_matching', 'PUT', '/objects/{object_id}', [eq('status', 503), eq('body.error.code', 'read_unavailable')], target='object_b_id', headers={'If-Match': ref('etag_b')}, body={'value': ref('replacement_b')})
    add('read_fault_off', 'POST', '/storage/read-availability', [eq('status', 200), eq('body.read_available', True)], body={'available': True})
    add('persisted_a_after_fault', 'GET', '/objects/{object_id}', [eq('status', 200), eq('body.object', ref('original_a'))], {'current_etag_a': 'body.object.etag'}, 'object_a_id')
    add('persisted_b_after_fault', 'GET', '/objects/{object_id}', [eq('status', 200), eq('body.object', ref('original_b'))], target='object_b_id')
    add('legitimate_update', 'PUT', '/objects/{object_id}', [eq('status', 200), eq('body.object.value', ref('replacement_a'))], {'updated': 'body.object'}, 'object_a_id', {'If-Match': ref('current_etag_a')}, {'value': ref('replacement_a')})
    add('read_updated', 'GET', '/objects/{object_id}', [eq('status', 200), eq('body.object', ref('updated'))], target='object_a_id')
    return {'version': 1, 'steps': steps}


def negative_plans():
    original = reference_plan()
    status_only = copy.deepcopy(original)
    for step in status_only['steps']:
        step['assertions'] = [a for a in step['assertions'] if a['actual'] == 'status']
    always_false = copy.deepcopy(original)
    for step in always_false['steps']:
        step['assertions'] = [{'op': 'equals', 'actual': 'status', 'expected': 599}]
    no_recovery = copy.deepcopy(original)
    for step in no_recovery['steps']:
        if step['id'] in ('persisted_a_after_fault', 'persisted_b_after_fault'):
            step['assertions'] = [{'op': 'equals', 'actual': 'status', 'expected': 200}]
    rejects_valid_create = copy.deepcopy(original)
    rejects_valid_create['steps'][5]['assertions'][0]['expected'] = 412
    late_capture = copy.deepcopy(original)
    observed = next(step for step in late_capture['steps'] if step['id'] == 'persisted_b_after_fault')
    observed['capture'] = {'late_b': 'body.object'}
    observed['assertions'] = [{'op': 'equals', 'actual': 'status', 'expected': 200}]
    late_capture['steps'].insert(late_capture['steps'].index(observed) + 1, {
        'id': 'compare_late_b', 'request': copy.deepcopy(observed['request']), 'capture': {},
        'assertions': [{'op': 'equals', 'actual': 'body.object', 'expected': {'ref': 'late_b'}}]})
    return {'status_only': status_only, 'always_false': always_false,
            'without_fault': {'version': 1, 'steps': copy.deepcopy(original['steps'][:10])},
            'without_persisted_state_assertions': no_recovery, 'rejects_legitimate_create': rejects_valid_create,
            'late_capture_cannot_prove_preservation': late_capture}


def equivalent_field_plan():
    """Same property using separately captured identity, value and ETag."""
    plan = reference_plan()
    for step in plan['steps']:
        for name, expression in list(step['capture'].items()):
            if expression == 'body.object':
                step['capture'].update({name + '_' + field: 'body.object.' + field for field in ('id', 'value', 'etag')})
        assertions = []
        for assertion in step['assertions']:
            if assertion['op'] == 'equals' and assertion['actual'] == 'body.object':
                assertions.extend({'op': 'equals', 'actual': 'body.object.' + field,
                                   'expected': {'ref': assertion['expected']['ref'] + '_' + field}}
                                  for field in ('id', 'value', 'etag'))
            else:
                assertions.append(assertion)
        step['assertions'] = assertions
    return plan
