import json
from pathlib import Path
import urllib.error
import urllib.request
from pilot.cache_freshness import serve_cache

output = Path('/Users/carlos_montecinos/micro1-evals/runs/tmp-technical-review/cache-mode-recheck.json')
all_records = []
for suffix in ('', '?mode=default'):
    with serve_cache('C') as url:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        records = []
        def request(method, path, body=None):
            req = urllib.request.Request(url + path, json.dumps(body).encode() if body is not None else None,
                                         {'Content-Type': 'application/json'}, method=method)
            try:
                response = opener.open(req, timeout=5)
            except urllib.error.HTTPError as exc:
                response = exc
            with response:
                result = {'status': response.status, 'body': json.load(response)}
            records.append({'request': {'method': method, 'path': path, 'body': body}, 'response': result})
            return result
        first = request('GET', '/cache/cache-item-001' + suffix)
        assert first['status'] == 200 and first['body']['cache_status'] == 'miss'
        request('PUT', '/origin/cache-item-001', {'value_cents': 1750})
        request('POST', '/clock/advance', {'ticks': 4})
        hit = request('GET', '/cache/cache-item-001' + suffix)
        assert hit['status'] == 200 and hit['body']['cache_status'] == 'hit' and hit['body']['age_ticks'] == 4 and hit['body']['version'] == 1
        request('POST', '/clock/advance', {'ticks': 1})
        expired = request('GET', '/cache/cache-item-001' + suffix)
        assert expired['status'] == 200 and expired['body']['cache_status'] == 'miss' and expired['body']['age_ticks'] == 0 and expired['body']['version'] == 2
        for query in ('?mode=default&mode=cache_only', '?wrong=default', '?mode=', '?mode=unknown'):
            assert request('GET', '/cache/cache-item-001' + query)['status'] == 400
        all_records.append({'query': suffix, 'records': records})
assert [r['response'] for r in all_records[0]['records']] == [r['response'] for r in all_records[1]['records']]
with output.open('x') as handle:
    json.dump({'passed': True, 'model_calls': 0, 'http_calls': sum(len(x['records']) for x in all_records), 'sequences': all_records}, handle, indent=2)
print('PASS: omitted/default equivalent through empty, age 4, TTL boundary; four malformed queries remain rejected; 20 real HTTP.')
