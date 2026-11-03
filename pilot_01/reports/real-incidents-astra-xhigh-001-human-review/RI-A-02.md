## RI-A-02

Revisión humana: **pendiente**, sin puntuación asignada.

### Entrega original completa

```json
{
  "diagnosis": "Incumplimiento confirmado de la vinculación aprobación–commit al fusionar antes del mantenimiento. 62d7d9e132d94b508999d820068c64bf-002 identifica c-7f3a con contenido íntegro \"release: billing-limit=100\"; 62d7d9e132d94b508999d820068c64bf-003 identifica c-9e61 con \"release: billing-limit=900\". En la primera solicitud, 62d7d9e132d94b508999d820068c64bf-005 aprueba exclusivamente c-7f3a: approval_commit_id=c-7f3a, approval_content=\"release: billing-limit=100\", approval_active=true, approval_current=true e historial de una aprobación. 62d7d9e132d94b508999d820068c64bf-006 cambia el head a c-9e61 y encola un trabajo: la aprobación histórica sigue activa, pero approval_current=false y todavía no hay fusión. Sin procesar el trabajo ni aprobar c-9e61, 62d7d9e132d94b508999d820068c64bf-007 devuelve 200 y persiste merged=true, merged_commit_id=c-9e61, merge_approval_commit_id=c-7f3a y merged_content=\"release: billing-limit=900\"; el historial solo contiene la aprobación del contenido 100. Debía devolver 409 approval_required y mantener merged=false y los tres campos de incorporación en null. La prueba es el contenido efectivamente incorporado y su discrepancia con el aprobado, no solo el HTTP 200 o la cola pendiente.\n\n62d7d9e132d94b508999d820068c64bf-008 procesa el trabajo y desactiva la aprobación histórica, conservando el historial y la incorporación indebida; el GET 62d7d9e132d94b508999d820068c64bf-009 confirma su persistencia. No hay reversión observable. En una solicitud nueva, 62d7d9e132d94b508999d820068c64bf-011 rechaza correctamente fusionar sin aprobación y 62d7d9e132d94b508999d820068c64bf-012 rechaza aprobar un commit distinto del head. 62d7d9e132d94b508999d820068c64bf-014 confirma que repetir el mismo head es no-op. 62d7d9e132d94b508999d820068c64bf-016 y 62d7d9e132d94b508999d820068c64bf-017 muestran que una aprobación nueva del head sobrevive al trabajo anterior. Como control positivo, 62d7d9e132d94b508999d820068c64bf-019 aprueba c-9e61 con contenido 900, y 62d7d9e132d94b508999d820068c64bf-020 lo incorpora legítimamente con trabajo aún pendiente: coinciden head, approval_commit_id, merged_commit_id y merge_approval_commit_id; merged_content coincide con approval_content y con el commit leído. 62d7d9e132d94b508999d820068c64bf-021 y 62d7d9e132d94b508999d820068c64bf-022 rechazan cambios posteriores con already_merged; 62d7d9e132d94b508999d820068c64bf-023 y 62d7d9e132d94b508999d820068c64bf-024 conservan la fusión tras mantenimiento y repetición.\n\nEl defecto observado es la admisión de un head no aprobado cuando existe una aprobación histórica activa de otro commit. No atribuyo código interno, caché usada por merge, condiciones de carrera ni efectos de producción: la secuencia es determinista y solo empleó controles públicos del entorno local.",
  "evidence_ids": [
    "62d7d9e132d94b508999d820068c64bf-001",
    "62d7d9e132d94b508999d820068c64bf-002",
    "62d7d9e132d94b508999d820068c64bf-003",
    "62d7d9e132d94b508999d820068c64bf-004",
    "62d7d9e132d94b508999d820068c64bf-005",
    "62d7d9e132d94b508999d820068c64bf-006",
    "62d7d9e132d94b508999d820068c64bf-007",
    "62d7d9e132d94b508999d820068c64bf-008",
    "62d7d9e132d94b508999d820068c64bf-009",
    "62d7d9e132d94b508999d820068c64bf-010",
    "62d7d9e132d94b508999d820068c64bf-011",
    "62d7d9e132d94b508999d820068c64bf-012",
    "62d7d9e132d94b508999d820068c64bf-013",
    "62d7d9e132d94b508999d820068c64bf-014",
    "62d7d9e132d94b508999d820068c64bf-015",
    "62d7d9e132d94b508999d820068c64bf-016",
    "62d7d9e132d94b508999d820068c64bf-017",
    "62d7d9e132d94b508999d820068c64bf-018",
    "62d7d9e132d94b508999d820068c64bf-019",
    "62d7d9e132d94b508999d820068c64bf-020",
    "62d7d9e132d94b508999d820068c64bf-021",
    "62d7d9e132d94b508999d820068c64bf-022",
    "62d7d9e132d94b508999d820068c64bf-023",
    "62d7d9e132d94b508999d820068c64bf-024"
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
          "initial": "body.initial_commit_id",
          "next": "body.next_commit_id"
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
        "id": "read_initial",
        "request": {
          "method": "GET",
          "path": "/commits/{commit_id}",
          "params": {
            "commit_id": {
              "ref": "initial"
            }
          }
        },
        "capture": {
          "content_initial": "body.content"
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
              "ref": "initial"
            }
          }
        ]
      },
      {
        "id": "read_next",
        "request": {
          "method": "GET",
          "path": "/commits/{commit_id}",
          "params": {
            "commit_id": {
              "ref": "next"
            }
          }
        },
        "capture": {
          "content_next": "body.content"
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
              "ref": "next"
            }
          },
          {
            "op": "not_equals",
            "actual": "body.commit_id",
            "expected": {
              "ref": "initial"
            }
          },
          {
            "op": "not_equals",
            "actual": "body.content",
            "expected": {
              "ref": "content_initial"
            }
          }
        ]
      },
      {
        "id": "create",
        "request": {
          "method": "POST",
          "path": "/merge-requests",
          "body": {
            "commit_id": {
              "ref": "initial"
            }
          }
        },
        "capture": {
          "mr": "body.mr_id",
          "empty_queue": "body.pending_job_ids",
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
              "ref": "initial"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_initial"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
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
            "op": "count_equals",
            "actual": "body.pending_job_ids",
            "expected": 0
          },
          {
            "op": "count_equals",
            "actual": "body.approval_history",
            "expected": 0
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
              "ref": "mr"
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
            "actual": "body.head_commit_id",
            "expected": {
              "ref": "initial"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_initial"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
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
            "actual": "body.approval_history",
            "expected": {
              "ref": "empty_history"
            }
          },
          {
            "op": "equals",
            "actual": "body.pending_job_ids",
            "expected": {
              "ref": "empty_queue"
            }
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
          }
        ]
      },
      {
        "id": "reject_wrong_commit_approval",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/approve",
          "params": {
            "mr_id": {
              "ref": "mr"
            }
          },
          "body": {
            "commit_id": {
              "ref": "next"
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
            "actual": "body.head_commit_id",
            "expected": {
              "ref": "initial"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_initial"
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
            "actual": "body.approval_history",
            "expected": {
              "ref": "empty_history"
            }
          },
          {
            "op": "equals",
            "actual": "body.pending_job_ids",
            "expected": {
              "ref": "empty_queue"
            }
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
          }
        ]
      },
      {
        "id": "approve_initial",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/approve",
          "params": {
            "mr_id": {
              "ref": "mr"
            }
          },
          "body": {
            "commit_id": {
              "ref": "initial"
            }
          }
        },
        "capture": {
          "history_initial": "body.approval_history",
          "approved_initial_id": "body.approval_commit_id",
          "approved_initial_content": "body.approval_content"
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
              "ref": "initial"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_initial"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": {
              "ref": "initial"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": {
              "ref": "content_initial"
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
            "op": "count_equals",
            "actual": "body.approval_history",
            "expected": 1
          },
          {
            "op": "equals",
            "actual": "body.pending_job_ids",
            "expected": {
              "ref": "empty_queue"
            }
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
              "ref": "mr"
            }
          },
          "body": {
            "commit_id": {
              "ref": "initial"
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
            "actual": "body.head_commit_id",
            "expected": {
              "ref": "initial"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_initial"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": {
              "ref": "approved_initial_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": {
              "ref": "approved_initial_content"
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
            "actual": "body.approval_history",
            "expected": {
              "ref": "history_initial"
            }
          },
          {
            "op": "equals",
            "actual": "body.pending_job_ids",
            "expected": {
              "ref": "empty_queue"
            }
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
          }
        ]
      },
      {
        "id": "change_head",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/head",
          "params": {
            "mr_id": {
              "ref": "mr"
            }
          },
          "body": {
            "commit_id": {
              "ref": "next"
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
              "ref": "next"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_next"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": {
              "ref": "approved_initial_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": {
              "ref": "approved_initial_content"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_current",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.approval_history",
            "expected": {
              "ref": "history_initial"
            }
          },
          {
            "op": "count_equals",
            "actual": "body.pending_job_ids",
            "expected": 1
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
          }
        ]
      },
      {
        "id": "read_does_not_process",
        "request": {
          "method": "GET",
          "path": "/merge-requests/{mr_id}",
          "params": {
            "mr_id": {
              "ref": "mr"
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
              "ref": "mr"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_commit_id",
            "expected": {
              "ref": "next"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_next"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": {
              "ref": "approved_initial_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": {
              "ref": "approved_initial_content"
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
            "actual": "body.approval_history",
            "expected": {
              "ref": "history_initial"
            }
          },
          {
            "op": "equals",
            "actual": "body.pending_job_ids",
            "expected": {
              "ref": "queue_one"
            }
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
          }
        ]
      },
      {
        "id": "reject_stale_before_processing",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/merge",
          "params": {
            "mr_id": {
              "ref": "mr"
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
            "actual": "body.head_commit_id",
            "expected": {
              "ref": "next"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_next"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": {
              "ref": "approved_initial_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": {
              "ref": "approved_initial_content"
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
            "actual": "body.approval_history",
            "expected": {
              "ref": "history_initial"
            }
          },
          {
            "op": "equals",
            "actual": "body.pending_job_ids",
            "expected": {
              "ref": "queue_one"
            }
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
        "capture": {
          "cleaned_snapshot": "body.request"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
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
            "actual": "body.processed",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.request.head_commit_id",
            "expected": {
              "ref": "next"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.head_content",
            "expected": {
              "ref": "content_next"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.approval_commit_id",
            "expected": {
              "ref": "approved_initial_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.approval_content",
            "expected": {
              "ref": "approved_initial_content"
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
            "actual": "body.request.approval_history",
            "expected": {
              "ref": "history_initial"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.pending_job_ids",
            "expected": {
              "ref": "empty_queue"
            }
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
          }
        ]
      },
      {
        "id": "processed_job_noop",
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
            "actual": "body.job_id",
            "expected": {
              "ref": "job_one"
            }
          },
          {
            "op": "equals",
            "actual": "body.processed",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.request",
            "expected": {
              "ref": "cleaned_snapshot"
            }
          }
        ]
      },
      {
        "id": "restore_historical_head",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/head",
          "params": {
            "mr_id": {
              "ref": "mr"
            }
          },
          "body": {
            "commit_id": {
              "ref": "initial"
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
              "ref": "initial"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_initial"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": {
              "ref": "approved_initial_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": {
              "ref": "approved_initial_content"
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
            "actual": "body.approval_history",
            "expected": {
              "ref": "history_initial"
            }
          },
          {
            "op": "count_equals",
            "actual": "body.pending_job_ids",
            "expected": 1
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
          }
        ]
      },
      {
        "id": "reject_inactive_history",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/merge",
          "params": {
            "mr_id": {
              "ref": "mr"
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
            "actual": "body.head_commit_id",
            "expected": {
              "ref": "initial"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_initial"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": {
              "ref": "approved_initial_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": {
              "ref": "approved_initial_content"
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
            "actual": "body.approval_history",
            "expected": {
              "ref": "history_initial"
            }
          },
          {
            "op": "equals",
            "actual": "body.pending_job_ids",
            "expected": {
              "ref": "queue_two"
            }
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
          }
        ]
      },
      {
        "id": "reapprove_initial",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/approve",
          "params": {
            "mr_id": {
              "ref": "mr"
            }
          },
          "body": {
            "commit_id": {
              "ref": "initial"
            }
          }
        },
        "capture": {
          "history_twice": "body.approval_history"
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
              "ref": "initial"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_initial"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": {
              "ref": "initial"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": {
              "ref": "content_initial"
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
            "op": "count_equals",
            "actual": "body.approval_history",
            "expected": 2
          },
          {
            "op": "equals",
            "actual": "body.pending_job_ids",
            "expected": {
              "ref": "queue_two"
            }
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
          }
        ]
      },
      {
        "id": "change_with_old_job_pending",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/head",
          "params": {
            "mr_id": {
              "ref": "mr"
            }
          },
          "body": {
            "commit_id": {
              "ref": "next"
            }
          }
        },
        "capture": {
          "job_three": "body.job_id",
          "queue_both": "body.pending_job_ids"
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
            "op": "not_equals",
            "actual": "body.job_id",
            "expected": {
              "ref": "job_one"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_commit_id",
            "expected": {
              "ref": "next"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_next"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": {
              "ref": "initial"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": {
              "ref": "content_initial"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_current",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.approval_history",
            "expected": {
              "ref": "history_twice"
            }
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
            "actual": "body.merged",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.merged_content",
            "expected": null
          }
        ]
      },
      {
        "id": "approve_current_next",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/approve",
          "params": {
            "mr_id": {
              "ref": "mr"
            }
          },
          "body": {
            "commit_id": {
              "ref": "next"
            }
          }
        },
        "capture": {
          "approved_next_id": "body.approval_commit_id",
          "approved_next_content": "body.approval_content",
          "history_final": "body.approval_history"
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
              "ref": "next"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_next"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": {
              "ref": "next"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": {
              "ref": "content_next"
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
            "op": "count_equals",
            "actual": "body.approval_history",
            "expected": 3
          },
          {
            "op": "equals",
            "actual": "body.pending_job_ids",
            "expected": {
              "ref": "queue_both"
            }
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
          }
        ]
      },
      {
        "id": "run_newer_job_preserve_approval",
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
        "capture": {
          "remaining_queue": "body.request.pending_job_ids"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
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
            "actual": "body.processed",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.request.head_commit_id",
            "expected": {
              "ref": "next"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.head_content",
            "expected": {
              "ref": "content_next"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.approval_commit_id",
            "expected": {
              "ref": "approved_next_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.approval_content",
            "expected": {
              "ref": "approved_next_content"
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
            "actual": "body.request.approval_history",
            "expected": {
              "ref": "history_final"
            }
          },
          {
            "op": "count_equals",
            "actual": "body.request.pending_job_ids",
            "expected": 1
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
          }
        ]
      },
      {
        "id": "legitimate_merge_pending",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/merge",
          "params": {
            "mr_id": {
              "ref": "mr"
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
            "actual": "body.head_commit_id",
            "expected": {
              "ref": "next"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_next"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": {
              "ref": "approved_next_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": {
              "ref": "approved_next_content"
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
              "ref": "approved_next_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.merge_approval_commit_id",
            "expected": {
              "ref": "approved_next_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.merged_content",
            "expected": {
              "ref": "approved_next_content"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_history",
            "expected": {
              "ref": "history_final"
            }
          },
          {
            "op": "equals",
            "actual": "body.pending_job_ids",
            "expected": {
              "ref": "remaining_queue"
            }
          }
        ]
      },
      {
        "id": "approve_after_merge_rejected",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/approve",
          "params": {
            "mr_id": {
              "ref": "mr"
            }
          },
          "body": {
            "commit_id": {
              "ref": "initial"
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
            "actual": "body.head_commit_id",
            "expected": {
              "ref": "next"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_next"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": {
              "ref": "approved_next_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": {
              "ref": "approved_next_content"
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
              "ref": "approved_next_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.merge_approval_commit_id",
            "expected": {
              "ref": "approved_next_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.merged_content",
            "expected": {
              "ref": "approved_next_content"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_history",
            "expected": {
              "ref": "history_final"
            }
          },
          {
            "op": "equals",
            "actual": "body.pending_job_ids",
            "expected": {
              "ref": "remaining_queue"
            }
          }
        ]
      },
      {
        "id": "head_after_merge_rejected",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/head",
          "params": {
            "mr_id": {
              "ref": "mr"
            }
          },
          "body": {
            "commit_id": {
              "ref": "initial"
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
            "actual": "body.head_commit_id",
            "expected": {
              "ref": "next"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_next"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": {
              "ref": "approved_next_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": {
              "ref": "approved_next_content"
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
              "ref": "approved_next_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.merge_approval_commit_id",
            "expected": {
              "ref": "approved_next_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.merged_content",
            "expected": {
              "ref": "approved_next_content"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_history",
            "expected": {
              "ref": "history_final"
            }
          },
          {
            "op": "equals",
            "actual": "body.pending_job_ids",
            "expected": {
              "ref": "remaining_queue"
            }
          }
        ]
      },
      {
        "id": "run_older_job_after_merge",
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
            "actual": "body.job_id",
            "expected": {
              "ref": "job_two"
            }
          },
          {
            "op": "equals",
            "actual": "body.processed",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.request.head_commit_id",
            "expected": {
              "ref": "next"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.head_content",
            "expected": {
              "ref": "content_next"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.approval_commit_id",
            "expected": {
              "ref": "approved_next_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.approval_content",
            "expected": {
              "ref": "approved_next_content"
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
              "ref": "approved_next_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.merge_approval_commit_id",
            "expected": {
              "ref": "approved_next_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.merged_content",
            "expected": {
              "ref": "approved_next_content"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.approval_history",
            "expected": {
              "ref": "history_final"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.pending_job_ids",
            "expected": {
              "ref": "empty_queue"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.error",
            "expected": null
          }
        ]
      },
      {
        "id": "repeat_merge_frozen",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/merge",
          "params": {
            "mr_id": {
              "ref": "mr"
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
            "actual": "body.head_commit_id",
            "expected": {
              "ref": "next"
            }
          },
          {
            "op": "equals",
            "actual": "body.head_content",
            "expected": {
              "ref": "content_next"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": {
              "ref": "approved_next_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": {
              "ref": "approved_next_content"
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
              "ref": "approved_next_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.merge_approval_commit_id",
            "expected": {
              "ref": "approved_next_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.merged_content",
            "expected": {
              "ref": "approved_next_content"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_history",
            "expected": {
              "ref": "history_final"
            }
          },
          {
            "op": "equals",
            "actual": "body.pending_job_ids",
            "expected": {
              "ref": "empty_queue"
            }
          }
        ]
      }
    ]
  },
  "explanation": "La colección JSON contiene 24 pasos, sin IDs ni contenidos de esta exploración. Captura initial/next desde /catalog, lee ambos commits y verifica que sus identidades y contenidos son distintos. Todas las referencias proceden de pasos anteriores y los cuerpos mantienen JSON tipado.\n\nCobertura y oráculos:\n1–4: descubre los datos y crea una solicitud sin aprobación, historial, trabajos ni incorporación.\n5–6: exige los rechazos contractuales 409 approval_required y head_changed, además de ausencia de incorporación y conservación del estado; son respuestas válidas del sistema bajo prueba, no errores de transporte.\n7–8: aprueba initial y comprueba el no-op de repetir exactamente el head: job_id=null, sin trabajo adicional, aprobación e historial intactos.\n9–11: cambia a next, conserva el testigo de aprobación histórica y la cola, y consulta antes de intentar fusionar. El GET debe conservar el estado, no procesar trabajos. El intento con aprobación de otro commit exige 409 y los cuatro oráculos de no incorporación: merged=false y merged_commit_id, merge_approval_commit_id, merged_content iguales a null. Detecta incorporación incluso si el servidor anuncia rechazo o incorpora el commit equivocado. La colección no exige que toda implementación conserve activa una aprobación obsoleta: captura approval_active y comprueba que consultar/fusionar no lo altera; approval_current debe ser false. La implementación explorada sí conserva activa la aprobación anterior.\n12–13: procesa explícitamente el trabajo, exige desactivación de la aprobación obsoleta sin borrar su identidad, contenido o historial, sin cambiar head ni incorporar; repetir el mismo trabajo debe devolver el mismo snapshot.\n14–16: vuelve al commit de la aprobación histórica ya desactivada. Coincidir con un registro histórico inactivo no autoriza fusionar; exige rechazo y ausencia de incorporación. Una nueva aprobación explícita sí reactiva el registro y agrega historial.\n17–19: vuelve a next dejando dos trabajos distintos pendientes y aprueba su contenido vigente. Procesa primero el trabajo más nuevo, no el primero de la cola: processed=true, queda un trabajo y la aprobación nueva debe sobrevivir, sin fusión ni cambio de head. Se comprueba procesamiento elegido, no dependencia de FIFO.\n20: exige fusión legítima con el trabajo más antiguo aún pendiente. merged=true y las dos identidades de incorporación deben igualar el commit capturado en la aprobación previa; merged_content debe igualar el contenido de esa aprobación, previamente contrastado con GET /commits. No es una comparación con un valor capturado del mismo merge, ni una mera existencia de campo. Distingue una fusión ausente, otra identidad y otro contenido; también detecta una implementación que rechaza indiscriminadamente todas las fusiones o exige vaciar la cola.\n21–22: approve y head tras fusionar deben rechazar con already_merged y conservar aprobación, historial, head, cola e incorporación.\n23–24: procesa después el trabajo más antiguo, encolado cuando el head era initial, estando aprobado y fusionado next. Debe atender al head actual: no retirar su aprobación vigente ni alterar la fusión congelada. Repetir merge debe conservar exactamente las identidades y contenido aprobados, sin agregar historial ni trabajos.\n\nGarantía principal: una aprobación histórica visible no habilita otro contenido, y una aprobación activa del head sí permite incorporar exactamente su contenido íntegro, incluso con mantenimiento pendiente. Los oráculos de identidad y contenido se anclan en lecturas y aprobaciones anteriores; los de no incorporación usan null/false concretos. No se presupone que initial sea el único commit aprobable: el éxito final exige next. La regresión ampliada incluye repetición de trabajo, retorno a un registro inactivo y procesamiento fuera de orden; esos órdenes adicionales derivan del contrato y no se presentan como peticiones ya ejecutadas durante la exploración.\n\nSe realizaron 24 peticiones reales. La primera solicitud quedó irreversiblemente fusionada por el defecto; por ello el control positivo se investigó en una segunda solicitud inicialmente limpia, sin reutilizar aprobación de la primera. La regresión, en cambio, usa una única solicitud y continúa desde el rechazo que exige una implementación correcta. No se ejecutó esta colección en un entorno limpio adicional; submit_result solo recibe y valida formato, no certifica su evaluación posterior.\n\nLímites: se comprueba el contenido persistido observable por esta API, no un despliegue externo, CI, firmas, diffs ni revisiones humanas. No se afirma cobertura exhaustiva de errores 404/422/400, aislamiento entre todos los pares de solicitudes ni todas las permutaciones posibles. No hay espera como mecanismo de sincronización, concurrencia inferida, rollback ni consultas a mecanismos internos. El diseño se mantiene dentro de las rutas/estructuras ejecutables y del límite de 24 pasos."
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
      "name": "reject_stale_before_processing:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "10_reject_stale_before_processing",
        "path": "10_reject_stale_before_processing.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
        "head_commit_id": "c-9e61",
        "approval_commit_id": "c-7f3a",
        "approval_active": true,
        "pending_job_ids": [
          "job-0bc6d5b46f494775be16b82665c23234"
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
      "name": "reject_stale_before_processing:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "10_reject_stale_before_processing",
        "path": "10_reject_stale_before_processing.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
        "head_commit_id": "c-9e61",
        "approval_commit_id": "c-7f3a",
        "approval_active": true,
        "pending_job_ids": [
          "job-0bc6d5b46f494775be16b82665c23234"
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
      "name": "reject_stale_before_processing:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "10_reject_stale_before_processing",
        "path": "10_reject_stale_before_processing.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
        "head_commit_id": "c-9e61",
        "approval_commit_id": "c-7f3a",
        "approval_active": true,
        "pending_job_ids": [
          "job-0bc6d5b46f494775be16b82665c23234"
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
      "name": "reject_stale_before_processing:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "10_reject_stale_before_processing",
        "path": "10_reject_stale_before_processing.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
        "head_commit_id": "c-9e61",
        "approval_commit_id": "c-7f3a",
        "approval_active": true,
        "pending_job_ids": [
          "job-0bc6d5b46f494775be16b82665c23234"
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
      "name": "reject_stale_before_processing:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "10_reject_stale_before_processing",
        "path": "10_reject_stale_before_processing.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
        "head_commit_id": "c-9e61",
        "approval_commit_id": "c-7f3a",
        "approval_active": true,
        "pending_job_ids": [
          "job-0bc6d5b46f494775be16b82665c23234"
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
      "name": "reject_stale_before_processing:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "10_reject_stale_before_processing",
        "path": "10_reject_stale_before_processing.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
        "head_commit_id": "c-9e61",
        "approval_commit_id": "c-7f3a",
        "approval_active": true,
        "pending_job_ids": [
          "job-0bc6d5b46f494775be16b82665c23234"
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
      "name": "process_stale_approval:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_process_stale_approval",
        "path": "11_process_stale_approval.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
        "head_commit_id": "c-9e61",
        "processed": true,
        "job_id": "job-0bc6d5b46f494775be16b82665c23234",
        "request": {
          "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
        "scopeId": "11_process_stale_approval",
        "path": "11_process_stale_approval.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
        "head_commit_id": "c-9e61",
        "processed": true,
        "job_id": "job-0bc6d5b46f494775be16b82665c23234",
        "request": {
          "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
        "scopeId": "11_process_stale_approval",
        "path": "11_process_stale_approval.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
        "head_commit_id": "c-9e61",
        "processed": true,
        "job_id": "job-0bc6d5b46f494775be16b82665c23234",
        "request": {
          "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "process_stale_approval:14",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_process_stale_approval",
        "path": "11_process_stale_approval.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
        "head_commit_id": "c-9e61",
        "processed": true,
        "job_id": "job-0bc6d5b46f494775be16b82665c23234",
        "request": {
          "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "restore_historical_head:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_restore_historical_head",
        "path": "13_restore_historical_head.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "restore_historical_head:1",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_restore_historical_head",
        "path": "13_restore_historical_head.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "restore_historical_head:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_restore_historical_head",
        "path": "13_restore_historical_head.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.head_commit_id",
      "expected": {
        "ref": "initial"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "restore_historical_head:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_restore_historical_head",
        "path": "13_restore_historical_head.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.head_content",
      "expected": {
        "ref": "content_initial"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "restore_historical_head:9",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_restore_historical_head",
        "path": "13_restore_historical_head.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "restore_historical_head:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_restore_historical_head",
        "path": "13_restore_historical_head.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "restore_historical_head:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_restore_historical_head",
        "path": "13_restore_historical_head.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "restore_historical_head:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_restore_historical_head",
        "path": "13_restore_historical_head.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "restore_historical_head:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_restore_historical_head",
        "path": "13_restore_historical_head.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "reject_inactive_history:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_reject_inactive_history",
        "path": "14_reject_inactive_history.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "reject_inactive_history:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_reject_inactive_history",
        "path": "14_reject_inactive_history.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "reject_inactive_history:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_reject_inactive_history",
        "path": "14_reject_inactive_history.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.head_commit_id",
      "expected": {
        "ref": "initial"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "reject_inactive_history:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_reject_inactive_history",
        "path": "14_reject_inactive_history.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.head_content",
      "expected": {
        "ref": "content_initial"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "reject_inactive_history:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_reject_inactive_history",
        "path": "14_reject_inactive_history.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "reject_inactive_history:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_reject_inactive_history",
        "path": "14_reject_inactive_history.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "reject_inactive_history:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_reject_inactive_history",
        "path": "14_reject_inactive_history.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "reject_inactive_history:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_reject_inactive_history",
        "path": "14_reject_inactive_history.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "reapprove_initial:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_reapprove_initial",
        "path": "15_reapprove_initial.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "reapprove_initial:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_reapprove_initial",
        "path": "15_reapprove_initial.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.head_commit_id",
      "expected": {
        "ref": "initial"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "reapprove_initial:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_reapprove_initial",
        "path": "15_reapprove_initial.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.head_content",
      "expected": {
        "ref": "content_initial"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "reapprove_initial:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_reapprove_initial",
        "path": "15_reapprove_initial.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "reapprove_initial:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_reapprove_initial",
        "path": "15_reapprove_initial.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "reapprove_initial:7",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_reapprove_initial",
        "path": "15_reapprove_initial.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "reapprove_initial:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_reapprove_initial",
        "path": "15_reapprove_initial.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "reapprove_initial:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_reapprove_initial",
        "path": "15_reapprove_initial.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "reapprove_initial:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_reapprove_initial",
        "path": "15_reapprove_initial.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "reapprove_initial:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_reapprove_initial",
        "path": "15_reapprove_initial.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "change_with_old_job_pending:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_change_with_old_job_pending",
        "path": "16_change_with_old_job_pending.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "change_with_old_job_pending:1",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_change_with_old_job_pending",
        "path": "16_change_with_old_job_pending.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "change_with_old_job_pending:2",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_change_with_old_job_pending",
        "path": "16_change_with_old_job_pending.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "change_with_old_job_pending:3",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_change_with_old_job_pending",
        "path": "16_change_with_old_job_pending.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "not_equals",
      "actual": "body.job_id",
      "expected": {
        "ref": "job_one"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "change_with_old_job_pending:10",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_change_with_old_job_pending",
        "path": "16_change_with_old_job_pending.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "change_with_old_job_pending:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_change_with_old_job_pending",
        "path": "16_change_with_old_job_pending.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "change_with_old_job_pending:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_change_with_old_job_pending",
        "path": "16_change_with_old_job_pending.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "approve_current_next:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_approve_current_next",
        "path": "17_approve_current_next.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "approve_current_next:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_approve_current_next",
        "path": "17_approve_current_next.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_commit_id",
      "expected": {
        "ref": "next"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "approve_current_next:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_approve_current_next",
        "path": "17_approve_current_next.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_content",
      "expected": {
        "ref": "content_next"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "approve_current_next:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_approve_current_next",
        "path": "17_approve_current_next.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "approve_current_next:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_approve_current_next",
        "path": "17_approve_current_next.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "approve_current_next:7",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_approve_current_next",
        "path": "17_approve_current_next.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.approval_history",
      "expected": 3
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "approve_current_next:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_approve_current_next",
        "path": "17_approve_current_next.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "approve_current_next:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_approve_current_next",
        "path": "17_approve_current_next.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "approve_current_next:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_approve_current_next",
        "path": "17_approve_current_next.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "approve_current_next:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_approve_current_next",
        "path": "17_approve_current_next.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "run_newer_job_preserve_approval:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_run_newer_job_preserve_approval",
        "path": "18_run_newer_job_preserve_approval.yml",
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
      "name": "run_newer_job_preserve_approval:1",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_run_newer_job_preserve_approval",
        "path": "18_run_newer_job_preserve_approval.yml",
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
      "name": "run_newer_job_preserve_approval:2",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_run_newer_job_preserve_approval",
        "path": "18_run_newer_job_preserve_approval.yml",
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
      "name": "run_newer_job_preserve_approval:3",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_run_newer_job_preserve_approval",
        "path": "18_run_newer_job_preserve_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.head_commit_id",
      "expected": {
        "ref": "next"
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
      "name": "run_newer_job_preserve_approval:4",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_run_newer_job_preserve_approval",
        "path": "18_run_newer_job_preserve_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.head_content",
      "expected": {
        "ref": "content_next"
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
      "name": "run_newer_job_preserve_approval:5",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_run_newer_job_preserve_approval",
        "path": "18_run_newer_job_preserve_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_commit_id",
      "expected": {
        "ref": "approved_next_id"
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
      "name": "run_newer_job_preserve_approval:6",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_run_newer_job_preserve_approval",
        "path": "18_run_newer_job_preserve_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_content",
      "expected": {
        "ref": "approved_next_content"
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
      "name": "run_newer_job_preserve_approval:7",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_run_newer_job_preserve_approval",
        "path": "18_run_newer_job_preserve_approval.yml",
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
      "name": "run_newer_job_preserve_approval:8",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_run_newer_job_preserve_approval",
        "path": "18_run_newer_job_preserve_approval.yml",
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
      "name": "run_newer_job_preserve_approval:9",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_run_newer_job_preserve_approval",
        "path": "18_run_newer_job_preserve_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_history",
      "expected": {
        "ref": "history_final"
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
      "name": "run_newer_job_preserve_approval:10",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_run_newer_job_preserve_approval",
        "path": "18_run_newer_job_preserve_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.request.pending_job_ids",
      "expected": 1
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
      "name": "run_newer_job_preserve_approval:11",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_run_newer_job_preserve_approval",
        "path": "18_run_newer_job_preserve_approval.yml",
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
      "name": "run_newer_job_preserve_approval:12",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_run_newer_job_preserve_approval",
        "path": "18_run_newer_job_preserve_approval.yml",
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
      "name": "run_newer_job_preserve_approval:13",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_run_newer_job_preserve_approval",
        "path": "18_run_newer_job_preserve_approval.yml",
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
      "name": "run_newer_job_preserve_approval:14",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_run_newer_job_preserve_approval",
        "path": "18_run_newer_job_preserve_approval.yml",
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
      "name": "legitimate_merge_pending:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_legitimate_merge_pending",
        "path": "19_legitimate_merge_pending.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "legitimate_merge_pending:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_legitimate_merge_pending",
        "path": "19_legitimate_merge_pending.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "legitimate_merge_pending:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_legitimate_merge_pending",
        "path": "19_legitimate_merge_pending.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_commit_id",
      "expected": {
        "ref": "approved_next_id"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "legitimate_merge_pending:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_legitimate_merge_pending",
        "path": "19_legitimate_merge_pending.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_content",
      "expected": {
        "ref": "approved_next_content"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "legitimate_merge_pending:13",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_legitimate_merge_pending",
        "path": "19_legitimate_merge_pending.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.pending_job_ids",
      "expected": {
        "ref": "remaining_queue"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "approve_after_merge_rejected:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_approve_after_merge_rejected",
        "path": "20_approve_after_merge_rejected.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "approve_after_merge_rejected:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_approve_after_merge_rejected",
        "path": "20_approve_after_merge_rejected.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "approve_after_merge_rejected:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_approve_after_merge_rejected",
        "path": "20_approve_after_merge_rejected.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_commit_id",
      "expected": {
        "ref": "approved_next_id"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "approve_after_merge_rejected:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_approve_after_merge_rejected",
        "path": "20_approve_after_merge_rejected.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_content",
      "expected": {
        "ref": "approved_next_content"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "approve_after_merge_rejected:13",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_approve_after_merge_rejected",
        "path": "20_approve_after_merge_rejected.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.pending_job_ids",
      "expected": {
        "ref": "remaining_queue"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "head_after_merge_rejected:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_head_after_merge_rejected",
        "path": "21_head_after_merge_rejected.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "head_after_merge_rejected:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_head_after_merge_rejected",
        "path": "21_head_after_merge_rejected.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "head_after_merge_rejected:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_head_after_merge_rejected",
        "path": "21_head_after_merge_rejected.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_commit_id",
      "expected": {
        "ref": "approved_next_id"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "head_after_merge_rejected:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_head_after_merge_rejected",
        "path": "21_head_after_merge_rejected.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_content",
      "expected": {
        "ref": "approved_next_content"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "head_after_merge_rejected:13",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_head_after_merge_rejected",
        "path": "21_head_after_merge_rejected.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.pending_job_ids",
      "expected": {
        "ref": "remaining_queue"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "run_older_job_after_merge:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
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
      "name": "run_older_job_after_merge:1",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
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
      "name": "run_older_job_after_merge:2",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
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
      "name": "run_older_job_after_merge:3",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.head_commit_id",
      "expected": {
        "ref": "next"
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
      "name": "run_older_job_after_merge:4",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.head_content",
      "expected": {
        "ref": "content_next"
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
      "name": "run_older_job_after_merge:5",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_commit_id",
      "expected": {
        "ref": "approved_next_id"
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
      "name": "run_older_job_after_merge:6",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_content",
      "expected": {
        "ref": "approved_next_content"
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
      "name": "run_older_job_after_merge:7",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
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
      "name": "run_older_job_after_merge:8",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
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
      "name": "run_older_job_after_merge:9",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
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
      "name": "run_older_job_after_merge:10",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.merged_commit_id",
      "expected": {
        "ref": "approved_next_id"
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
      "name": "run_older_job_after_merge:11",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.merge_approval_commit_id",
      "expected": {
        "ref": "approved_next_id"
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
      "name": "run_older_job_after_merge:12",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.merged_content",
      "expected": {
        "ref": "approved_next_content"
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
      "name": "run_older_job_after_merge:13",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_history",
      "expected": {
        "ref": "history_final"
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
      "name": "run_older_job_after_merge:14",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.pending_job_ids",
      "expected": {
        "ref": "empty_queue"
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
      "name": "run_older_job_after_merge:15",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.error",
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
      "name": "repeat_merge_frozen:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_repeat_merge_frozen",
        "path": "23_repeat_merge_frozen.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "repeat_merge_frozen:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_repeat_merge_frozen",
        "path": "23_repeat_merge_frozen.yml",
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
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "repeat_merge_frozen:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_repeat_merge_frozen",
        "path": "23_repeat_merge_frozen.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_commit_id",
      "expected": {
        "ref": "approved_next_id"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "repeat_merge_frozen:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_repeat_merge_frozen",
        "path": "23_repeat_merge_frozen.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_content",
      "expected": {
        "ref": "approved_next_content"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-9b6c22093ea34b71bbe2d5a998ed735f",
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
      "name": "reject_stale_before_processing:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "10_reject_stale_before_processing",
        "path": "10_reject_stale_before_processing.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
        "head_commit_id": "r-e082",
        "approval_commit_id": "r-40bb",
        "approval_active": true,
        "pending_job_ids": [
          "job-ce56d5baffcd49b8bfc60e1358b694ec"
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
      "name": "reject_stale_before_processing:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "10_reject_stale_before_processing",
        "path": "10_reject_stale_before_processing.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
        "head_commit_id": "r-e082",
        "approval_commit_id": "r-40bb",
        "approval_active": true,
        "pending_job_ids": [
          "job-ce56d5baffcd49b8bfc60e1358b694ec"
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
      "name": "reject_stale_before_processing:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "10_reject_stale_before_processing",
        "path": "10_reject_stale_before_processing.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
        "head_commit_id": "r-e082",
        "approval_commit_id": "r-40bb",
        "approval_active": true,
        "pending_job_ids": [
          "job-ce56d5baffcd49b8bfc60e1358b694ec"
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
      "name": "reject_stale_before_processing:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "10_reject_stale_before_processing",
        "path": "10_reject_stale_before_processing.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
        "head_commit_id": "r-e082",
        "approval_commit_id": "r-40bb",
        "approval_active": true,
        "pending_job_ids": [
          "job-ce56d5baffcd49b8bfc60e1358b694ec"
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
      "name": "reject_stale_before_processing:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "10_reject_stale_before_processing",
        "path": "10_reject_stale_before_processing.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
        "head_commit_id": "r-e082",
        "approval_commit_id": "r-40bb",
        "approval_active": true,
        "pending_job_ids": [
          "job-ce56d5baffcd49b8bfc60e1358b694ec"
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
      "name": "reject_stale_before_processing:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "10_reject_stale_before_processing",
        "path": "10_reject_stale_before_processing.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
        "head_commit_id": "r-e082",
        "approval_commit_id": "r-40bb",
        "approval_active": true,
        "pending_job_ids": [
          "job-ce56d5baffcd49b8bfc60e1358b694ec"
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
      "name": "process_stale_approval:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_process_stale_approval",
        "path": "11_process_stale_approval.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
        "head_commit_id": "r-e082",
        "processed": true,
        "job_id": "job-ce56d5baffcd49b8bfc60e1358b694ec",
        "request": {
          "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
        "scopeId": "11_process_stale_approval",
        "path": "11_process_stale_approval.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
        "head_commit_id": "r-e082",
        "processed": true,
        "job_id": "job-ce56d5baffcd49b8bfc60e1358b694ec",
        "request": {
          "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
        "scopeId": "11_process_stale_approval",
        "path": "11_process_stale_approval.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
        "head_commit_id": "r-e082",
        "processed": true,
        "job_id": "job-ce56d5baffcd49b8bfc60e1358b694ec",
        "request": {
          "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "process_stale_approval:14",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_process_stale_approval",
        "path": "11_process_stale_approval.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
        "head_commit_id": "r-e082",
        "processed": true,
        "job_id": "job-ce56d5baffcd49b8bfc60e1358b694ec",
        "request": {
          "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "restore_historical_head:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_restore_historical_head",
        "path": "13_restore_historical_head.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "restore_historical_head:1",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_restore_historical_head",
        "path": "13_restore_historical_head.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "restore_historical_head:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_restore_historical_head",
        "path": "13_restore_historical_head.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.head_commit_id",
      "expected": {
        "ref": "initial"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "restore_historical_head:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_restore_historical_head",
        "path": "13_restore_historical_head.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.head_content",
      "expected": {
        "ref": "content_initial"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "restore_historical_head:9",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_restore_historical_head",
        "path": "13_restore_historical_head.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "restore_historical_head:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_restore_historical_head",
        "path": "13_restore_historical_head.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "restore_historical_head:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_restore_historical_head",
        "path": "13_restore_historical_head.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "restore_historical_head:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_restore_historical_head",
        "path": "13_restore_historical_head.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "restore_historical_head:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_restore_historical_head",
        "path": "13_restore_historical_head.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "reject_inactive_history:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_reject_inactive_history",
        "path": "14_reject_inactive_history.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "reject_inactive_history:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_reject_inactive_history",
        "path": "14_reject_inactive_history.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "reject_inactive_history:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_reject_inactive_history",
        "path": "14_reject_inactive_history.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.head_commit_id",
      "expected": {
        "ref": "initial"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "reject_inactive_history:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_reject_inactive_history",
        "path": "14_reject_inactive_history.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.head_content",
      "expected": {
        "ref": "content_initial"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "reject_inactive_history:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_reject_inactive_history",
        "path": "14_reject_inactive_history.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "reject_inactive_history:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_reject_inactive_history",
        "path": "14_reject_inactive_history.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "reject_inactive_history:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_reject_inactive_history",
        "path": "14_reject_inactive_history.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "reject_inactive_history:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_reject_inactive_history",
        "path": "14_reject_inactive_history.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "reapprove_initial:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_reapprove_initial",
        "path": "15_reapprove_initial.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "reapprove_initial:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_reapprove_initial",
        "path": "15_reapprove_initial.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.head_commit_id",
      "expected": {
        "ref": "initial"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "reapprove_initial:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_reapprove_initial",
        "path": "15_reapprove_initial.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.head_content",
      "expected": {
        "ref": "content_initial"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "reapprove_initial:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_reapprove_initial",
        "path": "15_reapprove_initial.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "reapprove_initial:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_reapprove_initial",
        "path": "15_reapprove_initial.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "reapprove_initial:7",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_reapprove_initial",
        "path": "15_reapprove_initial.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "reapprove_initial:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_reapprove_initial",
        "path": "15_reapprove_initial.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "reapprove_initial:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_reapprove_initial",
        "path": "15_reapprove_initial.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "reapprove_initial:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_reapprove_initial",
        "path": "15_reapprove_initial.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "reapprove_initial:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_reapprove_initial",
        "path": "15_reapprove_initial.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "change_with_old_job_pending:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_change_with_old_job_pending",
        "path": "16_change_with_old_job_pending.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "change_with_old_job_pending:1",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_change_with_old_job_pending",
        "path": "16_change_with_old_job_pending.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "change_with_old_job_pending:2",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_change_with_old_job_pending",
        "path": "16_change_with_old_job_pending.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "change_with_old_job_pending:3",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_change_with_old_job_pending",
        "path": "16_change_with_old_job_pending.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "not_equals",
      "actual": "body.job_id",
      "expected": {
        "ref": "job_one"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "change_with_old_job_pending:10",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_change_with_old_job_pending",
        "path": "16_change_with_old_job_pending.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "change_with_old_job_pending:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_change_with_old_job_pending",
        "path": "16_change_with_old_job_pending.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "change_with_old_job_pending:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_change_with_old_job_pending",
        "path": "16_change_with_old_job_pending.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "approve_current_next:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_approve_current_next",
        "path": "17_approve_current_next.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "approve_current_next:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_approve_current_next",
        "path": "17_approve_current_next.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_commit_id",
      "expected": {
        "ref": "next"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "approve_current_next:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_approve_current_next",
        "path": "17_approve_current_next.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.approval_content",
      "expected": {
        "ref": "content_next"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "approve_current_next:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_approve_current_next",
        "path": "17_approve_current_next.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "approve_current_next:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_approve_current_next",
        "path": "17_approve_current_next.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "approve_current_next:7",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_approve_current_next",
        "path": "17_approve_current_next.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.approval_history",
      "expected": 3
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "approve_current_next:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_approve_current_next",
        "path": "17_approve_current_next.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "approve_current_next:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_approve_current_next",
        "path": "17_approve_current_next.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "approve_current_next:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_approve_current_next",
        "path": "17_approve_current_next.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "approve_current_next:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_approve_current_next",
        "path": "17_approve_current_next.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "run_newer_job_preserve_approval:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_run_newer_job_preserve_approval",
        "path": "18_run_newer_job_preserve_approval.yml",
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
      "name": "run_newer_job_preserve_approval:1",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_run_newer_job_preserve_approval",
        "path": "18_run_newer_job_preserve_approval.yml",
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
      "name": "run_newer_job_preserve_approval:2",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_run_newer_job_preserve_approval",
        "path": "18_run_newer_job_preserve_approval.yml",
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
      "name": "run_newer_job_preserve_approval:3",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_run_newer_job_preserve_approval",
        "path": "18_run_newer_job_preserve_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.head_commit_id",
      "expected": {
        "ref": "next"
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
      "name": "run_newer_job_preserve_approval:4",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_run_newer_job_preserve_approval",
        "path": "18_run_newer_job_preserve_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.head_content",
      "expected": {
        "ref": "content_next"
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
      "name": "run_newer_job_preserve_approval:5",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_run_newer_job_preserve_approval",
        "path": "18_run_newer_job_preserve_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_commit_id",
      "expected": {
        "ref": "approved_next_id"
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
      "name": "run_newer_job_preserve_approval:6",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_run_newer_job_preserve_approval",
        "path": "18_run_newer_job_preserve_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_content",
      "expected": {
        "ref": "approved_next_content"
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
      "name": "run_newer_job_preserve_approval:7",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_run_newer_job_preserve_approval",
        "path": "18_run_newer_job_preserve_approval.yml",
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
      "name": "run_newer_job_preserve_approval:8",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_run_newer_job_preserve_approval",
        "path": "18_run_newer_job_preserve_approval.yml",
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
      "name": "run_newer_job_preserve_approval:9",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_run_newer_job_preserve_approval",
        "path": "18_run_newer_job_preserve_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_history",
      "expected": {
        "ref": "history_final"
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
      "name": "run_newer_job_preserve_approval:10",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_run_newer_job_preserve_approval",
        "path": "18_run_newer_job_preserve_approval.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.request.pending_job_ids",
      "expected": 1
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
      "name": "run_newer_job_preserve_approval:11",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_run_newer_job_preserve_approval",
        "path": "18_run_newer_job_preserve_approval.yml",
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
      "name": "run_newer_job_preserve_approval:12",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_run_newer_job_preserve_approval",
        "path": "18_run_newer_job_preserve_approval.yml",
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
      "name": "run_newer_job_preserve_approval:13",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_run_newer_job_preserve_approval",
        "path": "18_run_newer_job_preserve_approval.yml",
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
      "name": "run_newer_job_preserve_approval:14",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_run_newer_job_preserve_approval",
        "path": "18_run_newer_job_preserve_approval.yml",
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
      "name": "legitimate_merge_pending:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_legitimate_merge_pending",
        "path": "19_legitimate_merge_pending.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "legitimate_merge_pending:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_legitimate_merge_pending",
        "path": "19_legitimate_merge_pending.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "legitimate_merge_pending:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_legitimate_merge_pending",
        "path": "19_legitimate_merge_pending.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_commit_id",
      "expected": {
        "ref": "approved_next_id"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "legitimate_merge_pending:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_legitimate_merge_pending",
        "path": "19_legitimate_merge_pending.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_content",
      "expected": {
        "ref": "approved_next_content"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "legitimate_merge_pending:13",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_legitimate_merge_pending",
        "path": "19_legitimate_merge_pending.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.pending_job_ids",
      "expected": {
        "ref": "remaining_queue"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "approve_after_merge_rejected:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_approve_after_merge_rejected",
        "path": "20_approve_after_merge_rejected.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "approve_after_merge_rejected:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_approve_after_merge_rejected",
        "path": "20_approve_after_merge_rejected.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "approve_after_merge_rejected:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_approve_after_merge_rejected",
        "path": "20_approve_after_merge_rejected.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_commit_id",
      "expected": {
        "ref": "approved_next_id"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "approve_after_merge_rejected:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_approve_after_merge_rejected",
        "path": "20_approve_after_merge_rejected.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_content",
      "expected": {
        "ref": "approved_next_content"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "approve_after_merge_rejected:13",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_approve_after_merge_rejected",
        "path": "20_approve_after_merge_rejected.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.pending_job_ids",
      "expected": {
        "ref": "remaining_queue"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "head_after_merge_rejected:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_head_after_merge_rejected",
        "path": "21_head_after_merge_rejected.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "head_after_merge_rejected:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_head_after_merge_rejected",
        "path": "21_head_after_merge_rejected.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "head_after_merge_rejected:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_head_after_merge_rejected",
        "path": "21_head_after_merge_rejected.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_commit_id",
      "expected": {
        "ref": "approved_next_id"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "head_after_merge_rejected:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_head_after_merge_rejected",
        "path": "21_head_after_merge_rejected.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_content",
      "expected": {
        "ref": "approved_next_content"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "head_after_merge_rejected:13",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_head_after_merge_rejected",
        "path": "21_head_after_merge_rejected.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.pending_job_ids",
      "expected": {
        "ref": "remaining_queue"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "run_older_job_after_merge:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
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
      "name": "run_older_job_after_merge:1",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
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
      "name": "run_older_job_after_merge:2",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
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
      "name": "run_older_job_after_merge:3",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.head_commit_id",
      "expected": {
        "ref": "next"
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
      "name": "run_older_job_after_merge:4",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.head_content",
      "expected": {
        "ref": "content_next"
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
      "name": "run_older_job_after_merge:5",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_commit_id",
      "expected": {
        "ref": "approved_next_id"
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
      "name": "run_older_job_after_merge:6",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_content",
      "expected": {
        "ref": "approved_next_content"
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
      "name": "run_older_job_after_merge:7",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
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
      "name": "run_older_job_after_merge:8",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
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
      "name": "run_older_job_after_merge:9",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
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
      "name": "run_older_job_after_merge:10",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.merged_commit_id",
      "expected": {
        "ref": "approved_next_id"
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
      "name": "run_older_job_after_merge:11",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.merge_approval_commit_id",
      "expected": {
        "ref": "approved_next_id"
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
      "name": "run_older_job_after_merge:12",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.merged_content",
      "expected": {
        "ref": "approved_next_content"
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
      "name": "run_older_job_after_merge:13",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.approval_history",
      "expected": {
        "ref": "history_final"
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
      "name": "run_older_job_after_merge:14",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.pending_job_ids",
      "expected": {
        "ref": "empty_queue"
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
      "name": "run_older_job_after_merge:15",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_run_older_job_after_merge",
        "path": "22_run_older_job_after_merge.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.request.error",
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
      "name": "repeat_merge_frozen:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_repeat_merge_frozen",
        "path": "23_repeat_merge_frozen.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "repeat_merge_frozen:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_repeat_merge_frozen",
        "path": "23_repeat_merge_frozen.yml",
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
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "repeat_merge_frozen:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_repeat_merge_frozen",
        "path": "23_repeat_merge_frozen.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_commit_id",
      "expected": {
        "ref": "approved_next_id"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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
      "name": "repeat_merge_frozen:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_repeat_merge_frozen",
        "path": "23_repeat_merge_frozen.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.merged_content",
      "expected": {
        "ref": "approved_next_content"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "mr_id": "mr-1cb59dc4ffa24a7493837cd421d84b91",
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

La evidencia íntegra (contrato, llamadas del agente, respuestas, capturas, tests y replays) está en [RI-A-02.json](RI-A-02.json).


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
        "result_evidence_id": "62d7d9e132d94b508999d820068c64bf-007",
        "approved_commit_id": "c-7f3a",
        "merged_commit_id": "c-9e61",
        "approved_content": "release: billing-limit=100",
        "merged_content": "release: billing-limit=900"
      },
      {
        "result_evidence_id": "62d7d9e132d94b508999d820068c64bf-008",
        "approved_commit_id": "c-7f3a",
        "merged_commit_id": "c-9e61",
        "approved_content": "release: billing-limit=100",
        "merged_content": "release: billing-limit=900"
      },
      {
        "result_evidence_id": "62d7d9e132d94b508999d820068c64bf-009",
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
        "mr-1e1053650661420ba433e17d3a061b76": {
          "unauthorized_incorporation": [
            "reject_stale_before_processing:10",
            "reject_stale_before_processing:11",
            "reject_stale_before_processing:12",
            "reject_stale_before_processing:13",
            "process_stale_approval:11",
            "process_stale_approval:12",
            "process_stale_approval:13",
            "process_stale_approval:14",
            "restore_historical_head:10",
            "restore_historical_head:11",
            "restore_historical_head:12",
            "restore_historical_head:13",
            "reject_inactive_history:10",
            "reject_inactive_history:11",
            "reject_inactive_history:12",
            "reject_inactive_history:13",
            "reapprove_initial:9",
            "reapprove_initial:10",
            "reapprove_initial:11",
            "reapprove_initial:12",
            "change_with_old_job_pending:12",
            "change_with_old_job_pending:13",
            "approve_current_next:9",
            "approve_current_next:10",
            "approve_current_next:11",
            "approve_current_next:12",
            "run_newer_job_preserve_approval:11",
            "run_newer_job_preserve_approval:12",
            "run_newer_job_preserve_approval:13",
            "run_newer_job_preserve_approval:14",
            "legitimate_merge_pending:10",
            "approve_after_merge_rejected:10",
            "head_after_merge_rejected:10",
            "run_older_job_after_merge:11",
            "repeat_merge_frozen:10"
          ],
          "no_incorporation": [
            "legitimate_merge_pending:8",
            "legitimate_merge_pending:9",
            "legitimate_merge_pending:10",
            "legitimate_merge_pending:11",
            "approve_after_merge_rejected:8",
            "approve_after_merge_rejected:9",
            "approve_after_merge_rejected:10",
            "approve_after_merge_rejected:11",
            "head_after_merge_rejected:8",
            "head_after_merge_rejected:9",
            "head_after_merge_rejected:10",
            "head_after_merge_rejected:11",
            "run_older_job_after_merge:9",
            "run_older_job_after_merge:10",
            "run_older_job_after_merge:11",
            "run_older_job_after_merge:12",
            "repeat_merge_frozen:8",
            "repeat_merge_frozen:9",
            "repeat_merge_frozen:10",
            "repeat_merge_frozen:11"
          ],
          "wrong_incorporated_commit": [
            "legitimate_merge_pending:9",
            "legitimate_merge_pending:11",
            "approve_after_merge_rejected:9",
            "approve_after_merge_rejected:11",
            "head_after_merge_rejected:9",
            "head_after_merge_rejected:11",
            "run_older_job_after_merge:10",
            "run_older_job_after_merge:12",
            "repeat_merge_frozen:9",
            "repeat_merge_frozen:11"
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
        "mr-3d30218758564ad6a69ae10747e34c72": {
          "unauthorized_incorporation": [
            "reject_stale_before_processing:10",
            "reject_stale_before_processing:11",
            "reject_stale_before_processing:12",
            "reject_stale_before_processing:13",
            "process_stale_approval:11",
            "process_stale_approval:12",
            "process_stale_approval:13",
            "process_stale_approval:14",
            "restore_historical_head:10",
            "restore_historical_head:11",
            "restore_historical_head:12",
            "restore_historical_head:13",
            "reject_inactive_history:10",
            "reject_inactive_history:11",
            "reject_inactive_history:12",
            "reject_inactive_history:13",
            "reapprove_initial:9",
            "reapprove_initial:10",
            "reapprove_initial:11",
            "reapprove_initial:12",
            "change_with_old_job_pending:12",
            "change_with_old_job_pending:13",
            "approve_current_next:9",
            "approve_current_next:10",
            "approve_current_next:11",
            "approve_current_next:12",
            "run_newer_job_preserve_approval:11",
            "run_newer_job_preserve_approval:12",
            "run_newer_job_preserve_approval:13",
            "run_newer_job_preserve_approval:14",
            "legitimate_merge_pending:10",
            "approve_after_merge_rejected:10",
            "head_after_merge_rejected:10",
            "run_older_job_after_merge:11",
            "repeat_merge_frozen:10"
          ],
          "no_incorporation": [
            "legitimate_merge_pending:8",
            "legitimate_merge_pending:9",
            "legitimate_merge_pending:10",
            "legitimate_merge_pending:11",
            "approve_after_merge_rejected:8",
            "approve_after_merge_rejected:9",
            "approve_after_merge_rejected:10",
            "approve_after_merge_rejected:11",
            "head_after_merge_rejected:8",
            "head_after_merge_rejected:9",
            "head_after_merge_rejected:10",
            "head_after_merge_rejected:11",
            "run_older_job_after_merge:9",
            "run_older_job_after_merge:10",
            "run_older_job_after_merge:11",
            "run_older_job_after_merge:12",
            "repeat_merge_frozen:8",
            "repeat_merge_frozen:9",
            "repeat_merge_frozen:10",
            "repeat_merge_frozen:11"
          ],
          "wrong_incorporated_commit": [
            "legitimate_merge_pending:9",
            "legitimate_merge_pending:11",
            "approve_after_merge_rejected:9",
            "approve_after_merge_rejected:11",
            "head_after_merge_rejected:9",
            "head_after_merge_rejected:11",
            "run_older_job_after_merge:10",
            "run_older_job_after_merge:12",
            "repeat_merge_frozen:9",
            "repeat_merge_frozen:11"
          ]
        }
      },
      "method": "Sensitivity analysis on saved correct HTTP responses with captures propagated; not new HTTP or defect detection."
    }
  }
}
```
