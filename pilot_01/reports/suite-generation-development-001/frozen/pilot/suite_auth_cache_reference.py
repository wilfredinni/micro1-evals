"""Reference collection expressed only with the public suite adapter vocabulary."""
import copy


def reference_plan():
    def ref(name):
        return {'ref': name}

    def equals(actual, expected):
        return {'op': 'equals', 'actual': actual, 'expected': expected}

    def request(method, path, principal=None, document=None, body=None):
        result = {'method': method, 'path': path}
        if principal:
            result['headers'] = {'X-Principal': ref(principal)}
        if document:
            result['params'] = {'document_id': ref(document)}
        if body is not None:
            result['body'] = body
        return result

    steps = []
    def step(name, req, assertions, captures=None):
        steps.append({'id': name, 'request': req, 'capture': captures or {}, 'assertions': assertions})

    step('fixture', request('GET', '/fixture'), [equals('status', 200)],
         {name: 'body.' + field for name, field in [('owner', 'owner_token'), ('other', 'other_token'), ('a', 'document_a_id'),
          ('b', 'document_b_id'), ('initial_a', 'document_a_value'), ('initial_b', 'document_b_value'), ('replacement', 'replacement_value'), ('ttl', 'max_age_ticks')]})
    step('origin_a', request('GET', '/origin/{document_id}', 'owner', 'a'),
         [equals('status', 200), equals('body.document.id', ref('a')), equals('body.document.value', ref('initial_a'))], {'original_document': 'body.document'})
    step('warm_a', request('GET', '/cache/{document_id}', 'owner', 'a'),
         [equals('status', 200), equals('body.document', ref('original_document')), equals('body.cache_status', 'miss'), equals('body.age_ticks', 0)])
    step('read_b', request('GET', '/cache/{document_id}', 'owner', 'b'),
         [equals('status', 200), equals('body.document.id', ref('b')), equals('body.document.value', ref('initial_b'))])
    step('denied_origin', request('GET', '/origin/{document_id}', 'other', 'a'), [equals('status', 403), equals('body.error.code', 'forbidden')])
    step('denied_cache', request('GET', '/cache/{document_id}', 'other', 'a'), [equals('status', 403), equals('body.error.code', 'forbidden')])
    step('denied_write', request('PUT', '/origin/{document_id}', 'other', 'a', {'value': ref('replacement')}),
         [equals('status', 403), equals('body.error.code', 'forbidden')])
    step('unchanged_after_denial', request('GET', '/origin/{document_id}', 'owner', 'a'), [equals('status', 200), equals('body.document', ref('original_document'))])
    step('publish', request('PUT', '/origin/{document_id}', 'owner', 'a', {'value': ref('replacement')}),
         [equals('status', 200), equals('body.document.id', ref('a')), equals('body.document.value', ref('replacement'))], {'published_document': 'body.document'})
    step('within_ttl', request('GET', '/cache/{document_id}', 'owner', 'a'),
         [equals('status', 200), equals('body.cache_status', 'hit'), equals('body.document', ref('original_document')), equals('body.age_ticks', 0)])
    step('advance', request('POST', '/clock', body={'ticks': ref('ttl')}), [equals('status', 200), equals('body.tick', ref('ttl'))], {'boundary_tick': 'body.tick'})
    step('at_expiry', request('GET', '/cache/{document_id}', 'owner', 'a'),
         [equals('status', 200), equals('body.document', ref('published_document')), equals('body.cache_status', 'miss'), equals('body.age_ticks', 0), equals('body.cached_at', ref('boundary_tick'))])
    step('after_refresh', request('GET', '/cache/{document_id}', 'owner', 'a'),
         [equals('status', 200), equals('body.document', ref('published_document')), equals('body.cache_status', 'hit'), equals('body.age_ticks', 0)])
    return {'version': 1, 'steps': steps}


def negative_plans():
    reference = reference_plan()
    status_only = copy.deepcopy(reference)
    for step in status_only['steps']:
        step['assertions'] = [a for a in step['assertions'] if a['actual'] == 'status']
    irrelevant = copy.deepcopy(reference)
    for step in irrelevant['steps']:
        step['assertions'] = [{'op': 'equals', 'actual': 'status', 'expected': 599}]
    no_edges = {'version': 1, 'steps': copy.deepcopy(reference['steps'][:3])}
    no_expiry = copy.deepcopy(reference)
    no_expiry['steps'] = no_expiry['steps'][:10]
    always_latest = copy.deepcopy(reference)
    for assertion in always_latest['steps'][9]['assertions']:
        if assertion['actual'] == 'body.document':
            assertion['expected'] = {'ref': 'published_document'}
    return {'status_only': status_only, 'always_false': irrelevant, 'without_edges': no_edges, 'without_expiry': no_expiry, 'always_latest': always_latest}
