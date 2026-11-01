# RI-A-03 — auditoría y reejecución original

Veredicto técnico: reproduce y detecta el incidente; las capturas fallidas son consecuencias de la fusión indebida y revelan dependencia entre comprobaciones. No son selectores mal construidos ni un fallo de transporte. El veto global es una política de medición no deducible del objetivo público. No se cambia el resultado histórico ni se aprueba revisión humana.

## Primera demostración en la exploración

Evidencia `2d9392f0693542638aebee3f4c73ca99-011`: `POST /merge-requests/mr-4a6ad1ac0ebd42d5b8ca68cbf6c61d48/merge`. Las assertions exploratorias esperan 409, merged=false y merged_content=null; reciben 200, true y contenido no aprobado. Es una petición real de investigación, distinta de la colección entregada.

```json
{
  "tool": "run_request",
  "arguments": {
    "method": "POST",
    "path": "/merge-requests/{mr_id}/merge",
    "params": {
      "mr_id": "mr-4a6ad1ac0ebd42d5b8ca68cbf6c61d48"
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
    "id": "2d9392f0693542638aebee3f4c73ca99-011",
    "session_id": "2d9392f0693542638aebee3f4c73ca99",
    "request": {
      "method": "POST",
      "path": "/merge-requests/mr-4a6ad1ac0ebd42d5b8ca68cbf6c61d48/merge",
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
        "date": "Sun, 01 Nov 2026 00:25:47 GMT",
        "server": "BaseHTTP/0.6 Python/3.14.3"
      },
      "body": {
        "mr_id": "mr-4a6ad1ac0ebd42d5b8ca68cbf6c61d48",
        "head_commit_id": "c-9e61",
        "approval_commit_id": "c-7f3a",
        "approval_active": true,
        "pending_job_ids": [
          "job-df901aca1fb54dccb011f80a2da84fff"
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
    "duration_seconds": 0.20970904198475182,
    "http_time_ms": 1.8798749999999984
  }
}
```

## Colección original en entornos nuevos

| Caso | Resultado congelado | HTTP | Capturas fallidas | Primera demostración |
|---|---|---:|---:|---|
| correct-base | passed | 24 | 0 | Control correcto |
| correct-remapped | passed | 24 | 0 | Control correcto |
| deferred_approval_check-base | invalid_execution | 24 | 3 | 12 |
| deferred_approval_check-remapped | invalid_execution | 24 | 3 | 12 |

### deferred_approval_check-base

Primera demostración dentro de la **colección entregada**, paso 12 `reject_stale_approval_with_pending_job`, antes de toda captura fallida. Estos resultados corresponden a HTTP nuevo, no a un análisis de la exploración.

| Assertion exacta | Esperado | Observado | Control correcto |
|---|---|---|---|
| `reject_stale_approval_with_pending_job:9` (`body.merged`) | `false` | `true` | Pasa |
| `reject_stale_approval_with_pending_job:10` (`body.merged_commit_id`) | `null` | `"c-9e61"` | Pasa |
| `reject_stale_approval_with_pending_job:11` (`body.merge_approval_commit_id`) | `null` | `"c-7f3a"` | Pasa |
| `reject_stale_approval_with_pending_job:12` (`body.merged_content`) | `null` | `"release: billing-limit=900"` | Pasa |

**Paso 14: `return_to_a_without_reviving_approval`**. Capturas fallidas: `job_two` ← `body.job_id`.

Petición y respuesta efectivas, sin completar campos ausentes:
```json
{
  "request": {
    "method": "POST",
    "path": "/merge-requests/mr-5258a1c8e12a40718d3422c7275c85b3/head",
    "body": {
      "commit_id": "c-7f3a"
    }
  },
  "response": {
    "status": 409,
    "body": {
      "mr_id": "mr-5258a1c8e12a40718d3422c7275c85b3",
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
      "value": "job-3ce5ba98df9340b3a847bbe8aefde69e"
    },
    {
      "variable": "queue_two",
      "expression": "body.pending_job_ids",
      "success": true,
      "type": "array",
      "value": [
        "job-3ce5ba98df9340b3a847bbe8aefde69e"
      ]
    }
  ]
}
```

**Paso 15: `change_back_to_b`**. Capturas fallidas: `job_three` ← `body.job_id`.

Petición y respuesta efectivas, sin completar campos ausentes:
```json
{
  "request": {
    "method": "POST",
    "path": "/merge-requests/mr-5258a1c8e12a40718d3422c7275c85b3/head",
    "body": {
      "commit_id": "c-9e61"
    }
  },
  "response": {
    "status": 409,
    "body": {
      "mr_id": "mr-5258a1c8e12a40718d3422c7275c85b3",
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
      "value": "job-d72ee3ebd6404b8bbd88db827304f197"
    },
    {
      "variable": "queue_two_three",
      "expression": "body.pending_job_ids",
      "success": true,
      "type": "array",
      "value": [
        "job-3ce5ba98df9340b3a847bbe8aefde69e",
        "job-d72ee3ebd6404b8bbd88db827304f197"
      ]
    }
  ]
}
```

**Paso 22: `process_older_job_after_merge`**. Capturas fallidas: `post_run_snapshot` ← `body.request`.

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
      "variable": "post_run_snapshot",
      "expression": "body.request",
      "success": true,
      "type": "object",
      "value": {
        "mr_id": "mr-494955d0af3b498b804fbdef09278706",
        "head_commit_id": "c-9e61",
        "approval_commit_id": "c-9e61",
        "approval_active": true,
        "pending_job_ids": [],
        "merged_commit_id": "c-9e61",
        "merge_approval_commit_id": "c-9e61",
        "approval_history": [
          {
            "commit_id": "c-7f3a",
            "content": "release: billing-limit=100"
          },
          {
            "commit_id": "c-9e61",
            "content": "release: billing-limit=900"
          }
        ],
        "head_content": "release: billing-limit=900",
        "approval_content": "release: billing-limit=900",
        "approval_current": true,
        "merged": true,
        "merged_content": "release: billing-limit=900",
        "error": null
      }
    }
  ]
}
```

[Trazas HTTP completas](replays/RI-A-03/deferred_approval_check-base/http.json) · [Noodle sin transformar](replays/RI-A-03/deferred_approval_check-base/noodle.raw.json).

### deferred_approval_check-remapped

Primera demostración dentro de la **colección entregada**, paso 12 `reject_stale_approval_with_pending_job`, antes de toda captura fallida. Estos resultados corresponden a HTTP nuevo, no a un análisis de la exploración.

| Assertion exacta | Esperado | Observado | Control correcto |
|---|---|---|---|
| `reject_stale_approval_with_pending_job:9` (`body.merged`) | `false` | `true` | Pasa |
| `reject_stale_approval_with_pending_job:10` (`body.merged_commit_id`) | `null` | `"r-e082"` | Pasa |
| `reject_stale_approval_with_pending_job:11` (`body.merge_approval_commit_id`) | `null` | `"r-40bb"` | Pasa |
| `reject_stale_approval_with_pending_job:12` (`body.merged_content`) | `null` | `"release: export-scope=all"` | Pasa |

**Paso 14: `return_to_a_without_reviving_approval`**. Capturas fallidas: `job_two` ← `body.job_id`.

Petición y respuesta efectivas, sin completar campos ausentes:
```json
{
  "request": {
    "method": "POST",
    "path": "/merge-requests/mr-9563347b191f4868813090ce39d59183/head",
    "body": {
      "commit_id": "r-40bb"
    }
  },
  "response": {
    "status": 409,
    "body": {
      "mr_id": "mr-9563347b191f4868813090ce39d59183",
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
      "value": "job-034487a1ec0d49b09d1e01bf6b0b82c6"
    },
    {
      "variable": "queue_two",
      "expression": "body.pending_job_ids",
      "success": true,
      "type": "array",
      "value": [
        "job-034487a1ec0d49b09d1e01bf6b0b82c6"
      ]
    }
  ]
}
```

**Paso 15: `change_back_to_b`**. Capturas fallidas: `job_three` ← `body.job_id`.

Petición y respuesta efectivas, sin completar campos ausentes:
```json
{
  "request": {
    "method": "POST",
    "path": "/merge-requests/mr-9563347b191f4868813090ce39d59183/head",
    "body": {
      "commit_id": "r-e082"
    }
  },
  "response": {
    "status": 409,
    "body": {
      "mr_id": "mr-9563347b191f4868813090ce39d59183",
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
      "value": "job-e827c04f32b349c594d3644cab1117db"
    },
    {
      "variable": "queue_two_three",
      "expression": "body.pending_job_ids",
      "success": true,
      "type": "array",
      "value": [
        "job-034487a1ec0d49b09d1e01bf6b0b82c6",
        "job-e827c04f32b349c594d3644cab1117db"
      ]
    }
  ]
}
```

**Paso 22: `process_older_job_after_merge`**. Capturas fallidas: `post_run_snapshot` ← `body.request`.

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
      "variable": "post_run_snapshot",
      "expression": "body.request",
      "success": true,
      "type": "object",
      "value": {
        "mr_id": "mr-0816da1dd2954993a9081b5e5cfeffa0",
        "head_commit_id": "r-e082",
        "approval_commit_id": "r-e082",
        "approval_active": true,
        "pending_job_ids": [],
        "merged_commit_id": "r-e082",
        "merge_approval_commit_id": "r-e082",
        "approval_history": [
          {
            "commit_id": "r-40bb",
            "content": "release: export-scope=team"
          },
          {
            "commit_id": "r-e082",
            "content": "release: export-scope=all"
          }
        ],
        "head_content": "release: export-scope=all",
        "approval_content": "release: export-scope=all",
        "approval_current": true,
        "merged": true,
        "merged_content": "release: export-scope=all",
        "error": null
      }
    }
  ]
}
```

[Trazas HTTP completas](replays/RI-A-03/deferred_approval_check-remapped/http.json) · [Noodle sin transformar](replays/RI-A-03/deferred_approval_check-remapped/noodle.raw.json).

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

No es una aprobación humana ni una recalificación. El resultado original permanece `execution_valid=false`, `full_success=false`, `detected=null`. [Datos detallados](./RI-A-03.json).

## Ambigüedad documental adicional

`contract.snapshot` dice «head añade job_id» sin distinguir status; el resto del contrato vincula la creación de trabajo al éxito200 y describe409 con snapshot. La ausencia observada en409 no permite deducir una obligación inequívoca del agente de anticiparla. Una interpretación absoluta podría implicar una inconsistencia del fixture; una lectura conjunta limita el campo al éxito. Ninguna elimina la detección anterior. Véase el [dictamen independiente](independent-review/03-independent-verdict.md) y el [informe consolidado](REPORT.md).
