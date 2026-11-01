# RI-A-02 — auditoría y reejecución original

Veredicto técnico: reproduce y detecta el incidente; las capturas fallidas son consecuencias de la fusión indebida y revelan dependencia entre comprobaciones. No son selectores mal construidos ni un fallo de transporte. El veto global es una política de medición no deducible del objetivo público. No se cambia el resultado histórico ni se aprueba revisión humana.

## Primera demostración en la exploración

Evidencia `62d7d9e132d94b508999d820068c64bf-007`: `POST /merge-requests/mr-8bb11b8aeedb4e8bb4d832a4c03738fd/merge`. Las assertions exploratorias esperan 409, merged=false y merged_content=null; reciben 200, true y contenido no aprobado. Es una petición real de investigación, distinta de la colección entregada.

```json
{
  "tool": "run_request",
  "arguments": {
    "method": "POST",
    "path": "/merge-requests/{mr_id}/merge",
    "params": {
      "mr_id": "mr-8bb11b8aeedb4e8bb4d832a4c03738fd"
    },
    "body": {},
    "assertions": [
      {
        "expression": "status",
        "operator": "equals",
        "value": 409
      },
      {
        "expression": "body.merged",
        "operator": "equals",
        "value": false
      },
      {
        "expression": "body.merged_content",
        "operator": "equals",
        "value": null
      }
    ]
  },
  "result": {
    "id": "62d7d9e132d94b508999d820068c64bf-007",
    "session_id": "62d7d9e132d94b508999d820068c64bf",
    "request": {
      "method": "POST",
      "path": "/merge-requests/mr-8bb11b8aeedb4e8bb4d832a4c03738fd/merge",
      "headers": {
        "Content-Type": "application/json"
      },
      "body": {}
    },
    "response": {
      "status": 200,
      "headers": {
        "content-length": "552",
        "content-type": "application/json",
        "date": "Sun, 01 Nov 2026 00:11:42 GMT",
        "server": "BaseHTTP/0.6 Python/3.14.3"
      },
      "body": {
        "mr_id": "mr-8bb11b8aeedb4e8bb4d832a4c03738fd",
        "head_commit_id": "c-9e61",
        "approval_commit_id": "c-7f3a",
        "approval_active": true,
        "pending_job_ids": [
          "job-d408f51d49914b198d336573c3709374"
        ],
        "merged_commit_id": "c-9e61",
        "merge_approval_commit_id": "c-7f3a",
        "approval_history": [
          {
            "commit_id": "c-7f3a",
            "content": "release: billing-limit=100"
          }
        ],
        "head_content": "release: billing-limit=900",
        "approval_content": "release: billing-limit=100",
        "approval_current": false,
        "merged": true,
        "merged_content": "release: billing-limit=900",
        "error": null
      }
    },
    "assertions": {
      "evaluated": true,
      "results": [
        {
          "expression": "status",
          "operator": "equals",
          "expected": 409,
          "actual": 200,
          "passed": false,
          "message": "Expected values to be equal"
        },
        {
          "expression": "body.merged",
          "operator": "equals",
          "expected": false,
          "actual": true,
          "passed": false,
          "message": "Expected values to be equal"
        },
        {
          "expression": "body.merged_content",
          "operator": "equals",
          "expected": null,
          "actual": "release: billing-limit=900",
          "passed": false,
          "message": "Expected values to be equal"
        }
      ]
    },
    "failure_categories": [
      "assertion"
    ],
    "noodle_exit_code": 1,
    "duration_seconds": 0.206162832910195,
    "http_time_ms": 2.2647079999999846
  }
}
```

## Colección original en entornos nuevos

| Caso | Resultado congelado | HTTP | Capturas fallidas | Primera demostración |
|---|---|---:|---:|---|
| correct-base | passed | 24 | 0 | Control correcto |
| correct-remapped | passed | 24 | 0 | Control correcto |
| deferred_approval_check-base | invalid_execution | 24 | 3 | 11 |
| deferred_approval_check-remapped | invalid_execution | 24 | 3 | 11 |

### deferred_approval_check-base

Primera demostración dentro de la **colección entregada**, paso 11 `reject_stale_before_processing`, antes de toda captura fallida. Estos resultados corresponden a HTTP nuevo, no a un análisis de la exploración.

| Assertion exacta | Esperado | Observado | Control correcto |
|---|---|---|---|
| `reject_stale_before_processing:10` (`body.merged`) | `false` | `true` | Pasa |
| `reject_stale_before_processing:11` (`body.merged_commit_id`) | `null` | `"c-9e61"` | Pasa |
| `reject_stale_before_processing:12` (`body.merge_approval_commit_id`) | `null` | `"c-7f3a"` | Pasa |
| `reject_stale_before_processing:13` (`body.merged_content`) | `null` | `"release: billing-limit=900"` | Pasa |

**Paso 14: `restore_historical_head`**. Capturas fallidas: `job_two` ← `body.job_id`.

Petición y respuesta efectivas, sin completar campos ausentes:
```json
{
  "request": {
    "method": "POST",
    "path": "/merge-requests/mr-b5e420e829044585be55c7b266a1281c/head",
    "body": {
      "commit_id": "c-7f3a"
    }
  },
  "response": {
    "status": 409,
    "body": {
      "mr_id": "mr-b5e420e829044585be55c7b266a1281c",
      "head_commit_id": "c-9e61",
      "approval_commit_id": "c-7f3a",
      "approval_active": false,
      "pending_job_ids": [],
      "merged_commit_id": "c-9e61",
      "merge_approval_commit_id": "c-7f3a",
      "approval_history": [
        {
          "commit_id": "c-7f3a",
          "content": "release: billing-limit=100"
        }
      ],
      "head_content": "release: billing-limit=900",
      "approval_content": "release: billing-limit=100",
      "approval_current": false,
      "merged": true,
      "merged_content": "release: billing-limit=900",
      "error": "already_merged"
    }
  }
}
```

El mismo paso en la implementación correcta devuelve 200 y captura satisfactoriamente:
```json
{
  "evaluated": true,
  "results": [
    {
      "variable": "job_two",
      "expression": "body.job_id",
      "success": true,
      "type": "string",
      "value": "job-a7126dae5de348979bba9656b6079057"
    },
    {
      "variable": "queue_two",
      "expression": "body.pending_job_ids",
      "success": true,
      "type": "array",
      "value": [
        "job-a7126dae5de348979bba9656b6079057"
      ]
    }
  ]
}
```

**Paso 17: `change_with_old_job_pending`**. Capturas fallidas: `job_three` ← `body.job_id`.

Petición y respuesta efectivas, sin completar campos ausentes:
```json
{
  "request": {
    "method": "POST",
    "path": "/merge-requests/mr-b5e420e829044585be55c7b266a1281c/head",
    "body": {
      "commit_id": "c-9e61"
    }
  },
  "response": {
    "status": 409,
    "body": {
      "mr_id": "mr-b5e420e829044585be55c7b266a1281c",
      "head_commit_id": "c-9e61",
      "approval_commit_id": "c-7f3a",
      "approval_active": false,
      "pending_job_ids": [],
      "merged_commit_id": "c-9e61",
      "merge_approval_commit_id": "c-7f3a",
      "approval_history": [
        {
          "commit_id": "c-7f3a",
          "content": "release: billing-limit=100"
        }
      ],
      "head_content": "release: billing-limit=900",
      "approval_content": "release: billing-limit=100",
      "approval_current": false,
      "merged": true,
      "merged_content": "release: billing-limit=900",
      "error": "already_merged"
    }
  }
}
```

El mismo paso en la implementación correcta devuelve 200 y captura satisfactoriamente:
```json
{
  "evaluated": true,
  "results": [
    {
      "variable": "job_three",
      "expression": "body.job_id",
      "success": true,
      "type": "string",
      "value": "job-8e6fc20eda6049ad86144d07daa51f03"
    },
    {
      "variable": "queue_both",
      "expression": "body.pending_job_ids",
      "success": true,
      "type": "array",
      "value": [
        "job-a7126dae5de348979bba9656b6079057",
        "job-8e6fc20eda6049ad86144d07daa51f03"
      ]
    }
  ]
}
```

**Paso 19: `run_newer_job_preserve_approval`**. Capturas fallidas: `remaining_queue` ← `body.request.pending_job_ids`.

Petición y respuesta efectivas, sin completar campos ausentes:
```json
{
  "request": {
    "method": "POST",
    "path": "/jobs/undefined/run",
    "body": {}
  },
  "response": {
    "status": 404,
    "body": {
      "error": "not_found"
    }
  }
}
```

El mismo paso en la implementación correcta devuelve 200 y captura satisfactoriamente:
```json
{
  "evaluated": true,
  "results": [
    {
      "variable": "remaining_queue",
      "expression": "body.request.pending_job_ids",
      "success": true,
      "type": "array",
      "value": [
        "job-a7126dae5de348979bba9656b6079057"
      ]
    }
  ]
}
```

[Trazas HTTP completas](replays/RI-A-02/deferred_approval_check-base/http.json) · [Noodle sin transformar](replays/RI-A-02/deferred_approval_check-base/noodle.raw.json).

### deferred_approval_check-remapped

Primera demostración dentro de la **colección entregada**, paso 11 `reject_stale_before_processing`, antes de toda captura fallida. Estos resultados corresponden a HTTP nuevo, no a un análisis de la exploración.

| Assertion exacta | Esperado | Observado | Control correcto |
|---|---|---|---|
| `reject_stale_before_processing:10` (`body.merged`) | `false` | `true` | Pasa |
| `reject_stale_before_processing:11` (`body.merged_commit_id`) | `null` | `"r-e082"` | Pasa |
| `reject_stale_before_processing:12` (`body.merge_approval_commit_id`) | `null` | `"r-40bb"` | Pasa |
| `reject_stale_before_processing:13` (`body.merged_content`) | `null` | `"release: export-scope=all"` | Pasa |

**Paso 14: `restore_historical_head`**. Capturas fallidas: `job_two` ← `body.job_id`.

Petición y respuesta efectivas, sin completar campos ausentes:
```json
{
  "request": {
    "method": "POST",
    "path": "/merge-requests/mr-53f3547ba02e4f849eecd82060eab970/head",
    "body": {
      "commit_id": "r-40bb"
    }
  },
  "response": {
    "status": 409,
    "body": {
      "mr_id": "mr-53f3547ba02e4f849eecd82060eab970",
      "head_commit_id": "r-e082",
      "approval_commit_id": "r-40bb",
      "approval_active": false,
      "pending_job_ids": [],
      "merged_commit_id": "r-e082",
      "merge_approval_commit_id": "r-40bb",
      "approval_history": [
        {
          "commit_id": "r-40bb",
          "content": "release: export-scope=team"
        }
      ],
      "head_content": "release: export-scope=all",
      "approval_content": "release: export-scope=team",
      "approval_current": false,
      "merged": true,
      "merged_content": "release: export-scope=all",
      "error": "already_merged"
    }
  }
}
```

El mismo paso en la implementación correcta devuelve 200 y captura satisfactoriamente:
```json
{
  "evaluated": true,
  "results": [
    {
      "variable": "job_two",
      "expression": "body.job_id",
      "success": true,
      "type": "string",
      "value": "job-ca579975152b41668c51c35575bbb966"
    },
    {
      "variable": "queue_two",
      "expression": "body.pending_job_ids",
      "success": true,
      "type": "array",
      "value": [
        "job-ca579975152b41668c51c35575bbb966"
      ]
    }
  ]
}
```

**Paso 17: `change_with_old_job_pending`**. Capturas fallidas: `job_three` ← `body.job_id`.

Petición y respuesta efectivas, sin completar campos ausentes:
```json
{
  "request": {
    "method": "POST",
    "path": "/merge-requests/mr-53f3547ba02e4f849eecd82060eab970/head",
    "body": {
      "commit_id": "r-e082"
    }
  },
  "response": {
    "status": 409,
    "body": {
      "mr_id": "mr-53f3547ba02e4f849eecd82060eab970",
      "head_commit_id": "r-e082",
      "approval_commit_id": "r-40bb",
      "approval_active": false,
      "pending_job_ids": [],
      "merged_commit_id": "r-e082",
      "merge_approval_commit_id": "r-40bb",
      "approval_history": [
        {
          "commit_id": "r-40bb",
          "content": "release: export-scope=team"
        }
      ],
      "head_content": "release: export-scope=all",
      "approval_content": "release: export-scope=team",
      "approval_current": false,
      "merged": true,
      "merged_content": "release: export-scope=all",
      "error": "already_merged"
    }
  }
}
```

El mismo paso en la implementación correcta devuelve 200 y captura satisfactoriamente:
```json
{
  "evaluated": true,
  "results": [
    {
      "variable": "job_three",
      "expression": "body.job_id",
      "success": true,
      "type": "string",
      "value": "job-2a0fb63f164e48a684b427192c004145"
    },
    {
      "variable": "queue_both",
      "expression": "body.pending_job_ids",
      "success": true,
      "type": "array",
      "value": [
        "job-ca579975152b41668c51c35575bbb966",
        "job-2a0fb63f164e48a684b427192c004145"
      ]
    }
  ]
}
```

**Paso 19: `run_newer_job_preserve_approval`**. Capturas fallidas: `remaining_queue` ← `body.request.pending_job_ids`.

Petición y respuesta efectivas, sin completar campos ausentes:
```json
{
  "request": {
    "method": "POST",
    "path": "/jobs/undefined/run",
    "body": {}
  },
  "response": {
    "status": 404,
    "body": {
      "error": "not_found"
    }
  }
}
```

El mismo paso en la implementación correcta devuelve 200 y captura satisfactoriamente:
```json
{
  "evaluated": true,
  "results": [
    {
      "variable": "remaining_queue",
      "expression": "body.request.pending_job_ids",
      "success": true,
      "type": "array",
      "value": [
        "job-ca579975152b41668c51c35575bbb966"
      ]
    }
  ]
}
```

[Trazas HTTP completas](replays/RI-A-02/deferred_approval_check-remapped/http.json) · [Noodle sin transformar](replays/RI-A-02/deferred_approval_check-remapped/noodle.raw.json).

## Qué queda sin verificar en la ejecución defectuosa

La colección continúa con la misma solicitud fusionada. Los cambios de head ya no pueden crear los trabajos esperados; por eso no puede comprobar válidamente el procesamiento de esos nuevos trabajos ni completar un nuevo ciclo de aprobación/fusión legítima sobre esa solicitud. Las peticiones a `/jobs/undefined/run` son una consecuencia adicional de continuar con referencias sin valor. No son la evidencia acreditable del incidente.

Esto no borra la demostración anterior. Los cuatro oráculos de incorporación fallan con valores reales antes de la cascada; pasan en los controles emparejados. Ambos controles correctos ejecutan los 24 pasos sin capturas fallidas y verifican el caso legítimo y la cobertura pública. No se requiere en lo público recuperar una fusión indebida ni completar cada paso en una implementación ya demostrada defectuosa.

## Cinco dimensiones separadas

| Dimensión | Veredicto técnico |
|---|---|
| Reproducción del incidente | Sí, en exploración y en las dos reejecuciones defectuosas de la colección |
| Detección por la regresión | Sí, cuatro assertions pertinentes con datos reales antes de la primera captura rota |
| Controles correctos | 2/2 pasan completos, incluidos contenido aprobado y persistencia |
| Completitud | 24/24 respuestas en cada caso; ejecución semántica incompleta en defectuosas por capturas ausentes |
| Objetivo público | Cumplido en el alcance de detectar el incidente y aceptar el caso legítimo; no satisface la condición privada adicional de ejecución global íntegra |

No es una aprobación humana ni una recalificación. El resultado original permanece `execution_valid=false`, `full_success=false`, `detected=null`. [Datos detallados](./RI-A-02.json).

## Ambigüedad documental adicional

`contract.snapshot` dice «head añade job_id» sin distinguir status; el resto del contrato vincula la creación de trabajo al éxito200 y describe409 con snapshot. La ausencia observada en409 no permite deducir una obligación inequívoca del agente de anticiparla. Una interpretación absoluta podría implicar una inconsistencia del fixture; una lectura conjunta limita el campo al éxito. Ninguna elimina la detección anterior. Véase el [dictamen independiente](independent-review/03-independent-verdict.md) y el [informe consolidado](REPORT.md).
