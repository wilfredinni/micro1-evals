"""Audit saved real attempts, without invoking a model or assigning human points."""
from pathlib import Path
from datetime import datetime, timedelta, timezone
from collections import Counter
import hashlib
import importlib
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from pilot.calibration import source_hashes
from pilot.codex_runner import verify_start, INSTRUCTIONS

HERE = Path(__file__).resolve().parent

def read(path):
    return json.loads(path.read_text())

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

freeze = read(HERE / 'freeze.json')
assert source_hashes() == freeze['source_sha256']
for name, expected in freeze['supporting_sha256'].items():
    assert digest(ROOT / name) == expected, name
rows, ends, threads, sessions = [], [], set(), set()
for task, prefix in [('auth_cache', 'AC'), ('idempotent_jobs', 'IJ'), ('live_pagination', 'LP')]:
    batch = ROOT / 'reports' / (task.replace('_', '-') + '-astra-xhigh-001')
    manifest, results = read(batch / 'manifest.json'), read(batch / 'results.json')
    assert manifest['source_sha256'] == freeze['source_sha256']
    assert manifest['coordinator_retries'] == 0 and not results['not_started']
    assert [r['id'] for r in results['attempts']] == [f'{prefix}-A-01', f'{prefix}-B-01']
    for row in results['attempts']:
        directory = batch / row['id']
        result, start = read(directory / 'attempt-result.json'), read(directory / 'attempt-start.json')
        metadata = result['metadata']
        assert metadata['model'] == 'gpt-6-astra' and metadata['reasoning_effort'] == 'xhigh'
        assert metadata['coordinator_retries'] == 0 and metadata['http_request_limit'] == 10
        assert metadata['wall_time_limit_seconds'] == 120
        assert row['human_review']['status'] == 'pending' and row['human_review']['score'] is None
        assert result['score']['complete_success'] is not True
        started = datetime.fromisoformat(start['started_at_utc'])
        assert started > datetime.fromisoformat(freeze['frozen_at_utc'])
        ended = started + timedelta(seconds=metadata['attempt_duration_seconds'])
        if ends:
            assert started >= ends[-1], 'Evaluated sessions overlapped'
        ends.append(ended)
        details = {'task': task, 'batch': str(batch.relative_to(ROOT)), **row,
                   'started_at_utc': started.isoformat(), 'ended_at_utc_estimate': ended.isoformat(),
                   'model_tokens': metadata.get('model_tokens'), 'cost_usd': metadata.get('model_cost_usd')}
        if (directory / 'preflight.json').exists():
            preflight = read(directory / 'preflight.json'); verify_start(preflight)
            tid = preflight['thread']['id']; assert tid not in threads; threads.add(tid)
            details['thread_id'] = tid
        rpc = [json.loads(line) for line in (directory / 'codex-rpc.jsonl').read_text().splitlines()]
        sent = [r['message'] for r in rpc if r['direction'] == 'to_codex']
        assert not any(m.get('method') in ['thread/resume', 'thread/fork'] for m in sent)
        starts = [m for m in sent if m.get('method') == 'thread/start']
        turns = [m for m in sent if m.get('method') == 'turn/start']
        assert len(starts) == 1 and len(turns) <= 1
        params = starts[0]['params']; assert params['baseInstructions'] == INSTRUCTIONS
        assert params['developerInstructions'] == '' and params['allowProviderModelFallback'] is False
        assert params['environments'] == params['runtimeWorkspaceRoots'] == params['selectedCapabilityRoots'] == []
        task_packet = read(ROOT / 'public' / (task + '.json'))
        assert params['dynamicTools'] == [{'type': 'function', 'name': t['name'], 'description': t['description'], 'inputSchema': t['parameters']} for t in task_packet['tools']]
        calls = [r['message']['params'] for r in rpc if r['direction'] == 'from_codex' and r['message'].get('method') == 'item/tool/call']
        assert all(not c.get('namespace') and c['tool'] in {t['name'] for t in task_packet['tools']} for c in calls)
        details['tools'] = dict(Counter(c['tool'] for c in calls))
        isolation = read(directory / 'isolation.json')
        paths, probes = isolation['private_paths'], isolation['denied_read_probes']
        assert len(paths['worktrees']) == 7 and isolation['private_file_read_blocked']
        for worktree in paths['worktrees']:
            assert str(Path(worktree) / 'pilot/evaluation.py') in probes
        for slug, case in [('auth-cache','auth_cache'),('idempotent-jobs','idempotent_jobs'),('live-pagination','live_pagination')]:
            wt = next(w for w in paths['worktrees'] if f'/eval-{slug}/' in w)
            assert str(Path(wt) / 'pilot' / (case + '_validation.py')) in probes
            assert str(Path(wt) / 'reports' / f'build-{slug}-001' / 'BUILD-SUMMARY.md') in probes
        details['denied_read_probes'] = len(probes)
        session = directory / 'session'
        if (session / 'metadata.json').exists():
            sm = read(session / 'metadata.json'); sid = sm['session_id']; assert sid not in sessions; sessions.add(sid)
            details['session_id'] = sid
            records = [read(p) for p in sorted((session / 'evidence').glob('*.json'))
                       if not any(marker in p.name for marker in ['.raw.', '.request.', '.partial.'])]
            assert all(r['session_id'] == sid for r in records)
            assert sum(r['phase'] == 'agent' for r in records) == row['http_calls'] <= 10
            assert sum(r['phase'] == 'incident' for r in records) == row['setup_http_calls']
            if turns:
                expected_input = read(directory / 'agent-input.json')
                assert json.loads(turns[0]['params']['input'][0]['text']) == expected_input
                assert expected_input == {k:v for k,v in read(session / 'task.json').items() if k != 'tools'}
            if (session / 'submission.json').exists():
                packet = read(session / 'human-review.json')
                recomputed = importlib.import_module(f'pilot.{task}_evaluation').evaluate(row['variant'], packet['original_request'], records, sid, read(session/'submission.json'))
                assert recomputed['automatic'] == row['automatic'], row['id']
                assert not packet['missing_evidence_ids']
                details['score_recomputed'] = True
            details['originals_sha256'] = {str(p.relative_to(session)):digest(p) for p in session.rglob('*') if p.is_file()}
        rows.append(details)
assert len(rows) == 6
baseline = read(HERE / 'baseline.json'); changed = []; checked = 0
for entry in subprocess.check_output(['git', 'ls-tree', '-r', '-z', baseline['base_commit'], '--', 'reports'], cwd=ROOT).split(b'\0'):
    if not entry: continue
    header, name = entry.split(b'\t',1); name = name.decode()
    if name in baseline['mutable_existing_reports']: continue
    data = (ROOT/name).read_bytes(); checked += 1
    if hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest() != header.split()[2].decode(): changed.append(name)
assert not changed, changed
report = {'verified_at_utc':datetime.now(timezone.utc).isoformat(), 'model':'gpt-6-astra','effort':'xhigh',
          'actual_attempts':len(rows),'unique_threads':len(threads),'unique_sessions':len(sessions),
          'sequential':True,'sources_unchanged':True,'coordinator_retries':0,'human_reviews_pending':6,
          'automatic_points':sum(r['automatic']['score'] or 0 for r in rows),
          'http_agent':sum(r['http_calls'] for r in rows),'http_setup':sum(r['setup_http_calls'] for r in rows),
          'agent_seconds':sum(r['duration_seconds'] or 0 for r in rows),
          'previous_report_files_verified':checked,'changed_previous_reports':changed,'attempts':rows}
(HERE / 'model-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k != 'attempts'},ensure_ascii=False,indent=2))
