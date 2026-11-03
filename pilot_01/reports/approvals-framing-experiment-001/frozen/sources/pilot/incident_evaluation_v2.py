"""Opt-in, post-hoc incident metrics over preserved HTTP evidence; never calls models."""
import json
from pathlib import Path

from .adapter import ToolError, json_equal
from .suite_core import family, make_request, test_outcomes, validate_plan
from .suite_validation import resolve, value_at

VERSION = 'real-incidents-metrics-2'


def inspect_execution(task, plan, replay, journal):
    """Keep a trustworthy prefix, even when later captures prevent continuation."""
    rows = replay.get('results', [])
    captures, progress, prefix = {}, [], 0
    first_interruption = None
    evidence_errors = []
    if len(rows) > len(plan['steps']) or len(journal) != sum(r.get('status') is not None for r in rows):
        evidence_errors.append('HTTP/result count mismatch')
    if not all(replay.get('controls', {}).get(stage, {}).get('passed') is True for stage in ('before', 'after')):
        evidence_errors.append('Private health controls not verified')
    if replay.get('status') == 'evaluator_error':
        evidence_errors.append('Evaluator error')
    cursor = 0
    for number, step in enumerate(plan['steps'], 1):
        row = rows[number - 1] if number <= len(rows) else None
        reasons, failed_captures = [], []
        event = None
        if row is None:
            reasons.append('step_not_recorded')
        else:
            if not json_equal(row.get('step'), step) or not json_equal(row.get('request'), step['request']):
                evidence_errors.append(f'Step {number}: submitted step differs from evidence')
            if row.get('status') is not None and cursor < len(journal):
                event = journal[cursor]
                cursor += 1
                if not json_equal(event['response'], {'status': row['status'], 'body': row['body']}):
                    evidence_errors.append(f'Step {number}: HTTP response differs from Noodle')
            if event is None:
                reasons.append('no_http_response')
            try:
                request = make_request(task, resolve(step['request'], captures))
                resolve(step['assertions'], captures)
                if event:
                    actual = event['request']
                    if any(not json_equal(actual.get(k), request.get(k)) for k in ('method', 'path', 'body')):
                        evidence_errors.append(f'Step {number}: resolved request differs from HTTP')
                    if any(actual.get('headers', {}).get(k) != v for k, v in request['headers'].items() if k != 'Content-Type'):
                        evidence_errors.append(f'Step {number}: request headers differ from HTTP')
            except (KeyError, ToolError) as exc:
                reasons.append('invalid_request_or_dependency: ' + str(exc))
            categories = set(row.get('failure_categories', []))
            reasons.extend(sorted(categories - {'http', 'test', 'capture'}))
            if 'capture' in categories:
                reasons.append('capture_failed')
            route = next(r for r in task['routes'] if (r['method'], r['path']) == (step['request']['method'], step['request']['path']))
            if row.get('status') is not None and row['status'] not in route['allowed_statuses']:
                reasons.append('undocumented_http_status')
            tests = row.get('tests', {})
            expected_tests = [f"{step['id']}:{i}" for i in range(len(step['assertions']))]
            observed_tests = tests.get('results', [])
            if (tests.get('error') or tests.get('errors') or row.get('error')
                    or [t.get('name') for t in observed_tests] != expected_tests
                    or any(type(t.get('passed')) is not bool for t in observed_tests)):
                reasons.append('assertions_not_fully_executed')
            recorded_captures = {c['variable']: c for c in row.get('captures', {}).get('results', [])}
            for name, expression in step['capture'].items():
                captured = recorded_captures.get(name, {})
                if captured.get('success') is not True:
                    reasons.append('capture_failed')
                    failed_captures.append({'name': name, 'expression': expression,
                                            'reason': captured.get('failureReason', 'not_recorded')})
                    continue
                try:
                    value = value_at(event, expression)
                    if not json_equal(value, captured.get('value')) or captured.get('expression') != expression:
                        raise ValueError('Capture differs from HTTP')
                    captures[name] = value
                except (KeyError, TypeError, ValueError):
                    evidence_errors.append(f'Step {number}: capture {name} differs from HTTP')
        detail = {'step_number': number, 'step_id': step['id'], 'http_response': event is not None,
                  'reasons': sorted(set(reasons)), 'failed_captures': failed_captures,
                  'response_status': row.get('status') if row else None,
                  'response_error': row.get('body', {}).get('error') if row and isinstance(row.get('body'), dict) else None}
        if reasons and first_interruption is None:
            first_interruption = detail
        if first_interruption is None:
            prefix += 1
        detail['eligible_prefix'] = first_interruption is None
        progress.append(detail)
    # Integrity failures cannot establish a reliable prefix; operational tail failures can.
    if evidence_errors:
        prefix = 0
        for detail in progress:
            detail['eligible_prefix'] = False
    complete = not evidence_errors and first_interruption is None
    return {'planned_steps': len(plan['steps']), 'http_steps': len(journal),
            'all_http_executed': len(journal) == len(plan['steps']),
            'last_http_step': max((p['step_number'] for p in progress if p['http_response']), default=0),
            'trusted_prefix_steps': prefix, 'continuation_complete': complete,
            'first_interruption': first_interruption, 'source_status': replay.get('status'),
            'source_reason': replay.get('reason'), 'evidence_errors': evidence_errors, 'steps': progress}


def evaluate(name, task, plan, previous, journals):
    """Version 2 keeps detection, correct controls and completion independent."""
    module = family(name)
    validate_plan(task, plan)
    expected_cases = {case for case, _, _ in module.CASES}
    if set(previous['implementations']) != expected_cases or set(journals) != expected_cases:
        raise ValueError('Every original implementation/dataset is required')
    reports, prefixes = {}, {}
    for case, implementation, dataset in module.CASES:
        replay, journal = previous['implementations'][case], journals[case]
        completeness = inspect_execution(task, plan, replay, journal)
        count = completeness['trusted_prefix_steps']
        prefix = {**replay, 'results': replay['results'][:count]}
        prefixes[case] = prefix
        failed = [key for key, passed in test_outcomes(replay).items() if passed is False]
        reports[case] = {'implementation': implementation, 'dataset': dataset, 'completeness': completeness,
                         'failed_assertions': failed, 'detected': None, 'attributed_detections': [],
                         'correct_control_passed': None, 'contract_coverage': None}
        if implementation == 'correct':
            reports[case]['correct_control_passed'] = completeness['continuation_complete'] and not failed
            if completeness['continuation_complete']:
                reports[case]['contract_coverage'] = replay.get('contract_coverage')
    for case, implementation, dataset in module.CASES:
        if implementation == 'correct':
            continue
        report, prefix = reports[case], prefixes[case]
        paired_case = next(c for c, i, d in module.CASES if i == 'correct' and d == dataset)
        actual, paired = test_outcomes(prefix), test_outcomes(prefixes[paired_case])
        count = report['completeness']['trusted_prefix_steps']
        witnesses = module.attribute(implementation, prefix, {'http': journals[case][:count]})
        attributed = []
        for witness in witnesses:
            key = f"{witness['step_id']}:{witness['assertion_index']}"
            if actual.get(key) is False and paired.get(key) is True:
                number = next(i for i, step in enumerate(plan['steps'], 1) if step['id'] == witness['step_id'])
                attributed.append({**witness, 'step_number': number, 'paired_control': paired_case})
        report['attributed_detections'] = attributed
        comparable = report['completeness']['continuation_complete'] and reports[paired_case]['completeness']['continuation_complete']
        report['detected'] = True if attributed else False if comparable else None
    defective = [r for r in reports.values() if r['implementation'] != 'correct']
    controls = [r for r in reports.values() if r['implementation'] == 'correct']
    detection = (True if all(r['detected'] is True for r in defective) else
                 False if any(r['detected'] is False for r in defective) else None)
    return {'metrics_version': VERSION, 'valid_collection': True, 'detected_in_all_datasets': detection,
            'correct_controls_passed': all(r['correct_control_passed'] for r in controls),
            'complete_in_all_environments': all(r['completeness']['continuation_complete'] for r in reports.values()),
            'contract_coverage_passed': all((r['contract_coverage'] or {}).get('passed') is True for r in controls),
            'contract_coverage_source': 'Preserved v1 coverage; not recalculated by this detection/completion revision.',
            'false_positive_cases': [c for c, r in reports.items() if r['implementation'] == 'correct' and r['failed_assertions']],
            'implementations': reports, 'human_review': {'status': 'pending', 'score': None},
            'numeric_score': None, 'approved': None}


def load_evidence(directory, plan):
    """Cross-check saved normalized observations against untouched Noodle output."""
    directory = Path(directory)
    previous = json.loads((directory / 'evaluation.json').read_text())
    journals = {}
    for case, replay in previous['implementations'].items():
        folder = directory / case
        if not json_equal(json.loads((folder / 'submitted-collection.json').read_text()), plan):
            raise ValueError('Saved collection differs from original submission: ' + case)
        raw = json.loads((folder / 'noodle.raw.json').read_text())
        rows = json.loads(raw['stdout'])['data']['results']
        if raw['exit_code'] not in (0, 1, 2) or len(rows) != len(replay['results']):
            raise ValueError('Raw Noodle result count/exit status mismatch: ' + case)
        for saved, observed in zip(replay['results'], rows):
            response = observed.get('response')
            expected = {'status': response['status'] if response else None,
                        'body': json.loads(response['body']) if response else None,
                        'captures': observed.get('captures', {}), 'tests': observed.get('tests', {}),
                        'failure_categories': sorted(observed.get('failureCategories', [])), 'error': observed.get('error')}
            if any(not json_equal(saved.get(key), value) for key, value in expected.items()):
                raise ValueError('Normalized observation differs from raw Noodle: ' + case)
        journals[case] = json.loads((folder / 'http.json').read_text())['public_http']
    return previous, journals
