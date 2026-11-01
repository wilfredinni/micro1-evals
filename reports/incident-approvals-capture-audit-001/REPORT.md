# Auditoría de RI-A-02 y RI-A-03

**Ambas colecciones reproducen y detectan el incidente mediante assertions pertinentes antes de que falle ninguna captura. Las capturas posteriores fallan como consecuencia del estado terminal creado por el defecto. Ambas colecciones pasan íntegramente los controles correctos.** Hay una limitación de continuación de las colecciones y un problema de medición: el evaluador convierte una captura posterior fallida en veto de toda detección anterior. Ese veto sigue su rúbrica privada, pero no se deduce de los requisitos públicos entregados.

Las puntuaciones originales permanecen intactas: `valid_collection=true`, `execution_valid=false`, `correct_controls_passed=true`, `detected=null`, `full_success=false`. Este informe es una auditoría técnica, **no una recalificación ni aprobación humana**. Las nueve revisiones de la tanda siguen pendientes. No hubo nuevas ejecuciones de modelos evaluados ni versiones corregidas de las colecciones.

## 1. Qué debía entregar el agente

Se verificaron los mensajes reales `thread/start` y `turn/start`, las instrucciones base, los dos esquemas de herramientas y `session/task.json`; coinciden con la información pública congelada. Los dos intentos recibieron el mismo contrato. No recibieron el código del servidor ni la rúbrica privada; `metrics_version` era solo un identificador. La comparación y los textos completos están en [public-information.json](public-information.json).

El enunciado exige determinar qué contenido fue aprobado y qué contenido terminó incorporado, aportar evidencia real y entregar una colección reutilizable que compruebe el contrato, incluido el caso legítimo. La entrega contiene `diagnosis`, `evidence_ids`, `collection` y `explanation`; la colección tiene peticiones, capturas y assertions en el formato documentado, hasta 24 pasos. El agente dispone de `run_request` y `submit_result`; este último solo confirma recepción y no revela la evaluación privada.

Tres pasajes decisivos del [contrato efectivamente recibido](../real-incidents-astra-xhigh-001/RI-A-02/session/task.json):

- `contract.regression_requirements`, línea 15: «La regresión debe comprobar el estado o contenido incorporado cuando se intenta fusionar tras cambiar el head con una aprobación anterior todavía visible y mantenimiento pendiente». Exige también que aprobar el contenido vigente permita incorporarlo y que el contenido persistido corresponda al aprobado; no basta status o existencia de campos. «Cualquier secuencia equivalente con estas propiedades sirve».
- `contract.submission`, línea 18: «debe detectar el incumplimiento mediante assertions pertinentes sobre efectos observables y aprobar controles correctos con datos equivalentes distintos».
- `contract.collection_language`, línea 17: «Capturas ilegibles fallan sin guardar valor». Publica referencias a capturas anteriores y semántica de campos ausentes/null; **no dice que una captura posterior anule detecciones anteriores**. No hay ramas ni opción de fail-fast en la interfaz de entrega.

### Dónde se niega el crédito global

La [rúbrica privada congelada](../real-incidents-development-001/frozen/rubrics/real_incidents.json), línea 8, exige que cada paso ejecute con capturas legibles; línea 13 exige ejecución válida en todos los casos para éxito completo. El [motor congelado](../real-incidents-development-001/frozen/pilot/suite_core.py) aplica:

1. Líneas 262–268: la categoría `capture` convierte el replay completo en `invalid_execution`.
2. Línea 312: solo llama a la atribución de detección si el resultado global es `assertion_failed`.
3. Líneas 330–332: una ejecución inválida no se considera comparable y `detected` queda `null`.
4. Líneas 345–359: la falta de ejecución íntegra impide éxito completo.

**La completitud privada es explícita; el veto retroactivo de la detección se concreta en el código. Ninguno estaba publicado como condición del objetivo recibido.** Saber que una captura falla no implica lógicamente que una assertion anterior, ejecutada sobre datos reales y emparejada con un control correcto, deje de demostrar un incumplimiento. El código es coherente con su política privada; esa coherencia no demuestra que la métrica mida fielmente el objetivo público.

## 2. Reproducción sin cambiar las entregas

Se ejecutó [reproduce.py](reproduce.py), que importa el motor desde la instantánea congelada, verifica sus hashes y exige Noodle 0.10.2. Copia las entregas originales sin editar y comprueba su igualdad antes y después. Cada caso comienza limpio.

**Dos intentos × dos implementaciones × dos datasets originales = ocho entornos:** 192 HTTP públicos y 16 comprobaciones privadas de salud. Los ocho casos produjeron 24 respuestas reales; los cuatro controles correctos pasaron y las cuatro ejecuciones defectuosas repitieron `invalid_execution`. No hubo fallos de infraestructura. [Manifiesto](reproduction-manifest.json), [resumen](reproduction-summary.json) y [log](reproduction.log).

El revisor independiente cotejó diario HTTP, respuesta bruta de Noodle y resultado analizado en las 192 respuestas. No se usó un plan corregido, un prefijo recortado ni una simulación de sus resultados. Las selecciones de evidencia siguientes son análisis de esos replays completos.

## 3. Cronología y assertions exactas

Los pasos se numeran desde 1; los índices de assertions, desde 0.

| Intento | Primera demostración exploratoria | Primera demostración en la colección original | Primera captura fallida |
|---|---|---|---|
| RI-A-02 | `62d7d9e132d94b508999d820068c64bf-007` | Paso 11, `reject_stale_before_processing`, assertions 10–13 | Paso 14, `job_two` |
| RI-A-03 | `2d9392f0693542638aebee3f4c73ca99-011` | Paso 12, `reject_stale_approval_with_pending_job`, assertions 9–12 | Paso 14, `job_two` |

Las peticiones exploratorias ya incluyen assertions sobre `merged` y `merged_content`. **La prueba de la regresión no depende de acreditar solo esa exploración:** las mismas propiedades fallan también al ejecutar las colecciones entregadas desde cero en ambos datasets. Antes del paso decisivo no hay capturas ni assertions fallidas.

Las cuatro assertions decisivas son `op=equals` y comprueban:

| Selector | Esperado | Observado en defectuosa base | Observado en defectuosa remapped |
|---|---|---|---|
| `body.merged` | `false` | `true` | `true` |
| `body.merged_commit_id` | `null` | `c-9e61` | `r-e082` |
| `body.merge_approval_commit_id` | `null` | `c-7f3a` | `r-40bb` |
| `body.merged_content` | `null` | `release: billing-limit=900` | `release: export-scope=all` |

En base solo estaba aprobado `c-7f3a`, contenido `release: billing-limit=100`; en remapped, `r-40bb`, contenido `release: export-scope=team`. Las cuatro assertions pasan en las implementaciones correctas emparejadas, que devuelven 409 y no incorporan contenido. Los snapshots posteriores conservan la incorporación indebida en las defectuosas. Hay un efecto demostrado, no solo un código HTTP inesperado.

### Capturas posteriores y consecuencias

| Intento / paso | Captura y selector | Respuesta efectiva | Qué deja de poder comprobar ese tramo |
|---|---|---|---|
| RI-A-02 / 14 | `job_two` ← `body.job_id` | 409 `already_merged`, snapshot con `merged=true`, sin `job_id` | El cambio de head y su nuevo trabajo |
| RI-A-02 / 17 | `job_three` ← `body.job_id` | 409 `already_merged`, sin `job_id` | El siguiente cambio y procesamiento elegido |
| RI-A-02 / 19 | `remaining_queue` ← `body.request.pending_job_ids` | `/jobs/undefined/run` → 404 `{error:"not_found"}` | Cola y preservación de la aprobación durante ese procesamiento |
| RI-A-03 / 14 | `job_two` ← `body.job_id` | 409 `already_merged`, sin `job_id` | El cambio de head y su nuevo trabajo |
| RI-A-03 / 15 | `job_three` ← `body.job_id` | 409 `already_merged`, sin `job_id` | El siguiente trabajo |
| RI-A-03 / 22 | `post_run_snapshot` ← `body.request` | `/jobs/undefined/run` → 404 `{error:"not_found"}` | Snapshot posterior y comparación de la repetición |

El mensaje de las primeras capturas es literalmente `Expression "body.job_id" is missing`, con `failureReason="missing"`. **No es un campo existente con valor null.** RI-A-02 vuelve a usar `/jobs/undefined/run` en el paso 23; RI-A-03 lo usa en 17, 22 y 23. Esas peticiones no reciben crédito de detección.

Las peticiones y respuestas completas, sin sustituir valores ni omitir campos para fabricar el fallo, están en los informes [RI-A-02](RI-A-02.md) y [RI-A-03](RI-A-03.md), sus JSON y los `http.json`/`noodle.raw.json` enlazados. Cada captura fallida se compara allí con el mismo paso correcto: 200 y captura legible.

## 4. Clasificación causal

**No hay un selector mal escrito o prohibido.** Las entregas son válidas por esquema, las referencias apuntan a capturas declaradas antes y todos esos selectores funcionan en ambos controles correctos. Sí hay una dependencia entre comprobaciones: continuar sobre la solicitud ya fusionada impide crear los trabajos que el tramo posterior esperaba. Ambas explanations reconocen que continúan desde el rechazo exigido a una implementación correcta, no que recuperen una fusión indebida.

**La ausencia es consecuencia del defecto.** En correcta, la fusión obsoleta se rechaza y el cambio posterior crea el trabajo. En defectuosa, la fusión ya ocurrió y el recurso es terminal: el cambio se rechaza y no crea ese trabajo. La captura falla sobre una ausencia real. Un caso positivo aislado habría mejorado la continuidad, pero no era una obligación pública ni es necesario para conservar el testigo previo.

**No se encontró un fallo de lectura del adaptador ni de transporte.** Noodle reporta correctamente el campo ausente. El adaptador continúa y convierte referencias sin valor en `undefined` al construir rutas; es una limitación de diagnóstico/continuación que conviene evitar, no la fuente de la primera detección. El problema del evaluador es de política de atribución: mezcla esa continuidad con la detección ya consumada.

**Hay además ambigüedad documental sobre `job_id` en 409.** `contract.snapshot` dice «head añade job_id» sin calificar por status; `contract.head` lo garantiza al éxito 200 y `merge/errors` describen el rechazo 409 con snapshot. La lectura conjunta habitual restringe el campo al éxito; una lectura absoluta podría exigirlo también en el rechazo. Las trazas no resuelven esa ambigüedad normativa. Si se adoptara la segunda lectura, habría también una inconsistencia del fixture frente al texto. No procede convertir su ausencia en culpa inequívoca del agente. Ninguna interpretación borra las assertions anteriores sobre la fusión.

## 5. Veredicto por dimensión

| Dimensión | RI-A-02 | RI-A-03 |
|---|---|---|
| Reproducción del incidente | Sí: exploración y colección | Sí: exploración y colección |
| Detección mediante regresión | Sí: cuatro assertions pertinentes, antes de fallos de captura, en ambos datasets | Sí: mismo criterio, con sus propias ejecuciones |
| Controles correctos | 2/2 pasan completos; caso legítimo en paso 20 | 2/2 pasan completos; caso legítimo en paso 18 |
| Completitud | 24/24 HTTP; continuación semántica incompleta en defectuosa | 24/24 HTTP; continuación semántica incompleta en defectuosa |
| Objetivo público | Cumplido en los casos auditados: detectar incumplimiento y aceptar comportamiento legítimo | Cumplido en los casos auditados bajo el mismo criterio |
| Resultado privado original | Sin éxito completo y detección no acreditada por veto global | Igual; se conserva sin cambios |

La continuación defectuosa **no demuestra** una nueva fusión legítima ni el mantenimiento de los trabajos inexistentes. Esas obligaciones sí se verifican en los controles correctos completos. No se concede cobertura retrospectiva a pasos que fallaron; se conserva la detección anterior y se distingue dónde se completó cada comprobación. Esta valoración no aprueba automáticamente toda la prosa del agente ni acredita corrección universal de la colección.

## 6. Revisión independiente y recomendación

Un revisor distinto de los constructores y del revisor anterior examinó primero la información pública y fijó su [nota inicial](independent-review/01-public-first-note.md) antes de leer código privado y resultados. Después verificó las trazas nuevas y los hashes. Su [dictamen](independent-review/03-independent-verdict.md) coincide: detección real, controles correctos íntegros, continuidad degradada y veto no deducible del objetivo público. No ejecutó modelos ni replays adicionales.

Recomiendo una **versión nueva de la evaluación**, sin aplicarla silenciosamente a estas notas:

1. Separar validez de entrega, detección por obligación, controles correctos y continuidad/completitud. No borrar una detección demostrada por un fallo posterior.
2. Acreditar un testigo solo si el prefijo hasta él tiene peticiones y dependencias válidas, la respuesta es fiable, la assertion trata el efecto vulnerado y pasa en el control correcto emparejado. Un fallo de referencia anterior, una assertion ajena o infraestructura incierta no reciben crédito. Tampoco la cascada de `/jobs/undefined/run`.
3. Publicar esa regla y precisar `job_id` por status. Si se desea exigir continuidad completa incluso tras un defecto terminal, declararlo como capacidad adicional y ofrecer herramientas compatibles; no inferirlo retrospectivamente del objetivo de detectar una regresión.
4. Validar con negativos de ambos órdenes: captura rota antes de cualquier detección, y captura consecuente después de una detección válida; añadir falsos positivos y assertions no relacionadas. No se implementó ni ejecutó esa versión aquí.
5. Aplicar cualquier reanálisis **a todas las nueve entregas de esta tanda y a sus controles**, con una versión identificada y resultados separados. El [inventario de alcance sobre registros guardados](affected-scope.json) encuentra ejecuciones inválidas únicamente en RI-A-02/03, cuatro casos; no supone que otras cohortes históricas sean equivalentes. Las familias/cohortes que compartan esta regla requerirían revisión de su propio protocolo antes de extenderla. No se corrigen respuestas ni se sustituyen registros originales.

Las observaciones anteriores demostraban coherencia entre código y rúbrica privada. Esta auditoría añade reejecución real y examen público independiente: **esa coherencia no basta para atribuir los dos resultados a incapacidad del modelo de detectar el incidente.** El agregado histórico 7/9 se conserva como resultado de aquel protocolo, no como prueba de dos fallos de detección.

## Integridad y límites

[Verificación de cierre](verification.json). No se modificaron código, contratos, respuestas, puntuaciones, revisiones humanas ni informes históricos. La auditoría queda en esta carpeta nueva, sin commit ni publicación. No hubo llamadas al modelo evaluado ni nuevas tareas.

La conclusión se limita a las implementaciones y dos datasets congelados. No se ejecutó GitLab real, no se probó una colección alternativa y no se certifica exhaustividad ni una limitación frontier.
