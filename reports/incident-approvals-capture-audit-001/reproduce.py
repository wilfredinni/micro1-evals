"""Replay untouched submissions with the frozen engine; never invokes a model."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[2]
FROZEN = ROOT / 'reports/real-incidents-development-001/frozen'
sys.path.insert(0, str(FROZEN))
import hashlib
import json
import shutil
import subprocess
from datetime import datetime, timezone
from pilot.adapter import write_json
from pilot import suite_core

OUT = Path(__file__).resolve().parent
ATTEMPTS = ('RI-A-02', 'RI-A-03')

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    assert Path(suite_core.__file__).resolve() == FROZEN / 'pilot/suite_core.py'
    freeze = json.loads((ROOT / 'reports/real-incidents-development-001/freeze.json').read_text())
    assert all(sha(FROZEN / p) == h for p, h in freeze['source_sha256'].items())
    version = subprocess.check_output(['noodle', '--version'], text=True).strip()
    assert version == freeze['noodle_version'] == '0.10.2'
    sources = {}
    for attempt in ATTEMPTS:
        folder = ROOT / 'reports/real-incidents-astra-xhigh-001' / attempt
        for path in folder.rglob('*'):
            if path.is_file() and 'tmp' not in path.relative_to(folder).parts:
                sources[str(path.relative_to(ROOT))] = sha(path)
    manifest = {'started_at_utc': datetime.now(timezone.utc).isoformat(),
        'attempts': ATTEMPTS, 'model_calls': 0, 'human_approvals_added': 0,
        'source_sha256': freeze['source_sha256'], 'original_files_sha256': sources,
        'engine': str(suite_core.__file__), 'noodle_version': version,
        'script_sha256': sha(Path(__file__)),
        'scope': 'Original accepted collections, all steps/assertions unchanged; two implementations x two original datasets for each attempt. Clean state per case. No model, corrective variant or regrading.'}
    write_json(OUT / 'reproduction-manifest.json', manifest)
    summaries = {}
    for attempt in ATTEMPTS:
        source = ROOT / 'reports/real-incidents-astra-xhigh-001' / attempt / 'session'
        target = OUT / 'inputs' / attempt; target.mkdir(parents=True, exist_ok=False)
        for name in ('submission.json','task.json'):
            shutil.copy2(source / name, target / name)
            assert sha(source / name) == sha(target / name)
        answer = json.loads((target / 'submission.json').read_text())
        task = json.loads((target / 'task.json').read_text())
        expected_plan = json.dumps(answer['collection'], sort_keys=True)
        result = suite_core.evaluate_suite('incident_approvals', answer['collection'], OUT / 'replays' / attempt, task)
        assert json.dumps(answer['collection'], sort_keys=True) == expected_plan
        for case in result['implementations']:
            actual = json.loads((OUT / 'replays' / attempt / case / 'submitted-collection.json').read_text())
            assert actual == answer['collection']
        summaries[attempt] = {k: v for k, v in result.items() if k != 'implementations'}
        summaries[attempt]['cases'] = {name: {k: r.get(k) for k in ('status','implementation','dataset','http_calls','observed_http_calls','detected','controls','contract_coverage')} for name, r in result['implementations'].items()}
        print(attempt, {k: r['status'] for k,r in result['implementations'].items()}, flush=True)
    assert all(sha(ROOT / p) == h for p,h in sources.items())
    write_json(OUT / 'reproduction-summary.json', {'ended_at_utc': datetime.now(timezone.utc).isoformat(),
        'originals_unchanged': True, 'original_files_verified': len(sources), 'model_calls': 0,
        'human_approvals_added': 0, 'collections_modified': False, 'attempts': summaries})

if __name__ == '__main__':
    main()
