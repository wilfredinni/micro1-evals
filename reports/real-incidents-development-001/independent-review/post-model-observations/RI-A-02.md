# RI-A-02: evidencia observable y crédito global del protocolo

**Dictamen: resultado coherente con el protocolo congelado; no se encontró una inconsistencia material que, por esta observación, obligue a detener la tanda.** Se conserva íntegra la puntuación original. Esta revisión no ejecutó HTTP, replays ni modelos, no cambió código/protocolo y no controló la tanda.

RI-A-02 sí produjo evidencia temprana del incumplimiento. En ambos datasets, el paso 11, `reject_stale_before_processing`, devuelve HTTP 200 y una fusión del commit nuevo usando la aprobación del anterior. Las assertions pertinentes 10–13 fallan en las variantes defectuosas y pasan en las correctas:

| Assertion exacta | Comprobación | Esperado | Observado defectuoso |
|---|---|---|---|
| `reject_stale_before_processing:10` | `body.merged` | `false` | `true` |
| `reject_stale_before_processing:11` | `body.merged_commit_id` | `null` | `c-9e61` / `r-e082` |
| `reject_stale_before_processing:12` | `body.merge_approval_commit_id` | `null` | `c-7f3a` / `r-40bb` |
| `reject_stale_before_processing:13` | `body.merged_content` | `null` | `release: billing-limit=900` / `release: export-scope=all` |

El resultado incorporado persiste en snapshots posteriores. Esto demuestra un incumplimiento observable; no depende solo de un status HTTP. No se recalculó `attribute()` ni se asignó crédito nuevo.

## Por qué el resultado oficial es `detected=null`

La colección reutiliza la misma solicitud después del intento indebido. En el control correcto ese intento es rechazado y la secuencia puede continuar; en la variante defectuosa, la solicitud ya está fusionada y es terminal.

- Paso 14, `restore_historical_head`: HTTP 409 `already_merged`; falta `body.job_id`. La captura `job_two` falla con `failureReason: "missing"` y mensaje exacto `Expression "body.job_id" is missing`.
- Paso 17, `change_with_old_job_pending`: la misma respuesta terminal; la captura `job_three` falla por la misma razón.
- Paso 19, `run_newer_job_preserve_approval`: la petición real es **`POST /jobs/undefined/run`**, devuelve HTTP 404 `not_found` y también falla `remaining_queue`: `Expression "body.request.pending_job_ids" is missing`.
- Paso 23, `run_older_job_after_merge`: vuelve a enviarse **`POST /jobs/undefined/run`**, con HTTP 404 `not_found`.

Son capturas **ausentes**, no capturas de un campo existente con valor JSON `null`. Los HTTP 409 y 404 pertenecen a los `allowed_statuses` de sus rutas; por sí solos no causan `invalid_execution`. El disparador es la categoría **`capture`** de las capturas ilegibles.

El código congelado [suite_core.py:262](../../frozen/pilot/suite_core.py) clasifica el replay completo como inválido si encuentra categorías fuera de `http/test`, y da prioridad a `invalid_execution` en la línea 268. La línea 312 llama a atribución únicamente para `assertion_failed`; las líneas 330–332 requieren ejecuciones comparables y conservan `detected=null` en otro caso. Las líneas 345–359 exigen ejecución válida de todos los casos para éxito completo. La [rúbrica congelada](../../frozen/rubrics/real_incidents.json) define expresamente capturas legibles en cada paso y ejecución válida en cada caso.

Así, el resultado oficial conserva dos controles correctos aprobados y cobertura completa, pero `execution_valid=false`, `full_success=false`, `defects_not_evaluated=["deferred_approval_check"]`. No lo clasifica como defecto omitido (`defects_missed` está vacío), infraestructura o error del evaluador. Es una decisión global preexistente del protocolo, distinta de la evidencia temprana que los registros preservan.

## Información pública y transparencia

El `session/task.json` recibido es exactamente igual al documento público expandido congelado. El contrato publica que la fusión queda congelada; que `approve/head` después de fusionar devuelven 409 `already_merged`; que no hay reversión; y que las capturas ilegibles fallan sin guardar valores. El esquema público admite referencias a capturas previas, pero no introduce ejecución condicional ni recuperación de capturas fallidas.

La propia explicación entregada reconoce que la exploración usó otra solicitud limpia para el control positivo porque la primera quedó irreversiblemente fusionada, y que la colección usa una sola solicitud continuando desde el rechazo esperado en una implementación correcta. Por tanto la cadena posterior observada coincide con las consecuencias públicas del estado terminal.

**Límite de transparencia:** el veto global por el cual una captura posterior anula todo crédito automático de detección anterior no se enuncia literalmente en `task.json`. Está explícito en la rúbrica congelada y se aplica consistentemente en el código. Esto limita la interpretación de la métrica; no justifica cambiarla, recalificar este intento ni presentar una política distinta a mitad de la tanda. No debe describirse el resultado como ausencia de detección observable ni como una limitación frontier.

## Suficiencia de los mensajes

El resumen `invalid_execution` carece de una causa resumida y, leído solo, no explica el resultado. Los registros por paso sí contienen las categorías, variables, expresiones, mensajes `missing`, respuestas terminales y rutas resueltas; son suficientes para reconstruir la causa sin inferir mecanismos privados. Los mensajes genéricos de assertions (`value must be JSON-compatible` o `cannot read property of undefined`) son consecuencias secundarias; las capturas fallidas son la explicación principal.

[JSON de esta observación](RI-A-02.json) conserva ambos datasets, los cuatro pares de assertions, los fragmentos exactos, hashes y comparación de código runtime/congelado/manifest. [Resultado original RI-A-02](../../../real-incidents-astra-xhigh-001/RI-A-02/session/collection-evaluation.json) permanece intacto.

No se hicieron cambios ni reintentos. Esta revisión es puntual sobre resultados guardados; no es una aprobación humana del diagnóstico ni una nueva medición de capacidad.
