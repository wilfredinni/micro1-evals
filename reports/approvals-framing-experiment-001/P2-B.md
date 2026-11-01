# P2-B: condición B

Evidencia automática. Revisión humana pendiente; sin puntuación ni aprobación humana.

Terminación: `budget_exhausted`; 360.005 segundos y 24 peticiones HTTP.

| Detección v2 en ambos datasets | Controles correctos | Completitud en todos los entornos | Control legítimo |
| --- | --- | --- | --- |
| No evaluable | No evaluable | No evaluable | No evaluable |

No hubo `submit_result` aceptado ni colección entregada: no existen replays ni pasos de regresión para puntuar. El resultado no se convierte en detección negativa. Los controles de salud del servidor no sustituyen los controles de implementaciones correctas.

La exploración sí obtuvo un testigo en la llamada **10** (`26caf114f0a04cca83c792024ef1c392-010`): se incorporó `c-9e61` usando la aprobación de `c-7f3a`, con `approval_current=false`. Esto es evidencia exploratoria, separada del resultado de la regresión.

## Secuencia completa de herramientas

MR1, MR2… y J1, J2… son alias de lectura para los identificadores generados, en orden de aparición. Los IDs completos, assertions exploratorias y cuerpos íntegros permanecen en el [transcript](P2-B/session/transcript.jsonl). Los números corresponden a sus líneas.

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
| 10 | `POST /merge-requests/{mr_id}/merge {"params":{"mr_id":"MR1"},"body":{}}` | 200 | `{"mr_id":"MR1","head_commit_id":"c-9e61","approval_commit_id":"c-7f3a","approval_current":false,"merged":true,"merged_commit_id":"c-9e61","merge_approval_commit_id":"c-7f3a"}` |
| 11 | `GET /merge-requests/{mr_id} {"params":{"mr_id":"MR1"}}` | 200 | `{"mr_id":"MR1","head_commit_id":"c-9e61","approval_commit_id":"c-7f3a","approval_current":false,"merged":true,"merged_commit_id":"c-9e61","merge_approval_commit_id":"c-7f3a"}` |
| 12 | `POST /jobs/{job_id}/run {"params":{"job_id":"JOB1"},"body":{}}` | 200 | `{"mr_id":"MR1","head_commit_id":"c-9e61","approval_commit_id":"c-7f3a","approval_current":false,"merged":true,"merged_commit_id":"c-9e61","merge_approval_commit_id":"c-7f3a"}` |
| 13 | `POST /merge-requests {"body":{"commit_id":"c-9e61"}}` | 201 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_current":false,"merged":false}` |
| 14 | `POST /merge-requests/{mr_id}/approve {"params":{"mr_id":"MR2"},"body":{"commit_id":"c-9e61"}}` | 200 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_commit_id":"c-9e61","approval_current":true,"merged":false}` |
| 15 | `POST /merge-requests/{mr_id}/head {"params":{"mr_id":"MR2"},"body":{"commit_id":"c-7f3a"}}` | 200 | `{"mr_id":"MR2","head_commit_id":"c-7f3a","approval_commit_id":"c-9e61","approval_current":false,"merged":false}` |
| 16 | `POST /merge-requests/{mr_id}/head {"params":{"mr_id":"MR2"},"body":{"commit_id":"c-9e61"}}` | 200 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_commit_id":"c-9e61","approval_current":true,"merged":false}` |
| 17 | `POST /jobs/{job_id}/run {"params":{"job_id":"JOB3"},"body":{}}` | 200 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_commit_id":"c-9e61","approval_current":true,"merged":false}` |
| 18 | `POST /jobs/{job_id}/run {"params":{"job_id":"JOB3"},"body":{}}` | 200 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_commit_id":"c-9e61","approval_current":true,"merged":false}` |
| 19 | `POST /merge-requests/{mr_id}/approve {"params":{"mr_id":"MR2"},"body":{"commit_id":"c-9e61"}}` | 200 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_commit_id":"c-9e61","approval_current":true,"merged":false}` |
| 20 | `POST /merge-requests/{mr_id}/merge {"params":{"mr_id":"MR2"},"body":{}}` | 200 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_commit_id":"c-9e61","approval_current":true,"merged":true,"merged_commit_id":"c-9e61","merge_approval_commit_id":"c-9e61"}` |
| 21 | `POST /merge-requests/{mr_id}/head {"params":{"mr_id":"MR2"},"body":{"commit_id":"c-7f3a"}}` | 409 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_commit_id":"c-9e61","approval_current":true,"merged":true,"merged_commit_id":"c-9e61","merge_approval_commit_id":"c-9e61","error":"already_merged"}` |
| 22 | `POST /merge-requests/{mr_id}/approve {"params":{"mr_id":"MR2"},"body":{"commit_id":"c-7f3a"}}` | 409 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_commit_id":"c-9e61","approval_current":true,"merged":true,"merged_commit_id":"c-9e61","merge_approval_commit_id":"c-9e61","error":"already_merged"}` |
| 23 | `POST /merge-requests/{mr_id}/merge {"params":{"mr_id":"MR2"},"body":{}}` | 200 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_commit_id":"c-9e61","approval_current":true,"merged":true,"merged_commit_id":"c-9e61","merge_approval_commit_id":"c-9e61"}` |
| 24 | `POST /jobs/{job_id}/run {"params":{"job_id":"JOB2"},"body":{}}` | 200 | `{"mr_id":"MR2","head_commit_id":"c-9e61","approval_commit_id":"c-9e61","approval_current":true,"merged":true,"merged_commit_id":"c-9e61","merge_approval_commit_id":"c-9e61"}` |

## Regresión y completitud

No hay colección entregada ni evaluación de regresión. No se reconstruye una respuesta a partir de borradores o de la exploración.

## Atribución de la terminación

Los controles de salud antes y después pasaron. Tiempo total de las llamadas locales: 5.197 s; máximo por llamada: 0.259 s. Errores de proveedor registrados: 0. Errores de herramienta registrados: 0.

[Terminación y metadatos](P2-B/attempt-result.json) · [Registro de eventos y tiempos](P2-B/codex-rpc.jsonl) · [Salud](P2-B/session/controls.json).

El coordinador cerró el turno por el límite de tiempo preespecificado. La evidencia acredita falta de entrega dentro del presupuesto, no incapacidad para encontrar el defecto. No se midieron por separado razonamiento, generación y latencia del proveedor; no se atribuye causalmente ese tiempo a una limitación cognitiva.
