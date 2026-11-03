import json,hashlib
from pathlib import Path
OUT=Path('/Users/carlos_montecinos/micro1-evals/reports/real-incidents-development-001/independent-review')
folders={'incident_approvals':'corrected-approvals-001','incident_storage':'corrected-storage-001','incident_webhooks':'corrected-webhooks-001'}
results={k:json.loads((OUT/v/'summary.json').read_text()) for k,v in folders.items()}
expected={'incident_approvals':{'reference':True,'original_weak_probe':False,'equivalent_negations':True,'self_confirmation':False,'typed_bool_numeric_trap':False},'incident_storage':{'reference':True,'original_late_capture_probe':False,'original_split_fields':True,'immutable_fixture_after_attempt':True},'incident_webhooks':{'reference':True,'original_field_probe':True,'original_operator_probe':True,'delivery_only_positive':True}}
for name,plans in expected.items():
    assert set(plans)==set(results[name])
    for label,want in plans.items():
        result=results[name][label]
        assert result['full_success'] is want and result['contract_coverage_passed'] is want,(name,label)
        assert not result['infrastructure_cases'] and not result['evaluator_error_cases']
all_results=[r for plans in results.values() for r in plans.values()]
family_hashes={}
for name,folder in folders.items():
    hashes=json.loads((OUT/folder/'source-hashes.json').read_text())
    relevant={p:h for p,h in hashes.items() if p.endswith('/pilot/'+name+'.py') or p.endswith('/pilot/'+name+'_reference.py') or p.endswith('/public/'+name+'.json')}
    assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in relevant.items()),name+' changed after independent revalidation'
    family_hashes[name]=relevant
report={'status':'passed_for_integration_and_final_freeze_validation','date':'2026-10-31','model_calls':0,'human_model_reviews_approved':0,'initial_report':'REVIEW.md','initial_findings_preserved':True,'findings':[{'id':'IR-1','status':'resolved','family':'incident_approvals','evidence':'corrected-approvals-001/summary.json'},{'id':'IR-2','status':'resolved','family':'incident_webhooks','evidence':'corrected-webhooks-001/summary.json'},{'id':'IR-3','status':'resolved','family':'incident_storage','evidence':'corrected-storage-001/summary.json'}],'blockers':[],'task_verdicts':{k:'pass independent corrected-version review; run final integrated checks before freeze' for k in folders},'revalidation':{'collections':len(all_results),'clean_environments':4*len(all_results),'public_replay_http':sum(r['http_calls'] for r in all_results),'infrastructure_errors':0,'evaluator_errors':0,'families':results},'reviewed_family_hashes':family_hashes,'executed_by_reviewer':['Original false-credit or false-rejection probes replayed on corrected code','Original references and equivalent positive collections on both correct and defective datasets','Approvals result self-comparison and boolean-versus-number typed assertion check','Storage immutable fixture read after attempt accepted while mutable late baseline rejected'],'analysis_only':['Review of corrected predicate logic and typed fields','Storage public contract now states temporal provenance and allowed immutable fixture baseline'],'externally_executed_evidence_inspected':{'coordinator_preflight':'../preflight-environment-001/preflight.json','fresh_ephemeral_no_inherited_instructions':True,'mcp_disabled':True,'no_turn_start':True},'not_executed':['Original commercial/open-source product deployments','Any model generation or human semantic grading','Coordinator final integrated test suite and freeze after integration'],'verdict':'No remaining blockers found in the three corrected adaptations. Suitable for integration and the coordinator final deterministic checks before freezing.'}
(OUT/'final-review-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
text='''What this change does: Las tres adaptaciones locales permiten investigar incidentes mediante herramientas HTTP públicas y entregar regresiones reutilizables. La revisión independiente halló tres problemas de crédito o equivalencia y comprobó sus correcciones antes de ejecutar modelos.

**Dictamen final independiente: apto para integrar y ejecutar la validación determinista final antes de congelar. No quedan bloqueantes observados en las versiones comprobadas.** Este dictamen técnico no modifica las revisiones humanas de futuros resultados.

El [dictamen inicial bloqueado](REVIEW.md), sus [hallazgos JSON](review-report.json), observaciones públicas iniciales y reproducciones se conservan sin sustituirlos. Los hashes de cada versión revalidada y el detalle completo están en [final-review-report.json](final-review-report.json).

| Tarea | Hallazgo | Resultado propio de revalidación |
|---|---|---|
| Aprobaciones | IR-1: crédito sin comprobar incorporación | Resuelto. El probe original, la autocomparación y la trampa booleano/número no reciben cobertura; referencia y negaciones equivalentes pasan. |
| Webhooks | IR-2: campos y operadores equivalentes rechazados | Resuelto. Pasan ambos probes originales, la referencia y la alternativa que usa exclusivamente campos de resultado de entrega. |
| Almacenamiento | IR-3: captura posterior acredita preservación previa | Resuelto. El probe tardío pierde cobertura y éxito completo; pasan referencia, igualdad por tres campos y fixture inmutable consultado después. |

'''
text+=f"Se reejecutaron **{len(all_results)} colecciones, {4*len(all_results)} entornos limpios y {sum(r['http_calls'] for r in all_results)} HTTP públicos de replay**. Cada colección se probó en correcto/defectuoso y ambos datasets. No hubo fallos de infraestructura ni del evaluador. No se llamaron modelos.\n\n"
text+='''- [Aprobaciones: resultados y cobertura](corrected-approvals-001/summary.json) · [hashes](corrected-approvals-001/source-hashes.json).
- [Webhooks: resultados y cobertura](corrected-webhooks-001/summary.json) · [hashes](corrected-webhooks-001/source-hashes.json).
- [Almacenamiento: resultados y cobertura](corrected-storage-001/summary.json) · [hashes](corrected-storage-001/source-hashes.json).

En aprobaciones, la corrección evalúa si las comprobaciones distinguen ausencia de incorporación y contenido incorrecto, propagando capturas para impedir autocomparaciones. El control booleano/número confirmó que `false` no se trata como `0`. Las propiedades de incorporación comprobadas tienen dominios públicos booleano, string o null; no se depende de equivalencias numéricas fuera de esos dominios.

En almacenamiento, el contrato y la cobertura coinciden ahora sobre la procedencia temporal: una base mutable debe observarse antes del intento rechazado; el fixture inmutable puede consultarse después. Comprobar por objeto completo o por sus tres campos sigue siendo válido. Webhooks admite los campos equivalentes de entrega y exclusiones que determinan exactamente el estado o booleano dentro de los dominios públicos.

La revisión inicial ya comprobó 56 entornos, 972 HTTP de replay, 55 HTTP diagnósticos y 344 denegaciones de lectura de archivos privados en 13 worktrees. El preflight real ejecutado por el coordinador también fue inspeccionado: sesión efímera, sin instrucciones heredadas ni fork, MCP deshabilitados y ausencia de `turn/start` en el registro. La diferencia entre comprobaciones realmente ejecutadas y análisis está conservada en ambos informes JSON.

Verdict: Ship to final deterministic integration validation.

Not checked: despliegues de productos originales, generación de modelos ni interpretación humana de diagnósticos. El coordinador debe comprobar el conjunto integrado y congelar exactamente las versiones validadas antes de la tanda.
'''
(OUT/'FINAL-REVIEW.md').write_text(text)
print(json.dumps({'status':report['status'],'collections':len(all_results),'environments':4*len(all_results),'http':report['revalidation']['public_replay_http'],'blockers':[]}))
