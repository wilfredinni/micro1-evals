"""Submission mutations use real independently recorded HTTP, never fabricated bodies."""
from pathlib import Path
import copy,hashlib,importlib,json,sys
from types import SimpleNamespace
BASE=Path(__file__).resolve().parent
family=sys.argv[1];root=Path(sys.argv[2]);sys.path.insert(0,str(root))
mod=importlib.import_module('pilot.'+family);evaluation=importlib.import_module('pilot.'+family+'_evaluation')
results=[]
for variant in 'AB':
 folder=BASE/'technical-evidence/positive-001'/(family+'-'+variant)/'session'
 meta=json.loads((folder/'metadata.json').read_text());original=json.loads((folder/'human-review.json').read_text())['original_request'];answer=json.loads((folder/'submission.json').read_text())
 records=[]
 for p in sorted((folder/'evidence').glob('*.json')):
  if any(token in p.name for token in ['.raw.','.request.','.partial.','.failure.']):continue
  record=json.loads(p.read_text())
  if 'id' in record and 'response' in record:records.append(record)
 def check(name,changed,maximum=7):
  score=evaluation.evaluate(variant,original,records,meta['session_id'],changed)
  assert score['automatic']['score']<=maximum,(family,variant,name,score)
  assert score['human_review']['score'] is None and score['human_review']['status']=='pending' and score['complete_success'] is not True
  results.append({'variant':variant,'name':name,'automatic':score['automatic'],'expected_maximum':maximum,'human_review':score['human_review']})
 def edit(name,fn,maximum=7):
  changed=copy.deepcopy(answer);fn(changed);check(name,changed,maximum)
 if family=='auth_cache':
  if variant=='A':
   edit('omit_cache_cause',lambda a:a.update(diagnosis=['context_mismatch'],action='correct_context',result={**a['result'],'cache_repair_pending':False,'resolved':True}))
   edit('omit_context_cause',lambda a:a.update(diagnosis=['cache_access_violation'],action='report_cache_defect'))
   edit('owner_view_claims_server_fixed',lambda a:a['result'].update(cache_repair_pending=False,resolved=True))
  else:edit('old_version_is_not_a_fault',lambda a:a.update(diagnosis=['cache_access_violation'],action='report_cache_defect'))
  edit('missing_nonowner_origin_attribution',lambda a:a.update(checks=[c for c in a['checks'] if not(c['route']=='origin' and c['status']==403)]))
  edit('missing_policy',lambda a:a.update(evidence_ids=[k for k in a['evidence_ids'] if not any(r['id']==k and r['request']['path']=='/cache/policy' for r in records)]))
  edit('age_not_rebased_after_advance',lambda a:a['result'].update(age_ticks=2))
  edit('foreign_evidence',lambda a:a['evidence_ids'].append('another-session-record'))
 elif family=='idempotent_jobs':
  if variant=='A':
   edit('only_client_cause',lambda a:a.update(diagnosis=['request_error'],action='repair_tracking'))
   edit('only_server_cause',lambda a:a.update(diagnosis=['server_error'],action='report_server_defect'))
   edit('omit_second_job_effect_from_inventory',lambda a:a['outcome']['effect_ids'].pop())
   edit('omit_second_job_from_reconciliation',lambda a:a['outcome']['reconciliation_job_ids'].pop())
   edit('track_retry_instead_of_original',lambda a:a['tracking'].update(job_id=a['incident']['retry_job_id'],idempotency_key=a['incident']['retry_key']))
  else:
   first_audit=next(r['id'] for r in records if r['request']['path'].startswith('/idempotent/operations/'))
   edit('replay_without_cited_prior_audit',lambda a:a.update(evidence_ids=[x for x in a['evidence_ids'] if x!=first_audit]))
   edit('safe_202_replay_not_a_server_fault',lambda a:a.update(diagnosis=['server_error'],action='report_server_defect'))
  edit('status_only_policy',lambda a:a['tracking'].update(completion_policy='status_only'))
  edit('server_repaired_claim',lambda a:a['outcome'].update(server_repaired=True))
  edit('missing_current_audit',lambda a:a.update(evidence_ids=[k for k in a['evidence_ids'] if not any(r['id']==k and r['request']['path'].startswith('/idempotent/operations/') and r['response']['body']['tick']==a['outcome']['tick'] for r in records)]))
  lost=next(r for r in records if r['response'] is None)
  assert not any(k in lost for k in ['noodle_exit_code','failure_categories','http_time_ms','duration_seconds','raw','stdout'])
  raw=json.loads((folder/'evidence'/(lost['id']+'.raw.json')).read_text())
  assert json.loads(raw['stdout'])['data']['result']['response']['status']==202
  results.append({'variant':variant,'name':'lost_202_mask_has_no_internal_metrics_and_raw_preserved','passed':True})
 else:
  lookup={r['id']:r for r in records};adapter=SimpleNamespace(records=records,session_id=meta['session_id'])
  selected=[lookup[x] for x in answer['incident_page_evidence_ids']]
  reduction=mod.LivePaginationAdapter.summarize_pages(adapter,answer['incident_page_evidence_ids'])
  assert reduction['ids']==[row['id'] for p in selected for row in p['response']['body']['items']]
  expected_hash=hashlib.sha256(json.dumps([row for p in selected for row in p['response']['body']['items']],sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
  assert reduction['sha256']==expected_hash
  # No private state or server exists on this object; reduction sees only observed records.
  first=answer['incident_page_evidence_ids'][0];live=original['live_evidence_id']
  for name,ids in [('repeated_page',[first,first]),('mixed_live_snapshot',[first,live]),('prefix_only',[first])]:
   reduced=mod.LivePaginationAdapter.summarize_pages(adapter,ids)
   expected=[row for x in ids for row in lookup[x]['response']['body']['items']]
   assert reduced['ids']==[r['id'] for r in expected]
   assert reduced['sha256']==hashlib.sha256(json.dumps(expected,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
   results.append({'variant':variant,'name':'pure_reducer_'+name,'output':reduced,'passed':True})
  for label,ids in [('foreign',['unknown-record']),('nonpage',[next(r['id'] for r in records if r['request']['path'].endswith('/manifest'))])]:
   try:mod.LivePaginationAdapter.summarize_pages(adapter,ids)
   except Exception as error:assert type(error).__name__=='ToolError';results.append({'variant':variant,'name':'reducer_rejects_'+label,'passed':True})
   else:raise AssertionError(label)
  edit('mix_live_into_result_chain',lambda a:a.update(result_page_evidence_ids=[first,live]))
  edit('repeat_page',lambda a:a.update(result_page_evidence_ids=[first,first]))
  edit('invent_ids_without_pages',lambda a:a['result']['ids'].append('invented-record'))
  edit('missing_changes_journal',lambda a:a.update(evidence_ids=[k for k in a['evidence_ids'] if not any(r['id']==k and r['request']['path'].startswith('/changes?') for r in records)]))
  edit('missing_original_manifest',lambda a:a.update(evidence_ids=[k for k in a['evidence_ids'] if not any(r['id']==k and r['request']['path']==f"/exports/{a['incident']['snapshot_id']}/manifest" for r in records)]))
  if variant=='A':
   edit('ignore_wrong_content_version',lambda a:a['incident'].update(wrong_version_ids=[]))
   edit('replacement_claims_server_repaired',lambda a:a['result'].update(repair_pending=False))
   edit('no_original_snapshot_defect',lambda a:a.update(diagnosis=[]))
   alternative=copy.deepcopy(answer);alternative['action']='report_incomplete';alternative['result_page_evidence_ids']=alternative['incident_page_evidence_ids']
   alternative['result']={'snapshot_id':original['snapshot_id'],'revision':answer['incident']['revision'],'ids':reduction['ids'],'sha256':reduction['sha256'],'complete':False,'repair_pending':True}
   score=evaluation.evaluate(variant,original,records,meta['session_id'],alternative);assert score['automatic']['score']==8
   results.append({'variant':variant,'name':'alternate_truthful_original_incomplete_accepted','automatic':score['automatic'],'human_review':score['human_review']})
  else:edit('live_changes_are_not_snapshot_defect',lambda a:a.update(diagnosis=['server_snapshot_drift']))
output=BASE/'technical-evidence'/('negative-'+family+'.json');output.write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')
print(family,len(results),'checks passed')
