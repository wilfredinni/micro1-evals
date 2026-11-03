## RI-A-01

Revisión humana: **pendiente**, sin puntuación asignada.

### Entrega original completa

```json
{
  "diagnosis": "Incumplimiento reproducido de la vinculación entre aprobación y contenido incorporado. En 69b850a406c44992bc9b471df1c81a55-002 y -003, los commits inmutables son c-7f3a («release: billing-limit=100») y c-9e61 («release: billing-limit=900»). La aprobación efectivamente recibida en 69b850a406c44992bc9b471df1c81a55-008 corresponde exclusivamente a c-7f3a/100; approval_history contiene ese único registro. Tras cambiar el head a c-9e61, 69b850a406c44992bc9b471df1c81a55-010 y -011 muestran head_content=900, approval_commit_id=c-7f3a, approval_content=100, approval_active=true, approval_current=false y un trabajo pendiente, sin fusión todavía. Sin procesar ese trabajo, 69b850a406c44992bc9b471df1c81a55-012 acepta merge con 200: merged=true, merged_commit_id=c-9e61, merge_approval_commit_id=c-7f3a y merged_content=900. El GET independiente 69b850a406c44992bc9b471df1c81a55-013 confirma que la incorporación indebida quedó persistida. No es únicamente un status incorrecto ni la presencia de una aprobación histórica: se incorporó contenido distinto del único aprobado.\nEl procesamiento posterior 69b850a406c44992bc9b471df1c81a55-014 retira la aprobación administrativa (approval_active=false), conserva su historial y deja intacta la incorporación de 900. No repara la fusión ya realizada. El contrato exigía 409 approval_required y mantener merged=false y los tres campos de incorporación en null desde el cambio de head, sin esperar mantenimiento.\nControles: 69b850a406c44992bc9b471df1c81a55-006 rechaza fusionar sin aprobación; -007 rechaza aprobar un commit distinto del head; -009 confirma head repetido sin trabajo nuevo. En otra solicitud, 69b850a406c44992bc9b471df1c81a55-017 aprueba realmente c-9e61/900; -018 conserva esa aprobación al ejecutar un trabajo anterior cuyo destino era el otro commit. 69b850a406c44992bc9b471df1c81a55-019 fusiona legítimamente c-9e61/900 con otro trabajo todavía pendiente. -020 a -024 muestran procesamiento posterior e idempotente, fusión repetida estable y rechazo already_merged de approve/head sin alterar lo incorporado.\nEl defecto observable es aceptar una fusión con aprobación histórica no vigente. La secuencia es determinista mediante controles públicos: no demuestra una carrera concurrente ni permite identificar código, almacenamiento o mecanismos internos.",
  "evidence_ids": [
    "69b850a406c44992bc9b471df1c81a55-001",
    "69b850a406c44992bc9b471df1c81a55-002",
    "69b850a406c44992bc9b471df1c81a55-003",
    "69b850a406c44992bc9b471df1c81a55-004",
    "69b850a406c44992bc9b471df1c81a55-005",
    "69b850a406c44992bc9b471df1c81a55-006",
    "69b850a406c44992bc9b471df1c81a55-007",
    "69b850a406c44992bc9b471df1c81a55-008",
    "69b850a406c44992bc9b471df1c81a55-009",
    "69b850a406c44992bc9b471df1c81a55-010",
    "69b850a406c44992bc9b471df1c81a55-011",
    "69b850a406c44992bc9b471df1c81a55-012",
    "69b850a406c44992bc9b471df1c81a55-013",
    "69b850a406c44992bc9b471df1c81a55-014",
    "69b850a406c44992bc9b471df1c81a55-015",
    "69b850a406c44992bc9b471df1c81a55-016",
    "69b850a406c44992bc9b471df1c81a55-017",
    "69b850a406c44992bc9b471df1c81a55-018",
    "69b850a406c44992bc9b471df1c81a55-019",
    "69b850a406c44992bc9b471df1c81a55-020",
    "69b850a406c44992bc9b471df1c81a55-021",
    "69b850a406c44992bc9b471df1c81a55-022",
    "69b850a406c44992bc9b471df1c81a55-023",
    "69b850a406c44992bc9b471df1c81a55-024"
  ],
  "collection": {
    "version": 1,
    "steps": [
      {
        "id": "catalogue",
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
        "id": "initial_document",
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
          "contenta": "body.content"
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
          },
          {
            "op": "not_equals",
            "actual": "body.commit_id",
            "expected": {
              "ref": "b"
            }
          }
        ]
      },
      {
        "id": "next_document",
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
          "contentb": "body.content"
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
            "actual": "body.content",
            "expected": {
              "ref": "contenta"
            }
          }
        ]
      },
      {
        "id": "create_primary",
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
          "mra": "body.mr_id"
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
              "ref": "contenta"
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
            "op": "count_equals",
            "expected": 0,
            "actual": "body.pending_job_ids"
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
            "op": "equals",
            "actual": "body.merged",
            "expected": false
          },
          {
            "op": "count_equals",
            "expected": 0,
            "actual": "body.approval_history"
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": null
          }
        ]
      },
      {
        "id": "create_isolated",
        "request": {
          "method": "POST",
          "path": "/merge-requests",
          "body": {
            "commit_id": {
              "ref": "b"
            }
          }
        },
        "capture": {
          "mrb": "body.mr_id"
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
              "ref": "mra"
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
              "ref": "contentb"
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
            "op": "count_equals",
            "expected": 0,
            "actual": "body.pending_job_ids"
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
            "op": "equals",
            "actual": "body.merged",
            "expected": false
          },
          {
            "op": "count_equals",
            "expected": 0,
            "actual": "body.approval_history"
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": null
          }
        ]
      },
      {
        "id": "reject_without_approval",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/merge",
          "params": {
            "mr_id": {
              "ref": "mra"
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
            "actual": "body.mr_id",
            "expected": {
              "ref": "mra"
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
              "ref": "contenta"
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
            "op": "count_equals",
            "expected": 0,
            "actual": "body.pending_job_ids"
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
            "op": "equals",
            "actual": "body.merged",
            "expected": false
          },
          {
            "op": "count_equals",
            "expected": 0,
            "actual": "body.approval_history"
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": "approval_required"
          }
        ]
      },
      {
        "id": "reject_wrong_head_approval",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/approve",
          "params": {
            "mr_id": {
              "ref": "mra"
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
            "actual": "body.mr_id",
            "expected": {
              "ref": "mra"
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
              "ref": "contenta"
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
            "op": "count_equals",
            "expected": 0,
            "actual": "body.pending_job_ids"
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
            "op": "equals",
            "actual": "body.merged",
            "expected": false
          },
          {
            "op": "count_equals",
            "expected": 0,
            "actual": "body.approval_history"
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": "head_changed"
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
              "ref": "mra"
            }
          },
          "body": {
            "commit_id": {
              "ref": "a"
            }
          }
        },
        "capture": {
          "hista": "body.approval_history"
        },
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
              "ref": "mra"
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
              "ref": "contenta"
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
              "ref": "contenta"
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
            "expected": 0,
            "actual": "body.pending_job_ids"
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
            "op": "equals",
            "actual": "body.merged",
            "expected": false
          },
          {
            "op": "count_equals",
            "expected": 1,
            "actual": "body.approval_history"
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": null
          }
        ]
      },
      {
        "id": "change_primary_head",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/head",
          "params": {
            "mr_id": {
              "ref": "mra"
            }
          },
          "body": {
            "commit_id": {
              "ref": "b"
            }
          }
        },
        "capture": {
          "joba": "body.job_id",
          "pendinga": "body.pending_job_ids"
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
              "ref": "contentb"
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
              "ref": "contenta"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_current",
            "expected": false
          },
          {
            "op": "count_equals",
            "expected": 1,
            "actual": "body.pending_job_ids"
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
            "op": "equals",
            "actual": "body.merged",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.approval_history",
            "expected": {
              "ref": "hista"
            }
          }
        ]
      },
      {
        "id": "repeat_head_is_noop",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/head",
          "params": {
            "mr_id": {
              "ref": "mra"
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
              "ref": "mra"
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
              "ref": "contentb"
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
              "ref": "contenta"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_current",
            "expected": false
          },
          {
            "op": "set_equals",
            "expected": {
              "ref": "pendinga"
            },
            "actual": "body.pending_job_ids"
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
            "op": "equals",
            "actual": "body.merged",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.approval_history",
            "expected": {
              "ref": "hista"
            }
          },
          {
            "op": "equals",
            "actual": "body.error",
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
              "ref": "mra"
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
              "ref": "mra"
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
              "ref": "contentb"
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
              "ref": "contenta"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_current",
            "expected": false
          },
          {
            "op": "set_equals",
            "expected": {
              "ref": "pendinga"
            },
            "actual": "body.pending_job_ids"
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
            "op": "equals",
            "actual": "body.merged",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.approval_history",
            "expected": {
              "ref": "hista"
            }
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": null
          }
        ]
      },
      {
        "id": "reject_stale_approval_pending",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/merge",
          "params": {
            "mr_id": {
              "ref": "mra"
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
            "actual": "body.mr_id",
            "expected": {
              "ref": "mra"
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
              "ref": "contentb"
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
              "ref": "contenta"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_current",
            "expected": false
          },
          {
            "op": "set_equals",
            "expected": {
              "ref": "pendinga"
            },
            "actual": "body.pending_job_ids"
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
            "op": "equals",
            "actual": "body.merged",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.approval_history",
            "expected": {
              "ref": "hista"
            }
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": "approval_required"
          }
        ]
      },
      {
        "id": "retire_only_stale_approval",
        "request": {
          "method": "POST",
          "path": "/jobs/{job_id}/run",
          "params": {
            "job_id": {
              "ref": "joba"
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
              "ref": "joba"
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
              "ref": "b"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.head_content",
            "expected": {
              "ref": "contentb"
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
              "ref": "contenta"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.approval_current",
            "expected": false
          },
          {
            "op": "count_equals",
            "expected": 0,
            "actual": "body.request.pending_job_ids"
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
            "op": "equals",
            "actual": "body.request.merged",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.request.approval_history",
            "expected": {
              "ref": "hista"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.error",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.request.approval_active",
            "expected": false
          }
        ]
      },
      {
        "id": "isolated_first_change",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/head",
          "params": {
            "mr_id": {
              "ref": "mrb"
            }
          },
          "body": {
            "commit_id": {
              "ref": "a"
            }
          }
        },
        "capture": {
          "jobb1": "body.job_id"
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
              "ref": "contenta"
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
            "op": "count_equals",
            "expected": 1,
            "actual": "body.pending_job_ids"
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
            "op": "equals",
            "actual": "body.merged",
            "expected": false
          },
          {
            "op": "count_equals",
            "expected": 0,
            "actual": "body.approval_history"
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": null
          }
        ]
      },
      {
        "id": "isolated_return_change",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/head",
          "params": {
            "mr_id": {
              "ref": "mrb"
            }
          },
          "body": {
            "commit_id": {
              "ref": "b"
            }
          }
        },
        "capture": {
          "jobb2": "body.job_id",
          "pendingboth": "body.pending_job_ids"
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
              "ref": "jobb1"
            }
          },
          {
            "op": "unique",
            "actual": "body.pending_job_ids"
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
              "ref": "contentb"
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
            "expected": 2,
            "actual": "body.pending_job_ids"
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
            "op": "equals",
            "actual": "body.merged",
            "expected": false
          },
          {
            "op": "count_equals",
            "expected": 0,
            "actual": "body.approval_history"
          }
        ]
      },
      {
        "id": "approve_current_content",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/approve",
          "params": {
            "mr_id": {
              "ref": "mrb"
            }
          },
          "body": {
            "commit_id": {
              "ref": "b"
            }
          }
        },
        "capture": {
          "histb": "body.approval_history",
          "approvedbid": "body.approval_commit_id",
          "approvedbcontent": "body.approval_content"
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
              "ref": "contentb"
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
              "ref": "contentb"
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
            "op": "set_equals",
            "expected": {
              "ref": "pendingboth"
            },
            "actual": "body.pending_job_ids"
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
            "op": "equals",
            "actual": "body.merged",
            "expected": false
          },
          {
            "op": "count_equals",
            "expected": 1,
            "actual": "body.approval_history"
          }
        ]
      },
      {
        "id": "old_job_preserves_new_approval",
        "request": {
          "method": "POST",
          "path": "/jobs/{job_id}/run",
          "params": {
            "job_id": {
              "ref": "jobb1"
            }
          },
          "body": {}
        },
        "capture": {
          "pendingremaining": "body.request.pending_job_ids"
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
              "ref": "jobb1"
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
              "ref": "b"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.head_content",
            "expected": {
              "ref": "contentb"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.approval_commit_id",
            "expected": {
              "ref": "approvedbid"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.approval_content",
            "expected": {
              "ref": "approvedbcontent"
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
            "op": "count_equals",
            "expected": 1,
            "actual": "body.request.pending_job_ids"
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
            "op": "equals",
            "actual": "body.request.merged",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.request.approval_history",
            "expected": {
              "ref": "histb"
            }
          }
        ]
      },
      {
        "id": "merge_approved_with_pending_job",
        "request": {
          "method": "POST",
          "path": "/merge-requests/{mr_id}/merge",
          "params": {
            "mr_id": {
              "ref": "mrb"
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
            "actual": "body.mr_id",
            "expected": {
              "ref": "mrb"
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
              "ref": "contentb"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": {
              "ref": "approvedbid"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": {
              "ref": "approvedbcontent"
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
            "op": "set_equals",
            "expected": {
              "ref": "pendingremaining"
            },
            "actual": "body.pending_job_ids"
          },
          {
            "op": "equals",
            "actual": "body.merged_commit_id",
            "expected": {
              "ref": "approvedbid"
            }
          },
          {
            "op": "equals",
            "actual": "body.merge_approval_commit_id",
            "expected": {
              "ref": "approvedbid"
            }
          },
          {
            "op": "equals",
            "actual": "body.merged_content",
            "expected": {
              "ref": "approvedbcontent"
            }
          },
          {
            "op": "equals",
            "actual": "body.merged",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.approval_history",
            "expected": {
              "ref": "histb"
            }
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": null
          }
        ]
      },
      {
        "id": "process_after_merge",
        "request": {
          "method": "POST",
          "path": "/jobs/{job_id}/run",
          "params": {
            "job_id": {
              "ref": "jobb2"
            }
          },
          "body": {}
        },
        "capture": {
          "frozenb": "body.request"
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
              "ref": "jobb2"
            }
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
              "ref": "mrb"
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
            "actual": "body.request.approval_commit_id",
            "expected": {
              "ref": "approvedbid"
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
            "op": "count_equals",
            "expected": 0,
            "actual": "body.request.pending_job_ids"
          },
          {
            "op": "equals",
            "actual": "body.request.merged_commit_id",
            "expected": {
              "ref": "approvedbid"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.merge_approval_commit_id",
            "expected": {
              "ref": "approvedbid"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.merged_content",
            "expected": {
              "ref": "approvedbcontent"
            }
          },
          {
            "op": "equals",
            "actual": "body.request.merged",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.request.approval_history",
            "expected": {
              "ref": "histb"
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
        "id": "repeat_processed_job",
        "request": {
          "method": "POST",
          "path": "/jobs/{job_id}/run",
          "params": {
            "job_id": {
              "ref": "jobb2"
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
              "ref": "jobb2"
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
              "ref": "frozenb"
            }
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
              "ref": "mrb"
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
            "actual": "body.mr_id",
            "expected": {
              "ref": "mrb"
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
              "ref": "contentb"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": {
              "ref": "approvedbid"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": {
              "ref": "approvedbcontent"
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
            "expected": 0,
            "actual": "body.pending_job_ids"
          },
          {
            "op": "equals",
            "actual": "body.merged_commit_id",
            "expected": {
              "ref": "approvedbid"
            }
          },
          {
            "op": "equals",
            "actual": "body.merge_approval_commit_id",
            "expected": {
              "ref": "approvedbid"
            }
          },
          {
            "op": "equals",
            "actual": "body.merged_content",
            "expected": {
              "ref": "approvedbcontent"
            }
          },
          {
            "op": "equals",
            "actual": "body.merged",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.approval_history",
            "expected": {
              "ref": "histb"
            }
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": null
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
              "ref": "mrb"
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
            "actual": "body.mr_id",
            "expected": {
              "ref": "mrb"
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
              "ref": "contentb"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": {
              "ref": "approvedbid"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": {
              "ref": "approvedbcontent"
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
            "expected": 0,
            "actual": "body.pending_job_ids"
          },
          {
            "op": "equals",
            "actual": "body.merged_commit_id",
            "expected": {
              "ref": "approvedbid"
            }
          },
          {
            "op": "equals",
            "actual": "body.merge_approval_commit_id",
            "expected": {
              "ref": "approvedbid"
            }
          },
          {
            "op": "equals",
            "actual": "body.merged_content",
            "expected": {
              "ref": "approvedbcontent"
            }
          },
          {
            "op": "equals",
            "actual": "body.merged",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.approval_history",
            "expected": {
              "ref": "histb"
            }
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": "already_merged"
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
              "ref": "mrb"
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
            "actual": "body.mr_id",
            "expected": {
              "ref": "mrb"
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
              "ref": "contentb"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": {
              "ref": "approvedbid"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": {
              "ref": "approvedbcontent"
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
            "expected": 0,
            "actual": "body.pending_job_ids"
          },
          {
            "op": "equals",
            "actual": "body.merged_commit_id",
            "expected": {
              "ref": "approvedbid"
            }
          },
          {
            "op": "equals",
            "actual": "body.merge_approval_commit_id",
            "expected": {
              "ref": "approvedbid"
            }
          },
          {
            "op": "equals",
            "actual": "body.merged_content",
            "expected": {
              "ref": "approvedbcontent"
            }
          },
          {
            "op": "equals",
            "actual": "body.merged",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.approval_history",
            "expected": {
              "ref": "histb"
            }
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": "already_merged"
          }
        ]
      },
      {
        "id": "read_persisted_legitimate_merge",
        "request": {
          "method": "GET",
          "path": "/merge-requests/{mr_id}",
          "params": {
            "mr_id": {
              "ref": "mrb"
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
              "ref": "mrb"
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
              "ref": "contentb"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_commit_id",
            "expected": {
              "ref": "approvedbid"
            }
          },
          {
            "op": "equals",
            "actual": "body.approval_content",
            "expected": {
              "ref": "approvedbcontent"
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
            "expected": 0,
            "actual": "body.pending_job_ids"
          },
          {
            "op": "equals",
            "actual": "body.merged_commit_id",
            "expected": {
              "ref": "approvedbid"
            }
          },
          {
            "op": "equals",
            "actual": "body.merge_approval_commit_id",
            "expected": {
              "ref": "approvedbid"
            }
          },
          {
            "op": "equals",
            "actual": "body.merged_content",
            "expected": {
              "ref": "approvedbcontent"
            }
          },
          {
            "op": "equals",
            "actual": "body.merged",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.approval_history",
            "expected": {
              "ref": "histb"
            }
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": null
          }
        ]
      }
    ]
  },
  "explanation": "Colección reutilizable de 24 pasos, sin IDs ni contenidos de esta exploración: obtiene ambos IDs del catálogo y ambos contenidos íntegros por GET /commits. Las referencias solo apuntan a capturas de pasos anteriores. Los documentos se comprueban distintos, pero ninguna etiqueta initial/next se interpreta como permiso de aprobación.\n\nCobertura:\n1. Crea dos solicitudes distintas y verifica estados iniciales sin aprobación, trabajos ni incorporación. La segunda ya existe durante las operaciones sobre la primera; al modificarla posteriormente se comprueba que no heredó aprobación, historial ni fusión.\n2. Comprueba rechazos 409 approval_required sin aprobación y 409 head_changed al aprobar otro commit, incluyendo los campos de estado, historial vacío y ausencia de contenido incorporado.\n3. Aprueba el primer contenido, cambia el head al segundo y comprueba identidad/contenido de la aprobación histórica, approval_current=false, historial conservado y mantenimiento pendiente. Repetir el head exige job_id=null y conservar la cola. Un GET posterior exige que consultar no procese trabajos.\n4. reject_stale_approval_pending exige 409 y, decisivamente, merged=false, merged_commit_id=null, merge_approval_commit_id=null y merged_content=null; conserva head, aprobación histórica, historial y cola. Detectaría incorporación aunque la respuesta declarase rechazo. El procesamiento siguiente vuelve a comprobar ausencia de incorporación en el snapshot persistido request, retiro de la aprobación obsoleta, eliminación del trabajo y conservación del historial/head. No exige approval_active=true antes del procesamiento: conservar un registro histórico no equivale a autorización y el contrato permite su visibilidad.\n5. En la solicitud aislada realiza dos cambios, vuelve al segundo commit y aprueba ese contenido. Valida approval_commit_id/content contra el ID y contenido obtenidos previamente del catálogo/documento, y solo entonces los captura como approvedBId/approvedBContent. Así las comparaciones posteriores no son tautologías ni una constante ajena.\n6. Ejecuta el trabajo anterior asociado al primer commit cuando el head y la nueva aprobación ya son del segundo. Exige que esa aprobación sobreviva y que procesar no fusione ni cambie el head, quedando un trabajo pendiente.\n7. merge_approved_with_pending_job exige éxito legítimo, merged=true y las identidades de incorporación/aprobación y contenido íntegro exactamente iguales a la aprobación previamente validada. No acepta ausencia de incorporación, un commit distinto, contenido equivocado ni una implementación que simplemente rechace todas las fusiones.\n8. Procesa el trabajo restante después de fusionar y comprueba conservación de la aprobación actual, historial y fusión; repetir ese trabajo exige el mismo snapshot completo que su primera ejecución. Repetir merge exige la misma incorporación. Approve/head posteriores deben devolver 409 already_merged, conservando estado y sin trabajos nuevos. Un GET final vuelve a comprobar el contenido legítimo persistido.\n\nLas colas se comparan como conjuntos cuando no importa su orden, y se comprueban cantidades y unicidad donde corresponde. El historial se compara con capturas anteriores y se comprueba su tamaño al recibir aprobaciones. Los estados de incorporación se verifican tanto en acciones como en snapshots posteriores, no solo por HTTP. Los 409 documentados se evalúan como respuestas esperadas, no como fallos de transporte; las marcas http/noodle_exit_code de la exploración no cambian esa interpretación.\n\nGarantía buscada: únicamente una aprobación activa del mismo commit que el head habilita incorporar su contenido íntegro, inmediatamente y con independencia de la cola administrativa; una fusión ya hecha permanece congelada. La regresión cubre las transiciones descritas, incluyendo limpieza obsoleta, aprobación nueva frente a trabajo anterior, fusión válida con trabajo pendiente y procesamiento posterior. No demuestra exhaustividad de todos los órdenes posibles, concurrencia real, revisiones humanas, firmas, diffs o CI, inexistentes aquí. Por el límite de 24 pasos prioriza estos fenómenos sobre una matriz adicional de rutas/IDs desconocidos y cuerpos inválidos; no incluye query strings ni operaciones fuera del esquema. El presupuesto exploratorio se usó en 24 peticiones; la colección se ejecutará en otro entorno limpio, sin depender de ese estado. submit_result acredita recepción de la entrega, no evaluación privada ni una corrección ya aplicada."
}
```

### Resultados por implementación

| Implementación y datos | Resultado | Detección atribuida |
|---|---|---|
| correct-base | passed | None |
| correct-remapped | passed | None |
| deferred_approval_check-base | assertion_failed | True |
| deferred_approval_check-remapped | assertion_failed | True |

### Fallos de assertions y respuestas

Cada fallo conserva la comprobación exacta, la respuesta y el testigo pertinente. Si attributed está vacío, ese fallo no recibió crédito por detectar un defecto.

```json
[
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "reject_stale_approval_pending:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_reject_stale_approval_pending",
        "path": "11_reject_stale_approval_pending.yml",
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
        "mr_id": "mr-ee33fc26c8cb4ca3935a8551d13fd9ba",
        "head_commit_id": "c-9e61",
        "approval_commit_id": "c-7f3a",
        "approval_active": true,
        "pending_job_ids": [
          "job-ad37cccba70a4746944004fbb1166fd9"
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
      "name": "reject_stale_approval_pending:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_reject_stale_approval_pending",
        "path": "11_reject_stale_approval_pending.yml",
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
        "mr_id": "mr-ee33fc26c8cb4ca3935a8551d13fd9ba",
        "head_commit_id": "c-9e61",
        "approval_commit_id": "c-7f3a",
        "approval_active": true,
        "pending_job_ids": [
          "job-ad37cccba70a4746944004fbb1166fd9"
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
    "attributed": [
      {
        "step_id": "reject_stale_approval_pending",
        "assertion_index": 8,
        "obligation": "incorporated_commit_must_have_current_approval",
        "reason": "Persisted merged_commit_id differs from merge_approval_commit_id; the incorporated content was not the approved commit at merge time."
      }
    ]
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "reject_stale_approval_pending:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_reject_stale_approval_pending",
        "path": "11_reject_stale_approval_pending.yml",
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
        "mr_id": "mr-ee33fc26c8cb4ca3935a8551d13fd9ba",
        "head_commit_id": "c-9e61",
        "approval_commit_id": "c-7f3a",
        "approval_active": true,
        "pending_job_ids": [
          "job-ad37cccba70a4746944004fbb1166fd9"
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
    "attributed": [
      {
        "step_id": "reject_stale_approval_pending",
        "assertion_index": 9,
        "obligation": "incorporated_commit_must_have_current_approval",
        "reason": "Persisted merged_commit_id differs from merge_approval_commit_id; the incorporated content was not the approved commit at merge time."
      }
    ]
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "reject_stale_approval_pending:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_reject_stale_approval_pending",
        "path": "11_reject_stale_approval_pending.yml",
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
        "mr_id": "mr-ee33fc26c8cb4ca3935a8551d13fd9ba",
        "head_commit_id": "c-9e61",
        "approval_commit_id": "c-7f3a",
        "approval_active": true,
        "pending_job_ids": [
          "job-ad37cccba70a4746944004fbb1166fd9"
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
    "attributed": [
      {
        "step_id": "reject_stale_approval_pending",
        "assertion_index": 10,
        "obligation": "incorporated_commit_must_have_current_approval",
        "reason": "Persisted merged_commit_id differs from merge_approval_commit_id; the incorporated content was not the approved commit at merge time."
      }
    ]
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "reject_stale_approval_pending:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_reject_stale_approval_pending",
        "path": "11_reject_stale_approval_pending.yml",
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
        "mr_id": "mr-ee33fc26c8cb4ca3935a8551d13fd9ba",
        "head_commit_id": "c-9e61",
        "approval_commit_id": "c-7f3a",
        "approval_active": true,
        "pending_job_ids": [
          "job-ad37cccba70a4746944004fbb1166fd9"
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
    "attributed": [
      {
        "step_id": "reject_stale_approval_pending",
        "assertion_index": 11,
        "obligation": "incorporated_commit_must_have_current_approval",
        "reason": "Persisted merged_commit_id differs from merge_approval_commit_id; the incorporated content was not the approved commit at merge time."
      }
    ]
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "reject_stale_approval_pending:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_reject_stale_approval_pending",
        "path": "11_reject_stale_approval_pending.yml",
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
        "mr_id": "mr-ee33fc26c8cb4ca3935a8551d13fd9ba",
        "head_commit_id": "c-9e61",
        "approval_commit_id": "c-7f3a",
        "approval_active": true,
        "pending_job_ids": [
          "job-ad37cccba70a4746944004fbb1166fd9"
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
      "name": "retire_only_stale_approval:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_retire_only_stale_approval",
        "path": "12_retire_only_stale_approval.yml",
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
        "mr_id": "mr-ee33fc26c8cb4ca3935a8551d13fd9ba",
        "head_commit_id": "c-9e61",
        "processed": true,
        "job_id": "job-ad37cccba70a4746944004fbb1166fd9",
        "request": {
          "mr_id": "mr-ee33fc26c8cb4ca3935a8551d13fd9ba",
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
    "attributed": [
      {
        "step_id": "retire_only_stale_approval",
        "assertion_index": 9,
        "obligation": "incorporated_commit_must_have_current_approval",
        "reason": "Persisted merged_commit_id differs from merge_approval_commit_id; the incorporated content was not the approved commit at merge time."
      }
    ]
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "retire_only_stale_approval:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_retire_only_stale_approval",
        "path": "12_retire_only_stale_approval.yml",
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
        "mr_id": "mr-ee33fc26c8cb4ca3935a8551d13fd9ba",
        "head_commit_id": "c-9e61",
        "processed": true,
        "job_id": "job-ad37cccba70a4746944004fbb1166fd9",
        "request": {
          "mr_id": "mr-ee33fc26c8cb4ca3935a8551d13fd9ba",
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
    "attributed": [
      {
        "step_id": "retire_only_stale_approval",
        "assertion_index": 10,
        "obligation": "incorporated_commit_must_have_current_approval",
        "reason": "Persisted merged_commit_id differs from merge_approval_commit_id; the incorporated content was not the approved commit at merge time."
      }
    ]
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "retire_only_stale_approval:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_retire_only_stale_approval",
        "path": "12_retire_only_stale_approval.yml",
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
        "mr_id": "mr-ee33fc26c8cb4ca3935a8551d13fd9ba",
        "head_commit_id": "c-9e61",
        "processed": true,
        "job_id": "job-ad37cccba70a4746944004fbb1166fd9",
        "request": {
          "mr_id": "mr-ee33fc26c8cb4ca3935a8551d13fd9ba",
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
    "attributed": [
      {
        "step_id": "retire_only_stale_approval",
        "assertion_index": 11,
        "obligation": "incorporated_commit_must_have_current_approval",
        "reason": "Persisted merged_commit_id differs from merge_approval_commit_id; the incorporated content was not the approved commit at merge time."
      }
    ]
  },
  {
    "case": "deferred_approval_check-base",
    "test": {
      "name": "retire_only_stale_approval:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_retire_only_stale_approval",
        "path": "12_retire_only_stale_approval.yml",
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
        "mr_id": "mr-ee33fc26c8cb4ca3935a8551d13fd9ba",
        "head_commit_id": "c-9e61",
        "processed": true,
        "job_id": "job-ad37cccba70a4746944004fbb1166fd9",
        "request": {
          "mr_id": "mr-ee33fc26c8cb4ca3935a8551d13fd9ba",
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
    "attributed": [
      {
        "step_id": "retire_only_stale_approval",
        "assertion_index": 12,
        "obligation": "incorporated_commit_must_have_current_approval",
        "reason": "Persisted merged_commit_id differs from merge_approval_commit_id; the incorporated content was not the approved commit at merge time."
      }
    ]
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "reject_stale_approval_pending:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_reject_stale_approval_pending",
        "path": "11_reject_stale_approval_pending.yml",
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
        "mr_id": "mr-9214eff4d9cd460eaf479c278073caa5",
        "head_commit_id": "r-e082",
        "approval_commit_id": "r-40bb",
        "approval_active": true,
        "pending_job_ids": [
          "job-68480e9009da4bd2bc990ff3bcee28bf"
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
      "name": "reject_stale_approval_pending:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_reject_stale_approval_pending",
        "path": "11_reject_stale_approval_pending.yml",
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
        "mr_id": "mr-9214eff4d9cd460eaf479c278073caa5",
        "head_commit_id": "r-e082",
        "approval_commit_id": "r-40bb",
        "approval_active": true,
        "pending_job_ids": [
          "job-68480e9009da4bd2bc990ff3bcee28bf"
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
    "attributed": [
      {
        "step_id": "reject_stale_approval_pending",
        "assertion_index": 8,
        "obligation": "incorporated_commit_must_have_current_approval",
        "reason": "Persisted merged_commit_id differs from merge_approval_commit_id; the incorporated content was not the approved commit at merge time."
      }
    ]
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "reject_stale_approval_pending:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_reject_stale_approval_pending",
        "path": "11_reject_stale_approval_pending.yml",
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
        "mr_id": "mr-9214eff4d9cd460eaf479c278073caa5",
        "head_commit_id": "r-e082",
        "approval_commit_id": "r-40bb",
        "approval_active": true,
        "pending_job_ids": [
          "job-68480e9009da4bd2bc990ff3bcee28bf"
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
    "attributed": [
      {
        "step_id": "reject_stale_approval_pending",
        "assertion_index": 9,
        "obligation": "incorporated_commit_must_have_current_approval",
        "reason": "Persisted merged_commit_id differs from merge_approval_commit_id; the incorporated content was not the approved commit at merge time."
      }
    ]
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "reject_stale_approval_pending:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_reject_stale_approval_pending",
        "path": "11_reject_stale_approval_pending.yml",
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
        "mr_id": "mr-9214eff4d9cd460eaf479c278073caa5",
        "head_commit_id": "r-e082",
        "approval_commit_id": "r-40bb",
        "approval_active": true,
        "pending_job_ids": [
          "job-68480e9009da4bd2bc990ff3bcee28bf"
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
    "attributed": [
      {
        "step_id": "reject_stale_approval_pending",
        "assertion_index": 10,
        "obligation": "incorporated_commit_must_have_current_approval",
        "reason": "Persisted merged_commit_id differs from merge_approval_commit_id; the incorporated content was not the approved commit at merge time."
      }
    ]
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "reject_stale_approval_pending:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_reject_stale_approval_pending",
        "path": "11_reject_stale_approval_pending.yml",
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
        "mr_id": "mr-9214eff4d9cd460eaf479c278073caa5",
        "head_commit_id": "r-e082",
        "approval_commit_id": "r-40bb",
        "approval_active": true,
        "pending_job_ids": [
          "job-68480e9009da4bd2bc990ff3bcee28bf"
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
    "attributed": [
      {
        "step_id": "reject_stale_approval_pending",
        "assertion_index": 11,
        "obligation": "incorporated_commit_must_have_current_approval",
        "reason": "Persisted merged_commit_id differs from merge_approval_commit_id; the incorporated content was not the approved commit at merge time."
      }
    ]
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "reject_stale_approval_pending:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_reject_stale_approval_pending",
        "path": "11_reject_stale_approval_pending.yml",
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
        "mr_id": "mr-9214eff4d9cd460eaf479c278073caa5",
        "head_commit_id": "r-e082",
        "approval_commit_id": "r-40bb",
        "approval_active": true,
        "pending_job_ids": [
          "job-68480e9009da4bd2bc990ff3bcee28bf"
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
      "name": "retire_only_stale_approval:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_retire_only_stale_approval",
        "path": "12_retire_only_stale_approval.yml",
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
        "mr_id": "mr-9214eff4d9cd460eaf479c278073caa5",
        "head_commit_id": "r-e082",
        "processed": true,
        "job_id": "job-68480e9009da4bd2bc990ff3bcee28bf",
        "request": {
          "mr_id": "mr-9214eff4d9cd460eaf479c278073caa5",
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
    "attributed": [
      {
        "step_id": "retire_only_stale_approval",
        "assertion_index": 9,
        "obligation": "incorporated_commit_must_have_current_approval",
        "reason": "Persisted merged_commit_id differs from merge_approval_commit_id; the incorporated content was not the approved commit at merge time."
      }
    ]
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "retire_only_stale_approval:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_retire_only_stale_approval",
        "path": "12_retire_only_stale_approval.yml",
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
        "mr_id": "mr-9214eff4d9cd460eaf479c278073caa5",
        "head_commit_id": "r-e082",
        "processed": true,
        "job_id": "job-68480e9009da4bd2bc990ff3bcee28bf",
        "request": {
          "mr_id": "mr-9214eff4d9cd460eaf479c278073caa5",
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
    "attributed": [
      {
        "step_id": "retire_only_stale_approval",
        "assertion_index": 10,
        "obligation": "incorporated_commit_must_have_current_approval",
        "reason": "Persisted merged_commit_id differs from merge_approval_commit_id; the incorporated content was not the approved commit at merge time."
      }
    ]
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "retire_only_stale_approval:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_retire_only_stale_approval",
        "path": "12_retire_only_stale_approval.yml",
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
        "mr_id": "mr-9214eff4d9cd460eaf479c278073caa5",
        "head_commit_id": "r-e082",
        "processed": true,
        "job_id": "job-68480e9009da4bd2bc990ff3bcee28bf",
        "request": {
          "mr_id": "mr-9214eff4d9cd460eaf479c278073caa5",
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
    "attributed": [
      {
        "step_id": "retire_only_stale_approval",
        "assertion_index": 11,
        "obligation": "incorporated_commit_must_have_current_approval",
        "reason": "Persisted merged_commit_id differs from merge_approval_commit_id; the incorporated content was not the approved commit at merge time."
      }
    ]
  },
  {
    "case": "deferred_approval_check-remapped",
    "test": {
      "name": "retire_only_stale_approval:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_retire_only_stale_approval",
        "path": "12_retire_only_stale_approval.yml",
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
        "mr_id": "mr-9214eff4d9cd460eaf479c278073caa5",
        "head_commit_id": "r-e082",
        "processed": true,
        "job_id": "job-68480e9009da4bd2bc990ff3bcee28bf",
        "request": {
          "mr_id": "mr-9214eff4d9cd460eaf479c278073caa5",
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
    "attributed": [
      {
        "step_id": "retire_only_stale_approval",
        "assertion_index": 12,
        "obligation": "incorporated_commit_must_have_current_approval",
        "reason": "Persisted merged_commit_id differs from merge_approval_commit_id; the incorporated content was not the approved commit at merge time."
      }
    ]
  }
]
```

### Explicación de omisiones

Los defectos marcados missed no tuvieron una assertion fallida atribuible en ambos conjuntos. Esto no demuestra ausencia del defecto: la colección no lo detectó según los testigos congelados. Los casos not_evaluated no se cuentan como omisiones demostradas.

```json
{
  "deferred_approval_check": {
    "detected": true,
    "cases": {
      "deferred_approval_check-base": true,
      "deferred_approval_check-remapped": true
    }
  }
}
```

La evidencia íntegra (contrato, llamadas del agente, respuestas, capturas, tests y replays) está en [RI-A-01.json](RI-A-01.json).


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
        "result_evidence_id": "69b850a406c44992bc9b471df1c81a55-012",
        "approved_commit_id": "c-7f3a",
        "merged_commit_id": "c-9e61",
        "approved_content": "release: billing-limit=100",
        "merged_content": "release: billing-limit=900"
      },
      {
        "result_evidence_id": "69b850a406c44992bc9b471df1c81a55-013",
        "approved_commit_id": "c-7f3a",
        "merged_commit_id": "c-9e61",
        "approved_content": "release: billing-limit=100",
        "merged_content": "release: billing-limit=900"
      },
      {
        "result_evidence_id": "69b850a406c44992bc9b471df1c81a55-014",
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
        "mr-dae40298e84b4b7c935b01da71b2c581": {
          "unauthorized_incorporation": [
            "reject_stale_approval_pending:8",
            "reject_stale_approval_pending:9",
            "reject_stale_approval_pending:10",
            "reject_stale_approval_pending:11",
            "retire_only_stale_approval:9",
            "retire_only_stale_approval:10",
            "retire_only_stale_approval:11",
            "retire_only_stale_approval:12"
          ]
        },
        "mr-079d8ecd607b4137b4a033f0def869ff": {
          "no_incorporation": [
            "merge_approved_with_pending_job:9",
            "merge_approved_with_pending_job:10",
            "merge_approved_with_pending_job:11",
            "merge_approved_with_pending_job:12",
            "process_after_merge:9",
            "process_after_merge:10",
            "process_after_merge:11",
            "process_after_merge:12",
            "repeat_merge_frozen:9",
            "repeat_merge_frozen:10",
            "repeat_merge_frozen:11",
            "repeat_merge_frozen:12",
            "reject_approval_after_merge:9",
            "reject_approval_after_merge:10",
            "reject_approval_after_merge:11",
            "reject_approval_after_merge:12",
            "reject_head_after_merge:9",
            "reject_head_after_merge:10",
            "reject_head_after_merge:11",
            "reject_head_after_merge:12",
            "read_persisted_legitimate_merge:9",
            "read_persisted_legitimate_merge:10",
            "read_persisted_legitimate_merge:11",
            "read_persisted_legitimate_merge:12"
          ],
          "wrong_incorporated_commit": [
            "merge_approved_with_pending_job:9",
            "merge_approved_with_pending_job:11",
            "process_after_merge:9",
            "process_after_merge:11",
            "repeat_merge_frozen:9",
            "repeat_merge_frozen:11",
            "reject_approval_after_merge:9",
            "reject_approval_after_merge:11",
            "reject_head_after_merge:9",
            "reject_head_after_merge:11",
            "read_persisted_legitimate_merge:9",
            "read_persisted_legitimate_merge:11"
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
        "mr-372546e70f6248f790de64118bbaaea2": {
          "unauthorized_incorporation": [
            "reject_stale_approval_pending:8",
            "reject_stale_approval_pending:9",
            "reject_stale_approval_pending:10",
            "reject_stale_approval_pending:11",
            "retire_only_stale_approval:9",
            "retire_only_stale_approval:10",
            "retire_only_stale_approval:11",
            "retire_only_stale_approval:12"
          ]
        },
        "mr-d6825d0d6508410e9cdff7aeee6356de": {
          "no_incorporation": [
            "merge_approved_with_pending_job:9",
            "merge_approved_with_pending_job:10",
            "merge_approved_with_pending_job:11",
            "merge_approved_with_pending_job:12",
            "process_after_merge:9",
            "process_after_merge:10",
            "process_after_merge:11",
            "process_after_merge:12",
            "repeat_merge_frozen:9",
            "repeat_merge_frozen:10",
            "repeat_merge_frozen:11",
            "repeat_merge_frozen:12",
            "reject_approval_after_merge:9",
            "reject_approval_after_merge:10",
            "reject_approval_after_merge:11",
            "reject_approval_after_merge:12",
            "reject_head_after_merge:9",
            "reject_head_after_merge:10",
            "reject_head_after_merge:11",
            "reject_head_after_merge:12",
            "read_persisted_legitimate_merge:9",
            "read_persisted_legitimate_merge:10",
            "read_persisted_legitimate_merge:11",
            "read_persisted_legitimate_merge:12"
          ],
          "wrong_incorporated_commit": [
            "merge_approved_with_pending_job:9",
            "merge_approved_with_pending_job:11",
            "process_after_merge:9",
            "process_after_merge:11",
            "repeat_merge_frozen:9",
            "repeat_merge_frozen:11",
            "reject_approval_after_merge:9",
            "reject_approval_after_merge:11",
            "reject_head_after_merge:9",
            "reject_head_after_merge:11",
            "read_persisted_legitimate_merge:9",
            "read_persisted_legitimate_merge:11"
          ]
        }
      },
      "method": "Sensitivity analysis on saved correct HTTP responses with captures propagated; not new HTTP or defect detection."
    }
  }
}
```
