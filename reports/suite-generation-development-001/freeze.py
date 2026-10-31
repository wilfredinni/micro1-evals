"""Coordinator-only freeze; refuses to run before required validation evidence exists."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

from pilot.adapter import write_json
from pilot.calibration import source_hashes
from pilot.session import public_task
from pilot.suite_core import FAMILIES, family

root = Path.cwd()
base = root / 'reports/suite-generation-development-001'
for name in ('integrated-pagination-001','integrated-suite_jobs-001','integrated-suite_auth_cache-001'):
    assert json.loads((base/name/'validation.json').read_text())['passed']
assert (base/'integrated-tests-001.log').read_text().rstrip().endswith('OK')
assert (base/'shared-tests-004.log').read_text().rstrip().endswith('OK')
assert json.loads((base/'session-smoke-001/verification.json').read_text())['passed']
assert (base/'independent-review/final-review.md').exists()
review=json.loads((base/'independent-review/final-review.json').read_text())
assert not review['outstanding_material_findings']
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in review['source_sha256'].items())
paths = [*root.glob('pilot/*.py'), *root.glob('public/*.json'), *root.glob('rubrics/*.json'), *root.glob('tests/*.py'),
         root/'requirements.txt', root/'requirements.lock', root/'.env.example', root/'SUITE-GENERATION.md', base/'freeze.py']
frozen = base/'frozen'; frozen.mkdir(exist_ok=False)
files={}
for source in sorted(paths):
    relative=source.relative_to(root); target=frozen/relative; target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source,target); files[str(relative)]=hashlib.sha256(source.read_bytes()).hexdigest()
public = base/'frozen-public-inputs'; public.mkdir(exist_ok=False)
public_hashes={}
for name in FAMILIES:
    write_json(public/(name+'.json'),public_task(name))
    public_hashes[name]=hashlib.sha256((public/(name+'.json')).read_bytes()).hexdigest()
manifest={'protocol_version':'suite-generation-protocol-1','metrics_version':'suite-metrics-1','frozen_at_utc':datetime.now(timezone.utc).isoformat(),
          'base_commit':subprocess.check_output(['git','rev-parse','HEAD']).decode().strip(),'model':'gpt-6-astra','effort':'xhigh',
          'attempts_fixed':9,'repetitions_per_family':3,'order':[f'{prefix}-{n:02}' for n in range(1,4) for prefix in ('SG-P','SG-J','SG-AC')],
          'exploration_http':24,'exploration_seconds':360,'collection_max_steps':24,'replay_seconds':180,
          'cases':{name:family(name).CASES for name in FAMILIES},'source_sha256':source_hashes(),'all_frozen_sha256':files,
          'public_input_sha256':public_hashes,'coordinator_retries':0,'model_calls_before_freeze':0,'human_review':'pending',
          'post_freeze_policy':'Preserve all attempts; no task changes after model results; material evaluator error invalidates affected batch.'}
write_json(base/'freeze.json',manifest)
print(json.dumps({'frozen_at_utc':manifest['frozen_at_utc'],'files':len(files),'attempts_fixed':9}))
