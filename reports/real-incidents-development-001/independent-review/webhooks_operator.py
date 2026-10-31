exec(open('/Users/carlos_montecinos/micro1-evals/reports/real-incidents-development-001/independent-review/probe_review.py').read().split('probes=[]')[0].replace("(OUT/'reviewed-hashes.json').write_text(json.dumps(hashes,indent=2))",''))
name='incident_webhooks'; plan=refs[name].reference_plan()
for s in plan['steps']:
    converted=[]
    for a in s['assertions']:
        if a['actual']=='body.local.access_allowed' and a['op']=='equals':
            a={**a,'op':'not_equals','expected':not a['expected']}
        if a['actual']=='body.local.status' and a['op']=='equals':
            converted.extend([{**a,'op':'not_equals','expected':other} for other in ('active','incomplete','canceled') if other!=a['expected']])
        else:
            converted.append(a)
    s['assertions']=converted
result=suite_core.evaluate_suite(name,plan,OUT/'webhooks-operator-equivalence',tasks[name])
print(json.dumps({k:result[k] for k in ['full_success','contract_coverage_passed','correct_controls_passed','defects_detected']}))
