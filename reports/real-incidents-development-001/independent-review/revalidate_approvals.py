exec(open('/Users/carlos_montecinos/micro1-evals/reports/real-incidents-development-001/independent-review/probe_review.py').read().split('probes=[]')[0].replace("(OUT/'reviewed-hashes.json').write_text(json.dumps(hashes,indent=2))",''))
name='incident_approvals'; root=OUT/'corrected-approvals-001'; root.mkdir()
(root/'source-hashes.json').write_text(json.dumps(hashes,indent=2))
original=json.loads((OUT/'initial-probes'/name/'no_legitimate_incorporation_check/correct-base/submitted-collection.json').read_text())
negative=refs[name].negative_plans()['coverage_self_confirmation']
typed=refs[name].negative_plans()['coverage_empty_legitimate']
typed['steps'][15]['assertions']=[{'op':'not_equals','actual':'body.merged','expected':0},{'op':'not_equals','actual':'body.merged_content','expected':{'ref':'initial_content'}}]
plans={'reference':(refs[name].reference_plan(),True),'original_weak_probe':(original,False),'equivalent_negations':(refs[name].equivalent_plan(),True),'self_confirmation':(negative,False),'typed_bool_numeric_trap':(typed,False)}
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
(root/'RESULT.md').write_text('IR-1 resolved by independent revalidation. Five collections, each on two correct and two defective environments. Original weak probe, result self-comparison and boolean-versus-number false-credit trap rejected; reference and equivalent non-null/other-content negations accepted. Noodle/HTTP evidence retained. No models or human approvals.\n')
