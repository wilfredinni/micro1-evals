exec(open('/Users/carlos_montecinos/micro1-evals/reports/real-incidents-development-001/independent-review/probe_review.py').read().split('probes=[]')[0].replace("(OUT/'reviewed-hashes.json').write_text(json.dumps(hashes,indent=2))",''))
name='incident_storage'
equivalent=refs[name].reference_plan()
objects={}
for s in equivalent['steps']:
    for capture,expr in list(s['capture'].items()):
        if expr=='body.object':
            objects[capture]=[capture+'_'+k for k in ['id','value','etag']]
            s['capture'].update({capture+'_'+k:'body.object.'+k for k in ['id','value','etag']})
    assertions=[]
    for a in s['assertions']:
        if a['actual']=='body.object' and a['op']=='equals':
            assertions += [{'op':'equals','actual':'body.object.'+k,'expected':{'ref':a['expected']['ref']+'_'+k}} for k in ['id','value','etag']]
        else: assertions.append(a)
    s['assertions']=assertions
late=refs[name].reference_plan()
for i,s in enumerate(late['steps']):
    if s['id']=='persisted_b_after_fault':
        s['assertions']=[{'op':'equals','actual':'status','expected':200}]
        s['capture']={'late_b':'body.object'}
        late['steps'].insert(i+1,{'id':'reread_b','request':copy.deepcopy(s['request']),'capture':{},'assertions':[{'op':'equals','actual':'body.object','expected':{'ref':'late_b'}}]})
        break
summary={}
for label,plan in [('equivalent_split_fields',equivalent),('late_capture_cannot_prove_preservation',late)]:
    r=suite_core.evaluate_suite(name,plan,OUT/'storage-controls'/label,tasks[name])
    summary[label]={k:v for k,v in r.items() if k!='implementations'}
    summary[label]['coverage']={c:v['contract_coverage'] for c,v in r['implementations'].items() if v['implementation']=='correct'}
    print(label,'full_success',r['full_success'],'coverage',r['contract_coverage_passed'],flush=True)
    (OUT/'storage-controls-summary.json').write_text(json.dumps(summary,indent=2))
