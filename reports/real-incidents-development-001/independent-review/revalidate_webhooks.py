exec(open('/Users/carlos_montecinos/micro1-evals/reports/real-incidents-development-001/independent-review/probe_review.py').read().split('probes=[]')[0].replace("(OUT/'reviewed-hashes.json').write_text(json.dumps(hashes,indent=2))",''))
name='incident_webhooks'; root=OUT/'corrected-webhooks-001'; root.mkdir()
(root/'source-hashes.json').write_text(json.dumps(hashes,indent=2))
fields=json.loads((OUT/'initial-probes'/name/'equivalent_delivery_state/correct-base/submitted-collection.json').read_text())
operators=json.loads((OUT/'webhooks-operator-equivalence/correct-base/submitted-collection.json').read_text())
plans={'reference':refs[name].reference_plan(),'original_field_probe':fields,'original_operator_probe':operators,'delivery_only_positive':refs[name].positive_plans()['equivalent_delivery_state']}
summary={}
for label,plan in plans.items():
    result=suite_core.evaluate_suite(name,plan,root/label,tasks[name])
    assert result['full_success'] is True,(label,result['full_success'])
    assert result['contract_coverage_passed'] is True
    assert not result['infrastructure_cases'] and not result['evaluator_error_cases']
    summary[label]={k:v for k,v in result.items() if k!='implementations'}
    summary[label]['coverage']={c:r['contract_coverage'] for c,r in result['implementations'].items() if r['implementation']=='correct'}
    (root/'summary.json').write_text(json.dumps(summary,indent=2))
    print(label,'full_success',result['full_success'],'coverage',result['contract_coverage_passed'],flush=True)
(root/'RESULT.md').write_text('IR-2 resolved by independent revalidation. Four collections, each on two correct and two defective environments. Original field-alias and operator-equivalence probes accepted; reference and delivery-only positive accepted. Full replay and coverage through shared runtime, no models or human approvals.\n')
