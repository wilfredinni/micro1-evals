exec(open('/Users/carlos_montecinos/micro1-evals/reports/real-incidents-development-001/independent-review/probe_review.py').read().split('probes=[]')[0].replace("(OUT/'reviewed-hashes.json').write_text(json.dumps(hashes,indent=2))",''))
from pilot.incident_validation import explore_diagnosis
summary={}
for name in ROOTS:
    print('Negative controls',name,flush=True)
    for label in ('status_only','always_false' if name!='incident_approvals' else 'always_fail'):
        plan=refs[name].negative_plans()[label]
        result=suite_core.evaluate_suite(name,plan,OUT/'additional-controls'/name/label,tasks[name])
        assert result['full_success'] is False and not result['defects_detected']
        assert not result['infrastructure_cases'] and not result['evaluator_error_cases']
        summary[name+'/'+label]={k:v for k,v in result.items() if k!='implementations'}
    invalid=refs[name].reference_plan(); invalid['steps'][0]['request']['path']='/_health'
    rejected=suite_core.evaluate_suite(name,invalid,OUT/'additional-controls'/name/'private-route',tasks[name])
    assert rejected['status']=='invalid_collection' and rejected['http_calls']==0
    summary[name+'/private-route']=rejected
    result=explore_diagnosis(name,refs[name].reference_plan(),OUT/'additional-controls'/name/'diagnosis',tasks[name])
    assert result['supported']['supported'] and not result['fabricated_evidence']['supported'] and not result['unrelated_evidence']['supported']
    summary[name+'/diagnosis']=result
    case=OUT/'initial-probes'/name/'reference'/(modules[name].IMPLEMENTATIONS[1]+'-base')
    replay=json.loads((case/'result.json').read_text()); journal=json.loads((case/'http.json').read_text())['public_http']
    broken=copy.deepcopy(replay); broken['results']=broken['results'][:-1]
    assert modules[name].attribute(modules[name].IMPLEMENTATIONS[1],broken,{'http':journal})==[]
    assert modules[name].assess_coverage(broken,{'http':journal})['passed'] is False
    summary[name+'/truncated_trace']={'detection':False,'coverage':False,'test':'Removed one result from saved actual HTTP replay; evaluators refuse to credit mismatched traces.'}
    (OUT/'additional-controls-summary.json').write_text(json.dumps(summary,indent=2))
    print('Finished',name,flush=True)
