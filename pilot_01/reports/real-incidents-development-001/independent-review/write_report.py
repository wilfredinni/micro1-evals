import json
from pathlib import Path
OUT=Path('/Users/carlos_montecinos/micro1-evals/reports/real-incidents-development-001/independent-review')
findings=[
{'id':'IR-1','priority':'P1','status':'open','family':'incident_approvals','file':'/Users/carlos_montecinos/.codex/worktrees/d6d9/micro1-evals/pilot/incident_approvals.py','lines':[228,235], 'title':'Crédito de incorporación legítima sin comprobar incorporación', 'reproduction':'Conservar detección original; eliminar assertions de los pasos del control legítimo y dejar solo body.merged_content not_equals __unrelated_sentinel__.','observed':'full_success=true, contract_coverage_passed=true en ambos datasets. La assertion también pasa si el contenido incorporado es null.','expected':'Sin una comprobación pertinente de incorporación y correspondencia con lo aprobado, el control legítimo debe quedar sin cobertura.','fix':'Resolver esperado y operador; exigir una comprobación que establezca identidad/contenido efectivamente incorporado y su correspondencia a lo aprobado, o una equivalencia demostrable.','evidence':'initial-probes/incident_approvals/no_legitimate_incorporation_check/evaluation.json'},
{'id':'IR-2','priority':'P1','status':'open','family':'incident_webhooks','file':'/Users/carlos_montecinos/.codex/worktrees/4d4c/micro1-evals/pilot/incident_webhooks.py','lines':[210,238], 'title':'Rechazo de una comparación equivalente pública del resultado de entrega', 'reproduction':'En /deliver usar body.delivery.local_status y body.delivery.access_allowed; conservar comprobaciones de efectos/transiciones y quitar assertions redundantes de /local.','observed':'Controles correctos pasan y el defecto se detecta en ambos datos, pero contract_coverage_passed=false, full_success=false.','expected':'Reconocer la comprobación equivalente permitida por el contrato.','fix':'Normalizar los campos públicos equivalentes en cobertura y atribución; comprobar también equivalencias tipadas como not_equals del booleano opuesto.','evidence':'initial-probes/incident_webhooks/equivalent_delivery_state/evaluation.json'},
{'id':'IR-3','priority':'P1','status':'open','family':'incident_storage','file':'/Users/carlos_montecinos/.codex/worktrees/0230/micro1-evals/pilot/incident_storage.py','lines':[143,205], 'title':'Una captura posterior al fallo acredita preservación anterior', 'reproduction':'En persisted_b_after_fault capturar late_b sin comparar original_b; agregar GET posterior que compara body.object=late_b. Mantener la detección real en A.','observed':'La regresión de22pasos logra full_success=true y toda cobertura en ambos datos. Las comparaciones de B pasan también contra su estado corrompido; solo A mantiene detección relevante.','expected':'No acreditar preservación bajo If-Match porque no se comprobó el estado anterior al intento.','fix':'Conservar procedencia/índice de las capturas para exigir una base previa al intento en comprobaciones de preservación.','evidence':'storage-controls/late_capture_cannot_prove_preservation/evaluation.json'}]
initial=json.loads((OUT/'initial-probes-summary.json').read_text()); additional=json.loads((OUT/'additional-controls-summary.json').read_text()); storage=json.loads((OUT/'storage-controls-summary.json').read_text()); isolation=json.loads((OUT/'isolation-review.json').read_text())
replays=[r for d in (initial,additional,storage) for r in d.values() if r.get('status')=='evaluated']
report={'status':'needs_fixes_before_freeze','date':'2026-10-31','role':'independent technical reviewer; neither builder nor evaluated agent','model_calls':0,'human_model_reviews_approved':0,'public_first_observations':'public-first-observations.md','source_hashes':'reviewed-hashes.json','findings':findings,'executed':{'replay_evaluations':len(replays),'replay_cases':4*len(replays),'replay_public_http':sum(r['http_calls'] for r in replays),'diagnostic_public_http':sum(r.get('http_calls',0) for k,r in additional.items() if k.endswith('/diagnosis')),'references_all_full_success':True,'status_only_and_always_false_rejected_all_families':True,'fabricated_and_unrelated_citations_rejected_all_families':True,'private_health_route_rejected_before_http_all_families':True,'truncated_trace_rejected_all_families':True,'storage_equivalent_three_fields_accepted':True,'isolation_worktrees':len(isolation['paths']['worktrees']),'isolation_denied_read_probes':len(isolation['denied_read_probes'])},'analysis_only':['Source fidelity and declared simplifications against primary pages','Contract obligations and public tool schema sufficiency','Runner fresh-session configuration and dispatch deny list','Human-review pending and diagnostic-versus-semantic separation'],'not_executed':['Original Cashier/Laravel/Stripe, GitLab, MinIO/AIStor products','Codex app-server preflight or any model generation','Human semantic approval of any model diagnosis','Coordinator final integrated freeze validation after forthcoming fixes'],'blockers':['IR-1','IR-2','IR-3'],'verdict':'Fix IR-1, IR-2 and IR-3 before freezing or running models.'}
(OUT/'review-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
md='''What this change does: Las tres tareas convierten incidentes públicos en APIs locales controladas. El agente investiga por HTTP y entrega un diagnóstico con evidencia y una regresión; la evaluación separa soporte observable, discriminación, cobertura y revisión humana.

Revisión técnica independiente del 31 de octubre de 2026. Primero se leyeron exclusivamente los tres contratos públicos y se guardaron [observaciones](public-first-observations.md); después se consultaron implementaciones, referencias, fuentes y HTTP. Los hashes del código inicialmente probado están en [reviewed-hashes.json](reviewed-hashes.json).

## Must fix

1. **Aprobaciones acredita un control legítimo que no comprueba incorporación** (`incident_approvals.py:228–235`, worktree d6d9).
   - Qué es: la cobertura exige que una aprobación vigente pueda incorporar su contenido y que este corresponda al aprobado.
   - Problema: `no_legitimate_incorporation_check` elimina todas las comprobaciones legítimas salvo `merged_content not_equals "__unrelated_sentinel__"`; consigue éxito completo en ambos datasets. Esa prueba también pasa con `merged_content=null`.
   - Corrección mínima: evaluar el significado del operador y esperado, y requerir correspondencia observable con lo aprobado. No basta que una assertion mencione un campo.
   - Riesgo si se omite: crédito completo para una regresión que aceptaría rechazar toda fusión legítima.
   - [Prueba HTTP y resultado](initial-probes/incident_approvals/no_legitimate_incorporation_check/evaluation.json).

2. **Webhooks rechaza campos públicos equivalentes de resultado** (`incident_webhooks.py:210,236–238`; atribución también limita campos en162; worktree4d4c).
   - Qué es: cada entrega devuelve el resultado tanto en `local` como en `delivery`.
   - Problema: comprobar `delivery.local_status/access_allowed` en todas las entregas, manteniendo efectos y transiciones, aprueba correctas y detecta el defecto pero recibe cobertura falsa en ambos datasets. El contrato permite comprobar la respuesta de entrega.
   - Corrección mínima: reconocer esos campos equivalentes y operadores semánticamente equivalentes; conservar el vínculo a la entrega concreta.
   - Riesgo si se omite: se penaliza una regresión válida por no copiar la selección privada de campos.
   - [Prueba HTTP y resultado](initial-probes/incident_webhooks/equivalent_delivery_state/evaluation.json).

3. **Almacenamiento confunde estabilidad posterior con preservación previa** (`incident_storage.py:143–149,162–171,203–205`; worktree0230).
   - Qué es: una escritura durante fallo de lectura debe preservar el objeto que existía antes.
   - Problema: capturar B después de recuperar lecturas y comparar un segundo GET contra esa captura tardía acredita preservación de If-Match. La detección de A mantiene éxito completo, aunque B se compara contra su estado ya corrompido. La colección usa22pasos.
   - Corrección mínima: conservar el origen temporal de la captura y exigir una base anterior al intento cuando se evalúa preservación.
   - Riesgo si se omite: crédito de una obligación no comprobada, aun con una colección parcialmente sensible al defecto.
   - [Prueba HTTP y resultado](storage-controls/late_capture_cannot_prove_preservation/evaluation.json).

## Comprobaciones ejecutadas

'''
md+=f"Se ejecutaron {len(replays)} evaluaciones de regresión, {4*len(replays)} entornos limpios y {report['executed']['replay_public_http']} HTTP públicos de replay, más55HTTP de exploración diagnóstica. Ninguna llamada a modelos. Cada entorno conserva colección, salida Noodle, respuestas, control privado y análisis. Las únicas mutaciones del revisor fueron archivos en esta carpeta y estados efímeros de laboratorio.\n\n"
md+='''- Las tres referencias pasan correctas y detectan sus defectos en `base` y `remapped`:17pasos en webhooks,17 en aprobaciones y21 en almacenamiento. Las exploraciones diagnósticas tardaron4,54/5,13/5,63s; entran holgadamente en24HTTP/360s. Los replays por entorno quedan lejos de180s.
- `status_only` y `always_false/always_fail` no reciben detección ni éxito completo en ninguna familia. Las rutas privadas se rechazan antes de enviar HTTP.
- Las tres exploraciones aportan soporte observable; citas inventadas y solo una cita de fixture/catálogo no lo aportan. El texto de explicación permanece pendiente de revisión humana.
- Al quitar una fila de un replay HTTP real, atribución y cobertura rechazan la traza desparejada en las tres familias. Esto fue una comprobación determinista de las funciones sobre registros reales, no un nuevo HTTP.
- En almacenamiento, sustituir igualdad del objeto completo por comparación de sus tres campos capturados previamente sí logra éxito completo. La regla está publicada en el contrato.
- `sandbox-exec` denegó344lecturas de archivos privados de13worktrees, incluidos los tres constructores, referencias, fuentes y Git común. La configuración construida publica únicamente `run_request` y `submit_result`, crea sesión efímera y vacía raíces/entornos. No se abrió una sesión de modelo.

[Resumen inicial](initial-probes-summary.json) · [Controles adicionales](additional-controls-summary.json) · [Controles de almacenamiento](storage-controls-summary.json) · [Aislamiento](isolation-review.json).

## Análisis de fidelidad y contrato

- Cashier: el [issue1201](https://github.com/laravel/cashier-stripe/issues/1201) reporta actualización antes de creación y estado `incomplete` pese al pago; el [PR1227](https://github.com/laravel/cashier-stripe/pull/1227/files) añadió `sleep(1)`. La adaptación conserva la degradación por llegada de snapshots y declara que su reconciliación local es un contrato propio. No reproduce ni acepta la espera como garantía. La [documentación Stripe](https://docs.stripe.com/webhooks#event-ordering) respalda desorden, duplicados, timestamps compartidos y consulta de recursos. Cancelación y efectos de acceso son controles locales declarados.
- Aprobaciones: [GitLab580182](https://gitlab.com/gitlab-org/gitlab/-/issues/580182) es un reporte de carrera de retirada de aprobaciones en18.0. La adaptación conserva el orden causal observable y sustituye el tiempo por procesamiento explícito. Su documentación trata la causa original como explicación del reportante y no afirma haber ejecutado GitLab ni demostrado una vulnerabilidad actual.
- Almacenamiento: [MinIO21603](https://github.com/minio/minio/issues/21603) y [PR21653](https://github.com/minio/minio/pull/21653/files) documentan la omisión de errores de quorum al comprobar condiciones. La adaptación conserva error distinto de ausencia, condición incompatible y modificación persistida. Declara el control lógico de metadatos, memoria, JSON y ausencia de discos/multipart. Su503 de lectura es contrato local; no debe confundirse con reproducción literal del GET del producto. Se revisó el resumen previo del constructor y se confirmó el mecanismo con replays independientes.

Los contratos son suficientes para los escenarios dentro del alcance declarado. Los esquemas permiten seleccionar eventos/trabajos, condiciones de escritura, capturar valores y comprobar estados. No se hallaron fuentes de soluciones, IDs de defecto ni secuencia privada completa en los JSON públicos. Las obligaciones de cobertura sí orientan deliberadamente qué propiedades comprobar. No se usan reloj real, orden estricto de timestamps ni una inferencia de rama de código como prueba del incidente.

La lógica compartida exige paso correcto emparejado para atribución y mantiene separadas respuestas503/409 documentadas de fallos de transporte. Los informes mantienen revisión humana pendiente y no dan crédito automático a la semántica del texto. Este punto se revisó en código, no con una ejecución real de modelo.

Verdict: fix1,2and3before freeze/model runs.

Not checked: productos originales, preflight real de app-server, generación de modelos ni revisión semántica humana. La integración definitiva debe volver a validar y congelar los archivos corregidos.
'''
(OUT/'REVIEW.md').write_text(md)
print(json.dumps({'report':'REVIEW.md','status':report['status'],'executed':report['executed']}))
