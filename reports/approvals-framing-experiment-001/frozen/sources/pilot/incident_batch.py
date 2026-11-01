"""Fixed sequential attempts against frozen local adaptations, with no retries."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

from .adapter import write_json
from .session import ROOT
from .suite_core import INCIDENT_FAMILIES, EXPLORATION_HTTP, EXPLORATION_SECONDS
from .suite_session import unevaluated


def frozen_hashes():
    from .calibration import source_hashes
    sources = source_hashes()
    paths = [*sorted((ROOT / 'tests').glob('*.py')), *sorted(ROOT.glob('INCIDENT-*.md')),
             ROOT / 'requirements.lock', ROOT / '.env.example']
    sources.update({str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    return sources


def incident_batch(output, freeze_path, tasks=INCIDENT_FAMILIES):
    from .codex_runner import MODEL, EFFORT, run_codex
    tasks = tuple(tasks)
    if not tasks or len(set(tasks)) != len(tasks) or not set(tasks) <= set(INCIDENT_FAMILIES):
        raise ValueError('Select distinct, validated incident tasks')
    freeze = json.loads(Path(freeze_path).read_text())
    if freeze.get('status') != 'frozen' or not set(tasks) <= set(freeze['validated_tasks']):
        raise ValueError('Tasks must have a validated freeze before any model call')
    expected = freeze['source_sha256']
    if frozen_hashes() != expected:
        raise ValueError('Frozen code, inputs, rubrics or controls changed before the batch')
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    prefixes = dict(zip(INCIDENT_FAMILIES, ('RI-W', 'RI-A', 'RI-S')))
    plan = [{'id': f'{prefixes[name]}-{r:02}', 'task': name, 'repetition': r}
            for r in range(1, 4) for name in tasks]
    manifest = {'created_at_utc': datetime.now(timezone.utc).isoformat(), 'protocol_version': 'real-incidents-protocol-1',
        'model': MODEL, 'effort': EFFORT, 'order': plan, 'source_sha256': expected, 'freeze_file': str(Path(freeze_path).resolve()),
        'freeze_sha256': hashlib.sha256(Path(freeze_path).read_bytes()).hexdigest(),
        'http_limit': EXPLORATION_HTTP, 'exploration_seconds': EXPLORATION_SECONDS, 'repetitions_per_task': 3,
        'coordinator_retries': 0, 'human_review': 'pending', 'development_only': True,
        'capability': 'incident_regression', 'blocked_tasks': freeze.get('blocked_tasks', [])}
    write_json(output / 'manifest.json', manifest)
    results = []
    stop_reason = None
    for item in plan:
        if frozen_hashes() != expected:
            stop_reason = 'Frozen files changed; affected batch retained and remaining attempts not started'
            break
        report = run_codex('A', output / item['id'], time_limit=EXPLORATION_SECONDS, task_name=item['task'])
        saved = json.loads((output / item['id'] / 'attempt-result.json').read_text())
        metadata = saved['metadata']
        session_path = output / item['id'] / 'session'
        session = json.loads((session_path / 'metadata.json').read_text()) if (session_path / 'metadata.json').exists() else {}
        row = {**item, 'delivery_status': 'accepted' if (session_path / 'submission.received.json').exists() else 'not_accepted',
            'metrics': report.get('metrics', unevaluated('Attempt failed before evaluation')),
            'diagnostic_evidence': report.get('diagnostic_evidence', {'status': 'not_evaluated', 'supported': None}),
            'full_automatic_success': report.get('full_automatic_success', False),
            'duration_seconds': metadata.get('agent_duration_seconds'), 'attempt_duration_seconds': metadata['attempt_duration_seconds'],
            'http_calls': session.get('http_calls', 0), 'termination': report['termination'],
            'provider_errors': metadata.get('provider_errors', []), 'human_review': {'status': 'pending', 'score': None}}
        results.append(row)
        with (output / 'progress.jsonl').open('a') as handle:
            handle.write(json.dumps(row, ensure_ascii=False) + '\n')
        write_json(output / f'results-checkpoint-{len(results):02d}.json', {'attempts': results, 'not_started': plan[len(results):], 'stop_reason': stop_reason})
        print(json.dumps({k: v for k, v in row.items() if k not in ('metrics', 'diagnostic_evidence')}, ensure_ascii=False), flush=True)
        if row['metrics'].get('evaluator_error_cases') or row['diagnostic_evidence'].get('status') == 'evaluator_error':
            stop_reason = 'Material evaluator error; affected batch retained and invalidated'
            break
        if row['termination']['status'] == 'manual_cancelled':
            stop_reason = 'Manual cancellation'
            break
    write_json(output / 'results.json', {'attempts': results, 'not_started': plan[len(results):], 'stop_reason': stop_reason})
    return 0 if len(results) == len(plan) and stop_reason is None else 1
