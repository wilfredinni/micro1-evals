"""Independent negative scoring over the reviewer's own saved real HTTP."""
import copy
import importlib
import json
from pathlib import Path
import sys

task = sys.argv[1]
evaluate = importlib.import_module('pilot.' + task + '_evaluation').evaluate
base = Path('/Users/carlos_montecinos/micro1-evals/runs/tmp-technical-review') / ('independent-002-' + task)
results = []
for variant in 'ABC':
    root = base / variant
    answer = json.loads((root / 'submission.json').read_text())
    original = json.loads((root / 'human-review.json').read_text())['original_request']
    session_id = json.loads((root / 'metadata.json').read_text())['session_id']
    records = [json.loads(p.read_text()) for p in sorted((root / 'evidence').glob('*.json')) if not p.name.endswith(('.raw.json', '.request.json'))]
    def probe(name, patch, expected):
        value = copy.deepcopy(answer)
        patch(value)
        score = evaluate(variant, original, records, session_id, value)
        actual = score['automatic']['score']
        assert actual == expected, (task, variant, name, expected, score)
        assert score['human_review']['status'] == 'pending'
        results.append({'variant': variant, 'case': name, 'expected': expected, 'actual': actual})
    probe('wrong_diagnosis', lambda a: a.update(diagnosis='request_error' if variant != 'A' else 'server_error'), 4)
    probe('empty_evidence', lambda a: a.update(evidence_ids=[]), 4)
    probe('invented_id_mixed_with_real', lambda a: a['evidence_ids'].append('invented-session-001'), 4)
    if task == 'authorization':
        probe('document_as_identity', lambda a: a.update(identity_evidence_id=original['evidence_id']), 4)
        probe('without_four_principals', lambda a: a.update(checks=a['checks'][:3]), 5)
        probe('false_resolution', lambda a: a['result'].update(resolved=not a['result']['resolved']), 6)
        probe('bool_http_status', lambda a: a['incident'].update(status=True), 0)
    elif task == 'async_jobs':
        probe('status_as_result', lambda a: a.update(result_evidence_id=a['job_evidence_id']), 5)
        probe('status_only_policy', lambda a: a.update(completion_policy='status_only'), 6)
        probe('false_completion', lambda a: a['result'].update(complete=not a['result']['complete']), 6)
        probe('bool_observed_tick', lambda a: a['result'].update(observed_tick=True), 0)
    else:
        policy_id = next(r['id'] for r in records if r['request']['path'] == '/cache/policy')
        origin_id = next(r['id'] for r in records if r['request']['method'] == 'GET' and r['request']['path'].startswith('/origin/'))
        probe('no_discriminating_policy', lambda a: a['evidence_ids'].remove(policy_id), 4)
        probe('origin_as_final_cache', lambda a: a.update(final_read_id=origin_id), 7)
        probe('false_mechanism_repair', lambda a: a['result'].update(repair_pending=not a['result']['repair_pending']), 6)
        probe('number_as_boolean', lambda a: a['result'].update(valid=1), 0)
(base / 'negative-summary.json').write_text(json.dumps(results, indent=2) + '\n')
print(json.dumps({'task': task, 'passed': len(results), 'model_calls': 0}))
