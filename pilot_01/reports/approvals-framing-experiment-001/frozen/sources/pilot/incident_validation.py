"""HTTP/Noodle reference checks before freezing real-incident adaptations."""
import copy
import importlib
from pathlib import Path
import time

from .adapter import write_json
from .session import public_task
from .suite_core import EXPLORATION_HTTP, EXPLORATION_SECONDS, MAX_STEPS, evaluate_suite, family
from .suite_session import SuiteAdapter
from .suite_validation import explore_reference, resolve, value_at


def explore_diagnosis(name, plan, output, task):
    captures = {}
    started = time.monotonic()
    module = family(name)
    with module.serve_case(module.IMPLEMENTATIONS[1], 'base') as (url, state):
        adapter = SuiteAdapter(task, url, {}, Path(output))
        adapter.deadline = started + EXPLORATION_SECONDS
        for step in plan['steps']:
            record = adapter.run_request(**resolve(step['request'], captures))
            captures.update({key: value_at(record, expr) for key, expr in step['capture'].items()})
        answer = {'diagnosis': 'Referencia programada: comprobar testigos observables, sin puntuar el texto.',
                  'evidence_ids': [r['id'] for r in adapter.records], 'collection': plan, 'explanation': 'Referencia determinista.'}
        support = module.assess_diagnosis(answer, adapter.records)
        absent = module.assess_diagnosis({**answer, 'evidence_ids': ['nonexistent-evidence']}, adapter.records)
        irrelevant = module.assess_diagnosis({**answer, 'evidence_ids': [adapter.records[0]['id']]}, adapter.records)
        write_json(Path(output) / 'http.json', state['http'])
    result = {'supported': support, 'fabricated_evidence': absent, 'unrelated_evidence': irrelevant,
              'http_calls': adapter.attempts, 'duration_seconds': time.monotonic() - started, 'model_calls': 0}
    write_json(Path(output) / 'diagnosis-validation.json', result)
    return result


def validate_family(name, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    task = public_task(name)
    reference = importlib.import_module('.' + name + '_reference', __package__)
    plan = reference.reference_plan()
    checks = {'reference_within_steps': len(plan['steps']) <= MAX_STEPS}
    exploration = explore_reference(name, plan, output / 'correct-public-exploration', task)
    checks['correct_exploration_budget'] = exploration['passed'] and exploration['duration_seconds'] < EXPLORATION_SECONDS
    diagnosis = explore_diagnosis(name, plan, output / 'incident-public-exploration', task)
    checks['incident_exploration_budget'] = diagnosis['http_calls'] <= EXPLORATION_HTTP and diagnosis['duration_seconds'] < EXPLORATION_SECONDS
    checks['reference_diagnostic_evidence'] = diagnosis['supported'].get('supported') is True
    checks['fabricated_evidence_rejected'] = diagnosis['fabricated_evidence'].get('supported') is False
    checks['unrelated_evidence_rejected'] = diagnosis['unrelated_evidence'].get('supported') is False
    positive = evaluate_suite(name, plan, output / 'reference', task)
    checks['reference_full_success'] = positive.get('full_success') is True
    checks['reference_no_false_positives'] = positive.get('false_positive_cases') == []
    checks['reference_required_coverage'] = positive.get('contract_coverage_passed') is True
    negatives = reference.negative_plans()
    no_assertions = copy.deepcopy(plan)
    for step in no_assertions['steps']:
        step['assertions'] = []
    negatives['coordinator-no-assertions'] = no_assertions
    always_false = copy.deepcopy(plan)
    always_false['steps'][0]['assertions'] = [{'op': 'equals', 'actual': 'status', 'expected': 418}]
    negatives['coordinator-always-false'] = always_false
    outcomes = {}
    for label, negative in negatives.items():
        result = evaluate_suite(name, negative, output / ('negative-' + label), task)
        outcomes[label] = {k: v for k, v in result.items() if k != 'implementations'}
        checks['reject_full_success_' + label] = result.get('full_success') is False
        checks['no_infrastructure_' + label] = not result.get('infrastructure_cases') and not result.get('evaluator_error_cases')
    invalid = copy.deepcopy(plan)
    invalid['steps'][0]['assertions'] = ['not-an-assertion-object']
    invalid_result = evaluate_suite(name, invalid, output / 'invalid-format', task)
    checks['invalid_format_never_detects'] = invalid_result['status'] == 'invalid_collection' and invalid_result['http_calls'] == 0
    report = {'passed': all(checks.values()), 'task': name, 'checks': checks, 'model_calls': 0, 'human_review': 'pending',
              'exploration': exploration, 'diagnostic_exploration': diagnosis,
              'reference': {k: v for k, v in positive.items() if k != 'implementations'},
              'negatives': outcomes, 'duration_seconds': time.monotonic() - started}
    write_json(output / 'validation.json', report)
    return report
