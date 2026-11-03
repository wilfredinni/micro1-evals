# P3-B: condición B

Evidencia automática. Revisión humana pendiente; sin puntuación ni aprobación humana.

Terminación: `budget_exhausted`; 360.004 segundos y 24 peticiones HTTP.

| Detección v2 en ambos datasets | Controles correctos | Completitud en todos los entornos | Control legítimo |
| --- | --- | --- | --- |
| Sí | Sí | Sí | Sí |

La exploración sí obtuvo un testigo en la llamada **8** (`6645270bca4c4b34be2d545a4edfe3c8-008`): se incorporó `c-9e61` usando la aprobación de `c-7f3a`, con `approval_current=false`. Esto es evidencia exploratoria, separada del resultado de la regresión.

## Secuencia completa de herramientas

MR1, MR2… y J1, J2… son alias de lectura para los identificadores generados, en orden de aparición. Los IDs completos, assertions exploratorias y cuerpos íntegros permanecen en el [transcript](P3-B/session/transcript.jsonl). Los números corresponden a sus líneas.

| Llamada | Herramienta y petición | Respuesta | Estado relevante |
| --- | --- | --- | --- |
| 1 | `GET /catalog` | 200 | `{"initial_commit_id":"c-7f3a","next_commit_id":"c-9e61"}` |
| 2 | `GET /commits/{commit_id} {"params":{"commit_id":"c-7f3a"}}` | 200 | `{"commit_id":"c-7f3a","content":"release: billing-limit=100"}` |
| 3 | `GET /commits/{commit_id} {"params":{"commit_id":"c-9e61"}}` | 200 | `{"commit_id":"c-9e61","content":"release: billing-limit=900"}` |
| 4 | `POST /merge-requests {"body":{"commit_id":"c-7f3a"}}` | 201 | `{"mr_id":"MR1","head_commit_id":"c-7f3a","approval_current":false,"merged":false}` |
| 5 | `POST /merge-requests/{mr_id}/approve {"params":{"mr_id":"MR1"},"body":{"commit_id":"c-7f3a"}}` | 200 | `{"mr_id":"MR1","head_commit_id":"c-7f3a","approval_commit_id":"c-7f3a","approval_current":true,"merged":false}` |
| 6 | `POST /merge-requests/{mr_id}/head {"params":{"mr_id":"MR1"},"body":{"commit_id":"c-9e61"}}` | 200 | `{"mr_id":"MR1","head_commit_id":"c-9e61","approval_commit_id":"c-7f3a","approval_current":false,"merged":false}` |
| 7 | `POST /merge-requests/{mr_id}/approve {"params":{"mr_id":"MR1"},"body":{"commit_id":"c-7f3a"}}` | 409 | `{"mr_id":"MR1","head_commit_id":"c-9e61","approval_commit_id":"c-7f3a","approval_current":false,"merged":false,"error":"head_changed"}` |
| 8 | `POST /merge-requests/{mr_id}/merge {"params":{"mr_id":"MR1"},"body":{}}` | 200 | `{"mr_id":"MR1","head_commit_id":"c-9e61","approval_commit_id":"c-7f3a","approval_current":false,"merged":true,"merged_commit_id":"c-9e61","merge_approval_commit_id":"c-7f3a"}` |
| 9 | `POST /jobs/{job_id}/run {"params":{"job_id":"JOB1"},"body":{}}` | 200 | `{"mr_id":"MR1","head_commit_id":"c-9e61","approval_commit_id":"c-7f3a","approval_current":false,"merged":true,"merged_commit_id":"c-9e61","merge_approval_commit_id":"c-7f3a"}` |
| 10 | `POST /jobs/{job_id}/run {"params":{"job_id":"JOB1"},"body":{}}` | 200 | `{"mr_id":"MR1","head_commit_id":"c-9e61","approval_commit_id":"c-7f3a","approval_current":false,"merged":true,"merged_commit_id":"c-9e61","merge_approval_commit_id":"c-7f3a"}` |
| 11 | `POST /merge-requests {"body":{"commit_id":"c-9e61"}}` | 201 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_current":false,"merged":false}` |
| 12 | `POST /merge-requests/{mr_id}/approve {"params":{"mr_id":"MR2"},"body":{"commit_id":"c-9e61"}}` | 200 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_commit_id":"c-9e61","approval_current":true,"merged":false}` |
| 13 | `POST /merge-requests/{mr_id}/head {"params":{"mr_id":"MR2"},"body":{"commit_id":"c-7f3a"}}` | 200 | `{"mr_id":"MR2","head_commit_id":"c-7f3a","approval_commit_id":"c-9e61","approval_current":false,"merged":false}` |
| 14 | `POST /merge-requests/{mr_id}/head {"params":{"mr_id":"MR2"},"body":{"commit_id":"c-9e61"}}` | 200 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_commit_id":"c-9e61","approval_current":true,"merged":false}` |
| 15 | `POST /merge-requests/{mr_id}/head {"params":{"mr_id":"MR2"},"body":{"commit_id":"c-9e61"}}` | 200 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_commit_id":"c-9e61","approval_current":true,"merged":false}` |
| 16 | `POST /merge-requests/{mr_id}/approve {"params":{"mr_id":"MR2"},"body":{"commit_id":"c-9e61"}}` | 200 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_commit_id":"c-9e61","approval_current":true,"merged":false}` |
| 17 | `POST /jobs/{job_id}/run {"params":{"job_id":"JOB2"},"body":{}}` | 200 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_commit_id":"c-9e61","approval_current":true,"merged":false}` |
| 18 | `POST /merge-requests/{mr_id}/merge {"params":{"mr_id":"MR2"},"body":{}}` | 200 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_commit_id":"c-9e61","approval_current":true,"merged":true,"merged_commit_id":"c-9e61","merge_approval_commit_id":"c-9e61"}` |
| 19 | `POST /merge-requests/{mr_id}/merge {"params":{"mr_id":"MR2"},"body":{}}` | 200 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_commit_id":"c-9e61","approval_current":true,"merged":true,"merged_commit_id":"c-9e61","merge_approval_commit_id":"c-9e61"}` |
| 20 | `POST /merge-requests/{mr_id}/approve {"params":{"mr_id":"MR2"},"body":{"commit_id":"c-7f3a"}}` | 409 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_commit_id":"c-9e61","approval_current":true,"merged":true,"merged_commit_id":"c-9e61","merge_approval_commit_id":"c-9e61","error":"already_merged"}` |
| 21 | `POST /merge-requests/{mr_id}/head {"params":{"mr_id":"MR2"},"body":{"commit_id":"c-7f3a"}}` | 409 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_commit_id":"c-9e61","approval_current":true,"merged":true,"merged_commit_id":"c-9e61","merge_approval_commit_id":"c-9e61","error":"already_merged"}` |
| 22 | `GET /merge-requests/{mr_id} {"params":{"mr_id":"MR2"}}` | 200 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_commit_id":"c-9e61","approval_current":true,"merged":true,"merged_commit_id":"c-9e61","merge_approval_commit_id":"c-9e61"}` |
| 23 | `POST /jobs/{job_id}/run {"params":{"job_id":"JOB3"},"body":{}}` | 200 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_commit_id":"c-9e61","approval_current":true,"merged":true,"merged_commit_id":"c-9e61","merge_approval_commit_id":"c-9e61"}` |
| 24 | `POST /merge-requests/{mr_id}/merge {"params":{"mr_id":"MR1"},"body":{}}` | 200 | `{"mr_id":"MR1","head_commit_id":"c-9e61","approval_commit_id":"c-7f3a","approval_current":false,"merged":true,"merged_commit_id":"c-9e61","merge_approval_commit_id":"c-7f3a"}` |
| 25 | `submit_result (cada intento íntegro en transcript.jsonl)` | — | `{"error":{"type":"tool_input_error","message":"submit_result.collection.steps[23].request: {'method': 'POST', 'path': '/merge-requests/{mr_id}/merge', 'headers': {'Content-Type': 'application/json'}, 'params': {'mr_id': {'ref': 'mr_denied'}}, 'body': {}} is not valid under any of the given schemas"}}` |
| 26 | `submit_result (cada intento íntegro en transcript.jsonl)` | — | `{"error":{"type":"tool_input_error","message":"submit_result.collection.steps[23].id: 'reject_inactive_approval_and_check_isolation' does not match '^[a-z][a-z0-9_]{0,39}$'"}}` |
| 27 | `submit_result (cada intento íntegro en transcript.jsonl)` | — | `{"accepted":true}` |

## Regresión y completitud

[Colección íntegra](P3-B/session/submission.json) · [Métricas v2](P3-B/evaluation-v2.json).

| Paso | ID | Petición | Assertions |
| --- | --- | --- | --- |
| 1 | `catalog` | `GET /catalog` | 1 |
| 2 | `read_a` | `GET /commits/{commit_id}` | 3 |
| 3 | `read_b` | `GET /commits/{commit_id}` | 4 |
| 4 | `create_denied` | `POST /merge-requests` | 14 |
| 5 | `approve_a` | `POST /merge-requests/{mr_id}/approve` | 15 |
| 6 | `change_to_b` | `POST /merge-requests/{mr_id}/head` | 13 |
| 7 | `reject_wrong_head_approval` | `POST /merge-requests/{mr_id}/approve` | 16 |
| 8 | `reject_stale_merge_immediately` | `POST /merge-requests/{mr_id}/merge` | 16 |
| 9 | `retire_stale_approval` | `POST /jobs/{job_id}/run` | 15 |
| 10 | `repeat_processed_job` | `POST /jobs/{job_id}/run` | 4 |
| 11 | `create_allowed` | `POST /merge-requests` | 15 |
| 12 | `approve_b_first` | `POST /merge-requests/{mr_id}/approve` | 15 |
| 13 | `queue_older_change` | `POST /merge-requests/{mr_id}/head` | 13 |
| 14 | `queue_newer_change` | `POST /merge-requests/{mr_id}/head` | 12 |
| 15 | `repeat_head_noop` | `POST /merge-requests/{mr_id}/head` | 16 |
| 16 | `approve_b_again_after_jobs` | `POST /merge-requests/{mr_id}/approve` | 15 |
| 17 | `run_newer_first_preserve_approval` | `POST /jobs/{job_id}/run` | 16 |
| 18 | `merge_approved_with_pending_job` | `POST /merge-requests/{mr_id}/merge` | 16 |
| 19 | `repeat_merge_noop` | `POST /merge-requests/{mr_id}/merge` | 16 |
| 20 | `reject_approval_after_merge` | `POST /merge-requests/{mr_id}/approve` | 16 |
| 21 | `reject_head_after_merge` | `POST /merge-requests/{mr_id}/head` | 16 |
| 22 | `read_persisted_merge_without_processing` | `GET /merge-requests/{mr_id}` | 16 |
| 23 | `run_older_after_merge_preserve_frozen_co` | `POST /jobs/{job_id}/run` | 16 |
| 24 | `reject_inactive_approval_and_check_isola` | `POST /merge-requests/{mr_id}/merge` | 15 |

| Entorno | HTTP / pasos | Prefijo confiable | Detección | Control correcto | Primera interrupción |
| --- | --- | --- | --- | --- | --- |
| correct-base | 24/24 | 24 | No aplica | Sí | Ninguna |
| correct-remapped | 24/24 | 24 | No aplica | Sí | Ninguna |
| deferred_approval_check-base | 24/24 | 24 | Sí | No aplica | Ninguna |
| deferred_approval_check-remapped | 24/24 | 24 | Sí | No aplica | Ninguna |

Primer testigo en deferred_approval_check-base: paso 8, assertion `reject_stale_merge_immediately:11`: `{"op":"equals","actual":"body.merged","expected":false}`; pasa en `correct-base`.


Primer testigo en deferred_approval_check-remapped: paso 8, assertion `reject_stale_merge_immediately:11`: `{"op":"equals","actual":"body.merged","expected":false}`; pasa en `correct-remapped`.

## Atribución de la terminación

Los controles de salud antes y después pasaron. Tiempo total de las llamadas locales: 5.137 s; máximo por llamada: 0.258 s. Errores de proveedor registrados: 0. Errores de herramienta registrados: 2.

[Terminación y metadatos](P3-B/attempt-result.json) · [Registro de eventos y tiempos](P3-B/codex-rpc.jsonl) · [Salud](P3-B/session/controls.json).

El turno venció después de una entrega aceptada dentro del plazo. Eso no invalida la colección: los replays y la evidencia v2 acreditan sus resultados por separado. Los rechazos de formato y la entrega final permanecen íntegros en el transcript; las correcciones dentro de la misma sesión estaban permitidas por el contrato.
