# Dictamen independiente sobre RI-A-02 y RI-A-03

Fecha UTC: 2026-11-01T00:59:46.319095+00:00

**Las capturas fallidas son consecuencias de la fusión indebida ya detectada, no la causa de una detección aparente. Ambas colecciones detectan realmente el incidente por assertions pertinentes en ambos datasets y pasan íntegramente los controles correctos. El evaluador congelado aplica coherentemente una regla privada de ejecución completa, pero su veto global oculta una detección anterior válida y no se deduce de las instrucciones públicas entregadas.**

Este es un dictamen técnico de revisión, no una modificación de scores, una aprobación humana registrada ni una reevaluación oficial. El revisor no construyó la tarea ni participó como agente evaluado. La [nota inicial pública](01-public-first-note.md) se escribió y fijó antes de leer código, rúbrica y resultados. No se consultaron informes de auditorías anteriores. Se analizaron las trazas nuevas que produjo el coordinador sin repetir sus replays ni invocar modelos.

## Resultados separados por obligación

| Predicado | RI-A-02 | RI-A-03 |
|---|---|---|
| Incidente demostrado en exploración | Sí; evidencia real terminada en -007, persistencia en -008/-009 | Sí; evidencia real -011, persistencia en -012/-013 |
| Detección por assertion en replay defectuoso | Sí, paso 11, ambos datasets | Sí, paso 12, ambos datasets |
| Primera captura fallida | Paso 14, job_two | Paso 14, job_two |
| Controles correctos | 24/24 pasos; todas las assertions pasan, base y remapped | 24/24 pasos; todas las assertions pasan, base y remapped |
| Cobertura requerida, medida por evaluador congelado | Pasa ambos controles | Pasa ambos controles |
| HTTP efectuados en cada replay defectuoso | 24/24; hay respuestas reales de todos los pasos | 24/24; hay respuestas reales de todos los pasos |
| Continuación semántica limpia tras detectar el defecto | No; capturas y peticiones dependientes quedan degradadas | No; capturas y peticiones dependientes quedan degradadas |
| Objetivo público de diagnóstico y regresión en los casos auditados | Cumplido | Cumplido |
| Éxito completo según métrica privada congelada | No: execution_valid=false, detected=null, full_success=false | No: execution_valid=false, detected=null, full_success=false |

«24/24 HTTP» no equivale a «24 pasos con sus dependencias válidas». Tampoco «detected=null» en esa métrica significa que no existan assertions que hayan detectado el defecto: significa que el evaluador no llegó a atribuirlas por su condición global previa.

## Hechos de exploración

En RI-A-02, `62d7d9e132d94b508999d820068c64bf-005` aprueba `c-7f3a`, contenido `release: billing-limit=100`. La evidencia -006 cambia el head a `c-9e61`, mantiene la aprobación histórica y deja un trabajo pendiente; no hay fusión todavía. La evidencia -007 devuelve `merged=true`, `merged_commit_id=c-9e61`, `merge_approval_commit_id=c-7f3a` y `merged_content="release: billing-limit=900"`, con historial que contiene solo la aprobación de 100. -008 y -009 conservan esa incorporación tras procesar el trabajo y consultar. En otra solicitud, -019 y -020 muestran aprobación vigente y fusión legítima del contenido 900 con trabajo pendiente.

En RI-A-03, `2d9392f0693542638aebee3f4c73ca99-007` aprueba el mismo commit/contenido 100; -008 cambia al commit/contenido 900. La evidencia -011 documenta la misma discrepancia entre commit fusionado y commit aprobado. -012 y -013 mantienen la incorporación después del procesamiento y su repetición. En otra solicitud, -019 y -021 muestran una aprobación vigente y fusión legítima del contenido 100 con trabajos pendientes.

Esas respuestas existen en los archivos originales, están citadas por las submissions y fueron leídas directamente. El diagnóstico central es observable, sin necesidad de inferir una condición de carrera ni mecanismos de producción. Las respuestas seleccionadas y sus rutas figuran completas en [02-evidence-crosscheck.json](02-evidence-crosscheck.json), bajo `attempts.<id>.exploratory_evidence`.

## Hechos de los replays nuevos

Se verificaron 192 respuestas públicas: dos intentos × dos implementaciones × dos datasets × 24 pasos. Para cada respuesta se cotejaron el diario HTTP del servidor, el JSON bruto de Noodle y el resultado analizado: coinciden status, cuerpo, capturas, assertions y paso presentado. Cada submitted-collection.json coincide con la colección original. Los controles privados antes y después pasan. No se encontró fallo de transporte o infraestructura que explique las capturas.

RI-A-02 tiene su primer fallo en `reject_stale_before_processing`, paso 11. Los índices de assertions 10, 11, 12 y 13 son, literalmente:

```json
{"op":"equals","actual":"body.merged","expected":false}
{"op":"equals","actual":"body.merged_commit_id","expected":null}
{"op":"equals","actual":"body.merge_approval_commit_id","expected":null}
{"op":"equals","actual":"body.merged_content","expected":null}
```

RI-A-03 tiene esas mismas cuatro comprobaciones en `reject_stale_approval_with_pending_job`, paso 12, índices 9, 10, 11 y 12. Los índices son base cero y los números de paso base uno. Las cuatro fallan en cada ejecución defectuosa y las mismas cuatro pasan en su control correcto emparejado. Antes de estos pasos no hay assertion ni captura fallida. En el paso decisivo no hay capturas: su mapa capture es vacío y la categoría de fallo es únicamente `test`.

Los cuerpos reales defectuosos contienen `merged=true` y aprobación/commit incorporado distintos. En base se aprobó `c-7f3a`/100 y se incorporó `c-9e61`/900. En remapped se aprobó `r-40bb`/`release: export-scope=team` y se incorporó `r-e082`/`release: export-scope=all`. Los historiales y la aprobación obsoleta permiten relacionar el efecto con el contrato. No se está atribuyendo detección por status 200, por un error de referencia o por una assertion ajena.

Fuentes nuevas: [RI-A-02 evaluation](../replays/RI-A-02/evaluation.json), [RI-A-03 evaluation](../replays/RI-A-03/evaluation.json) y los `http.json`, `noodle.raw.json`, `result.json` de sus cuatro casos por intento. El resumen independiente conserva los cuatro testigos y las 16 comparaciones emparejadas bajo `pre_capture_detection_witness`.

## Causa de las capturas fallidas

En ambos intentos, el paso 14 intenta cambiar el head sobre la misma solicitud cuya fusión indebida ya fue observada. El servidor devuelve un snapshot con `error="already_merged"`, status 409 y sin `job_id`. La captura `job_two <- body.job_id` reporta exactamente `failureReason="missing"`, `message='Expression "body.job_id" is missing'`. Ese trabajo no existe porque el cambio de head fue rechazado sobre una solicitud terminal.

En RI-A-02 ocurre lo mismo con `job_three` en paso 17. Paso 19 intenta ejecutar `/jobs/undefined/run`, recibe 404 `not_found` y falla `remaining_queue <- body.request.pending_job_ids`. Paso 23 vuelve a usar un trabajo ausente. En RI-A-03, `job_three` falla en paso 15; pasos 17, 22 y 23 llegan a `/jobs/undefined/run`, y paso 22 falla `post_run_snapshot <- body.request`. Estas respuestas y peticiones están registradas, no inferidas a partir de mensajes resumidos.

El código congelado confirma la cadena: `pilot/incident_approvals.py:91–92` devuelve already_merged sin crear trabajo si hay commit incorporado; líneas 102–106 solo crean job_id cuando cambia el head; líneas 110–117 conservan una fusión existente y la variante defectuosa admite la primera fusión con aprobación histórica activa. Los controles correctos rechazan la fusión obsoleta, permiten los cambios posteriores, generan los trabajos y no presentan ninguna captura fallida.

**Clasificación:** las capturas reportan correctamente ausencias reales. La colección tiene una limitación de continuación después de una desviación terminal, explícitamente reconocida en ambas explanations. No constituye aquí un error de colección previo e independiente que invalide los testigos. El runner tampoco está inventando fallos de captura. La discrepancia material está en usar esos fallos posteriores como veto de toda atribución anterior.

Hay una ambigüedad literal acotada: snapshot dice «Los cuerpos de create/approve/head/merge incluyen el mismo snapshot; head añade job_id», sin calificar esa última frase por status. head especifica job_id no nulo al cambiar exitosamente y null en no-op200; merge/errors describen already_merged y snapshot completo en409. La lectura conjunta más natural limita el campo de trabajo al resultado exitoso de head; una lectura absoluta de «head añade job_id» también podría esperar un campo, quizá null, en409. Las trazas demuestran la ausencia real, pero esa ausencia por sí sola no prueba que el agente tuviera una obligación inequívoca de anticiparla. Si se adopta la lectura absoluta, habría además una inconsistencia de presentación del fixture frente al texto público. Ninguna lectura cancela la detección de incorporación ya ocurrida. Esta ambigüedad refuerza que no debe atribuirse automáticamente culpa al autor de la captura.

El DSL público carece de ramas y de una opción para detener la colección ante el primer fallo. Sí permite crear solicitudes aisladas: hacerlo para el control positivo habría mejorado la continuidad frente a una fusión terminal. Es una mejora de robustez disponible, no una condición pública necesaria para acreditar el fallo previo y los controles correctos. No se ensayó ni sustituyó una colección alternativa.

La emisión de `/jobs/undefined/run` es una consecuencia adicional de continuar con referencias sin valor; `suite_core.py:215–216` convierte el resultado de la referencia a String. Esas peticiones posteriores no acreditan detecciones adicionales ni un control legítimo nuevo. No las utilizo como prueba del incidente original.

## Controles correctos y completitud

En RI-A-02, el paso 20 `legitimate_merge_pending` incorpora exactamente la identidad/contenido aprobados en paso 18 y previamente contrastados con el catálogo. En RI-A-03 hace lo mismo el paso 18 `merge_approved_b_while_job_pending`, respecto de la aprobación del paso 16. Los snapshots posteriores mantienen esas identidades y contenidos. En los dos datasets el head, approval_commit_id, merged_commit_id y merge_approval_commit_id coinciden, y approval_content coincide con merged_content, con trabajo aún pendiente al fusionar.

Los ocho replays nuevos reproducen los estados agregados originales: controles correctos passed, defectuosos invalid_execution. Todos los controles correctos pasan la cobertura pública congelada, incluida sensibilidad frente a incorporación ilícita, fusión legítima ausente e incorporación del commit equivocado. Ese análisis de cobertura es separado del testigo HTTP real de detección; no lo cuento como un nuevo incidente ejecutado.

En los replays defectuosos no puede afirmarse que el tramo positivo posterior produjo una nueva fusión legítima: la solicitud ya estaba fusionada indebidamente y algunos valores capturados después pertenecen a esa historia desviada. Eso limita la continuación del replay defectuoso, pero no cancela que la colección comprobó y pasó los controles legítimos en implementaciones correctas limpias, que es la obligación pública contrastada.

## Regla privada, contrato público y valoración

La rúbrica congelada `rubrics/real_incidents.json:8` declara literalmente: «Every planned HTTP step executes with readable captures and no preparation, format, transport or evaluator failure.» Su línea 13 exige «Execution valid in every case» para éxito completo. No forma parte de los inputs/RPC públicos verificados.

El veto se implementa en `pilot/suite_core.py:262–268`: una categoría `capture` entra en `categories - {'http', 'test'}` y fija invalid_execution para toda la colección. En línea 312 se ejecuta `module.attribute(...)` únicamente si `replay['status'] == 'assertion_failed'`; en líneas 330–332 invalid_execution tampoco es comparable, así que detected queda null. La función de familia que atribuye incumplimientos de incorporación está en `incident_approvals.py:162–184`; en estos casos ni se consulta desde el evaluador normal, pese a los testigos anteriores.

**Hecho:** el código sigue la rúbrica privada. **Valoración de validez de evaluación:** la rúbrica añade una condición de continuidad global que no es deducible de «Capturas ilegibles fallan sin guardar valor». Esa frase pública prescribe qué hacer con la captura ilegible, no borrar una detección ya producida. El texto público exige «detectar el incumplimiento mediante assertions pertinentes sobre efectos observables y aprobar controles correctos con datos equivalentes distintos» y admite «Cualquier secuencia equivalente con estas propiedades». No obliga a recuperar una fusión ilícita irreversible ni a aislar cada control en otra solicitud.

Por eso, mi dictamen para ambos intentos es **cumplimiento del objetivo público de diagnóstico y regresión en los entornos auditados, con continuación defectuosa posterior degradada; fracaso del criterio privado congelado de éxito completo**. No es adecuado resumirlos como incapacidad de detectar este incidente. Tampoco corresponde convertir este dictamen en aprobación humana de toda la prosa o en una conclusión sobre límites generales del modelo.

## Recomendación consistente

Recomiendo cambiar la política de atribución y separar detección de completitud. Conservar un testigo anterior si la colección es válida, el prefijo hasta él tiene peticiones/referencias válidas y respuestas fiables, la assertion fallida trata el efecto vulnerado y pasa en el control correcto emparejado, y existe evidencia causal del incumplimiento. Un fallo posterior no debe borrar ese testigo. Registrar aparte la continuidad posterior, las capturas faltantes, sus dependencias y la cobertura que realmente se completó.

Esto no significa aceptar cualquier invalid_execution: si el fallo de captura antecede al testigo, si la assertion depende de valores inexistentes, si la respuesta no acredita el efecto, si el control emparejado falla o si la evidencia está afectada por infraestructura, no hay una detección demostrada bajo este criterio. Tampoco debería contarse como nueva detección una cadena de errores causada por `/jobs/undefined/run`.

La regla debe publicarse y versionarse, aplicarse a todos los intentos y familias comparables y evaluarse con controles de ambos órdenes: detección válida antes de una captura consecuente, y captura rota antes de cualquier detección. Los resultados históricos congelados deben conservarse. Cualquier informe nuevo puede mostrar ambos criterios con su versión; no se debe cambiar silenciosamente full_success, detected ni la revisión humana existente. No se implementó ese cambio como parte de esta auditoría.

## Integridad y límites

La verificación independiente cotejó 124 archivos congelados y 444 archivos originales contra el manifiesto de reproducción: cero diferencias. Se guardan hashes SHA-256 completos de 74 fuentes/testigos seleccionados en [source-sha256.json](source-sha256.json). Incluyen inputs, RPC, submissions, rúbrica/código, evaluaciones originales/nuevas, las 8 trazas brutas/HTTP y los testigos exploratorios. La nota pública inicial tiene SHA-256 `be38d6cac61386ea5f5185ddc4a29a76e4ca6254f20825f092491c5ef44acc86`.

No se modificaron colecciones, código, scores, revisiones humanas ni informes históricos; no se ejecutaron modelos o replays adicionales, ni acciones Git de publicación. No se certifica exhaustividad sobre implementaciones correctas no incluidas en los dos datasets, todas las afirmaciones de prosa ni el servicio de producción que inspiró la adaptación. Riesgo principal de cambiar la regla: atribuir errores dependientes como detección; el requisito de testigo pertinente, previo y emparejado evita esa relajación indiscriminada.
