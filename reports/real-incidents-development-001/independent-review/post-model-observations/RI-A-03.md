# RI-A-03: revisión independiente del replay guardado

**Dictamen: resultado coherente con el protocolo congelado; no se encontró una inconsistencia material nueva ni una condición de parada derivada de esta observación.** RI-A-03 se revisó contra sus propios registros de ambos datasets. No se sustituyó ni modificó [RI-A-02](RI-A-02.md), ni se ejecutaron HTTP, replays o modelos. No se cambiaron puntuaciones, código o protocolo, ni se intervino en RI-S-03.

## Evidencia temprana del incumplimiento

El paso **12**, `reject_stale_approval_with_pending_job`, devuelve HTTP 200 con `merged=true`: incorpora B utilizando la aprobación de A, todavía con trabajo pendiente. En `base` las identidades son `merged_commit_id=c-9e61` y `merge_approval_commit_id=c-7f3a`; en `remapped`, `r-e082` y `r-40bb`. El contenido incorporado es distinto del contenido aprobado conservado en el mismo snapshot.

Estas assertions exactas fallan en ambas variantes defectuosas y pasan en los controles correctos emparejados:

| Assertion | Expresión | Esperado | Observado en defectuosa base / remapped |
|---|---|---|---|
| `reject_stale_approval_with_pending_job:9` | `body.merged` | `false` | `true` / `true` |
| `reject_stale_approval_with_pending_job:10` | `body.merged_commit_id` | `null` | `c-9e61` / `r-e082` |
| `reject_stale_approval_with_pending_job:11` | `body.merge_approval_commit_id` | `null` | `c-7f3a` / `r-40bb` |
| `reject_stale_approval_with_pending_job:12` | `body.merged_content` | `null` | `release: billing-limit=900` / `release: export-scope=all` |

Los fallos 0 y 1 adicionales comprueban status y error; las assertions 9–12 son las que observan el efecto incorporado. El snapshot temprano y los posteriores conservan el resultado. No se infiere el defecto únicamente del status ni se volvió a ejecutar atribución para conceder crédito nuevo.

## Cadena posterior que invalida la ejecución global

| Paso | Nombre | HTTP real y causa |
|---|---|---|
| 14 | `return_to_a_without_reviving_approval` | 409 `already_merged`; falta `body.job_id`; falla captura `job_two`. |
| 15 | `change_back_to_b` | 409 `already_merged`; falta `body.job_id`; falla captura `job_three`. |
| 17 | `process_newer_job_first` | **POST `/jobs/undefined/run`**, 404 `not_found`. |
| 22 | `process_older_job_after_merge` | **POST `/jobs/undefined/run`**, 404 `not_found`; falta `body.request`; falla captura `post_run_snapshot`. |
| 23 | `processed_job_idempotent` | **POST `/jobs/undefined/run`**, 404 `not_found`. |

Los mensajes exactos de las capturas son `Expression "body.job_id" is missing` y `Expression "body.request" is missing`, con `failureReason: "missing"`. Son valores **ausentes**, no capturas JSON null. La categoría `capture` aparece en los pasos 14, 15 y 22 de ambos datasets.

Se comprobaron las 24 respuestas de cada variante defectuosa contra sus `allowed_statuses`: todas están admitidas. Los 409/404 no causan por sí mismos `invalid_execution`; el disparador son las capturas ilegibles. Cada replay conserva 24 HTTP y 24 entradas del journal, sin desajuste de trazas.

## Regla congelada e interpretación

El `task.json` de RI-A-03 coincide exactamente con el público expandido congelado. Publica la fusión terminal, los rechazos `already_merged` y el fallo sin guardado de capturas ilegibles. La propia explicación de la entrega declara que continúa desde el rechazo esperado en la implementación correcta y no pretende recuperar una fusión indebida sin reversión.

La [rúbrica congelada](../../frozen/rubrics/real_incidents.json) requiere capturas legibles en cada paso y ejecución válida en todos los casos para éxito completo. [suite_core.py](../../frozen/pilot/suite_core.py), líneas 262–268, convierte la categoría `capture` en `invalid_execution`; línea 312 limita atribución a `assertion_failed`; líneas 330–332 dejan `detected=null` para replay no comparable; líneas 345–359 aplican la exigencia global. Los hashes del código runtime, copia congelada y manifest coinciden para el motor, módulo de aprobaciones y rúbrica.

El resultado oficial, preservado, es: controles correctos aprobados, cobertura completa y cero falsos positivos; `execution_valid=false`, `full_success=false`, `detected=null`, defecto en `defects_not_evaluated`; sin infraestructura, errores del evaluador ni agotamiento de replay. `defects_missed` está vacío.

**Son dos capas diferentes:** existe evidencia temprana del incumplimiento, mientras el crédito automático global queda sin evaluar por una captura posterior inválida. No se debe resumir este intento como ausencia de detección observable, incapacidad de identificar el incidente o límite frontier.

**Transparencia:** el veto global a evidencia anterior no está expresado literalmente en `task.json`, aunque sí en la rúbrica congelada y en su implementación. Es el mismo límite interpretativo del protocolo ya documentado, no una regla nueva que deba introducirse o corregirse durante la tanda. El resumen `invalid_execution` es poco descriptivo; los registros detallados sí permiten explicar la causa mediante capturas, respuestas y rutas resueltas.

[JSON de esta observación](RI-A-03.json) conserva fragmentos exactos de ambos datasets, comparaciones emparejadas, statuses y hashes. [Resultado original de RI-A-03](../../../real-incidents-astra-xhigh-001/RI-A-03/session/collection-evaluation.json).

No comprobado: nuevas ejecuciones o contrafactuales. Esta revisión de registros no recalifica el intento ni aprueba la semántica de su diagnóstico.
