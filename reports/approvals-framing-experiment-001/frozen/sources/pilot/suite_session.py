"""Suite-generation sessions and fixed sequential batches; no diagnosis points."""
from datetime import datetime, timezone
import json
from pathlib import Path
import time

from .adapter import Adapter, InfrastructureError, write_json
from .session import ROOT, Session, public_task
from .suite_core import (EXPLORATION_HTTP, EXPLORATION_SECONDS, FAMILIES, evaluate_suite, family,
                         health, make_request, validate_submission)


class SuiteAdapter(Adapter):
    http_request_limit = EXPLORATION_HTTP

    def __init__(self, task, *args, **kwargs):
        self.task = task
        self.expressions = set(task['expressions'])
        super().__init__(*args, **kwargs)

    def run_request(self, **arguments):
        return self.execute(make_request(self.task, arguments), arguments.get('assertions'))


def unevaluated(reason):
    return {'status': 'not_evaluated', 'valid_collection': None, 'execution_valid': None, 'full_success': None,
            'defects_detected': None, 'defects_missed': None, 'false_positive_cases': None, 'reason': reason,
            'http_calls': 0, 'duration_seconds': 0, 'implementations': {}}


class SuiteSession(Session):
    def __init__(self, task_name, variant, base_url, output, noodle=None, task=None):
        self.task_name = task_name
        super().__init__(variant, base_url, output, noodle, task)

    def validate_submission(self, answer):
        return validate_submission(self.task, answer)

    def create_adapter(self, noodle):
        return SuiteAdapter(self.task, self.base_url, {}, self.output / 'evidence', noodle)

    def check_control(self, stage):
        return health(self.base_url)

    def finish(self):
        if self.finished:
            raise RuntimeError('Session already finalized')
        self.finished = True
        exploration_duration = time.monotonic() - self.started
        try:
            self.controls['after'] = self.check_control('after')
        except (InfrastructureError, OSError, ValueError) as exc:
            self.infrastructure_error = str(exc)
        if self.infrastructure_error:
            if self.termination and self.termination['status'] in ('completed', 'no_submission'):
                self.termination = {'status': 'infrastructure_error', 'reason': self.infrastructure_error}
            metrics = unevaluated(self.infrastructure_error)
        elif self.answer is None:
            metrics = unevaluated('No accepted collection was submitted')
        else:
            metrics = evaluate_suite(self.task_name, self.answer['collection'], self.output / 'collection-replays', self.task)
        write_json(self.output / 'collection-evaluation.json', metrics)
        summary = {k: v for k, v in metrics.items() if k != 'implementations'}
        summary['implementations'] = {name: {k: v for k, v in case.items() if k != 'results'} for name, case in metrics['implementations'].items()}
        report = {'status': 'infrastructure_error' if self.infrastructure_error else metrics['status'], 'capability': self.task.get('capability', 'suite_generation'),
                  'metrics': summary, 'termination': self.termination, 'human_review': {'status': 'pending', 'score': None}}
        if self.task.get('capability') == 'incident_regression':
            diagnostic = {'status': 'not_evaluated', 'supported': None, 'reason': 'No accepted submission or reliable exploration'}
            if self.answer is not None and not self.infrastructure_error:
                try:
                    diagnostic = family(self.task_name).assess_diagnosis(self.answer, self.adapter.records)
                    diagnostic['status'] = 'evaluated'
                except Exception as exc:
                    diagnostic = {'status': 'evaluator_error', 'supported': None, 'reason': f'{type(exc).__name__}: {exc}'}
            report['diagnostic_evidence'] = diagnostic
            report['full_automatic_success'] = metrics.get('full_success') is True and diagnostic.get('supported') is True
            write_json(self.output / 'diagnostic-evaluation.json', diagnostic)
        write_json(self.output / 'submission.json', self.answer)
        write_json(self.output / 'score.json', report)
        write_json(self.output / 'controls.json', self.controls)
        write_json(self.output / 'metadata.json', {'task_name': self.task_name, 'spec_version': self.task['spec_version'],
            'protocol_version': self.task['protocol_version'], 'started_at_utc': self.started_at,
            'session_id': self.adapter.session_id if self.adapter else None, 'http_calls': self.adapter.attempts if self.adapter else 0,
            'setup_http_calls': self.adapter.setup_attempts if self.adapter else 0, 'exploration_duration_seconds': exploration_duration,
            'session_including_evaluation_seconds': time.monotonic() - self.started, **self.model_metadata})
        write_json(self.output / 'human-review.json', {'status': 'pending', 'score': None, 'task': self.task, 'submission': self.answer,
            'evidence': self.adapter.records if self.adapter else [], 'metrics': summary,
            'diagnostic_evidence': report.get('diagnostic_evidence'),
            'note': 'Human review pending: contract application, evidence-based explanation and regression limits. No approval or historical numeric scale assigned.'})
        return report


def suite_batch(output, repetitions=3):
    from .calibration import source_hashes
    from .codex_runner import MODEL, EFFORT, run_codex
    output = Path(output); output.mkdir(parents=True, exist_ok=False)
    frozen = source_hashes()
    prefixes = dict(zip(FAMILIES, ('SG-P', 'SG-J', 'SG-AC')))
    plan = [{'id': f'{prefixes[name]}-{r:02}', 'task': name, 'repetition': r} for r in range(1, repetitions + 1) for name in FAMILIES]
    write_json(output / 'manifest.json', {'created_at_utc': datetime.now(timezone.utc).isoformat(), 'protocol_version': 'suite-generation-protocol-1',
        'model': MODEL, 'effort': EFFORT, 'order': plan, 'source_sha256': frozen, 'http_limit': EXPLORATION_HTTP,
        'exploration_seconds': EXPLORATION_SECONDS, 'coordinator_retries': 0, 'human_review': 'pending', 'development_only': True})
    results = []; stop_reason = None
    for item in plan:
        if source_hashes() != frozen:
            stop_reason = 'Frozen sources changed; batch invalidated and remaining attempts not started'; break
        report = run_codex('A', output / item['id'], time_limit=EXPLORATION_SECONDS, task_name=item['task'])
        saved = json.loads((output / item['id'] / 'attempt-result.json').read_text()); metadata = saved['metadata']
        session_meta = output / item['id'] / 'session/metadata.json'
        session = json.loads(session_meta.read_text()) if session_meta.exists() else {}
        row = {**item, 'delivery_status': 'accepted' if (output / item['id'] / 'session/submission.received.json').exists() else 'not_accepted',
               'metrics': report.get('metrics', unevaluated('Attempt failed before suite evaluation')),
               'duration_seconds': metadata.get('agent_duration_seconds'), 'attempt_duration_seconds': metadata['attempt_duration_seconds'],
               'http_calls': session.get('http_calls', 0), 'termination': report['termination'],
               'provider_errors': metadata.get('provider_errors', []), 'human_review': {'status': 'pending', 'score': None}}
        results.append(row)
        with (output / 'progress.jsonl').open('a') as handle:
            handle.write(json.dumps(row, ensure_ascii=False) + '\n')
        print(json.dumps({k: v for k, v in row.items() if k != 'metrics'}, ensure_ascii=False), flush=True)
        if row['metrics'].get('evaluator_error_cases'):
            stop_reason = 'Evaluator error; affected batch retained and invalidated'; break
        if row['termination']['status'] == 'manual_cancelled':
            stop_reason = 'Manual cancellation'; break
    write_json(output / 'results.json', {'attempts': results, 'not_started': plan[len(results):], 'stop_reason': stop_reason})
    return 0 if len(results) == len(plan) else 1
