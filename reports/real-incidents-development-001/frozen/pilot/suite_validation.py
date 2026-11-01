"""Deterministic references and public-tool feasibility; never calls a model."""
import copy
import importlib
from pathlib import Path
import time

from .adapter import write_json
from .session import public_task
from .suite_core import EXPLORATION_HTTP, EXPLORATION_SECONDS, MAX_STEPS, evaluate_suite, family
from .suite_session import SuiteAdapter


def resolve(value, captures):
    if isinstance(value, dict):
        if set(value) == {'ref'}:
            return copy.deepcopy(captures[value['ref']])
        return {k: resolve(v, captures) for k, v in value.items()}
    if isinstance(value, list):
        return [resolve(v, captures) for v in value]
    return value


def value_at(record, expression):
    if expression == 'status':
        return record['response']['status']
    value = record['response']['body']
    for field in expression.split('.')[1:]:
        value = value[field]
    return value


def explore_reference(name, plan, output, task=None):
    task = task or public_task(name); captures = {}; started = time.monotonic()
    with family(name).serve_case('correct', 'base') as (url, state):
        adapter = SuiteAdapter(task, url, {}, Path(output))
        adapter.deadline = started + EXPLORATION_SECONDS
        for step in plan['steps']:
            arguments = resolve(step['request'], captures)
            arguments['assertions'] = [{'expression': a['actual'], 'operator': 'equals', 'value': resolve(a['expected'], captures)}
                                       for a in step['assertions'] if a['op'] == 'equals']
            record = adapter.run_request(**arguments)
            assert all(a['passed'] for a in record['assertions']['results'])
            captures.update({key: value_at(record, expr) for key, expr in step['capture'].items()})
    result = {'passed': adapter.attempts <= EXPLORATION_HTTP, 'http_calls': adapter.attempts,
              'duration_seconds': time.monotonic() - started, 'model_calls': 0, 'capabilities': 'public run_request only'}
    write_json(Path(output) / 'feasibility.json', result)
    return result


def validate_family(name, output):
    output = Path(output); output.mkdir(parents=True, exist_ok=False); started = time.monotonic()
    task = public_task(name); reference = importlib.import_module('.' + name + '_reference', __package__)
    plan = reference.reference_plan()
    checks = {'reference_budget_steps': len(plan['steps']) <= MAX_STEPS}
    exploration = explore_reference(name, plan, output / 'public-exploration', task)
    checks['public_exploration_budget'] = exploration['passed'] and exploration['duration_seconds'] < EXPLORATION_SECONDS
    positive = evaluate_suite(name, plan, output / 'reference', task)
    checks['reference_full_success'] = positive['full_success']
    checks['reference_no_false_positives'] = not positive['false_positive_cases']
    negative_results = {}
    for label, negative in reference.negative_plans().items():
        result = evaluate_suite(name, negative, output / ('negative-' + label), task)
        negative_results[label] = {k: v for k, v in result.items() if k != 'implementations'}
        checks['reject_full_success_' + label] = result['full_success'] is False
        checks['negative_no_infrastructure_' + label] = not result.get('infrastructure_cases')
    invalid = copy.deepcopy(plan); invalid['steps'][0]['request']['path'] = '/not-public'
    result = evaluate_suite(name, invalid, output / 'invalid-format', task)
    checks['invalid_format_never_detects'] = result['status'] == 'invalid_collection' and result['http_calls'] == 0
    report = {'passed': all(checks.values()), 'checks': checks, 'task': name, 'model_calls': 0, 'human_review': 'pending',
              'exploration': exploration, 'reference': {k: v for k, v in positive.items() if k != 'implementations'},
              'negatives': negative_results, 'duration_seconds': time.monotonic() - started}
    write_json(output / 'validation.json', report)
    return report
