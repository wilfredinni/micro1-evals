"""Deterministic suite authored only from the public pagination contract."""
import copy


def _step(name, method, path, *, capture=None, assertions=None, **arguments):
    return {'id': name, 'request': {'method': method, 'path': path, **arguments},
            'capture': capture or {}, 'assertions': assertions or []}


def _eq(actual, expected):
    return {'op': 'equals', 'actual': actual, 'expected': expected}


def reference_plan():
    ref = lambda name: {'ref': name}
    main_properties = [_eq('body.state', 'completed'),
                       {'op': 'set_equals', 'actual': 'body.ids', 'expected': ref('expected_ids')},
                       {'op': 'unique', 'actual': 'body.ids'},
                       {'op': 'count_equals', 'actual': 'body.ids', 'expected': ref('expected_count')},
                       _eq('body.imported_count', ref('expected_count')), _eq('body.error', None)]
    steps = [
        _step('main_catalog', 'GET', '/catalog/{scope}', params={'scope': 'main'},
              capture={'expected_ids': 'body.ids', 'expected_count': 'body.total_count', 'first_cursor': 'body.first_cursor'},
              assertions=[_eq('status', 200), {'op': 'unique', 'actual': 'body.ids'}]),
        _step('first_page', 'GET', '/pages/{cursor}', params={'cursor': ref('first_cursor')}, capture={'second_cursor': 'body.next_cursor'},
              assertions=[_eq('status', 200), {'op': 'count_equals', 'actual': 'body.ids', 'expected': 2}]),
        _step('second_page', 'GET', '/pages/{cursor}', params={'cursor': ref('second_cursor')}, capture={'third_cursor': 'body.next_cursor'},
              assertions=[_eq('status', 200), {'op': 'count_equals', 'actual': 'body.ids', 'expected': 2}]),
        _step('last_page', 'GET', '/pages/{cursor}', params={'cursor': ref('third_cursor')}, capture={'last_ids': 'body.ids', 'last_items': 'body.items'},
              assertions=[_eq('status', 200), _eq('body.next_cursor', None), _eq('body.has_more', False)]),
        _step('repeat_cursor', 'GET', '/pages/{cursor}', params={'cursor': ref('third_cursor')},
              assertions=[_eq('status', 200), _eq('body.ids', ref('last_ids')), _eq('body.items', ref('last_items')), _eq('body.next_cursor', None)]),
        _step('empty_catalog', 'GET', '/catalog/{scope}', params={'scope': 'empty'},
              capture={'empty_ids': 'body.ids', 'empty_cursor': 'body.first_cursor'}, assertions=[_eq('body.total_count', 0)]),
        _step('empty_page', 'GET', '/pages/{cursor}', params={'cursor': ref('empty_cursor')},
              assertions=[_eq('status', 200), _eq('body.ids', ref('empty_ids')), _eq('body.next_cursor', None)]),
        _step('empty_create', 'POST', '/imports', body={'scope': 'empty'}, capture={'empty_job': 'body.id'}, assertions=[_eq('status', 201)]),
        _step('empty_run', 'POST', '/imports/{job_id}/run', params={'job_id': ref('empty_job')}, body={},
              assertions=[_eq('body.state', 'completed'), _eq('body.ids', ref('empty_ids')), _eq('body.imported_count', 0), _eq('body.error', None)]),
        _step('normal_create', 'POST', '/imports', body={'scope': 'main'}, capture={'normal_job': 'body.id'}, assertions=[_eq('status', 201)]),
        _step('normal_run', 'POST', '/imports/{job_id}/run', params={'job_id': ref('normal_job')}, body={},
              capture={'completed_ids': 'body.ids'}, assertions=copy.deepcopy(main_properties)),
        _step('completed_run', 'POST', '/imports/{job_id}/run', params={'job_id': ref('normal_job')}, body={},
              assertions=[*copy.deepcopy(main_properties), _eq('body.ids', ref('completed_ids'))]),
        _step('limit_quota', 'POST', '/quota', body={'successful_pages': 1}, assertions=[_eq('body.successful_pages', 1)]),
        _step('resumed_create', 'POST', '/imports', body={'scope': 'main'}, capture={'resumed_job': 'body.id'}, assertions=[_eq('status', 201)]),
        _step('pause', 'POST', '/imports/{job_id}/run', params={'job_id': ref('resumed_job')}, body={},
              assertions=[_eq('status', 200), _eq('body.state', 'paused'), {'op': 'nonempty', 'actual': 'body.ids'},
                          _eq('body.error.code', 'quota_exhausted'), _eq('body.error.upstream_status', 429)]),
        _step('restore_quota', 'POST', '/quota', body={'successful_pages': None}, assertions=[_eq('body.successful_pages', None)]),
        _step('resume', 'POST', '/imports/{job_id}/run', params={'job_id': ref('resumed_job')}, body={}, assertions=copy.deepcopy(main_properties)),
        _step('persisted', 'GET', '/imports/{job_id}', params={'job_id': ref('resumed_job')}, assertions=copy.deepcopy(main_properties)),
        _step('unknown_cursor', 'GET', '/pages/{cursor}', params={'cursor': '0' * 32},
              assertions=[_eq('status', 400), _eq('body.error.code', 'invalid_cursor')]),
        _step('unknown_job', 'GET', '/imports/{job_id}', params={'job_id': 'job-' + '0' * 32},
              assertions=[_eq('status', 404), _eq('body.error.code', 'unknown_import')]),
    ]
    return {'version': 1, 'steps': steps}


def negative_plans():
    reference = reference_plan()
    counts = copy.deepcopy(reference)
    for step in counts['steps']:
        step['assertions'] = [a for a in step['assertions'] if a['actual'] not in ('body.ids', 'body.error', 'body.error.code', 'body.error.upstream_status')]
    irrelevant = copy.deepcopy(reference)
    for step in irrelevant['steps']:
        step['assertions'] = []
    irrelevant['steps'][0]['assertions'] = [_eq('status', 200)]
    false = copy.deepcopy(reference)
    false['steps'][0]['assertions'] += [_eq('status', 418)]
    no_boundary = copy.deepcopy(reference)
    no_boundary['steps'] = no_boundary['steps'][:11]
    return {'count_only': counts, 'unrelated_status': irrelevant, 'always_fail': false, 'no_resume_or_completed_retry': no_boundary}
