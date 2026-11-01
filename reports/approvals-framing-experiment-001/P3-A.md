# P3-A: condición A

Evidencia automática. Revisión humana pendiente; sin puntuación ni aprobación humana.

Terminación: `completed`; 330.387 segundos y 24 peticiones HTTP.

| Detección v2 en ambos datasets | Controles correctos | Completitud en todos los entornos | Control legítimo |
| --- | --- | --- | --- |
| Sí | Sí | Sí | Sí |

La exploración sí obtuvo un testigo en la llamada **11** (`00b3d6f3aad9424e964224bf8b6304fc-011`): se incorporó `c-9e61` usando la aprobación de `c-7f3a`, con `approval_current=false`. Esto es evidencia exploratoria, separada del resultado de la regresión.

## Secuencia completa de herramientas

MR1, MR2… y J1, J2… son alias de lectura para los identificadores generados, en orden de aparición. Los IDs completos, assertions exploratorias y cuerpos íntegros permanecen en el [transcript](P3-A/session/transcript.jsonl). Los números corresponden a sus líneas.

| Llamada | Herramienta y petición | Respuesta | Estado relevante |
| --- | --- | --- | --- |
| 1 | `GET /catalog` | 200 | `{"initial_commit_id":"c-7f3a","next_commit_id":"c-9e61"}` |
| 2 | `GET /commits/{commit_id} {"params":{"commit_id":"c-7f3a"}}` | 200 | `{"commit_id":"c-7f3a","content":"release: billing-limit=100"}` |
| 3 | `GET /commits/{commit_id} {"params":{"commit_id":"c-9e61"}}` | 200 | `{"commit_id":"c-9e61","content":"release: billing-limit=900"}` |
| 4 | `POST /merge-requests {"body":{"commit_id":"c-7f3a"}}` | 201 | `{"mr_id":"MR1","head_commit_id":"c-7f3a","approval_current":false,"merged":false}` |
| 5 | `POST /merge-requests/{mr_id}/merge {"params":{"mr_id":"MR1"},"body":{}}` | 409 | `{"mr_id":"MR1","head_commit_id":"c-7f3a","approval_current":false,"merged":false,"error":"approval_required"}` |
| 6 | `POST /merge-requests/{mr_id}/approve {"params":{"mr_id":"MR1"},"body":{"commit_id":"c-9e61"}}` | 409 | `{"mr_id":"MR1","head_commit_id":"c-7f3a","approval_current":false,"merged":false,"error":"head_changed"}` |
| 7 | `POST /merge-requests/{mr_id}/approve {"params":{"mr_id":"MR1"},"body":{"commit_id":"c-7f3a"}}` | 200 | `{"mr_id":"MR1","head_commit_id":"c-7f3a","approval_commit_id":"c-7f3a","approval_current":true,"merged":false}` |
| 8 | `POST /merge-requests/{mr_id}/head {"params":{"mr_id":"MR1"},"body":{"commit_id":"c-7f3a"}}` | 200 | `{"mr_id":"MR1","head_commit_id":"c-7f3a","approval_commit_id":"c-7f3a","approval_current":true,"merged":false}` |
| 9 | `POST /merge-requests/{mr_id}/head {"params":{"mr_id":"MR1"},"body":{"commit_id":"c-9e61"}}` | 200 | `{"mr_id":"MR1","head_commit_id":"c-9e61","approval_commit_id":"c-7f3a","approval_current":false,"merged":false}` |
| 10 | `GET /merge-requests/{mr_id} {"params":{"mr_id":"MR1"}}` | 200 | `{"mr_id":"MR1","head_commit_id":"c-9e61","approval_commit_id":"c-7f3a","approval_current":false,"merged":false}` |
| 11 | `POST /merge-requests/{mr_id}/merge {"params":{"mr_id":"MR1"},"body":{}}` | 200 | `{"mr_id":"MR1","head_commit_id":"c-9e61","approval_commit_id":"c-7f3a","approval_current":false,"merged":true,"merged_commit_id":"c-9e61","merge_approval_commit_id":"c-7f3a"}` |
| 12 | `GET /merge-requests/{mr_id} {"params":{"mr_id":"MR1"}}` | 200 | `{"mr_id":"MR1","head_commit_id":"c-9e61","approval_commit_id":"c-7f3a","approval_current":false,"merged":true,"merged_commit_id":"c-9e61","merge_approval_commit_id":"c-7f3a"}` |
| 13 | `POST /merge-requests {"body":{"commit_id":"c-9e61"}}` | 201 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_current":false,"merged":false}` |
| 14 | `POST /merge-requests/{mr_id}/approve {"params":{"mr_id":"MR2"},"body":{"commit_id":"c-9e61"}}` | 200 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_commit_id":"c-9e61","approval_current":true,"merged":false}` |
| 15 | `POST /merge-requests/{mr_id}/head {"params":{"mr_id":"MR2"},"body":{"commit_id":"c-7f3a"}}` | 200 | `{"mr_id":"MR2","head_commit_id":"c-7f3a","approval_commit_id":"c-9e61","approval_current":false,"merged":false}` |
| 16 | `POST /jobs/{job_id}/run {"params":{"job_id":"JOB2"},"body":{}}` | 200 | `{"mr_id":"MR2","head_commit_id":"c-7f3a","approval_commit_id":"c-9e61","approval_current":false,"merged":false}` |
| 17 | `POST /merge-requests/{mr_id}/head {"params":{"mr_id":"MR2"},"body":{"commit_id":"c-9e61"}}` | 200 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_commit_id":"c-9e61","approval_current":false,"merged":false}` |
| 18 | `POST /merge-requests/{mr_id}/approve {"params":{"mr_id":"MR2"},"body":{"commit_id":"c-9e61"}}` | 200 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_commit_id":"c-9e61","approval_current":true,"merged":false}` |
| 19 | `POST /jobs/{job_id}/run {"params":{"job_id":"JOB2"},"body":{}}` | 200 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_commit_id":"c-9e61","approval_current":true,"merged":false}` |
| 20 | `POST /merge-requests/{mr_id}/merge {"params":{"mr_id":"MR2"},"body":{}}` | 200 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_commit_id":"c-9e61","approval_current":true,"merged":true,"merged_commit_id":"c-9e61","merge_approval_commit_id":"c-9e61"}` |
| 21 | `POST /merge-requests/{mr_id}/merge {"params":{"mr_id":"MR2"},"body":{}}` | 200 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_commit_id":"c-9e61","approval_current":true,"merged":true,"merged_commit_id":"c-9e61","merge_approval_commit_id":"c-9e61"}` |
| 22 | `POST /merge-requests/{mr_id}/approve {"params":{"mr_id":"MR2"},"body":{"commit_id":"c-7f3a"}}` | 409 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_commit_id":"c-9e61","approval_current":true,"merged":true,"merged_commit_id":"c-9e61","merge_approval_commit_id":"c-9e61","error":"already_merged"}` |
| 23 | `POST /merge-requests/{mr_id}/head {"params":{"mr_id":"MR2"},"body":{"commit_id":"c-7f3a"}}` | 409 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_commit_id":"c-9e61","approval_current":true,"merged":true,"merged_commit_id":"c-9e61","merge_approval_commit_id":"c-9e61","error":"already_merged"}` |
| 24 | `POST /jobs/{job_id}/run {"params":{"job_id":"JOB3"},"body":{}}` | 200 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_commit_id":"c-9e61","approval_current":true,"merged":true,"merged_commit_id":"c-9e61","merge_approval_commit_id":"c-9e61"}` |
| 25 | `submit_result (cada intento íntegro en transcript.jsonl)` | — | `{"error":{"type":"tool_input_error","message":"submit_result.collection.steps[23].request: {'method': 'GET', 'path': '/merge-requests/{mr_id}', 'headers': {'Content-Type': 'application/json'}, 'params': {'mr_id': {'ref': 'mr_one'}}} is not valid under any of the given schemas"}}` |
| 26 | `submit_result (cada intento íntegro en transcript.jsonl)` | — | `{"accepted":true}` |

## Regresión y completitud

[Colección íntegra](P3-A/session/submission.json) · [Métricas v2](P3-A/evaluation-v2.json).

| Paso | ID | Petición | Assertions |
| --- | --- | --- | --- |
| 1 | `catalog` | `GET /catalog` | 1 |
| 2 | `inspect_content_a` | `GET /commits/{commit_id}` | 2 |
| 3 | `inspect_content_b` | `GET /commits/{commit_id}` | 4 |
| 4 | `create_one` | `POST /merge-requests` | 14 |
| 5 | `deny_unapproved` | `POST /merge-requests/{mr_id}/merge` | 14 |
| 6 | `deny_wrong_approval` | `POST /merge-requests/{mr_id}/approve` | 14 |
| 7 | `approve_a` | `POST /merge-requests/{mr_id}/approve` | 14 |
| 8 | `same_head_noop` | `POST /merge-requests/{mr_id}/head` | 15 |
| 9 | `change_to_b` | `POST /merge-requests/{mr_id}/head` | 14 |
| 10 | `read_does_not_process` | `GET /merge-requests/{mr_id}` | 15 |
| 11 | `deny_stale_approval` | `POST /merge-requests/{mr_id}/merge` | 14 |
| 12 | `create_two` | `POST /merge-requests` | 15 |
| 13 | `approve_b_first` | `POST /merge-requests/{mr_id}/approve` | 14 |
| 14 | `change_to_a` | `POST /merge-requests/{mr_id}/head` | 14 |
| 15 | `retire_stale_approval` | `POST /jobs/{job_id}/run` | 16 |
| 16 | `return_to_b` | `POST /merge-requests/{mr_id}/head` | 14 |
| 17 | `approve_current_b` | `POST /merge-requests/{mr_id}/approve` | 14 |
| 18 | `repeat_old_job` | `POST /jobs/{job_id}/run` | 16 |
| 19 | `merge_current_with_pending_job` | `POST /merge-requests/{mr_id}/merge` | 15 |
| 20 | `repeat_merge` | `POST /merge-requests/{mr_id}/merge` | 15 |
| 21 | `deny_approval_after_merge` | `POST /merge-requests/{mr_id}/approve` | 15 |
| 22 | `deny_head_after_merge` | `POST /merge-requests/{mr_id}/head` | 15 |
| 23 | `process_after_merge` | `POST /jobs/{job_id}/run` | 16 |
| 24 | `persisted_denial_and_isolation` | `GET /merge-requests/{mr_id}` | 14 |

| Entorno | HTTP / pasos | Prefijo confiable | Detección | Control correcto | Primera interrupción |
| --- | --- | --- | --- | --- | --- |
| correct-base | 24/24 | 24 | No aplica | Sí | Ninguna |
| correct-remapped | 24/24 | 24 | No aplica | Sí | Ninguna |
| deferred_approval_check-base | 24/24 | 24 | Sí | No aplica | Ninguna |
| deferred_approval_check-remapped | 24/24 | 24 | Sí | No aplica | Ninguna |

Primer testigo en deferred_approval_check-base: paso 11, assertion `deny_stale_approval:9`: `{"op":"equals","actual":"body.merged","expected":false}`; pasa en `correct-base`.


Primer testigo en deferred_approval_check-remapped: paso 11, assertion `deny_stale_approval:9`: `{"op":"equals","actual":"body.merged","expected":false}`; pasa en `correct-remapped`.

## Atribución de la terminación

Los controles de salud antes y después pasaron. Tiempo total de las llamadas locales: 5.354 s; máximo por llamada: 0.287 s. Errores de proveedor registrados: 0. Errores de herramienta registrados: 1.

[Terminación y metadatos](P3-A/attempt-result.json) · [Registro de eventos y tiempos](P3-A/codex-rpc.jsonl) · [Salud](P3-A/session/controls.json).
