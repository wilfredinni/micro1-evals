exec(open('/Users/carlos_montecinos/micro1-evals/reports/real-incidents-development-001/independent-review/probe_review.py').read().split('probes=[]')[0].replace("(OUT/'reviewed-hashes.json').write_text(json.dumps(hashes,indent=2))",''))
name='incident_storage'; root=OUT/'corrected-storage-001'; root.mkdir()
(root/'source-hashes.json').write_text(json.dumps(hashes,indent=2))
def saved(label): return json.loads((OUT/'storage-controls'/label/'correct-base/submitted-collection.json').read_text())
fixture=refs[name].reference_plan()
target=next(s for s in fixture['steps'] if s['id']=='persisted_b_after_fault')
target['assertions']=[{'op':'equals','actual':'body.object.'+k,'expected':{'ref':'fixture_b_'+k}} for k in ('id','value','etag')]
fixture['steps'].insert(fixture['steps'].index(target),{'id':'immutable_fixture_again','request':{'method':'GET','path':'/fixture'},'capture':{'fixture_b_id':'body.object_b_id','fixture_b_value':'body.initial_b','fixture_b_etag':'body.etag_b'},'assertions':[]})
plans={'reference':(refs[name].reference_plan(),True),'original_late_capture_probe':(saved('late_capture_cannot_prove_preservation'),False),'original_split_fields':(saved('equivalent_split_fields'),True),'immutable_fixture_after_attempt':(fixture,True)}
summary={}
for label,(plan,expected) in plans.items():
    result=suite_core.evaluate_suite(name,plan,root/label,tasks[name])
    assert result['full_success'] is expected,(label,result['full_success'])
    assert result['contract_coverage_passed'] is expected
    assert not result['infrastructure_cases'] and not result['evaluator_error_cases']
    summary[label]={k:v for k,v in result.items() if k!='implementations'}
    summary[label]['coverage']={c:r['contract_coverage'] for c,r in result['implementations'].items() if r['implementation']=='correct'}
    (root/'summary.json').write_text(json.dumps(summary,indent=2))
    print(label,'full_success',result['full_success'],'coverage',result['contract_coverage_passed'],flush=True)
(root/'RESULT.md').write_text('IR-3 resolved by independent revalidation. Four collections, each on two correct and two defective environments. Original late-capture false-credit probe rejected; reference, original equivalent split fields, and immutable fixture captured after the attempt accepted. Public contract explicitly states temporal baseline requirement and immutable-fixture alternative. No models or human approvals.\n')
