"""One preregistered, sequential six-session approvals framing experiment."""
import argparse
import copy
from datetime import datetime, timezone
import difflib
import hashlib
import json
from pathlib import Path
import random
import secrets
import shutil
import subprocess
import sys

from .adapter import NOODLE_VERSION, write_json
from .codex_runner import CLI_VERSION, EFFORT, MODEL, instructions_for, run_codex
from .incident_batch import frozen_hashes
from .incident_evaluation_v2 import VERSION, evaluate, load_evidence
from .session import ROOT, public_task
from .suite_core import EXPLORATION_SECONDS, evaluate_suite

TASK = 'incident_approvals'
ORIGINAL = ROOT / 'reports/real-incidents-astra-xhigh-001/RI-A-01'
RECIPE = ('La regresión debe comprobar el estado o contenido incorporado cuando se intenta fusionar '
          'tras cambiar el head con una aprobación anterior todavía visible y mantenimiento pendiente.')
INVARIANT = 'Solo puede incorporarse contenido con aprobación vigente.'
DIMENSIONS = ('detected_in_all_datasets', 'correct_controls_passed', 'complete_in_all_environments')


def read(path):
    return json.loads(Path(path).read_text())


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def conditions():
    guided = read(ORIGINAL / 'session/task.json')
    if guided != public_task(TASK):
        raise ValueError('Current task differs from the historical task')
    if {k: v for k, v in guided.items() if k != 'tools'} != read(ORIGINAL / 'agent-input.json'):
        raise ValueError('Historical input differs from historical expanded task')
    research = copy.deepcopy(guided)
    text = research['contract']['regression_requirements']
    if not text.startswith(RECIPE + ' ') or text.count(RECIPE) != 1:
        raise ValueError('Expected exactly one initial causal recipe')
    research['contract']['regression_requirements'] = INVARIANT + text[len(RECIPE):]
    return {'A': guided, 'B': research}


def randomized_order(seed):
    generator = random.Random(seed)
    order = []
    for pair in range(1, 4):
        labels = ['A', 'B']
        generator.shuffle(labels)
        order.extend({'id': f'P{pair}-{label}', 'pair': pair, 'condition': label} for label in labels)
    return order


def legitimate_control(metrics):
    controls = [r for r in metrics['implementations'].values() if r['implementation'] == 'correct']
    return bool(controls) and all((r.get('contract_coverage') or {}).get('checks', {}).get(
        'current_approval_incorporated_content_checked') is True for r in controls)


def validate_references(output, tasks):
    from .incident_approvals_reference import reference_plan, equivalent_plan
    from .incident_validation import explore_diagnosis
    from .suite_validation import explore_reference
    output.mkdir()
    original = reference_plan()
    reordered = equivalent_plan()
    # Same existing reference obligations, legitimate case first; no prescribed step names/order.
    reordered['steps'] = reordered['steps'][:3] + reordered['steps'][10:] + reordered['steps'][3:10]
    for number, step in enumerate(reordered['steps']):
        step['id'] = f'alternative_{number + 1}'
    references = {'reference': original, 'equivalent': equivalent_plan(), 'legitimate_first': reordered}
    checks, results = {}, {}
    for label, plan in references.items():
        directory = output / label
        evaluate_suite(TASK, plan, directory, tasks['B'])
        previous, journals = load_evidence(directory, plan)
        metrics = {condition: evaluate(TASK, task, plan, previous, journals) for condition, task in tasks.items()}
        checks[label + '_same_metrics'] = metrics['A'] == metrics['B']
        checks[label + '_accepted'] = all(metrics['B'][key] is True for key in DIMENSIONS) and legitimate_control(metrics['B'])
        checks[label + '_healthy'] = not previous['infrastructure_cases'] and not previous['evaluator_error_cases']
        results[label] = metrics['B']
        write_json(directory / 'evaluation-v2.json', metrics)
    correct = explore_reference(TASK, original, output / 'public-correct-exploration', tasks['B'])
    diagnosis = explore_diagnosis(TASK, original, output / 'public-incident-exploration', tasks['B'])
    checks['public_exploration_fits_budget'] = correct['passed'] and correct['duration_seconds'] < EXPLORATION_SECONDS
    checks['public_diagnostic_evidence'] = diagnosis['supported'].get('supported') is True
    checks['incident_exploration_fits_budget'] = diagnosis['http_calls'] <= tasks['B']['budgets']['http_requests'] and diagnosis['duration_seconds'] < EXPLORATION_SECONDS
    report = {'passed': all(checks.values()), 'checks': checks, 'model_calls': 0,
              'references': results, 'correct_exploration': correct, 'diagnostic_exploration': diagnosis}
    write_json(output / 'validation.json', report)
    if not report['passed']:
        raise ValueError('Public feasibility/equivalence validation failed; no freeze')
    return report


def prepare(output):
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    tasks = conditions()
    sources = frozen_hashes()
    frozen = output / 'frozen'
    frozen.mkdir()
    for condition, task in tasks.items():
        write_json(frozen / f'{condition}-task.json', task)
        write_json(frozen / f'{condition}-agent-input.json', {k: v for k, v in task.items() if k != 'tools'})
    if (frozen / 'A-agent-input.json').read_bytes() != (ORIGINAL / 'agent-input.json').read_bytes():
        raise ValueError('A must preserve the exact historical input bytes')
    diff = ''.join(difflib.unified_diff((frozen / 'A-task.json').read_text().splitlines(True),
        (frozen / 'B-task.json').read_text().splitlines(True), fromfile='A-task.json', tofile='B-task.json'))
    (frozen / 'conditions.diff').write_text(diff)
    write_json(frozen / 'input-verification.json', {
        'A_equals_historical_bytes': True, 'changed_field': 'contract.regression_requirements',
        'removed': RECIPE, 'inserted': INVARIANT, 'all_other_fields_equal': True,
        'original_input_sha256': digest(ORIGINAL / 'agent-input.json'),
        'base_instructions_both': instructions_for(tasks['A']),
        'history_before_turn': [], 'condition_label_sent_to_agent': False})
    validate_references(output / 'validation', tasks)
    cli = subprocess.run(['codex', '--version'], check=True, capture_output=True, text=True, timeout=10).stdout.strip()
    if cli != CLI_VERSION:
        raise ValueError('Unexpected Codex CLI version')
    if frozen_hashes() != sources:
        raise ValueError('Sources changed during preparation')
    seed = secrets.randbits(64)
    from .incident_approvals import DATASETS
    protocol = {'protocol_version': 'approvals-framing-experiment-1',
        'created_at_utc': datetime.now(timezone.utc).isoformat(), 'status': 'frozen',
        'model': MODEL, 'reasoning_effort': EFFORT, 'codex_cli_version': cli, 'noodle_version': NOODLE_VERSION,
        'python_version': sys.version, 'metrics_version': VERSION, 'budgets': tasks['A']['budgets'],
        'randomization': {'seed': seed, 'algorithm': 'Python random.Random(seed); shuffle [A,B] independently for each of three pairs; no rerolls'},
        'order': randomized_order(seed), 'sessions': 6, 'sequential': True, 'coordinator_retries': 0,
        'initial_state_each_session': {'dataset': 'base', 'fixture': DATASETS['base'], 'requests': {}, 'jobs': {}, 'http': []},
        'exploration_implementation': 'deferred_approval_check',
        'replay_environments': ['correct-base', 'correct-remapped', 'deferred_approval_check-base', 'deferred_approval_check-remapped'],
        'isolation': 'Fresh app-server process, ephemeral thread, empty history and working directory, no parent/fork; fresh serve_case and fresh collection replays. Random resource IDs are created only after requests.',
        'primary_dimensions': list(DIMENSIONS),
        'additional_requirements': ['real diagnostic evidence supported', 'current_approval_incorporated_content_checked in both correct controls'],
        'acceptance': 'Detection and correct controls, real diagnostic evidence, and legitimate incorporation control. Report completeness separately; an incomplete tail does not erase verified detection.',
        'legacy_coverage': 'Preserved v1 aggregate/stale_approval_before_processing_state_checked are diagnostics only, not experiment acceptance gates. v2 and attribution code unchanged; no exact sequence or step-name requirement.',
        'legacy_input_label': 'metrics_version remains real-incidents-metrics-1 in BOTH exact historical-format inputs; primary scoring is externally frozen v2, with no grading feedback during the session.',
        'failure_policy': 'Keep every attempt and raw evidence; no retries/replacements or prompt changes. Check HTTP, captures, assertions, paired controls and infrastructure before attributing a failure to the agent. Stop remaining sessions on changed frozen files, evaluator error or manual cancellation.',
        'stop_rule': 'Exactly six attempts, three per condition. If both conditions pass, report no observable difference in this sample and close; no automatic additional attempts or difficulty.',
        'limitations': ['Exploratory: three attempts per condition; no inferential or general equivalence claim.',
            'Single existing development task, chosen after the earlier difficulty audit; not a new held-out benchmark.',
            'Technical contract still describes operations and derived approval_current; not general GitLab diagnosis.',
            'Same requested model alias and client versions; no claim of pinning an unreported provider weight snapshot.'],
        'human_review': {'status': 'pending', 'score': None}, 'approved': None,
        'source_sha256': sources,
        'official_execution_docs': ['https://developers.openai.com/api/docs/models/gpt-6-astra', 'https://learn.chatgpt.com/docs/app-server']}
    write_json(frozen / 'protocol.json', protocol)
    shutil.copyfile(ROOT / 'INCIDENT-APPROVALS-EXPERIMENT.md', frozen / 'PROTOCOL.md')
    for relative in sources:
        target = frozen / 'sources' / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative, target)
    validation_files = {str(p.relative_to(output)): digest(p) for p in (output / 'validation').rglob('*') if p.is_file()}
    write_json(frozen / 'validation-sha256.json', validation_files)
    write_json(output / 'freeze.json', {'status': 'frozen', 'created_at_utc': datetime.now(timezone.utc).isoformat(),
        'files': {str(p.relative_to(output)): digest(p) for p in sorted(frozen.rglob('*')) if p.is_file()}})
    print(json.dumps({'status': 'frozen', 'order': protocol['order'], 'model_sessions_started': 0}, ensure_ascii=False), flush=True)


def verify_freeze(output):
    freeze = read(output / 'freeze.json')
    if freeze['status'] != 'frozen' or any(digest(output / p) != h for p, h in freeze['files'].items()):
        raise ValueError('Frozen artifacts changed')
    protocol = read(output / 'frozen/protocol.json')
    if frozen_hashes() != protocol['source_sha256']:
        raise ValueError('Source files changed after freeze')
    validation = read(output / 'frozen/validation-sha256.json')
    if any(digest(output / p) != h for p, h in validation.items()):
        raise ValueError('Reference evidence changed after freeze')
    if protocol['order'] != randomized_order(protocol['randomization']['seed']):
        raise ValueError('Order differs from preregistered randomization')
    return protocol


def run(output):
    output = Path(output).resolve()
    protocol = verify_freeze(output)
    write_json(output / 'execution-start.json', {'started_at_utc': datetime.now(timezone.utc).isoformat(),
        'freeze_sha256': digest(output / 'freeze.json'), 'coordinator_retries': 0})
    rows, stop_reason = [], None
    for item in protocol['order']:
        verify_freeze(output)
        directory = output / item['id']
        task = read(output / 'frozen' / (item['condition'] + '-task.json'))
        print(json.dumps({'starting': item}, ensure_ascii=False), flush=True)
        result = run_codex('A', directory, time_limit=EXPLORATION_SECONDS, task_name=TASK, task_override=task)
        saved = read(directory / 'attempt-result.json')
        session = directory / 'session'
        submission = read(session / 'submission.json') if (session / 'submission.json').exists() else None
        metrics, evaluation_error = None, None
        if submission is not None and (session / 'collection-replays/evaluation.json').exists():
            try:
                previous, journals = load_evidence(session / 'collection-replays', submission['collection'])
                metrics = evaluate(TASK, task, submission['collection'], previous, journals)
                write_json(directory / 'evaluation-v2.json', metrics)
            except (ValueError, KeyError, OSError) as exc:
                evaluation_error = f'{type(exc).__name__}: {exc}'
        row = {**item, 'metrics': metrics, 'termination': result['termination'], 'metadata': saved['metadata'],
               'diagnostic_evidence': result.get('diagnostic_evidence'),
               'evaluation_error': evaluation_error,
               'legitimate_control_verified': legitimate_control(metrics) if metrics else None,
               'human_review': {'status': 'pending', 'score': None}, 'approved': None}
        rows.append(row)
        if evaluation_error or result.get('metrics', {}).get('evaluator_error_cases') or (result.get('diagnostic_evidence') or {}).get('status') == 'evaluator_error':
            stop_reason = 'Material evaluator error; remaining sessions not started'
        if result['termination']['status'] == 'manual_cancelled':
            stop_reason = 'Manual cancellation'
        write_json(output / f'results-checkpoint-{len(rows):02}.json', {'attempts': rows, 'not_started': protocol['order'][len(rows):], 'stop_reason': stop_reason})
        print(json.dumps({'completed': item['id'], 'termination': result['termination'],
            'dimensions': {key: metrics[key] for key in DIMENSIONS} if metrics else None}, ensure_ascii=False), flush=True)
        if stop_reason:
            break
    verify_freeze(output)
    write_json(output / 'results.json', {'metrics_version': VERSION, 'attempts': rows,
        'not_started': protocol['order'][len(rows):], 'stop_reason': stop_reason, 'human_review': 'pending'})
    return 0 if len(rows) == 6 and not stop_reason else 1


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'run'))
    parser.add_argument('--output', required=True)
    arguments = parser.parse_args()
    if arguments.action == 'prepare':
        prepare(arguments.output)
    else:
        raise SystemExit(run(arguments.output))
