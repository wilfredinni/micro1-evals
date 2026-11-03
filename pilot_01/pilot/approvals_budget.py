"""Five exploratory B sessions at 720 seconds, using the unchanged approvals runner."""
import argparse
from datetime import datetime, timezone
import difflib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from .adapter import NOODLE_VERSION, write_json
from .approvals_experiment import TASK, DIMENSIONS, digest, read, legitimate_control
from .codex_runner import CLI_VERSION, MODEL, EFFORT, CONFIG, instructions_for, run_codex
from .incident_batch import frozen_hashes
from .incident_evaluation_v2 import VERSION, evaluate, load_evidence
from .session import ROOT

BASELINE = ROOT / 'reports/approvals-framing-experiment-001'
SECONDS = 720
ORDER = [f'B720-{number:02}' for number in range(1, 6)]


def task_input():
    task = read(BASELINE / 'frozen/B-task.json')
    for key in ('wall_time_limit_seconds', 'provisional_candidate_seconds'):
        if task['budgets'][key] != 360:
            raise ValueError('Expected the historical 360-second B input')
        task['budgets'][key] = SECONDS
    return task


def historical_files():
    return {str(p.relative_to(ROOT)): digest(p) for p in sorted(BASELINE.rglob('*'))
            if p.is_file() and 'tmp' not in p.relative_to(BASELINE).parts}


def prepare(output):
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    old = read(BASELINE / 'frozen/protocol.json')
    # New orchestration files may be added; every historical execution source must match.
    for path, checksum in old['source_sha256'].items():
        if digest(ROOT / path) != checksum:
            raise ValueError('Historical execution source changed: ' + path)
    for path, checksum in read(BASELINE / 'freeze.json')['files'].items():
        if digest(BASELINE / path) != checksum:
            raise ValueError('Historical frozen artifact changed: ' + path)
    for path, checksum in read(BASELINE / 'frozen/validation-sha256.json').items():
        if digest(BASELINE / path) != checksum:
            raise ValueError('Historical reference evidence changed: ' + path)
    if not read(BASELINE / 'validation/validation.json')['passed']:
        raise ValueError('Historical validation did not pass')
    versions = {}
    for label, executable, expected in [('codex', 'codex', CLI_VERSION),
            ('noodle', os.environ.get('NOODLE_BIN', 'noodle'), NOODLE_VERSION)]:
        value = subprocess.run([executable, '--version'], capture_output=True, text=True, check=True, timeout=10).stdout.strip()
        if value != expected:
            raise ValueError(f'{label}: expected {expected}, found {value}; no model substitution')
        versions[label] = value
    task = task_input()
    frozen = output / 'frozen'
    frozen.mkdir()
    write_json(frozen / 'task.json', task)
    write_json(frozen / 'agent-input.json', {k: v for k, v in task.items() if k != 'tools'})
    before = (BASELINE / 'frozen/B-agent-input.json').read_text().splitlines(True)
    after = (frozen / 'agent-input.json').read_text().splitlines(True)
    (frozen / 'input.diff').write_text(''.join(difflib.unified_diff(before, after, fromfile='B-360', tofile='B-720')))
    # One real public request and health checks, not a new reference suite or model run.
    from .incident_approvals import serve_case
    from .suite_core import health
    from .suite_session import SuiteAdapter
    with serve_case('deferred_approval_check', 'base') as (url, state):
        before_health = health(url)
        adapter = SuiteAdapter(task, url, {}, output / 'operational-check')
        record = adapter.run_request(method='GET', path='/catalog')
        after_health = health(url)
        if record['response']['status'] != 200 or not before_health['passed'] or not after_health['passed']:
            raise ValueError('Operational check failed')
    write_json(output / 'operational-check.json', {'before': before_health, 'after': after_health,
        'public_http_calls': 1, 'model_turns': 0, 'versions': versions, 'evidence_id': record['id']})
    startup = run_codex('A', output / 'startup-check', preflight_only=True, time_limit=SECONDS,
                        task_name=TASK, task_override=task)
    if startup.get('status') != 'preflight_passed' or startup.get('generation_started') is not False:
        raise ValueError('Isolated startup check failed; no freeze')
    sources = frozen_hashes()
    protocol = {**{k: old[k] for k in ('exploration_implementation', 'initial_state_each_session',
        'replay_environments', 'isolation', 'primary_dimensions', 'additional_requirements', 'acceptance',
        'legacy_coverage', 'legacy_input_label', 'failure_policy')},
        'protocol_version': 'approvals-B720-exploratory-1', 'status': 'frozen',
        'created_at_utc': datetime.now(timezone.utc).isoformat(), 'model': MODEL, 'reasoning_effort': EFFORT,
        'versions': versions, 'python_version': sys.version, 'client_config': CONFIG,
        'base_instructions': instructions_for(task), 'metrics_version': VERSION, 'budgets': task['budgets'],
        'condition': 'B', 'order': ORDER, 'attempts': 5, 'sequential': True, 'coordinator_retries': 0,
        'held_out': False, 'motivation': 'Exploratory follow-up to missing deliveries at 360 seconds; historical and new cohorts remain separate.',
        'historical_comparison': ['P1-B', 'P2-B', 'P3-B'], 'historical_batch': str(BASELINE.relative_to(ROOT)),
        'validation': 'Reuse the archived positive/equivalent/negative validation; check hashes, versions, one public HTTP request and isolated startup only.',
        'effective_differences': {'session_time_limit_seconds': [360, SECONDS],
            'public_metadata': ['budgets.wall_time_limit_seconds', 'budgets.provisional_candidate_seconds'],
            'cohort': 'Five new B sessions, sequential, at a different time; no concurrent A or 360-second control.',
            'orchestration': 'New fixed five-attempt coordinator and postprocessing; unchanged client, adapter, schemas, fixtures, tools and evaluator.'},
        'delivery': 'Preserve and evaluate an accepted collection even if the turn later expires. Without an accepted collection: no delivery and semantic dimensions not evaluable.',
        'timing': {'clock': 'Existing monotonic deadline from just before turn/start through completion/interruption; tool calls and format corrections share the same 720 seconds.',
            'excluded': 'Preflight/startup, post-turn cleanup and regression replays; replay limit remains 180 seconds per environment.',
            'measurement': 'Record request/response timestamps for each tool call, acceptance interval, local tool handling, Noodle process duration and reported HTTP time, last HTTP response, turn and total attempt duration.',
            'unknown': 'No separate reasoning, generation, provider queue or network latency durations. Residual time must not be labelled reasoning. Tool, Noodle and HTTP intervals overlap and must not be added together.'},
        'stop_rule': 'Exactly five planned attempts; no replacements, added repetitions, prompt edits or automatic follow-up. Previous infrastructure/retry policy unchanged.',
        'human_review': {'status': 'pending', 'reviewer': None, 'score': None, 'approved': None},
        'source_sha256': sources, 'baseline_sha256': historical_files()}
    write_json(frozen / 'protocol.json', protocol)
    write_json(frozen / 'reused-validation.json', {'source': str((BASELINE / 'validation/validation.json').relative_to(ROOT)),
        'sha256': digest(BASELINE / 'validation/validation.json'), 'new_reference_replays': 0})
    for relative in sources:
        target = frozen / 'sources' / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative, target)
    write_json(output / 'freeze.json', {'status': 'frozen', 'created_at_utc': datetime.now(timezone.utc).isoformat(),
        'files': {str(p.relative_to(output)): digest(p) for p in sorted(frozen.rglob('*')) if p.is_file()}})
    print(json.dumps({'status': 'frozen', 'order': ORDER, 'model_turns': 0, 'differences': protocol['effective_differences']}, ensure_ascii=False), flush=True)


def verify(output):
    frozen = read(output / 'freeze.json')
    if frozen.get('status') != 'frozen' or any(digest(output / p) != h for p, h in frozen['files'].items()):
        raise ValueError('Frozen artifacts changed')
    protocol = read(output / 'frozen/protocol.json')
    if protocol['order'] != ORDER or protocol['budgets']['wall_time_limit_seconds'] != SECONDS:
        raise ValueError('Unexpected fixed attempt plan')
    if frozen_hashes() != protocol['source_sha256']:
        raise ValueError('Sources changed after freezing')
    if historical_files() != protocol['baseline_sha256']:
        raise ValueError('Historical artifacts changed')
    return protocol


def timing(directory):
    directory = Path(directory)
    metadata = read(directory / 'attempt-result.json')['metadata']
    path = directory / 'codex-rpc.jsonl'
    events = [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []
    start = metadata.get('agent_started_monotonic_seconds')
    calls = []
    for index, event in enumerate(events):
        message = event['message']
        if event['direction'] != 'from_codex' or message.get('method') != 'item/tool/call':
            continue
        response = None
        for candidate in events[index + 1:]:
            reply = candidate['message']
            if candidate['direction'] == 'from_codex' and reply.get('method') == 'item/tool/call':
                break
            if candidate['direction'] == 'to_codex' and reply.get('id') == message['id'] and 'result' in reply:
                response = candidate
                break
        payload = json.loads(response['message']['result']['contentItems'][0]['text']) if response else None
        sent = event['monotonic_seconds'] - start if start is not None else None
        returned = response['monotonic_seconds'] - start if response and start is not None else None
        calls.append({'number': len(calls) + 1, 'tool': message['params']['tool'], 'request_seconds': sent,
            'response_seconds': returned, 'local_handling_seconds': returned - sent if returned is not None else None,
            'arguments': message['params'].get('arguments'), 'result': payload})
    elapsed = metadata.get('agent_duration_seconds')
    complete = all(c['local_handling_seconds'] is not None for c in calls)
    tool_seconds = sum(c['local_handling_seconds'] for c in calls) if complete else None
    http = [c for c in calls if c['tool'] == 'run_request' and (c['result'] or {}).get('response')]
    last_http = http[-1]['response_seconds'] if http else None
    accepted = next((c for c in calls if c['tool'] == 'submit_result' and (c['result'] or {}).get('accepted') is True), None)
    limit = metadata['wall_time_limit_seconds']
    receipt_exists = (directory / 'session/submission.received.json').exists()
    within = (False if not receipt_exists else None) if accepted is None else True if accepted['response_seconds'] <= limit else None
    return {'session_limit_seconds': limit, 'turn_seconds': elapsed,
        'attempt_including_setup_cleanup_replays_seconds': metadata.get('attempt_duration_seconds'),
        'accepted': receipt_exists or accepted is not None, 'accepted_within_budget': within,
        'acceptance_request_seconds': accepted['request_seconds'] if accepted else None,
        'acceptance_response_seconds': accepted['response_seconds'] if accepted else None,
        'format_rejections': [c for c in calls if c['tool'] == 'submit_result' and ((c['result'] or {}).get('error') or {}).get('type') == 'tool_input_error'],
        'local_tool_handling_seconds': tool_seconds, 'all_tool_calls_have_responses': complete,
        'outside_local_tool_handling_seconds': elapsed - tool_seconds if elapsed is not None and tool_seconds is not None else None,
        'noodle_process_seconds': sum(c['result']['duration_seconds'] for c in http),
        'reported_http_seconds': sum(c['result']['http_time_ms'] / 1000 for c in http) if all(c['result'].get('http_time_ms') is not None for c in http) else None,
        'last_http_response_seconds': last_http,
        'after_last_http_response_seconds': elapsed - last_http if elapsed is not None and last_http is not None else None,
        'reasoning_seconds': None, 'generation_seconds': None, 'provider_queue_seconds': None,
        'provider_network_seconds': None, 'timing_note': 'Nested measurements; residual and post-HTTP time are not reasoning estimates.',
        'client_reported_tokens': metadata.get('model_tokens'), 'calls': calls}


def run(output):
    output = Path(output).resolve()
    protocol = verify(output)
    write_json(output / 'execution-start.json', {'started_at_utc': datetime.now(timezone.utc).isoformat(),
        'freeze_sha256': digest(output / 'freeze.json'), 'model': MODEL, 'effort': EFFORT})
    rows, stop_reason = [], None
    task = read(output / 'frozen/task.json')
    for identity in ORDER:
        verify(output)
        directory = output / identity
        print(json.dumps({'starting': identity}), flush=True)
        result = run_codex('A', directory, time_limit=SECONDS, task_name=TASK, task_override=task)
        saved = read(directory / 'attempt-result.json')
        session = directory / 'session'
        submission = read(session / 'submission.json') if (session / 'submission.json').exists() else None
        metrics, error = None, None
        if submission is not None and (session / 'collection-replays/evaluation.json').exists():
            try:
                previous, journals = load_evidence(session / 'collection-replays', submission['collection'])
                metrics = evaluate(TASK, task, submission['collection'], previous, journals)
                write_json(directory / 'evaluation-v2.json', metrics)
            except (ValueError, KeyError, OSError) as exc:
                error = f'{type(exc).__name__}: {exc}'
        times = timing(directory)
        write_json(directory / 'timing.json', times)
        session_metadata = read(session / 'metadata.json') if (session / 'metadata.json').exists() else {}
        row = {'id': identity, 'condition': 'B', 'budget_seconds': SECONDS, 'metrics': metrics,
            'delivery_accepted': times['accepted'], 'delivery_within_budget': times['accepted_within_budget'],
            'timing': {k: v for k, v in times.items() if k not in ('calls', 'format_rejections')},
            'format_rejections': len(times['format_rejections']), 'http_calls': session_metadata.get('http_calls', 0),
            'termination': result['termination'], 'metadata': saved['metadata'], 'evaluation_error': error,
            'diagnostic_evidence': result.get('diagnostic_evidence'),
            'legitimate_control_verified': legitimate_control(metrics) if metrics else None,
            'human_review': {'status': 'pending', 'reviewer': None, 'score': None, 'approved': None}}
        rows.append(row)
        if error or result.get('metrics', {}).get('evaluator_error_cases') or (result.get('diagnostic_evidence') or {}).get('status') == 'evaluator_error':
            stop_reason = 'Material evaluator error; remaining sessions not started'
        if result['termination']['status'] == 'manual_cancelled':
            stop_reason = 'Manual cancellation'
        write_json(output / f'results-checkpoint-{len(rows):02}.json', {'attempts': rows, 'not_started': ORDER[len(rows):], 'stop_reason': stop_reason})
        print(json.dumps({'completed': identity, 'accepted': times['accepted'], 'accepted_by_seconds': times['acceptance_response_seconds'],
            'termination': result['termination'], 'dimensions': {k: metrics[k] for k in DIMENSIONS} if metrics else None}), flush=True)
        if stop_reason:
            break
    verify(output)
    write_json(output / 'results.json', {'protocol_version': protocol['protocol_version'], 'attempts': rows,
        'not_started': ORDER[len(rows):], 'stop_reason': stop_reason, 'human_review': 'pending'})
    return 0 if len(rows) == 5 and stop_reason is None else 1


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'run'))
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    if args.action == 'prepare':
        prepare(args.output)
    else:
        raise SystemExit(run(args.output))
