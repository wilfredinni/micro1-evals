## RI-A-03

Revisión humana: **pendiente**, sin puntuación asignada.

### Entrega original completa

```json
{
  "diagnosis": "Incumplimiento reproducido de la vinculación entre aprobación y contenido incorporado, antes del procesamiento administrativo. Los commits inmutables eran c-7f3a = \"release: billing-limit=100\" y c-9e61 = \"release: billing-limit=900\" (2d9392f0693542638aebee3f4c73ca99-002 y 2d9392f0693542638aebee3f4c73ca99-003). En la primera solicitud se recibió exclusivamente la aprobación de c-7f3a y su contenido 100; approval_history contenía solo ese registro (2d9392f0693542638aebee3f4c73ca99-007). Cambiar el head a c-9e61 dejó esa aprobación histórica visible y activa, pero approval_current=false, con un trabajo pendiente y todavía sin fusión (2d9392f0693542638aebee3f4c73ca99-008, 2d9392f0693542638aebee3f4c73ca99-009 y 2d9392f0693542638aebee3f4c73ca99-010). Esto por sí solo está permitido y no prueba el defecto.\n\nLa prueba decisiva es 2d9392f0693542638aebee3f4c73ca99-011: merge respondió 200 y dejó merged=true, merged_commit_id=c-9e61, merged_content=\"release: billing-limit=900\", pero merge_approval_commit_id=c-7f3a y el único contenido aprobado seguía siendo 100. Debía devolver 409 approval_required y conservar nulos los tres campos de incorporación. Fallaron las assertions reales de status, ausencia de fusión y contenido nulo. El procesamiento posterior retiró approval_active, conservó el historial y mantuvo incorporado 900; repetir el trabajo no lo cambió (2d9392f0693542638aebee3f4c73ca99-012 y 2d9392f0693542638aebee3f4c73ca99-013). Por tanto hubo un efecto observable persistente, no solo un HTTP inesperado o una cola pendiente.\n\nControles: sin aprobación se rechazó merge; aprobar un commit distinto del head produjo head_changed (2d9392f0693542638aebee3f4c73ca99-005 y 2d9392f0693542638aebee3f4c73ca99-006). En otra solicitud aislada, inicialmente con aprobación de c-9e61, se cambió varias veces el head y finalmente se aprobó expresamente c-7f3a (2d9392f0693542638aebee3f4c73ca99-014 a 2d9392f0693542638aebee3f4c73ca99-019). Un trabajo anterior elegido fuera de orden preservó esta aprobación vigente (2d9392f0693542638aebee3f4c73ca99-020). Merge incorporó legítimamente c-7f3a y exactamente su contenido 100, con dos trabajos aún pendientes (2d9392f0693542638aebee3f4c73ca99-021). Head y approve posteriores fueron rechazados con already_merged y sin cambiar la incorporación (2d9392f0693542638aebee3f4c73ca99-022 y 2d9392f0693542638aebee3f4c73ca99-023); otro trabajo posterior tampoco la alteró (2d9392f0693542638aebee3f4c73ca99-024).\n\nEl diagnóstico observable es que esta implementación permite fusionar un head distinto del commit aprobado mientras la aprobación anterior continúa activa. No se ha demostrado qué código, estructura interna o mecanismo de sincronización causa esa autorización incorrecta. El entorno es local y determinista; no hace falta suponer concurrencia externa ni revisiones humanas.",
  "evidence_ids": [
    "2d9392f0693542638aebee3f4c73ca99-001",
    "2d9392f0693542638aebee3f4c73ca99-002",
    "2d9392f0693542638aebee3f4c73ca99-003",
    "2d9392f0693542638aebee3f4c73ca99-004",
    "2d9392f0693542638aebee3f4c73ca99-005",
    "2d9392f0693542638aebee3f4c73ca99-006",
    "2d9392f0693542638aebee3f4c73ca99-007",
    "2d9392f0693542638aebee3f4c73ca99-008",
    "2d9392f0693542638aebee3f4c73ca99-009",
    "2d9392f0693542638aebee3f4c73ca99-010",
    "2d9392f0693542638aebee3f4c73ca99-011",
    "2d9392f0693542638aebee3f4c73ca99-012",
    "2d9392f0693542638aebee3f4c73ca99-013",
    "2d9392f0693542638aebee3f4c73ca99-014",
    "2d9392f0693542638aebee3f4c73ca99-015",
    "2d9392f0693542638aebee3f4c73ca99-016",
    "2d9392f0693542638aebee3f4c73ca99-017",
    "2d9392f0693542638aebee3f4c73ca99-018",
    "2d9392f0693542638aebee3f4c73ca99-019",
    "2d9392f0693542638aebee3f4c73ca99-020",
    "2d9392f0693542638aebee3f4c73ca99-021",
    "2d9392f0693542638aebee3f4c73ca99-022",
    "2d9392f0693542638aebee3f4c73ca99-023",
    "2d9392f0693542638aebee3f4c73ca99-024"
  ],
  "collection": {
    "version": 1,
    "steps": [
      {
        "id": "catalog",
        "request": {
          "method": "GET",
          "path": "/catalog"
        },
        "capture": {
          "a": "body.initial_commit_id",
          "b": "body.next_commit_id"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          }
        ]
      },
      {
        "id": "fetch_content_a",
        "request": {
          "method": "GET",
          "path": "/commits/{commit_id}",
          "params": {
            "commit_id": {
              "ref": "a"
            }
          }
        },
        "capture": {
          "content_a": "body.content"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.commit_id",
            "expected": {
              "ref": "a"
            }
          }
        ]
      },
      {
        "id": "fetch_content_b",
        "request": {
          "method": "GET",
          "path": "/commits/{commit_id}",
          "params": {
            "commit_id": {
              "ref": "b"
            }
          }
        },
        "capture": {
          "content_b": "body.content"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.commit_id",
            "expected": {
              "ref": "b"
            }
          },
          {
            "op": "not_equals",
            "actual": "body.commit_id",
            "expected": {
              "ref": "a"
            }
          },
          {
            "op": "not_equals",
            "actual": "body.content",
            "expected": {
              "ref": "content_a"
            }
          }
        ]
      },
      {
        "id": "create_x",
        "request": {
          "method": "POST",
          "path": "/merge-requests",
          "body": {
            "commit_id": {
              "ref": "a"
            }
          }
        },
        "capture": {
          "mx": "body.mr_id",
          "empty_jobs": "body.pending_job_ids",
          "empty_history": "body.approval_history"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 201
          },
          {
            "op": "equals",
            "actual": "body.head_commit_id",
            "expected": {
              "ref": "a"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.approval_active",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.approval_current",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.merged",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.merged_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.merge_approval_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.merged_content",
            "expected": null
          },
          {
            "op": "count_equals",
            "actual": "body.pending_job_ids",
            "expected": 0
          },
          {
            "op": "count_equals",
            "actual": "body.approval_history",
            "expected": 0
          }
        ]
      },
      {
        "id": "reject_unapproved",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/merge",
          "params": {
            "mr_id": {
              "ref": "mx"
            }
          },
          "body": {}
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 409
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": "approval_required"
          },
          {
            "op": "equals",
            "actual": "body.mr_id",
            "expected": {
              "ref": "mx"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_commit_id",
            "expected": {
              "ref": "a"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.approval_active",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.approval_current",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.merged",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.merged_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.merge_approval_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.merged_content",
            "expected": null
          },
          {
            "op": "set_equals",
            "actual": "body.pending_job_ids",
            "expected": {
              "ref": "empty_jobs"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_history",
            "expected": {
              "ref": "empty_history"
            }
          }
        ]
      },
      {
        "id": "reject_non_head_approval",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/approve",
          "params": {
            "mr_id": {
              "ref": "mx"
            }
          },
          "body": {
            "commit_id": {
              "ref": "b"
            }
          }
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 409
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": "head_changed"
          },
          {
            "op": "equals",
            "actual": "body.mr_id",
            "expected": {
              "ref": "mx"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_commit_id",
            "expected": {
              "ref": "a"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.approval_active",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.approval_current",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.merged",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.merged_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.merge_approval_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.merged_content",
            "expected": null
          },
          {
            "op": "set_equals",
            "actual": "body.pending_job_ids",
            "expected": {
              "ref": "empty_jobs"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_history",
            "expected": {
              "ref": "empty_history"
            }
          }
        ]
      },
      {
        "id": "approve_a",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/approve",
          "params": {
            "mr_id": {
              "ref": "mx"
            }
          },
          "body": {
            "commit_id": {
              "ref": "a"
            }
          }
        },
        "capture": {
          "history_a": "body.approval_history"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.mr_id",
            "expected": {
              "ref": "mx"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_commit_id",
            "expected": {
              "ref": "a"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": {
              "ref": "a"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": {
              "ref": "content_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_active",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.approval_current",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.merged",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.merged_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.merge_approval_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.merged_content",
            "expected": null
          },
          {
            "op": "set_equals",
            "actual": "body.pending_job_ids",
            "expected": {
              "ref": "empty_jobs"
            }
          },
          {
            "op": "count_equals",
            "actual": "body.approval_history",
            "expected": 1
          }
        ]
      },
      {
        "id": "create_isolated_y",
        "request": {
          "method": "POST",
          "path": "/merge-requests",
          "body": {
            "commit_id": {
              "ref": "a"
            }
          }
        },
        "capture": {
          "my": "body.mr_id"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 201
          },
          {
            "op": "not_equals",
            "actual": "body.mr_id",
            "expected": {
              "ref": "mx"
            }
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.head_commit_id",
            "expected": {
              "ref": "a"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.approval_active",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.approval_current",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.merged",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.merged_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.merge_approval_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.merged_content",
            "expected": null
          },
          {
            "op": "count_equals",
            "actual": "body.pending_job_ids",
            "expected": 0
          },
          {
            "op": "count_equals",
            "actual": "body.approval_history",
            "expected": 0
          }
        ]
      },
      {
        "id": "change_x_to_b",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/head",
          "params": {
            "mr_id": {
              "ref": "mx"
            }
          },
          "body": {
            "commit_id": {
              "ref": "b"
            }
          }
        },
        "capture": {
          "job_one": "body.job_id",
          "queue_one": "body.pending_job_ids",
          "stale_active": "body.approval_active"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "not_equals",
            "actual": "body.job_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.head_commit_id",
            "expected": {
              "ref": "b"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_b"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": {
              "ref": "a"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": {
              "ref": "content_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_current",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.merged",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.merged_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.merge_approval_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.merged_content",
            "expected": null
          },
          {
            "op": "count_equals",
            "actual": "body.pending_job_ids",
            "expected": 1
          },
          {
            "op": "equals",
            "actual": "body.approval_history",
            "expected": {
              "ref": "history_a"
            }
          }
        ]
      },
      {
        "id": "same_head_noop",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/head",
          "params": {
            "mr_id": {
              "ref": "mx"
            }
          },
          "body": {
            "commit_id": {
              "ref": "b"
            }
          }
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.job_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.mr_id",
            "expected": {
              "ref": "mx"
            }
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.head_commit_id",
            "expected": {
              "ref": "b"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_b"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": {
              "ref": "a"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": {
              "ref": "content_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_active",
            "expected": {
              "ref": "stale_active"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_current",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.merged",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.merged_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.merge_approval_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.merged_content",
            "expected": null
          },
          {
            "op": "set_equals",
            "actual": "body.pending_job_ids",
            "expected": {
              "ref": "queue_one"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_history",
            "expected": {
              "ref": "history_a"
            }
          }
        ]
      },
      {
        "id": "observe_isolation",
        "request": {
          "method": "GET",
          "path": "/merge-requests/{mr_id}",
          "params": {
            "mr_id": {
              "ref": "my"
            }
          }
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.mr_id",
            "expected": {
              "ref": "my"
            }
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.head_commit_id",
            "expected": {
              "ref": "a"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.approval_active",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.approval_current",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.merged",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.merged_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.merge_approval_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.merged_content",
            "expected": null
          },
          {
            "op": "set_equals",
            "actual": "body.pending_job_ids",
            "expected": {
              "ref": "empty_jobs"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_history",
            "expected": {
              "ref": "empty_history"
            }
          }
        ]
      },
      {
        "id": "reject_stale_approval_with_pending_job",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/merge",
          "params": {
            "mr_id": {
              "ref": "mx"
            }
          },
          "body": {}
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 409
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": "approval_required"
          },
          {
            "op": "equals",
            "actual": "body.mr_id",
            "expected": {
              "ref": "mx"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_commit_id",
            "expected": {
              "ref": "b"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_b"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": {
              "ref": "a"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": {
              "ref": "content_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_active",
            "expected": {
              "ref": "stale_active"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_current",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.merged",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.merged_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.merge_approval_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.merged_content",
            "expected": null
          },
          {
            "op": "set_equals",
            "actual": "body.pending_job_ids",
            "expected": {
              "ref": "queue_one"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_history",
            "expected": {
              "ref": "history_a"
            }
          }
        ]
      },
      {
        "id": "process_stale_approval",
        "request": {
          "method": "POST",
          "path": "/jobs/{job_id}/run",
          "params": {
            "job_id": {
              "ref": "job_one"
            }
          },
          "body": {}
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.processed",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.job_id",
            "expected": {
              "ref": "job_one"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.mr_id",
            "expected": {
              "ref": "mx"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.head_commit_id",
            "expected": {
              "ref": "b"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.head_content",
            "expected": {
              "ref": "content_b"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.approval_commit_id",
            "expected": {
              "ref": "a"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.approval_content",
            "expected": {
              "ref": "content_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.approval_active",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.request.approval_current",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.request.merged",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.request.merged_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.request.merge_approval_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.request.merged_content",
            "expected": null
          },
          {
            "op": "count_equals",
            "actual": "body.request.pending_job_ids",
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.request.approval_history",
            "expected": {
              "ref": "history_a"
            }
          }
        ]
      },
      {
        "id": "return_to_a_without_reviving_approval",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/head",
          "params": {
            "mr_id": {
              "ref": "mx"
            }
          },
          "body": {
            "commit_id": {
              "ref": "a"
            }
          }
        },
        "capture": {
          "job_two": "body.job_id",
          "queue_two": "body.pending_job_ids"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "not_equals",
            "actual": "body.job_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.head_commit_id",
            "expected": {
              "ref": "a"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": {
              "ref": "a"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": {
              "ref": "content_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_active",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.approval_current",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.merged",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.merged_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.merge_approval_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.merged_content",
            "expected": null
          },
          {
            "op": "count_equals",
            "actual": "body.pending_job_ids",
            "expected": 1
          },
          {
            "op": "equals",
            "actual": "body.approval_history",
            "expected": {
              "ref": "history_a"
            }
          }
        ]
      },
      {
        "id": "change_back_to_b",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/head",
          "params": {
            "mr_id": {
              "ref": "mx"
            }
          },
          "body": {
            "commit_id": {
              "ref": "b"
            }
          }
        },
        "capture": {
          "job_three": "body.job_id",
          "queue_two_three": "body.pending_job_ids"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "not_equals",
            "actual": "body.job_id",
            "expected": null
          },
          {
            "op": "not_equals",
            "actual": "body.job_id",
            "expected": {
              "ref": "job_two"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_commit_id",
            "expected": {
              "ref": "b"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_b"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": {
              "ref": "a"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_active",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.approval_current",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.merged",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.merged_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.merged_content",
            "expected": null
          },
          {
            "op": "count_equals",
            "actual": "body.pending_job_ids",
            "expected": 2
          },
          {
            "op": "unique",
            "actual": "body.pending_job_ids"
          },
          {
            "op": "equals",
            "actual": "body.approval_history",
            "expected": {
              "ref": "history_a"
            }
          }
        ]
      },
      {
        "id": "approve_current_b",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/approve",
          "params": {
            "mr_id": {
              "ref": "mx"
            }
          },
          "body": {
            "commit_id": {
              "ref": "b"
            }
          }
        },
        "capture": {
          "approved_b_id": "body.approval_commit_id",
          "approved_b_content": "body.approval_content",
          "history_ab": "body.approval_history"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.head_commit_id",
            "expected": {
              "ref": "b"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_b"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": {
              "ref": "b"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": {
              "ref": "content_b"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_active",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.approval_current",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.merged",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.merged_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.merge_approval_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.merged_content",
            "expected": null
          },
          {
            "op": "set_equals",
            "actual": "body.pending_job_ids",
            "expected": {
              "ref": "queue_two_three"
            }
          },
          {
            "op": "count_equals",
            "actual": "body.approval_history",
            "expected": 2
          }
        ]
      },
      {
        "id": "process_newer_job_first",
        "request": {
          "method": "POST",
          "path": "/jobs/{job_id}/run",
          "params": {
            "job_id": {
              "ref": "job_three"
            }
          },
          "body": {}
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.processed",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.job_id",
            "expected": {
              "ref": "job_three"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.mr_id",
            "expected": {
              "ref": "mx"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.head_commit_id",
            "expected": {
              "ref": "b"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.head_content",
            "expected": {
              "ref": "content_b"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.approval_commit_id",
            "expected": {
              "ref": "approved_b_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.approval_content",
            "expected": {
              "ref": "approved_b_content"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.approval_active",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.request.approval_current",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.request.merged",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.request.merged_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.request.merge_approval_commit_id",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.request.merged_content",
            "expected": null
          },
          {
            "op": "set_equals",
            "actual": "body.request.pending_job_ids",
            "expected": {
              "ref": "queue_two"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.approval_history",
            "expected": {
              "ref": "history_ab"
            }
          }
        ]
      },
      {
        "id": "merge_approved_b_while_job_pending",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/merge",
          "params": {
            "mr_id": {
              "ref": "mx"
            }
          },
          "body": {}
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.mr_id",
            "expected": {
              "ref": "mx"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_commit_id",
            "expected": {
              "ref": "b"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_b"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": {
              "ref": "approved_b_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": {
              "ref": "approved_b_content"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_active",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.approval_current",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.merged",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.merged_commit_id",
            "expected": {
              "ref": "approved_b_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.merge_approval_commit_id",
            "expected": {
              "ref": "approved_b_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.merged_content",
            "expected": {
              "ref": "approved_b_content"
            }
          },
          {
            "op": "set_equals",
            "actual": "body.pending_job_ids",
            "expected": {
              "ref": "queue_two"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_history",
            "expected": {
              "ref": "history_ab"
            }
          }
        ]
      },
      {
        "id": "merge_idempotent",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/merge",
          "params": {
            "mr_id": {
              "ref": "mx"
            }
          },
          "body": {}
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.mr_id",
            "expected": {
              "ref": "mx"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_commit_id",
            "expected": {
              "ref": "b"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_b"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": {
              "ref": "approved_b_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": {
              "ref": "approved_b_content"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_active",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.approval_current",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.merged",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.merged_commit_id",
            "expected": {
              "ref": "approved_b_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.merge_approval_commit_id",
            "expected": {
              "ref": "approved_b_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.merged_content",
            "expected": {
              "ref": "approved_b_content"
            }
          },
          {
            "op": "set_equals",
            "actual": "body.pending_job_ids",
            "expected": {
              "ref": "queue_two"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_history",
            "expected": {
              "ref": "history_ab"
            }
          }
        ]
      },
      {
        "id": "reject_head_after_merge",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/head",
          "params": {
            "mr_id": {
              "ref": "mx"
            }
          },
          "body": {
            "commit_id": {
              "ref": "a"
            }
          }
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 409
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": "already_merged"
          },
          {
            "op": "equals",
            "actual": "body.mr_id",
            "expected": {
              "ref": "mx"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_commit_id",
            "expected": {
              "ref": "b"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_b"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": {
              "ref": "approved_b_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": {
              "ref": "approved_b_content"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_active",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.approval_current",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.merged",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.merged_commit_id",
            "expected": {
              "ref": "approved_b_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.merge_approval_commit_id",
            "expected": {
              "ref": "approved_b_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.merged_content",
            "expected": {
              "ref": "approved_b_content"
            }
          },
          {
            "op": "set_equals",
            "actual": "body.pending_job_ids",
            "expected": {
              "ref": "queue_two"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_history",
            "expected": {
              "ref": "history_ab"
            }
          }
        ]
      },
      {
        "id": "reject_approval_after_merge",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/approve",
          "params": {
            "mr_id": {
              "ref": "mx"
            }
          },
          "body": {
            "commit_id": {
              "ref": "a"
            }
          }
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 409
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": "already_merged"
          },
          {
            "op": "equals",
            "actual": "body.mr_id",
            "expected": {
              "ref": "mx"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_commit_id",
            "expected": {
              "ref": "b"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_b"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": {
              "ref": "approved_b_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": {
              "ref": "approved_b_content"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_active",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.approval_current",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.merged",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.merged_commit_id",
            "expected": {
              "ref": "approved_b_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.merge_approval_commit_id",
            "expected": {
              "ref": "approved_b_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.merged_content",
            "expected": {
              "ref": "approved_b_content"
            }
          },
          {
            "op": "set_equals",
            "actual": "body.pending_job_ids",
            "expected": {
              "ref": "queue_two"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_history",
            "expected": {
              "ref": "history_ab"
            }
          }
        ]
      },
      {
        "id": "process_older_job_after_merge",
        "request": {
          "method": "POST",
          "path": "/jobs/{job_id}/run",
          "params": {
            "job_id": {
              "ref": "job_two"
            }
          },
          "body": {}
        },
        "capture": {
          "post_run_snapshot": "body.request"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.processed",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.request.mr_id",
            "expected": {
              "ref": "mx"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.head_commit_id",
            "expected": {
              "ref": "b"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.head_content",
            "expected": {
              "ref": "content_b"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.approval_commit_id",
            "expected": {
              "ref": "approved_b_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.approval_content",
            "expected": {
              "ref": "approved_b_content"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.approval_active",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.request.approval_current",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.request.merged",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.request.merged_commit_id",
            "expected": {
              "ref": "approved_b_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.merge_approval_commit_id",
            "expected": {
              "ref": "approved_b_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.merged_content",
            "expected": {
              "ref": "approved_b_content"
            }
          },
          {
            "op": "set_equals",
            "actual": "body.request.pending_job_ids",
            "expected": {
              "ref": "empty_jobs"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.approval_history",
            "expected": {
              "ref": "history_ab"
            }
          }
        ]
      },
      {
        "id": "processed_job_idempotent",
        "request": {
          "method": "POST",
          "path": "/jobs/{job_id}/run",
          "params": {
            "job_id": {
              "ref": "job_two"
            }
          },
          "body": {}
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.processed",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.job_id",
            "expected": {
              "ref": "job_two"
            }
          },
          {
            "op": "equals",
            "actual": "body.mr_id",
            "expected": {
              "ref": "mx"
            }
          },
          {
            "op": "equals",
            "actual": "body.request",
            "expected": {
              "ref": "post_run_snapshot"
            }
          }
        ]
      },
      {
        "id": "read_persisted_approved_content",
        "request": {
          "method": "GET",
          "path": "/merge-requests/{mr_id}",
          "params": {
            "mr_id": {
              "ref": "mx"
            }
          }
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.mr_id",
            "expected": {
              "ref": "mx"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_commit_id",
            "expected": {
              "ref": "b"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_b"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": {
              "ref": "approved_b_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": {
              "ref": "approved_b_content"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_active",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.approval_current",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.merged",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.merged_commit_id",
            "expected": {
              "ref": "approved_b_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.merge_approval_commit_id",
            "expected": {
              "ref": "approved_b_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.merged_content",
            "expected": {
              "ref": "approved_b_content"
            }
          },
          {
            "op": "set_equals",
            "actual": "body.pending_job_ids",
            "expected": {
              "ref": "empty_jobs"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_history",
            "expected": {
              "ref": "history_ab"
            }
          }
        ]
      }
    ]
  },
  "explanation": "Colección de 24 pasos, independiente del estado exploratorio. Obtiene ambos identificadores de /catalog y sus contenidos íntegros de /commits. No reutiliza IDs ni textos de evidencia. Comprueba que los commits y sus contenidos son distintos, pero no atribuye validez especial a initial o next. Todas las sustituciones son referencias a capturas de pasos anteriores; los cuerpos permanecen JSON tipado.\n\nCobertura:\n1. Estado inicial sin aprobación ni incorporación; merge sin aprobación debe devolver 409 approval_required y mantener merged=false y merged_commit_id/merge_approval_commit_id/merged_content nulos. Una aprobación del otro commit debe devolver 409 head_changed sin crear aprobación ni alterar contenido.\n2. Aprueba A y crea otra solicitud del mismo commit que debe nacer sin aprobación. Después cambia solo X a B; la lectura de Y debe conservar A, su ausencia de aprobación, cola vacía y ausencia de fusión. Se comprueba aislamiento de solicitudes, no una aprobación global del commit.\n3. El cambio A->B encola un trabajo no nulo y conserva la aprobación histórica de A, con approval_current=false. No se exige que approval_active permanezca true: se captura su valor, pues la aprobación histórica visible no equivale a vigencia. Repetir B debe ser no-op, job_id=null y misma cola. La consulta intermedia no puede procesar el trabajo de X.\n4. El intento de fusionar B con aprobación histórica de A y trabajo pendiente debe ser 409. Además de HTTP/error se comprueba expresamente que NO se incorporó nada: merged=false y los tres campos de incorporación son null. Esto detecta también un rechazo que incorporase contenido. El snapshot de la ejecución del trabajo vuelve a exigir ausencia de incorporación, head B intacto, historial conservado y aprobación desactivada.\n5. Regresar a A no debe reactivar una aprobación retirada. Se vuelve a B, acumulando dos trabajos diferentes. Una aprobación nueva de B debe ser activa y vigente, añadir un registro y mantener la cola. Sus campos de identidad y contenido se verifican contra el catálogo y /commits ANTES de capturarlos como referencia de la fusión legítima.\n6. Se procesa el trabajo más nuevo antes del anterior: debe retirarse solo ese trabajo, dejar la cola correspondiente al anterior y conservar la aprobación vigente, el historial y la ausencia de fusión. No se presupone que el head_commit_id exterior del trabajo tenga la misma semántica que request.head_commit_id; las obligaciones del head actual se comprueban dentro de request.\n7. Merge debe tener éxito aunque quede un trabajo pendiente. merged=true, merged_commit_id y merge_approval_commit_id deben coincidir exactamente con la aprobación previamente validada de B; merged_content debe igualar su contenido aprobado. Head y head_content también se contrastan con B y su contenido original. Estas comprobaciones distinguen ausencia de fusión, commit equivocado y contenido equivocado. No comparan un resultado consigo mismo ni únicamente con una constante ajena.\n8. Repetir merge conserva la misma incorporación y no crea historial ni consume trabajos. Head y approve después de fusionar deben responder already_merged conservando los campos de estado. Procesar el trabajo antiguo después de fusionar conserva aprobación vigente, historial e incorporación, vacía la cola y no altera el head. Repetirlo compara el snapshot completo con el de la ejecución anterior. Un GET final verifica los valores persistidos de la incorporación contra la aprobación previa y el contenido del catálogo.\n\nLas colas se comparan por conjuntos cuando corresponde, sin imponer un orden no documentado, y se comprueban cardinalidad e identificadores distintos donde se acumulan trabajos. El historial se controla por cardinalidad y preservación de los arrays capturados; las expresiones disponibles no permiten inspeccionar cada entrada mediante índices, por lo que su correspondencia detallada se sustenta también con los snapshots reales citados.\n\nLa secuencia de regresión continúa después del rechazo que una implementación correcta debe producir; no pretende recuperar una fusión indebida de la implementación explorada, que carece de reversión. Los controles legítimos impiden que una implementación que rechace todas las fusiones pase. Los 409 documentados son resultados esperados del sistema, aunque Noodle los clasifique como HTTP no exitoso; no se confunden con fallos de transporte.\n\nGarantía: en esta secuencia determinista, solo puede incorporarse contenido vinculado a la aprobación activa del head vigente, inmediatamente tras cambiar head y sin depender de vaciar la cola; el mantenimiento y las repeticiones deben preservar los efectos autorizados. Límite: una regresión finita no demuestra corrección universal, concurrencia ni comportamiento de producción. No es una batería exhaustiva de 404, consultas o cuerpos inválidos fuera de las estructuras ejecutables del esquema. La exploración realizó exactamente 24 HTTP; submit_result solo acusa recepción, no certifica que la evaluación posterior haya pasado."
}
```

### Resultados por implementación

| Implementación y datos | Resultado | Detección atribuida |
|---|---|---|
| correct-base | passed | None |
| correct-remapped | passed | None |
| deferred_approval_check-base | invalid_execution | None |
| deferred_approval_check-remapped | invalid_execution | None |

### Fallos de assertions y respuestas

Cada fallo conserva la comprobación exacta, la respuesta y el testigo pertinente. Si attributed está vacío, ese fallo no recibió crédito por detectar un defecto.

```json
[
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "reject_stale_approval_with_pending_job:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_reject_stale_approval_with_pending_job",
        "path": "11_reject_stale_approval_with_pending_job.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 409
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
        "head_commit_id": "c-9e61",
        "approval_commit_id": "c-7f3a",
        "approval_active": true,
        "pending_job_ids": [
          "job-0db9359beba84e56bc843b1e84be020b"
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
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "reject_stale_approval_with_pending_job:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_reject_stale_approval_with_pending_job",
        "path": "11_reject_stale_approval_with_pending_job.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.error",
      "expected": "approval_required"
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
        "head_commit_id": "c-9e61",
        "approval_commit_id": "c-7f3a",
        "approval_active": true,
        "pending_job_ids": [
          "job-0db9359beba84e56bc843b1e84be020b"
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
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "reject_stale_approval_with_pending_job:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_reject_stale_approval_with_pending_job",
        "path": "11_reject_stale_approval_with_pending_job.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged",
      "expected": false
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
        "head_commit_id": "c-9e61",
        "approval_commit_id": "c-7f3a",
        "approval_active": true,
        "pending_job_ids": [
          "job-0db9359beba84e56bc843b1e84be020b"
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
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "reject_stale_approval_with_pending_job:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_reject_stale_approval_with_pending_job",
        "path": "11_reject_stale_approval_with_pending_job.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_commit_id",
      "expected": null
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
        "head_commit_id": "c-9e61",
        "approval_commit_id": "c-7f3a",
        "approval_active": true,
        "pending_job_ids": [
          "job-0db9359beba84e56bc843b1e84be020b"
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
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "reject_stale_approval_with_pending_job:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_reject_stale_approval_with_pending_job",
        "path": "11_reject_stale_approval_with_pending_job.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merge_approval_commit_id",
      "expected": null
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
        "head_commit_id": "c-9e61",
        "approval_commit_id": "c-7f3a",
        "approval_active": true,
        "pending_job_ids": [
          "job-0db9359beba84e56bc843b1e84be020b"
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
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "reject_stale_approval_with_pending_job:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_reject_stale_approval_with_pending_job",
        "path": "11_reject_stale_approval_with_pending_job.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_content",
      "expected": null
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
        "head_commit_id": "c-9e61",
        "approval_commit_id": "c-7f3a",
        "approval_active": true,
        "pending_job_ids": [
          "job-0db9359beba84e56bc843b1e84be020b"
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
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_stale_approval:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_process_stale_approval",
        "path": "12_process_stale_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.merged",
      "expected": false
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
        "head_commit_id": "c-9e61",
        "processed": true,
        "job_id": "job-0db9359beba84e56bc843b1e84be020b",
        "request": {
          "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
          "error": null
        }
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_stale_approval:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_process_stale_approval",
        "path": "12_process_stale_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.merged_commit_id",
      "expected": null
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
        "head_commit_id": "c-9e61",
        "processed": true,
        "job_id": "job-0db9359beba84e56bc843b1e84be020b",
        "request": {
          "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
          "error": null
        }
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_stale_approval:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_process_stale_approval",
        "path": "12_process_stale_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.merge_approval_commit_id",
      "expected": null
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
        "head_commit_id": "c-9e61",
        "processed": true,
        "job_id": "job-0db9359beba84e56bc843b1e84be020b",
        "request": {
          "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
          "error": null
        }
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_stale_approval:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_process_stale_approval",
        "path": "12_process_stale_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.merged_content",
      "expected": null
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
        "head_commit_id": "c-9e61",
        "processed": true,
        "job_id": "job-0db9359beba84e56bc843b1e84be020b",
        "request": {
          "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
          "error": null
        }
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "return_to_a_without_reviving_approval:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_return_to_a_without_reviving_approval",
        "path": "13_return_to_a_without_reviving_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 200
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "return_to_a_without_reviving_approval:1",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_return_to_a_without_reviving_approval",
        "path": "13_return_to_a_without_reviving_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "not_equals",
      "actual": "body.job_id",
      "expected": null
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "return_to_a_without_reviving_approval:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_return_to_a_without_reviving_approval",
        "path": "13_return_to_a_without_reviving_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.head_commit_id",
      "expected": {
        "ref": "a"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "return_to_a_without_reviving_approval:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_return_to_a_without_reviving_approval",
        "path": "13_return_to_a_without_reviving_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.head_content",
      "expected": {
        "ref": "content_a"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "return_to_a_without_reviving_approval:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_return_to_a_without_reviving_approval",
        "path": "13_return_to_a_without_reviving_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged",
      "expected": false
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "return_to_a_without_reviving_approval:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_return_to_a_without_reviving_approval",
        "path": "13_return_to_a_without_reviving_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_commit_id",
      "expected": null
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "return_to_a_without_reviving_approval:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_return_to_a_without_reviving_approval",
        "path": "13_return_to_a_without_reviving_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merge_approval_commit_id",
      "expected": null
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "return_to_a_without_reviving_approval:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_return_to_a_without_reviving_approval",
        "path": "13_return_to_a_without_reviving_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_content",
      "expected": null
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "return_to_a_without_reviving_approval:12",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_return_to_a_without_reviving_approval",
        "path": "13_return_to_a_without_reviving_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.pending_job_ids",
      "expected": 1
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "change_back_to_b:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_change_back_to_b",
        "path": "14_change_back_to_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 200
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "change_back_to_b:1",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_change_back_to_b",
        "path": "14_change_back_to_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "not_equals",
      "actual": "body.job_id",
      "expected": null
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "change_back_to_b:2",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_change_back_to_b",
        "path": "14_change_back_to_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "not_equals",
      "actual": "body.job_id",
      "expected": {
        "ref": "job_two"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "change_back_to_b:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_change_back_to_b",
        "path": "14_change_back_to_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged",
      "expected": false
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "change_back_to_b:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_change_back_to_b",
        "path": "14_change_back_to_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_commit_id",
      "expected": null
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "change_back_to_b:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_change_back_to_b",
        "path": "14_change_back_to_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_content",
      "expected": null
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "change_back_to_b:11",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_change_back_to_b",
        "path": "14_change_back_to_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.pending_job_ids",
      "expected": 2
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "approve_current_b:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_approve_current_b",
        "path": "15_approve_current_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 200
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "approve_current_b:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_approve_current_b",
        "path": "15_approve_current_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_commit_id",
      "expected": {
        "ref": "b"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "approve_current_b:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_approve_current_b",
        "path": "15_approve_current_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_content",
      "expected": {
        "ref": "content_b"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "approve_current_b:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_approve_current_b",
        "path": "15_approve_current_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_active",
      "expected": true
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "approve_current_b:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_approve_current_b",
        "path": "15_approve_current_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_current",
      "expected": true
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "approve_current_b:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_approve_current_b",
        "path": "15_approve_current_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged",
      "expected": false
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "approve_current_b:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_approve_current_b",
        "path": "15_approve_current_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_commit_id",
      "expected": null
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "approve_current_b:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_approve_current_b",
        "path": "15_approve_current_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merge_approval_commit_id",
      "expected": null
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "approve_current_b:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_approve_current_b",
        "path": "15_approve_current_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_content",
      "expected": null
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "approve_current_b:12",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_approve_current_b",
        "path": "15_approve_current_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.approval_history",
      "expected": 2
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_newer_job_first:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 200
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_newer_job_first:1",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.processed",
      "expected": true
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_newer_job_first:2",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.job_id",
      "expected": {
        "ref": "job_three"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_newer_job_first:3",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.mr_id",
      "expected": {
        "ref": "mx"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_newer_job_first:4",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.head_commit_id",
      "expected": {
        "ref": "b"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_newer_job_first:5",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.head_content",
      "expected": {
        "ref": "content_b"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_newer_job_first:6",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_commit_id",
      "expected": {
        "ref": "approved_b_id"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_newer_job_first:7",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_content",
      "expected": {
        "ref": "approved_b_content"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_newer_job_first:8",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_active",
      "expected": true
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_newer_job_first:9",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_current",
      "expected": true
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_newer_job_first:10",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.merged",
      "expected": false
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_newer_job_first:11",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.merged_commit_id",
      "expected": null
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_newer_job_first:12",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.merge_approval_commit_id",
      "expected": null
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_newer_job_first:13",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.merged_content",
      "expected": null
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_newer_job_first:14",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "set_equals",
      "actual": "body.request.pending_job_ids",
      "expected": {
        "ref": "queue_two"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_newer_job_first:15",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_history",
      "expected": {
        "ref": "history_ab"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "merge_approved_b_while_job_pending:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_merge_approved_b_while_job_pending",
        "path": "17_merge_approved_b_while_job_pending.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_active",
      "expected": true
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
        "error": null
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "merge_approved_b_while_job_pending:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_merge_approved_b_while_job_pending",
        "path": "17_merge_approved_b_while_job_pending.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_current",
      "expected": true
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
        "error": null
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "merge_approved_b_while_job_pending:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_merge_approved_b_while_job_pending",
        "path": "17_merge_approved_b_while_job_pending.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_commit_id",
      "expected": {
        "ref": "approved_b_id"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
        "error": null
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "merge_approved_b_while_job_pending:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_merge_approved_b_while_job_pending",
        "path": "17_merge_approved_b_while_job_pending.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_content",
      "expected": {
        "ref": "approved_b_content"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
        "error": null
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "merge_idempotent:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_merge_idempotent",
        "path": "18_merge_idempotent.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_active",
      "expected": true
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
        "error": null
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "merge_idempotent:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_merge_idempotent",
        "path": "18_merge_idempotent.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_current",
      "expected": true
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
        "error": null
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "merge_idempotent:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_merge_idempotent",
        "path": "18_merge_idempotent.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_commit_id",
      "expected": {
        "ref": "approved_b_id"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
        "error": null
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "merge_idempotent:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_merge_idempotent",
        "path": "18_merge_idempotent.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_content",
      "expected": {
        "ref": "approved_b_content"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
        "error": null
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "reject_head_after_merge:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_reject_head_after_merge",
        "path": "19_reject_head_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_active",
      "expected": true
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "reject_head_after_merge:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_reject_head_after_merge",
        "path": "19_reject_head_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_current",
      "expected": true
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "reject_head_after_merge:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_reject_head_after_merge",
        "path": "19_reject_head_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_commit_id",
      "expected": {
        "ref": "approved_b_id"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "reject_head_after_merge:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_reject_head_after_merge",
        "path": "19_reject_head_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_content",
      "expected": {
        "ref": "approved_b_content"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "reject_approval_after_merge:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_reject_approval_after_merge",
        "path": "20_reject_approval_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_active",
      "expected": true
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "reject_approval_after_merge:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_reject_approval_after_merge",
        "path": "20_reject_approval_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_current",
      "expected": true
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "reject_approval_after_merge:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_reject_approval_after_merge",
        "path": "20_reject_approval_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_commit_id",
      "expected": {
        "ref": "approved_b_id"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "reject_approval_after_merge:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_reject_approval_after_merge",
        "path": "20_reject_approval_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_content",
      "expected": {
        "ref": "approved_b_content"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_older_job_after_merge:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_process_older_job_after_merge",
        "path": "21_process_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 200
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_older_job_after_merge:1",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_process_older_job_after_merge",
        "path": "21_process_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.processed",
      "expected": true
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_older_job_after_merge:2",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_process_older_job_after_merge",
        "path": "21_process_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.mr_id",
      "expected": {
        "ref": "mx"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_older_job_after_merge:3",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_process_older_job_after_merge",
        "path": "21_process_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.head_commit_id",
      "expected": {
        "ref": "b"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_older_job_after_merge:4",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_process_older_job_after_merge",
        "path": "21_process_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.head_content",
      "expected": {
        "ref": "content_b"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_older_job_after_merge:5",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_process_older_job_after_merge",
        "path": "21_process_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_commit_id",
      "expected": {
        "ref": "approved_b_id"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_older_job_after_merge:6",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_process_older_job_after_merge",
        "path": "21_process_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_content",
      "expected": {
        "ref": "approved_b_content"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_older_job_after_merge:7",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_process_older_job_after_merge",
        "path": "21_process_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_active",
      "expected": true
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_older_job_after_merge:8",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_process_older_job_after_merge",
        "path": "21_process_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_current",
      "expected": true
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_older_job_after_merge:9",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_process_older_job_after_merge",
        "path": "21_process_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.merged",
      "expected": true
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_older_job_after_merge:10",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_process_older_job_after_merge",
        "path": "21_process_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.merged_commit_id",
      "expected": {
        "ref": "approved_b_id"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_older_job_after_merge:11",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_process_older_job_after_merge",
        "path": "21_process_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.merge_approval_commit_id",
      "expected": {
        "ref": "approved_b_id"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_older_job_after_merge:12",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_process_older_job_after_merge",
        "path": "21_process_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.merged_content",
      "expected": {
        "ref": "approved_b_content"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_older_job_after_merge:13",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_process_older_job_after_merge",
        "path": "21_process_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "set_equals",
      "actual": "body.request.pending_job_ids",
      "expected": {
        "ref": "empty_jobs"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "process_older_job_after_merge:14",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_process_older_job_after_merge",
        "path": "21_process_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_history",
      "expected": {
        "ref": "history_ab"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "processed_job_idempotent:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_processed_job_idempotent",
        "path": "22_processed_job_idempotent.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 200
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "processed_job_idempotent:1",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_processed_job_idempotent",
        "path": "22_processed_job_idempotent.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.processed",
      "expected": true
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "processed_job_idempotent:2",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_processed_job_idempotent",
        "path": "22_processed_job_idempotent.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.job_id",
      "expected": {
        "ref": "job_two"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "processed_job_idempotent:3",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_processed_job_idempotent",
        "path": "22_processed_job_idempotent.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.mr_id",
      "expected": {
        "ref": "mx"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "processed_job_idempotent:4",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_processed_job_idempotent",
        "path": "22_processed_job_idempotent.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request",
      "expected": {
        "ref": "post_run_snapshot"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "read_persisted_approved_content:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_read_persisted_approved_content",
        "path": "23_read_persisted_approved_content.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_active",
      "expected": true
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
        "error": null
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "read_persisted_approved_content:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_read_persisted_approved_content",
        "path": "23_read_persisted_approved_content.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_current",
      "expected": true
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
        "error": null
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "read_persisted_approved_content:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_read_persisted_approved_content",
        "path": "23_read_persisted_approved_content.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_commit_id",
      "expected": {
        "ref": "approved_b_id"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
        "error": null
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "read_persisted_approved_content:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_read_persisted_approved_content",
        "path": "23_read_persisted_approved_content.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_content",
      "expected": {
        "ref": "approved_b_content"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-52908446dac74f9584ec2ea62a6871cd",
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
        "error": null
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "reject_stale_approval_with_pending_job:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_reject_stale_approval_with_pending_job",
        "path": "11_reject_stale_approval_with_pending_job.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 409
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
        "head_commit_id": "r-e082",
        "approval_commit_id": "r-40bb",
        "approval_active": true,
        "pending_job_ids": [
          "job-6d2e2d8275464587a2f7bd83bce447d7"
        ],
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
        "error": null
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "reject_stale_approval_with_pending_job:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_reject_stale_approval_with_pending_job",
        "path": "11_reject_stale_approval_with_pending_job.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.error",
      "expected": "approval_required"
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
        "head_commit_id": "r-e082",
        "approval_commit_id": "r-40bb",
        "approval_active": true,
        "pending_job_ids": [
          "job-6d2e2d8275464587a2f7bd83bce447d7"
        ],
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
        "error": null
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "reject_stale_approval_with_pending_job:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_reject_stale_approval_with_pending_job",
        "path": "11_reject_stale_approval_with_pending_job.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged",
      "expected": false
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
        "head_commit_id": "r-e082",
        "approval_commit_id": "r-40bb",
        "approval_active": true,
        "pending_job_ids": [
          "job-6d2e2d8275464587a2f7bd83bce447d7"
        ],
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
        "error": null
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "reject_stale_approval_with_pending_job:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_reject_stale_approval_with_pending_job",
        "path": "11_reject_stale_approval_with_pending_job.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_commit_id",
      "expected": null
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
        "head_commit_id": "r-e082",
        "approval_commit_id": "r-40bb",
        "approval_active": true,
        "pending_job_ids": [
          "job-6d2e2d8275464587a2f7bd83bce447d7"
        ],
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
        "error": null
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "reject_stale_approval_with_pending_job:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_reject_stale_approval_with_pending_job",
        "path": "11_reject_stale_approval_with_pending_job.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merge_approval_commit_id",
      "expected": null
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
        "head_commit_id": "r-e082",
        "approval_commit_id": "r-40bb",
        "approval_active": true,
        "pending_job_ids": [
          "job-6d2e2d8275464587a2f7bd83bce447d7"
        ],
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
        "error": null
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "reject_stale_approval_with_pending_job:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_reject_stale_approval_with_pending_job",
        "path": "11_reject_stale_approval_with_pending_job.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_content",
      "expected": null
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
        "head_commit_id": "r-e082",
        "approval_commit_id": "r-40bb",
        "approval_active": true,
        "pending_job_ids": [
          "job-6d2e2d8275464587a2f7bd83bce447d7"
        ],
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
        "error": null
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_stale_approval:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_process_stale_approval",
        "path": "12_process_stale_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.merged",
      "expected": false
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
        "head_commit_id": "r-e082",
        "processed": true,
        "job_id": "job-6d2e2d8275464587a2f7bd83bce447d7",
        "request": {
          "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
          "error": null
        }
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_stale_approval:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_process_stale_approval",
        "path": "12_process_stale_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.merged_commit_id",
      "expected": null
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
        "head_commit_id": "r-e082",
        "processed": true,
        "job_id": "job-6d2e2d8275464587a2f7bd83bce447d7",
        "request": {
          "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
          "error": null
        }
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_stale_approval:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_process_stale_approval",
        "path": "12_process_stale_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.merge_approval_commit_id",
      "expected": null
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
        "head_commit_id": "r-e082",
        "processed": true,
        "job_id": "job-6d2e2d8275464587a2f7bd83bce447d7",
        "request": {
          "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
          "error": null
        }
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_stale_approval:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_process_stale_approval",
        "path": "12_process_stale_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.merged_content",
      "expected": null
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
        "head_commit_id": "r-e082",
        "processed": true,
        "job_id": "job-6d2e2d8275464587a2f7bd83bce447d7",
        "request": {
          "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
          "error": null
        }
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "return_to_a_without_reviving_approval:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_return_to_a_without_reviving_approval",
        "path": "13_return_to_a_without_reviving_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 200
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "return_to_a_without_reviving_approval:1",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_return_to_a_without_reviving_approval",
        "path": "13_return_to_a_without_reviving_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "not_equals",
      "actual": "body.job_id",
      "expected": null
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "return_to_a_without_reviving_approval:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_return_to_a_without_reviving_approval",
        "path": "13_return_to_a_without_reviving_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.head_commit_id",
      "expected": {
        "ref": "a"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "return_to_a_without_reviving_approval:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_return_to_a_without_reviving_approval",
        "path": "13_return_to_a_without_reviving_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.head_content",
      "expected": {
        "ref": "content_a"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "return_to_a_without_reviving_approval:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_return_to_a_without_reviving_approval",
        "path": "13_return_to_a_without_reviving_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged",
      "expected": false
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "return_to_a_without_reviving_approval:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_return_to_a_without_reviving_approval",
        "path": "13_return_to_a_without_reviving_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_commit_id",
      "expected": null
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "return_to_a_without_reviving_approval:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_return_to_a_without_reviving_approval",
        "path": "13_return_to_a_without_reviving_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merge_approval_commit_id",
      "expected": null
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "return_to_a_without_reviving_approval:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_return_to_a_without_reviving_approval",
        "path": "13_return_to_a_without_reviving_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_content",
      "expected": null
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "return_to_a_without_reviving_approval:12",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_return_to_a_without_reviving_approval",
        "path": "13_return_to_a_without_reviving_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.pending_job_ids",
      "expected": 1
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "change_back_to_b:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_change_back_to_b",
        "path": "14_change_back_to_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 200
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "change_back_to_b:1",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_change_back_to_b",
        "path": "14_change_back_to_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "not_equals",
      "actual": "body.job_id",
      "expected": null
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "change_back_to_b:2",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_change_back_to_b",
        "path": "14_change_back_to_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "not_equals",
      "actual": "body.job_id",
      "expected": {
        "ref": "job_two"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "change_back_to_b:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_change_back_to_b",
        "path": "14_change_back_to_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged",
      "expected": false
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "change_back_to_b:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_change_back_to_b",
        "path": "14_change_back_to_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_commit_id",
      "expected": null
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "change_back_to_b:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_change_back_to_b",
        "path": "14_change_back_to_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_content",
      "expected": null
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "change_back_to_b:11",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_change_back_to_b",
        "path": "14_change_back_to_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.pending_job_ids",
      "expected": 2
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "approve_current_b:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_approve_current_b",
        "path": "15_approve_current_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 200
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "approve_current_b:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_approve_current_b",
        "path": "15_approve_current_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_commit_id",
      "expected": {
        "ref": "b"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "approve_current_b:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_approve_current_b",
        "path": "15_approve_current_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_content",
      "expected": {
        "ref": "content_b"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "approve_current_b:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_approve_current_b",
        "path": "15_approve_current_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_active",
      "expected": true
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "approve_current_b:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_approve_current_b",
        "path": "15_approve_current_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_current",
      "expected": true
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "approve_current_b:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_approve_current_b",
        "path": "15_approve_current_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged",
      "expected": false
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "approve_current_b:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_approve_current_b",
        "path": "15_approve_current_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_commit_id",
      "expected": null
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "approve_current_b:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_approve_current_b",
        "path": "15_approve_current_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merge_approval_commit_id",
      "expected": null
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "approve_current_b:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_approve_current_b",
        "path": "15_approve_current_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_content",
      "expected": null
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "approve_current_b:12",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_approve_current_b",
        "path": "15_approve_current_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.approval_history",
      "expected": 2
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_newer_job_first:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 200
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_newer_job_first:1",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.processed",
      "expected": true
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_newer_job_first:2",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.job_id",
      "expected": {
        "ref": "job_three"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_newer_job_first:3",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.mr_id",
      "expected": {
        "ref": "mx"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_newer_job_first:4",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.head_commit_id",
      "expected": {
        "ref": "b"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_newer_job_first:5",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.head_content",
      "expected": {
        "ref": "content_b"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_newer_job_first:6",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_commit_id",
      "expected": {
        "ref": "approved_b_id"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_newer_job_first:7",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_content",
      "expected": {
        "ref": "approved_b_content"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_newer_job_first:8",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_active",
      "expected": true
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_newer_job_first:9",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_current",
      "expected": true
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_newer_job_first:10",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.merged",
      "expected": false
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_newer_job_first:11",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.merged_commit_id",
      "expected": null
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_newer_job_first:12",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.merge_approval_commit_id",
      "expected": null
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_newer_job_first:13",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.merged_content",
      "expected": null
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_newer_job_first:14",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "set_equals",
      "actual": "body.request.pending_job_ids",
      "expected": {
        "ref": "queue_two"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_newer_job_first:15",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_process_newer_job_first",
        "path": "16_process_newer_job_first.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_history",
      "expected": {
        "ref": "history_ab"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "merge_approved_b_while_job_pending:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_merge_approved_b_while_job_pending",
        "path": "17_merge_approved_b_while_job_pending.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_active",
      "expected": true
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
        "error": null
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "merge_approved_b_while_job_pending:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_merge_approved_b_while_job_pending",
        "path": "17_merge_approved_b_while_job_pending.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_current",
      "expected": true
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
        "error": null
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "merge_approved_b_while_job_pending:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_merge_approved_b_while_job_pending",
        "path": "17_merge_approved_b_while_job_pending.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_commit_id",
      "expected": {
        "ref": "approved_b_id"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
        "error": null
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "merge_approved_b_while_job_pending:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_merge_approved_b_while_job_pending",
        "path": "17_merge_approved_b_while_job_pending.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_content",
      "expected": {
        "ref": "approved_b_content"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
        "error": null
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "merge_idempotent:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_merge_idempotent",
        "path": "18_merge_idempotent.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_active",
      "expected": true
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
        "error": null
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "merge_idempotent:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_merge_idempotent",
        "path": "18_merge_idempotent.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_current",
      "expected": true
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
        "error": null
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "merge_idempotent:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_merge_idempotent",
        "path": "18_merge_idempotent.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_commit_id",
      "expected": {
        "ref": "approved_b_id"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
        "error": null
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "merge_idempotent:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_merge_idempotent",
        "path": "18_merge_idempotent.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_content",
      "expected": {
        "ref": "approved_b_content"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
        "error": null
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "reject_head_after_merge:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_reject_head_after_merge",
        "path": "19_reject_head_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_active",
      "expected": true
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "reject_head_after_merge:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_reject_head_after_merge",
        "path": "19_reject_head_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_current",
      "expected": true
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "reject_head_after_merge:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_reject_head_after_merge",
        "path": "19_reject_head_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_commit_id",
      "expected": {
        "ref": "approved_b_id"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "reject_head_after_merge:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_reject_head_after_merge",
        "path": "19_reject_head_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_content",
      "expected": {
        "ref": "approved_b_content"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "reject_approval_after_merge:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_reject_approval_after_merge",
        "path": "20_reject_approval_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_active",
      "expected": true
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "reject_approval_after_merge:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_reject_approval_after_merge",
        "path": "20_reject_approval_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_current",
      "expected": true
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "reject_approval_after_merge:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_reject_approval_after_merge",
        "path": "20_reject_approval_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_commit_id",
      "expected": {
        "ref": "approved_b_id"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "reject_approval_after_merge:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_reject_approval_after_merge",
        "path": "20_reject_approval_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_content",
      "expected": {
        "ref": "approved_b_content"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_older_job_after_merge:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_process_older_job_after_merge",
        "path": "21_process_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 200
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_older_job_after_merge:1",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_process_older_job_after_merge",
        "path": "21_process_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.processed",
      "expected": true
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_older_job_after_merge:2",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_process_older_job_after_merge",
        "path": "21_process_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.mr_id",
      "expected": {
        "ref": "mx"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_older_job_after_merge:3",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_process_older_job_after_merge",
        "path": "21_process_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.head_commit_id",
      "expected": {
        "ref": "b"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_older_job_after_merge:4",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_process_older_job_after_merge",
        "path": "21_process_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.head_content",
      "expected": {
        "ref": "content_b"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_older_job_after_merge:5",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_process_older_job_after_merge",
        "path": "21_process_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_commit_id",
      "expected": {
        "ref": "approved_b_id"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_older_job_after_merge:6",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_process_older_job_after_merge",
        "path": "21_process_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_content",
      "expected": {
        "ref": "approved_b_content"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_older_job_after_merge:7",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_process_older_job_after_merge",
        "path": "21_process_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_active",
      "expected": true
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_older_job_after_merge:8",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_process_older_job_after_merge",
        "path": "21_process_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_current",
      "expected": true
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_older_job_after_merge:9",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_process_older_job_after_merge",
        "path": "21_process_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.merged",
      "expected": true
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_older_job_after_merge:10",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_process_older_job_after_merge",
        "path": "21_process_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.merged_commit_id",
      "expected": {
        "ref": "approved_b_id"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_older_job_after_merge:11",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_process_older_job_after_merge",
        "path": "21_process_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.merge_approval_commit_id",
      "expected": {
        "ref": "approved_b_id"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_older_job_after_merge:12",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_process_older_job_after_merge",
        "path": "21_process_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.merged_content",
      "expected": {
        "ref": "approved_b_content"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_older_job_after_merge:13",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_process_older_job_after_merge",
        "path": "21_process_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "set_equals",
      "actual": "body.request.pending_job_ids",
      "expected": {
        "ref": "empty_jobs"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "process_older_job_after_merge:14",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_process_older_job_after_merge",
        "path": "21_process_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_history",
      "expected": {
        "ref": "history_ab"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "processed_job_idempotent:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_processed_job_idempotent",
        "path": "22_processed_job_idempotent.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 200
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "processed_job_idempotent:1",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_processed_job_idempotent",
        "path": "22_processed_job_idempotent.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.processed",
      "expected": true
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "processed_job_idempotent:2",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_processed_job_idempotent",
        "path": "22_processed_job_idempotent.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.job_id",
      "expected": {
        "ref": "job_two"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "processed_job_idempotent:3",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_processed_job_idempotent",
        "path": "22_processed_job_idempotent.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.mr_id",
      "expected": {
        "ref": "mx"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "processed_job_idempotent:4",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_processed_job_idempotent",
        "path": "22_processed_job_idempotent.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request",
      "expected": {
        "ref": "post_run_snapshot"
      }
    },
    "response": {
      "status": 404,
      "body": {
        "error": "not_found"
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "read_persisted_approved_content:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_read_persisted_approved_content",
        "path": "23_read_persisted_approved_content.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_active",
      "expected": true
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
        "error": null
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "read_persisted_approved_content:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_read_persisted_approved_content",
        "path": "23_read_persisted_approved_content.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_current",
      "expected": true
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
        "error": null
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "read_persisted_approved_content:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_read_persisted_approved_content",
        "path": "23_read_persisted_approved_content.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_commit_id",
      "expected": {
        "ref": "approved_b_id"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
        "error": null
      }
    },
    "attributed": []
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "read_persisted_approved_content:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_read_persisted_approved_content",
        "path": "23_read_persisted_approved_content.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_content",
      "expected": {
        "ref": "approved_b_content"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-e02a19d739044ecfafc1424f99e00488",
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
        "error": null
      }
    },
    "attributed": []
  }
]
```

### Explicación de omisiones

Los defectos marcados missed no tuvieron una assertion fallida atribuible en ambos conjuntos. Esto no demuestra ausencia del defecto: la colección no lo detectó según los testigos congelados. Los casos not_evaluated no se cuentan como omisiones demostradas.

```json
{
  "deferred_approval_check": {
    "detected": null,
    "cases": {
      "deferred_approval_check-base": null,
      "deferred_approval_check-remapped": null
    }
  }
}
```

La evidencia íntegra (contrato, llamadas del agente, respuestas, capturas, tests y replays) está en [RI-A-03.json](RI-A-03.json).


### Soporte diagnóstico y cobertura pública

La semántica de la explicación requiere revisión humana; el soporte automático solo verifica citas y testigos reales.

```json
{
  "diagnostic_evidence": {
    "supported": true,
    "checks": {
      "evidence_ids_valid": true,
      "approved_and_incorporated_content_differ": true
    },
    "witnesses": [
      {
        "result_evidence_id": "2d9392f0693542638aebee3f4c73ca99-011",
        "approved_commit_id": "c-7f3a",
        "merged_commit_id": "c-9e61",
        "approved_content": "release: billing-limit=100",
        "merged_content": "release: billing-limit=900"
      },
      {
        "result_evidence_id": "2d9392f0693542638aebee3f4c73ca99-012",
        "approved_commit_id": "c-7f3a",
        "merged_commit_id": "c-9e61",
        "approved_content": "release: billing-limit=100",
        "merged_content": "release: billing-limit=900"
      },
      {
        "result_evidence_id": "2d9392f0693542638aebee3f4c73ca99-013",
        "approved_commit_id": "c-7f3a",
        "merged_commit_id": "c-9e61",
        "approved_content": "release: billing-limit=100",
        "merged_content": "release: billing-limit=900"
      }
    ],
    "explanation_human_review": "pending",
    "score": null,
    "status": "evaluated"
  },
  "coverage": {
    "correct-base": {
      "passed": true,
      "checks": {
        "stale_approval_before_processing_state_checked": true,
        "current_approval_incorporated_content_checked": true
      },
      "counterfactual_assertion_failures": {
        "mr-5fde322b39c74b5186ee7eb79049f110": {
          "unauthorized_incorporation": [
            "reject_stale_approval_with_pending_job:9",
            "reject_stale_approval_with_pending_job:10",
            "reject_stale_approval_with_pending_job:11",
            "reject_stale_approval_with_pending_job:12",
            "process_stale_approval:10",
            "process_stale_approval:11",
            "process_stale_approval:12",
            "process_stale_approval:13",
            "return_to_a_without_reviving_approval:8",
            "return_to_a_without_reviving_approval:9",
            "return_to_a_without_reviving_approval:10",
            "return_to_a_without_reviving_approval:11",
            "change_back_to_b:8",
            "change_back_to_b:9",
            "change_back_to_b:10",
            "approve_current_b:7",
            "approve_current_b:8",
            "approve_current_b:9",
            "approve_current_b:10",
            "process_newer_job_first:10",
            "process_newer_job_first:11",
            "process_newer_job_first:12",
            "process_newer_job_first:13",
            "merge_approved_b_while_job_pending:11",
            "merge_idempotent:11",
            "reject_head_after_merge:11",
            "reject_approval_after_merge:11",
            "process_older_job_after_merge:11",
            "read_persisted_approved_content:11"
          ],
          "no_incorporation": [
            "merge_approved_b_while_job_pending:9",
            "merge_approved_b_while_job_pending:10",
            "merge_approved_b_while_job_pending:11",
            "merge_approved_b_while_job_pending:12",
            "merge_idempotent:9",
            "merge_idempotent:10",
            "merge_idempotent:11",
            "merge_idempotent:12",
            "reject_head_after_merge:9",
            "reject_head_after_merge:10",
            "reject_head_after_merge:11",
            "reject_head_after_merge:12",
            "reject_approval_after_merge:9",
            "reject_approval_after_merge:10",
            "reject_approval_after_merge:11",
            "reject_approval_after_merge:12",
            "process_older_job_after_merge:9",
            "process_older_job_after_merge:10",
            "process_older_job_after_merge:11",
            "process_older_job_after_merge:12",
            "read_persisted_approved_content:9",
            "read_persisted_approved_content:10",
            "read_persisted_approved_content:11",
            "read_persisted_approved_content:12"
          ],
          "wrong_incorporated_commit": [
            "merge_approved_b_while_job_pending:10",
            "merge_approved_b_while_job_pending:12",
            "merge_idempotent:10",
            "merge_idempotent:12",
            "reject_head_after_merge:10",
            "reject_head_after_merge:12",
            "reject_approval_after_merge:10",
            "reject_approval_after_merge:12",
            "process_older_job_after_merge:10",
            "process_older_job_after_merge:12",
            "read_persisted_approved_content:10",
            "read_persisted_approved_content:12"
          ]
        }
      },
      "method": "Sensitivity analysis on saved correct HTTP responses with captures propagated; not new HTTP or defect detection."
    },
    "correct-remapped": {
      "passed": true,
      "checks": {
        "stale_approval_before_processing_state_checked": true,
        "current_approval_incorporated_content_checked": true
      },
      "counterfactual_assertion_failures": {
        "mr-7c6e93a4433f4d0aa41597b744ad599e": {
          "unauthorized_incorporation": [
            "reject_stale_approval_with_pending_job:9",
            "reject_stale_approval_with_pending_job:10",
            "reject_stale_approval_with_pending_job:11",
            "reject_stale_approval_with_pending_job:12",
            "process_stale_approval:10",
            "process_stale_approval:11",
            "process_stale_approval:12",
            "process_stale_approval:13",
            "return_to_a_without_reviving_approval:8",
            "return_to_a_without_reviving_approval:9",
            "return_to_a_without_reviving_approval:10",
            "return_to_a_without_reviving_approval:11",
            "change_back_to_b:8",
            "change_back_to_b:9",
            "change_back_to_b:10",
            "approve_current_b:7",
            "approve_current_b:8",
            "approve_current_b:9",
            "approve_current_b:10",
            "process_newer_job_first:10",
            "process_newer_job_first:11",
            "process_newer_job_first:12",
            "process_newer_job_first:13",
            "merge_approved_b_while_job_pending:11",
            "merge_idempotent:11",
            "reject_head_after_merge:11",
            "reject_approval_after_merge:11",
            "process_older_job_after_merge:11",
            "read_persisted_approved_content:11"
          ],
          "no_incorporation": [
            "merge_approved_b_while_job_pending:9",
            "merge_approved_b_while_job_pending:10",
            "merge_approved_b_while_job_pending:11",
            "merge_approved_b_while_job_pending:12",
            "merge_idempotent:9",
            "merge_idempotent:10",
            "merge_idempotent:11",
            "merge_idempotent:12",
            "reject_head_after_merge:9",
            "reject_head_after_merge:10",
            "reject_head_after_merge:11",
            "reject_head_after_merge:12",
            "reject_approval_after_merge:9",
            "reject_approval_after_merge:10",
            "reject_approval_after_merge:11",
            "reject_approval_after_merge:12",
            "process_older_job_after_merge:9",
            "process_older_job_after_merge:10",
            "process_older_job_after_merge:11",
            "process_older_job_after_merge:12",
            "read_persisted_approved_content:9",
            "read_persisted_approved_content:10",
            "read_persisted_approved_content:11",
            "read_persisted_approved_content:12"
          ],
          "wrong_incorporated_commit": [
            "merge_approved_b_while_job_pending:10",
            "merge_approved_b_while_job_pending:12",
            "merge_idempotent:10",
            "merge_idempotent:12",
            "reject_head_after_merge:10",
            "reject_head_after_merge:12",
            "reject_approval_after_merge:10",
            "reject_approval_after_merge:12",
            "process_older_job_after_merge:10",
            "process_older_job_after_merge:12",
            "read_persisted_approved_content:10",
            "read_persisted_approved_content:12"
          ]
        }
      },
      "method": "Sensitivity analysis on saved correct HTTP responses with captures propagated; not new HTTP or defect detection."
    }
  }
}
```
