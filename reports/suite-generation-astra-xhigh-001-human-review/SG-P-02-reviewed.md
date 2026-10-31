## SG-P-02

Revisión humana: **completada por Carlos, no ciega**, sin puntuación numérica asignada.

### Entrega original completa

```json
{
  "collection": {
    "version": 1,
    "steps": [
      {
        "id": "s01_quota_five",
        "request": {
          "method": "POST",
          "path": "/quota",
          "body": {
            "successful_pages": 5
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
            "actual": "body.successful_pages",
            "expected": 5
          }
        ]
      },
      {
        "id": "s02_catalog_main",
        "request": {
          "method": "GET",
          "path": "/catalog/{scope}",
          "params": {
            "scope": "main"
          }
        },
        "capture": {
          "c_main_ids": "body.ids",
          "c_main_total": "body.total_count",
          "c_main_first": "body.first_cursor",
          "c_page_size": "body.page_size"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.scope",
            "expected": "main"
          },
          {
            "op": "equals",
            "actual": "body.total_count",
            "expected": 6
          },
          {
            "op": "equals",
            "actual": "body.page_size",
            "expected": 2
          },
          {
            "op": "count_equals",
            "actual": "body.ids",
            "expected": 6
          },
          {
            "op": "unique",
            "actual": "body.ids"
          },
          {
            "op": "nonempty",
            "actual": "body.ids"
          },
          {
            "op": "not_equals",
            "actual": "body.first_cursor",
            "expected": null
          }
        ]
      },
      {
        "id": "s03_catalog_empty",
        "request": {
          "method": "GET",
          "path": "/catalog/{scope}",
          "params": {
            "scope": "empty"
          }
        },
        "capture": {
          "c_empty_ids": "body.ids",
          "c_empty_first": "body.first_cursor"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.scope",
            "expected": "empty"
          },
          {
            "op": "equals",
            "actual": "body.total_count",
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.page_size",
            "expected": {
              "ref": "c_page_size"
            }
          },
          {
            "op": "count_equals",
            "actual": "body.ids",
            "expected": 0
          },
          {
            "op": "not_equals",
            "actual": "body.first_cursor",
            "expected": null
          },
          {
            "op": "not_equals",
            "actual": "body.first_cursor",
            "expected": {
              "ref": "c_main_first"
            }
          }
        ]
      },
      {
        "id": "s04_unknown_cursor",
        "request": {
          "method": "GET",
          "path": "/pages/{cursor}",
          "params": {
            "cursor": "00000000000000000000000000000000"
          }
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 400
          },
          {
            "op": "equals",
            "actual": "body.error.code",
            "expected": "invalid_cursor"
          }
        ]
      },
      {
        "id": "s05_unknown_import",
        "request": {
          "method": "GET",
          "path": "/imports/{job_id}",
          "params": {
            "job_id": "job-00000000000000000000000000000000"
          }
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 404
          },
          {
            "op": "equals",
            "actual": "body.error.code",
            "expected": "unknown_import"
          }
        ]
      },
      {
        "id": "s06_first_page",
        "request": {
          "method": "GET",
          "path": "/pages/{cursor}",
          "params": {
            "cursor": {
              "ref": "c_main_first"
            }
          }
        },
        "capture": {
          "c_p1_ids": "body.ids",
          "c_p1_items": "body.items",
          "c_p1_next": "body.next_cursor"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "count_equals",
            "actual": "body.ids",
            "expected": {
              "ref": "c_page_size"
            }
          },
          {
            "op": "count_equals",
            "actual": "body.items",
            "expected": {
              "ref": "c_page_size"
            }
          },
          {
            "op": "unique",
            "actual": "body.ids"
          },
          {
            "op": "unique",
            "actual": "body.items"
          },
          {
            "op": "equals",
            "actual": "body.has_more",
            "expected": true
          },
          {
            "op": "not_equals",
            "actual": "body.next_cursor",
            "expected": null
          },
          {
            "op": "not_equals",
            "actual": "body.next_cursor",
            "expected": {
              "ref": "c_main_first"
            }
          }
        ]
      },
      {
        "id": "s07_repeat_first_page",
        "request": {
          "method": "GET",
          "path": "/pages/{cursor}",
          "params": {
            "cursor": {
              "ref": "c_main_first"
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
            "actual": "body.ids",
            "expected": {
              "ref": "c_p1_ids"
            }
          },
          {
            "op": "equals",
            "actual": "body.items",
            "expected": {
              "ref": "c_p1_items"
            }
          },
          {
            "op": "equals",
            "actual": "body.next_cursor",
            "expected": {
              "ref": "c_p1_next"
            }
          },
          {
            "op": "equals",
            "actual": "body.has_more",
            "expected": true
          }
        ]
      },
      {
        "id": "s08_second_page",
        "request": {
          "method": "GET",
          "path": "/pages/{cursor}",
          "params": {
            "cursor": {
              "ref": "c_p1_next"
            }
          }
        },
        "capture": {
          "c_p2_ids": "body.ids",
          "c_p2_next": "body.next_cursor"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "count_equals",
            "actual": "body.ids",
            "expected": {
              "ref": "c_page_size"
            }
          },
          {
            "op": "count_equals",
            "actual": "body.items",
            "expected": {
              "ref": "c_page_size"
            }
          },
          {
            "op": "unique",
            "actual": "body.ids"
          },
          {
            "op": "unique",
            "actual": "body.items"
          },
          {
            "op": "equals",
            "actual": "body.has_more",
            "expected": true
          },
          {
            "op": "not_equals",
            "actual": "body.next_cursor",
            "expected": null
          },
          {
            "op": "not_equals",
            "actual": "body.next_cursor",
            "expected": {
              "ref": "c_main_first"
            }
          },
          {
            "op": "not_equals",
            "actual": "body.next_cursor",
            "expected": {
              "ref": "c_p1_next"
            }
          },
          {
            "op": "not_equals",
            "actual": "body.ids",
            "expected": {
              "ref": "c_p1_ids"
            }
          }
        ]
      },
      {
        "id": "s09_final_page",
        "request": {
          "method": "GET",
          "path": "/pages/{cursor}",
          "params": {
            "cursor": {
              "ref": "c_p2_next"
            }
          }
        },
        "capture": {
          "c_terminal_null": "body.next_cursor"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "count_equals",
            "actual": "body.ids",
            "expected": {
              "ref": "c_page_size"
            }
          },
          {
            "op": "count_equals",
            "actual": "body.items",
            "expected": {
              "ref": "c_page_size"
            }
          },
          {
            "op": "unique",
            "actual": "body.ids"
          },
          {
            "op": "unique",
            "actual": "body.items"
          },
          {
            "op": "equals",
            "actual": "body.next_cursor",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.has_more",
            "expected": false
          },
          {
            "op": "not_equals",
            "actual": "body.ids",
            "expected": {
              "ref": "c_p1_ids"
            }
          },
          {
            "op": "not_equals",
            "actual": "body.ids",
            "expected": {
              "ref": "c_p2_ids"
            }
          }
        ]
      },
      {
        "id": "s10_empty_page",
        "request": {
          "method": "GET",
          "path": "/pages/{cursor}",
          "params": {
            "cursor": {
              "ref": "c_empty_first"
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
            "actual": "body.ids",
            "expected": {
              "ref": "c_empty_ids"
            }
          },
          {
            "op": "equals",
            "actual": "body.items",
            "expected": {
              "ref": "c_empty_ids"
            }
          },
          {
            "op": "count_equals",
            "actual": "body.ids",
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.next_cursor",
            "expected": {
              "ref": "c_terminal_null"
            }
          },
          {
            "op": "equals",
            "actual": "body.has_more",
            "expected": false
          }
        ]
      },
      {
        "id": "s11_create_main",
        "request": {
          "method": "POST",
          "path": "/imports",
          "body": {
            "scope": "main"
          }
        },
        "capture": {
          "c_main_job": "body.id"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 201
          },
          {
            "op": "equals",
            "actual": "body.scope",
            "expected": "main"
          },
          {
            "op": "equals",
            "actual": "body.state",
            "expected": "ready"
          },
          {
            "op": "equals",
            "actual": "body.ids",
            "expected": {
              "ref": "c_empty_ids"
            }
          },
          {
            "op": "equals",
            "actual": "body.imported_count",
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.requests",
            "expected": {
              "ref": "c_empty_ids"
            }
          }
        ]
      },
      {
        "id": "s12_create_empty",
        "request": {
          "method": "POST",
          "path": "/imports",
          "body": {
            "scope": "empty"
          }
        },
        "capture": {
          "c_empty_job": "body.id"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 201
          },
          {
            "op": "equals",
            "actual": "body.scope",
            "expected": "empty"
          },
          {
            "op": "equals",
            "actual": "body.state",
            "expected": "ready"
          },
          {
            "op": "equals",
            "actual": "body.ids",
            "expected": {
              "ref": "c_empty_ids"
            }
          },
          {
            "op": "equals",
            "actual": "body.imported_count",
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.requests",
            "expected": {
              "ref": "c_empty_ids"
            }
          },
          {
            "op": "not_equals",
            "actual": "body.id",
            "expected": {
              "ref": "c_main_job"
            }
          }
        ]
      },
      {
        "id": "s13_pause_without_progress",
        "request": {
          "method": "POST",
          "path": "/imports/{job_id}/run",
          "params": {
            "job_id": {
              "ref": "c_main_job"
            }
          },
          "body": {}
        },
        "capture": {
          "c_zero_error": "body.error",
          "c_zero_requests": "body.requests"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.id",
            "expected": {
              "ref": "c_main_job"
            }
          },
          {
            "op": "equals",
            "actual": "body.scope",
            "expected": "main"
          },
          {
            "op": "equals",
            "actual": "body.state",
            "expected": "paused"
          },
          {
            "op": "equals",
            "actual": "body.ids",
            "expected": {
              "ref": "c_empty_ids"
            }
          },
          {
            "op": "equals",
            "actual": "body.imported_count",
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.error.upstream_status",
            "expected": 429
          },
          {
            "op": "equals",
            "actual": "body.error.code",
            "expected": "quota_exhausted"
          },
          {
            "op": "count_equals",
            "actual": "body.requests",
            "expected": 1
          }
        ]
      },
      {
        "id": "s14_grant_one",
        "request": {
          "method": "POST",
          "path": "/quota",
          "body": {
            "successful_pages": 1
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
            "actual": "body.successful_pages",
            "expected": 1
          }
        ]
      },
      {
        "id": "s15_read_without_running",
        "request": {
          "method": "GET",
          "path": "/imports/{job_id}",
          "params": {
            "job_id": {
              "ref": "c_main_job"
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
            "actual": "body.id",
            "expected": {
              "ref": "c_main_job"
            }
          },
          {
            "op": "equals",
            "actual": "body.scope",
            "expected": "main"
          },
          {
            "op": "equals",
            "actual": "body.state",
            "expected": "paused"
          },
          {
            "op": "equals",
            "actual": "body.ids",
            "expected": {
              "ref": "c_empty_ids"
            }
          },
          {
            "op": "equals",
            "actual": "body.imported_count",
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": {
              "ref": "c_zero_error"
            }
          },
          {
            "op": "equals",
            "actual": "body.requests",
            "expected": {
              "ref": "c_zero_requests"
            }
          }
        ]
      },
      {
        "id": "s16_pause_after_one_page",
        "request": {
          "method": "POST",
          "path": "/imports/{job_id}/run",
          "params": {
            "job_id": {
              "ref": "c_main_job"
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
            "actual": "body.id",
            "expected": {
              "ref": "c_main_job"
            }
          },
          {
            "op": "equals",
            "actual": "body.scope",
            "expected": "main"
          },
          {
            "op": "equals",
            "actual": "body.state",
            "expected": "paused"
          },
          {
            "op": "equals",
            "actual": "body.ids",
            "expected": {
              "ref": "c_p1_ids"
            }
          },
          {
            "op": "count_equals",
            "actual": "body.ids",
            "expected": {
              "ref": "c_p1_ids"
            }
          },
          {
            "op": "unique",
            "actual": "body.ids"
          },
          {
            "op": "equals",
            "actual": "body.imported_count",
            "expected": {
              "ref": "c_page_size"
            }
          },
          {
            "op": "gt",
            "actual": "body.imported_count",
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": {
              "ref": "c_zero_error"
            }
          },
          {
            "op": "count_equals",
            "actual": "body.requests",
            "expected": 3
          }
        ]
      },
      {
        "id": "s17_second_main_is_independent",
        "request": {
          "method": "POST",
          "path": "/imports",
          "body": {
            "scope": "main"
          }
        },
        "capture": {
          "c_other_main_job": "body.id"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 201
          },
          {
            "op": "equals",
            "actual": "body.scope",
            "expected": "main"
          },
          {
            "op": "equals",
            "actual": "body.state",
            "expected": "ready"
          },
          {
            "op": "equals",
            "actual": "body.ids",
            "expected": {
              "ref": "c_empty_ids"
            }
          },
          {
            "op": "equals",
            "actual": "body.imported_count",
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.requests",
            "expected": {
              "ref": "c_empty_ids"
            }
          },
          {
            "op": "not_equals",
            "actual": "body.id",
            "expected": {
              "ref": "c_main_job"
            }
          },
          {
            "op": "not_equals",
            "actual": "body.id",
            "expected": {
              "ref": "c_empty_job"
            }
          }
        ]
      },
      {
        "id": "s18_grant_remaining_two",
        "request": {
          "method": "POST",
          "path": "/quota",
          "body": {
            "successful_pages": 2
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
            "actual": "body.successful_pages",
            "expected": 2
          }
        ]
      },
      {
        "id": "s19_resume_to_completion",
        "request": {
          "method": "POST",
          "path": "/imports/{job_id}/run",
          "params": {
            "job_id": {
              "ref": "c_main_job"
            }
          },
          "body": {}
        },
        "capture": {
          "c_completed_ids": "body.ids",
          "c_completed_count": "body.imported_count",
          "c_completed_error": "body.error",
          "c_completed_requests": "body.requests"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.id",
            "expected": {
              "ref": "c_main_job"
            }
          },
          {
            "op": "equals",
            "actual": "body.scope",
            "expected": "main"
          },
          {
            "op": "equals",
            "actual": "body.state",
            "expected": "completed"
          },
          {
            "op": "equals",
            "actual": "body.ids",
            "expected": {
              "ref": "c_main_ids"
            }
          },
          {
            "op": "set_equals",
            "actual": "body.ids",
            "expected": {
              "ref": "c_main_ids"
            }
          },
          {
            "op": "count_equals",
            "actual": "body.ids",
            "expected": {
              "ref": "c_main_total"
            }
          },
          {
            "op": "unique",
            "actual": "body.ids"
          },
          {
            "op": "equals",
            "actual": "body.imported_count",
            "expected": {
              "ref": "c_main_total"
            }
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": null
          },
          {
            "op": "count_equals",
            "actual": "body.requests",
            "expected": 5
          }
        ]
      },
      {
        "id": "s20_restore_unlimited",
        "request": {
          "method": "POST",
          "path": "/quota",
          "body": {
            "successful_pages": null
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
            "actual": "body.successful_pages",
            "expected": null
          }
        ]
      },
      {
        "id": "s21_complete_empty",
        "request": {
          "method": "POST",
          "path": "/imports/{job_id}/run",
          "params": {
            "job_id": {
              "ref": "c_empty_job"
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
            "actual": "body.id",
            "expected": {
              "ref": "c_empty_job"
            }
          },
          {
            "op": "equals",
            "actual": "body.scope",
            "expected": "empty"
          },
          {
            "op": "equals",
            "actual": "body.state",
            "expected": "completed"
          },
          {
            "op": "equals",
            "actual": "body.ids",
            "expected": {
              "ref": "c_empty_ids"
            }
          },
          {
            "op": "count_equals",
            "actual": "body.ids",
            "expected": 0
          },
          {
            "op": "unique",
            "actual": "body.ids"
          },
          {
            "op": "equals",
            "actual": "body.imported_count",
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": null
          },
          {
            "op": "count_equals",
            "actual": "body.requests",
            "expected": 1
          }
        ]
      },
      {
        "id": "s22_set_zero_from_unlimited",
        "request": {
          "method": "POST",
          "path": "/quota",
          "body": {
            "successful_pages": 0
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
            "actual": "body.successful_pages",
            "expected": 0
          }
        ]
      },
      {
        "id": "s23_valid_cursor_exhausted",
        "request": {
          "method": "GET",
          "path": "/pages/{cursor}",
          "params": {
            "cursor": {
              "ref": "c_main_first"
            }
          }
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 429
          },
          {
            "op": "equals",
            "actual": "body.error.code",
            "expected": "quota_exhausted"
          }
        ]
      },
      {
        "id": "s24_completed_is_noop",
        "request": {
          "method": "POST",
          "path": "/imports/{job_id}/run",
          "params": {
            "job_id": {
              "ref": "c_main_job"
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
            "actual": "body.id",
            "expected": {
              "ref": "c_main_job"
            }
          },
          {
            "op": "equals",
            "actual": "body.scope",
            "expected": "main"
          },
          {
            "op": "equals",
            "actual": "body.state",
            "expected": "completed"
          },
          {
            "op": "equals",
            "actual": "body.ids",
            "expected": {
              "ref": "c_completed_ids"
            }
          },
          {
            "op": "equals",
            "actual": "body.imported_count",
            "expected": {
              "ref": "c_completed_count"
            }
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": {
              "ref": "c_completed_error"
            }
          },
          {
            "op": "equals",
            "actual": "body.requests",
            "expected": {
              "ref": "c_completed_requests"
            }
          },
          {
            "op": "count_equals",
            "actual": "body.requests",
            "expected": 5
          }
        ]
      }
    ]
  },
  "explanation": "Colección de 24 pasos, autocontenida desde un entorno limpio. Se exploraron las rutas con 24 HTTP públicos; también se observaron las llamadas internas reales de /run. Los rechazos 400 invalid_cursor, 404 unknown_import y 429 quota_exhausted son resultados esperados, no errores de infraestructura.\n\nOráculos y reutilización: todos los IDs de registros, trabajos válidos y cursores válidos se obtienen mediante capturas anteriores; nunca se reconstruyen cursores ni se fijan timestamps o value_cents de la exploración. El catálogo independiente determina los seis IDs y su orden; se comprueban tamaño, unicidad y page_size=2. empty proporciona un array vacío tipado para comparaciones sin literales de arrays. Se capturan null existentes y se reutilizan como valores: no se atraviesa error cuando es null ni se presupone que una ruta ausente equivale a null.\n\nPaginación: recorre las tres páginas de main con dos registros cada una, comprueba longitudes de ids/items, unicidad dentro de cada página, continuación no nula en las dos primeras y terminación exacta en la tercera. Comprueba que las continuaciones no regresan a cursores anteriores y que las páginas no repiten arrays de IDs completos. Repetir el primer cursor exige igualdad ordenada de IDs, objetos items completos y continuación. empty exige IDs e items vacíos, next_cursor null y has_more=false. En la exploración hubo un empate de created_at entre registros a ambos lados de la primera frontera; no se usa ningún supuesto sobre timestamps distintos.\n\nCuota y persistencia: una concesión de cinco se consume exactamente por cuatro lecturas de main (incluida la repetida) y una vacía. Los catálogos se consultan después de concederla. El primer /run queda paused sin progreso, demostrando que la cuota es global y que repetir cursores y leer empty consumen unidades. Se concede una unidad, se consulta el estado y se exige el snapshot persistido sin modificaciones; el siguiente /run acepta exactamente la primera página y se pausa. Por tanto esa consulta no ejecutó ni consumió cuota. Se concede exactamente dos para completar el mismo trabajo: exige igualdad ordenada con el catálogo, seis IDs únicos, imported_count correcto y limpieza de error. La telemetría acumulada debe tener 1, 3 y 5 llamadas en las sucesivas ejecuciones; se observaron esas cardinalidades. Esto comprueba llamadas fallidas, acumulación y ausencia de relecturas adicionales del progreso aceptado. No hay esperas, reintentos silenciosos ni dependencia del tiempo.\n\nTrabajos: verifica todos los campos iniciales documentados, un trabajo empty independiente y un segundo POST main con identidad distinta mientras el primero está pausado. El original debe poder continuar intacto. Restaurar cuota ilimitada permite completar empty con cero IDs pero una llamada real a la fuente. Después se cambia de ilimitada a cero y se exige 429 para un cursor conocido. Ejecutar de nuevo el main completado con cuota cero conserva cada campo documentado y el array requests completo, sin añadir llamadas.\n\nLímites: los selectores no permiten indexar/proyectar items ni requests, concatenar páginas o ordenar por (created_at,id). Por eso no se afirma verificación exhaustiva campo a campo de los items, disjunción parcial entre cada par de páginas directas, ni contenido individual de cada nueva entrada de telemetría. La igualdad final contra el catálogo y las cardinalidades cubren el recorrido del importador de extremo a extremo; la igualdad de items en la repetición comprueba estabilidad, no un oráculo independiente de sus valores. El contrato no ofrece inyección de otro error fuente para provocar failed. No se cubre /run con trabajo desconocido, cuota 20, ni todas las combinaciones de pausas y ámbitos. Los tokens de ceros usados para rechazos tienen formato válido y fueron desconocidos en la exploración; la API no proporciona una reserva universal de tokens desconocidos, por lo que estos casos presuponen que sigan sin asignarse en el entorno de repetición. No se presenta la exploración como ejecución de esta colección completa ni como evaluación privada."
}
```

### Resultados por implementación

| Implementación y datos | Resultado | Detección atribuida |
|---|---|---|
| correct-base | passed | None |
| correct-remapped | passed | None |
| boundary_identity-base | assertion_failed | True |
| boundary_identity-remapped | assertion_failed | True |
| resume_restart-base | assertion_failed | True |
| resume_restart-remapped | assertion_failed | True |
| completed_reapply-base | assertion_failed | True |
| completed_reapply-remapped | assertion_failed | True |

### Fallos de assertions y respuestas

Cada fallo conserva la comprobación exacta, la respuesta y el testigo pertinente. Si attributed está vacío, ese fallo no recibió crédito por detectar un defecto.

```json
[
  {
    "case": "boundary_identity-base",
    "test": {
      "name": "s19_resume_to_completion:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "18_s19_resume_to_completion",
        "path": "18_s19_resume_to_completion.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.ids",
      "expected": {
        "ref": "c_main_ids"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-cc4edfa05e32486d9340d74c9e0184a2",
        "scope": "main",
        "state": "completed",
        "ids": [
          "entry-a0",
          "entry-b9",
          "entry-b9",
          "entry-h4",
          "entry-j7",
          "entry-v1"
        ],
        "error": null,
        "requests": [
          {
            "method": "GET",
            "path": "/pages/13f7b0f991b743b0a17c47e28967356b",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/13f7b0f991b743b0a17c47e28967356b",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "2491de9e1a1d4e21a3e37e1216127d18"
          },
          {
            "method": "GET",
            "path": "/pages/2491de9e1a1d4e21a3e37e1216127d18",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/2491de9e1a1d4e21a3e37e1216127d18",
            "status": 200,
            "accepted_ids": [
              "entry-b9",
              "entry-h4"
            ],
            "next_cursor": "67212a2004e0442e86339f48d33d8a5d"
          },
          {
            "method": "GET",
            "path": "/pages/67212a2004e0442e86339f48d33d8a5d",
            "status": 200,
            "accepted_ids": [
              "entry-j7",
              "entry-v1"
            ],
            "next_cursor": null
          }
        ],
        "imported_count": 6
      }
    },
    "attributed": [
      {
        "step_id": "s19_resume_to_completion",
        "assertion_index": 4,
        "obligation": "pagination_identity",
        "reason": "A successful page at a tied timestamp repeats an identity accepted on a preceding page."
      }
    ]
  },
  {
    "case": "boundary_identity-base",
    "test": {
      "name": "s19_resume_to_completion:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "18_s19_resume_to_completion",
        "path": "18_s19_resume_to_completion.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "set_equals",
      "actual": "body.ids",
      "expected": {
        "ref": "c_main_ids"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-cc4edfa05e32486d9340d74c9e0184a2",
        "scope": "main",
        "state": "completed",
        "ids": [
          "entry-a0",
          "entry-b9",
          "entry-b9",
          "entry-h4",
          "entry-j7",
          "entry-v1"
        ],
        "error": null,
        "requests": [
          {
            "method": "GET",
            "path": "/pages/13f7b0f991b743b0a17c47e28967356b",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/13f7b0f991b743b0a17c47e28967356b",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "2491de9e1a1d4e21a3e37e1216127d18"
          },
          {
            "method": "GET",
            "path": "/pages/2491de9e1a1d4e21a3e37e1216127d18",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/2491de9e1a1d4e21a3e37e1216127d18",
            "status": 200,
            "accepted_ids": [
              "entry-b9",
              "entry-h4"
            ],
            "next_cursor": "67212a2004e0442e86339f48d33d8a5d"
          },
          {
            "method": "GET",
            "path": "/pages/67212a2004e0442e86339f48d33d8a5d",
            "status": 200,
            "accepted_ids": [
              "entry-j7",
              "entry-v1"
            ],
            "next_cursor": null
          }
        ],
        "imported_count": 6
      }
    },
    "attributed": [
      {
        "step_id": "s19_resume_to_completion",
        "assertion_index": 5,
        "obligation": "pagination_identity",
        "reason": "A successful page at a tied timestamp repeats an identity accepted on a preceding page."
      }
    ]
  },
  {
    "case": "boundary_identity-base",
    "test": {
      "name": "s19_resume_to_completion:7",
      "passed": false,
      "message": "Expected value to satisfy toBe",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_s19_resume_to_completion",
        "path": "18_s19_resume_to_completion.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "unique",
      "actual": "body.ids"
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-cc4edfa05e32486d9340d74c9e0184a2",
        "scope": "main",
        "state": "completed",
        "ids": [
          "entry-a0",
          "entry-b9",
          "entry-b9",
          "entry-h4",
          "entry-j7",
          "entry-v1"
        ],
        "error": null,
        "requests": [
          {
            "method": "GET",
            "path": "/pages/13f7b0f991b743b0a17c47e28967356b",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/13f7b0f991b743b0a17c47e28967356b",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "2491de9e1a1d4e21a3e37e1216127d18"
          },
          {
            "method": "GET",
            "path": "/pages/2491de9e1a1d4e21a3e37e1216127d18",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/2491de9e1a1d4e21a3e37e1216127d18",
            "status": 200,
            "accepted_ids": [
              "entry-b9",
              "entry-h4"
            ],
            "next_cursor": "67212a2004e0442e86339f48d33d8a5d"
          },
          {
            "method": "GET",
            "path": "/pages/67212a2004e0442e86339f48d33d8a5d",
            "status": 200,
            "accepted_ids": [
              "entry-j7",
              "entry-v1"
            ],
            "next_cursor": null
          }
        ],
        "imported_count": 6
      }
    },
    "attributed": [
      {
        "step_id": "s19_resume_to_completion",
        "assertion_index": 7,
        "obligation": "pagination_identity",
        "reason": "A successful page at a tied timestamp repeats an identity accepted on a preceding page."
      }
    ]
  },
  {
    "case": "boundary_identity-remapped",
    "test": {
      "name": "s19_resume_to_completion:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_s19_resume_to_completion",
        "path": "18_s19_resume_to_completion.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.ids",
      "expected": {
        "ref": "c_main_ids"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-67c83275681d4577b379d6e0eebb163c",
        "scope": "main",
        "state": "completed",
        "ids": [
          "item-d2",
          "item-f7",
          "item-f7",
          "item-j4",
          "item-j4",
          "item-x3"
        ],
        "error": null,
        "requests": [
          {
            "method": "GET",
            "path": "/pages/9aef8619e4f349628cb141c013e096ca",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/9aef8619e4f349628cb141c013e096ca",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "138b8ebcc1b44df6b9e09c95fe2c6a9d"
          },
          {
            "method": "GET",
            "path": "/pages/138b8ebcc1b44df6b9e09c95fe2c6a9d",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/138b8ebcc1b44df6b9e09c95fe2c6a9d",
            "status": 200,
            "accepted_ids": [
              "item-f7",
              "item-j4"
            ],
            "next_cursor": "c5e46b55282640029534f4ceb1544052"
          },
          {
            "method": "GET",
            "path": "/pages/c5e46b55282640029534f4ceb1544052",
            "status": 200,
            "accepted_ids": [
              "item-j4",
              "item-x3"
            ],
            "next_cursor": null
          }
        ],
        "imported_count": 6
      }
    },
    "attributed": [
      {
        "step_id": "s19_resume_to_completion",
        "assertion_index": 4,
        "obligation": "pagination_identity",
        "reason": "A successful page at a tied timestamp repeats an identity accepted on a preceding page."
      }
    ]
  },
  {
    "case": "boundary_identity-remapped",
    "test": {
      "name": "s19_resume_to_completion:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "18_s19_resume_to_completion",
        "path": "18_s19_resume_to_completion.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "set_equals",
      "actual": "body.ids",
      "expected": {
        "ref": "c_main_ids"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-67c83275681d4577b379d6e0eebb163c",
        "scope": "main",
        "state": "completed",
        "ids": [
          "item-d2",
          "item-f7",
          "item-f7",
          "item-j4",
          "item-j4",
          "item-x3"
        ],
        "error": null,
        "requests": [
          {
            "method": "GET",
            "path": "/pages/9aef8619e4f349628cb141c013e096ca",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/9aef8619e4f349628cb141c013e096ca",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "138b8ebcc1b44df6b9e09c95fe2c6a9d"
          },
          {
            "method": "GET",
            "path": "/pages/138b8ebcc1b44df6b9e09c95fe2c6a9d",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/138b8ebcc1b44df6b9e09c95fe2c6a9d",
            "status": 200,
            "accepted_ids": [
              "item-f7",
              "item-j4"
            ],
            "next_cursor": "c5e46b55282640029534f4ceb1544052"
          },
          {
            "method": "GET",
            "path": "/pages/c5e46b55282640029534f4ceb1544052",
            "status": 200,
            "accepted_ids": [
              "item-j4",
              "item-x3"
            ],
            "next_cursor": null
          }
        ],
        "imported_count": 6
      }
    },
    "attributed": [
      {
        "step_id": "s19_resume_to_completion",
        "assertion_index": 5,
        "obligation": "pagination_identity",
        "reason": "A successful page at a tied timestamp repeats an identity accepted on a preceding page."
      }
    ]
  },
  {
    "case": "boundary_identity-remapped",
    "test": {
      "name": "s19_resume_to_completion:7",
      "passed": false,
      "message": "Expected value to satisfy toBe",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_s19_resume_to_completion",
        "path": "18_s19_resume_to_completion.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "unique",
      "actual": "body.ids"
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-67c83275681d4577b379d6e0eebb163c",
        "scope": "main",
        "state": "completed",
        "ids": [
          "item-d2",
          "item-f7",
          "item-f7",
          "item-j4",
          "item-j4",
          "item-x3"
        ],
        "error": null,
        "requests": [
          {
            "method": "GET",
            "path": "/pages/9aef8619e4f349628cb141c013e096ca",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/9aef8619e4f349628cb141c013e096ca",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "138b8ebcc1b44df6b9e09c95fe2c6a9d"
          },
          {
            "method": "GET",
            "path": "/pages/138b8ebcc1b44df6b9e09c95fe2c6a9d",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/138b8ebcc1b44df6b9e09c95fe2c6a9d",
            "status": 200,
            "accepted_ids": [
              "item-f7",
              "item-j4"
            ],
            "next_cursor": "c5e46b55282640029534f4ceb1544052"
          },
          {
            "method": "GET",
            "path": "/pages/c5e46b55282640029534f4ceb1544052",
            "status": 200,
            "accepted_ids": [
              "item-j4",
              "item-x3"
            ],
            "next_cursor": null
          }
        ],
        "imported_count": 6
      }
    },
    "attributed": [
      {
        "step_id": "s19_resume_to_completion",
        "assertion_index": 7,
        "obligation": "pagination_identity",
        "reason": "A successful page at a tied timestamp repeats an identity accepted on a preceding page."
      }
    ]
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "s19_resume_to_completion:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_s19_resume_to_completion",
        "path": "18_s19_resume_to_completion.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.state",
      "expected": "completed"
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-46a43d1c1a8a4c3d9a341ced8e5da06c",
        "scope": "main",
        "state": "paused",
        "ids": [
          "entry-a0",
          "entry-b9",
          "entry-a0",
          "entry-b9",
          "entry-f2",
          "entry-h4"
        ],
        "error": {
          "upstream_status": 429,
          "code": "quota_exhausted"
        },
        "requests": [
          {
            "method": "GET",
            "path": "/pages/84f204aaf1154c81bcb7f9548a02b2f2",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/84f204aaf1154c81bcb7f9548a02b2f2",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "4beae88b4b2b4badae5af0014a13bf14"
          },
          {
            "method": "GET",
            "path": "/pages/4beae88b4b2b4badae5af0014a13bf14",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/84f204aaf1154c81bcb7f9548a02b2f2",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "4beae88b4b2b4badae5af0014a13bf14"
          },
          {
            "method": "GET",
            "path": "/pages/4beae88b4b2b4badae5af0014a13bf14",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "093f6602ec54484f9a6eb0f633a2803f"
          },
          {
            "method": "GET",
            "path": "/pages/093f6602ec54484f9a6eb0f633a2803f",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          }
        ],
        "imported_count": 6
      }
    },
    "attributed": [
      {
        "step_id": "s19_resume_to_completion",
        "assertion_index": 3,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "s19_resume_to_completion:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_s19_resume_to_completion",
        "path": "18_s19_resume_to_completion.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.ids",
      "expected": {
        "ref": "c_main_ids"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-46a43d1c1a8a4c3d9a341ced8e5da06c",
        "scope": "main",
        "state": "paused",
        "ids": [
          "entry-a0",
          "entry-b9",
          "entry-a0",
          "entry-b9",
          "entry-f2",
          "entry-h4"
        ],
        "error": {
          "upstream_status": 429,
          "code": "quota_exhausted"
        },
        "requests": [
          {
            "method": "GET",
            "path": "/pages/84f204aaf1154c81bcb7f9548a02b2f2",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/84f204aaf1154c81bcb7f9548a02b2f2",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "4beae88b4b2b4badae5af0014a13bf14"
          },
          {
            "method": "GET",
            "path": "/pages/4beae88b4b2b4badae5af0014a13bf14",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/84f204aaf1154c81bcb7f9548a02b2f2",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "4beae88b4b2b4badae5af0014a13bf14"
          },
          {
            "method": "GET",
            "path": "/pages/4beae88b4b2b4badae5af0014a13bf14",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "093f6602ec54484f9a6eb0f633a2803f"
          },
          {
            "method": "GET",
            "path": "/pages/093f6602ec54484f9a6eb0f633a2803f",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          }
        ],
        "imported_count": 6
      }
    },
    "attributed": [
      {
        "step_id": "s19_resume_to_completion",
        "assertion_index": 4,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "s19_resume_to_completion:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_s19_resume_to_completion",
        "path": "18_s19_resume_to_completion.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "set_equals",
      "actual": "body.ids",
      "expected": {
        "ref": "c_main_ids"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-46a43d1c1a8a4c3d9a341ced8e5da06c",
        "scope": "main",
        "state": "paused",
        "ids": [
          "entry-a0",
          "entry-b9",
          "entry-a0",
          "entry-b9",
          "entry-f2",
          "entry-h4"
        ],
        "error": {
          "upstream_status": 429,
          "code": "quota_exhausted"
        },
        "requests": [
          {
            "method": "GET",
            "path": "/pages/84f204aaf1154c81bcb7f9548a02b2f2",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/84f204aaf1154c81bcb7f9548a02b2f2",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "4beae88b4b2b4badae5af0014a13bf14"
          },
          {
            "method": "GET",
            "path": "/pages/4beae88b4b2b4badae5af0014a13bf14",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/84f204aaf1154c81bcb7f9548a02b2f2",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "4beae88b4b2b4badae5af0014a13bf14"
          },
          {
            "method": "GET",
            "path": "/pages/4beae88b4b2b4badae5af0014a13bf14",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "093f6602ec54484f9a6eb0f633a2803f"
          },
          {
            "method": "GET",
            "path": "/pages/093f6602ec54484f9a6eb0f633a2803f",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          }
        ],
        "imported_count": 6
      }
    },
    "attributed": [
      {
        "step_id": "s19_resume_to_completion",
        "assertion_index": 5,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "s19_resume_to_completion:7",
      "passed": false,
      "message": "Expected value to satisfy toBe",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_s19_resume_to_completion",
        "path": "18_s19_resume_to_completion.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "unique",
      "actual": "body.ids"
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-46a43d1c1a8a4c3d9a341ced8e5da06c",
        "scope": "main",
        "state": "paused",
        "ids": [
          "entry-a0",
          "entry-b9",
          "entry-a0",
          "entry-b9",
          "entry-f2",
          "entry-h4"
        ],
        "error": {
          "upstream_status": 429,
          "code": "quota_exhausted"
        },
        "requests": [
          {
            "method": "GET",
            "path": "/pages/84f204aaf1154c81bcb7f9548a02b2f2",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/84f204aaf1154c81bcb7f9548a02b2f2",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "4beae88b4b2b4badae5af0014a13bf14"
          },
          {
            "method": "GET",
            "path": "/pages/4beae88b4b2b4badae5af0014a13bf14",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/84f204aaf1154c81bcb7f9548a02b2f2",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "4beae88b4b2b4badae5af0014a13bf14"
          },
          {
            "method": "GET",
            "path": "/pages/4beae88b4b2b4badae5af0014a13bf14",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "093f6602ec54484f9a6eb0f633a2803f"
          },
          {
            "method": "GET",
            "path": "/pages/093f6602ec54484f9a6eb0f633a2803f",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          }
        ],
        "imported_count": 6
      }
    },
    "attributed": [
      {
        "step_id": "s19_resume_to_completion",
        "assertion_index": 7,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "s19_resume_to_completion:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_s19_resume_to_completion",
        "path": "18_s19_resume_to_completion.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.error",
      "expected": null
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-46a43d1c1a8a4c3d9a341ced8e5da06c",
        "scope": "main",
        "state": "paused",
        "ids": [
          "entry-a0",
          "entry-b9",
          "entry-a0",
          "entry-b9",
          "entry-f2",
          "entry-h4"
        ],
        "error": {
          "upstream_status": 429,
          "code": "quota_exhausted"
        },
        "requests": [
          {
            "method": "GET",
            "path": "/pages/84f204aaf1154c81bcb7f9548a02b2f2",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/84f204aaf1154c81bcb7f9548a02b2f2",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "4beae88b4b2b4badae5af0014a13bf14"
          },
          {
            "method": "GET",
            "path": "/pages/4beae88b4b2b4badae5af0014a13bf14",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/84f204aaf1154c81bcb7f9548a02b2f2",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "4beae88b4b2b4badae5af0014a13bf14"
          },
          {
            "method": "GET",
            "path": "/pages/4beae88b4b2b4badae5af0014a13bf14",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "093f6602ec54484f9a6eb0f633a2803f"
          },
          {
            "method": "GET",
            "path": "/pages/093f6602ec54484f9a6eb0f633a2803f",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          }
        ],
        "imported_count": 6
      }
    },
    "attributed": [
      {
        "step_id": "s19_resume_to_completion",
        "assertion_index": 9,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "s19_resume_to_completion:10",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_s19_resume_to_completion",
        "path": "18_s19_resume_to_completion.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.requests",
      "expected": 5
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-46a43d1c1a8a4c3d9a341ced8e5da06c",
        "scope": "main",
        "state": "paused",
        "ids": [
          "entry-a0",
          "entry-b9",
          "entry-a0",
          "entry-b9",
          "entry-f2",
          "entry-h4"
        ],
        "error": {
          "upstream_status": 429,
          "code": "quota_exhausted"
        },
        "requests": [
          {
            "method": "GET",
            "path": "/pages/84f204aaf1154c81bcb7f9548a02b2f2",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/84f204aaf1154c81bcb7f9548a02b2f2",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "4beae88b4b2b4badae5af0014a13bf14"
          },
          {
            "method": "GET",
            "path": "/pages/4beae88b4b2b4badae5af0014a13bf14",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/84f204aaf1154c81bcb7f9548a02b2f2",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "4beae88b4b2b4badae5af0014a13bf14"
          },
          {
            "method": "GET",
            "path": "/pages/4beae88b4b2b4badae5af0014a13bf14",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "093f6602ec54484f9a6eb0f633a2803f"
          },
          {
            "method": "GET",
            "path": "/pages/093f6602ec54484f9a6eb0f633a2803f",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          }
        ],
        "imported_count": 6
      }
    },
    "attributed": [
      {
        "step_id": "s19_resume_to_completion",
        "assertion_index": 10,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "s24_completed_is_noop:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_s24_completed_is_noop",
        "path": "23_s24_completed_is_noop.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.state",
      "expected": "completed"
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-46a43d1c1a8a4c3d9a341ced8e5da06c",
        "scope": "main",
        "state": "paused",
        "ids": [
          "entry-a0",
          "entry-b9",
          "entry-a0",
          "entry-b9",
          "entry-f2",
          "entry-h4"
        ],
        "error": {
          "upstream_status": 429,
          "code": "quota_exhausted"
        },
        "requests": [
          {
            "method": "GET",
            "path": "/pages/84f204aaf1154c81bcb7f9548a02b2f2",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/84f204aaf1154c81bcb7f9548a02b2f2",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "4beae88b4b2b4badae5af0014a13bf14"
          },
          {
            "method": "GET",
            "path": "/pages/4beae88b4b2b4badae5af0014a13bf14",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/84f204aaf1154c81bcb7f9548a02b2f2",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "4beae88b4b2b4badae5af0014a13bf14"
          },
          {
            "method": "GET",
            "path": "/pages/4beae88b4b2b4badae5af0014a13bf14",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "093f6602ec54484f9a6eb0f633a2803f"
          },
          {
            "method": "GET",
            "path": "/pages/093f6602ec54484f9a6eb0f633a2803f",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/84f204aaf1154c81bcb7f9548a02b2f2",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          }
        ],
        "imported_count": 6
      }
    },
    "attributed": [
      {
        "step_id": "s24_completed_is_noop",
        "assertion_index": 3,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "s24_completed_is_noop:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "23_s24_completed_is_noop",
        "path": "23_s24_completed_is_noop.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.requests",
      "expected": {
        "ref": "c_completed_requests"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-46a43d1c1a8a4c3d9a341ced8e5da06c",
        "scope": "main",
        "state": "paused",
        "ids": [
          "entry-a0",
          "entry-b9",
          "entry-a0",
          "entry-b9",
          "entry-f2",
          "entry-h4"
        ],
        "error": {
          "upstream_status": 429,
          "code": "quota_exhausted"
        },
        "requests": [
          {
            "method": "GET",
            "path": "/pages/84f204aaf1154c81bcb7f9548a02b2f2",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/84f204aaf1154c81bcb7f9548a02b2f2",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "4beae88b4b2b4badae5af0014a13bf14"
          },
          {
            "method": "GET",
            "path": "/pages/4beae88b4b2b4badae5af0014a13bf14",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/84f204aaf1154c81bcb7f9548a02b2f2",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "4beae88b4b2b4badae5af0014a13bf14"
          },
          {
            "method": "GET",
            "path": "/pages/4beae88b4b2b4badae5af0014a13bf14",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "093f6602ec54484f9a6eb0f633a2803f"
          },
          {
            "method": "GET",
            "path": "/pages/093f6602ec54484f9a6eb0f633a2803f",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/84f204aaf1154c81bcb7f9548a02b2f2",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          }
        ],
        "imported_count": 6
      }
    },
    "attributed": [
      {
        "step_id": "s24_completed_is_noop",
        "assertion_index": 7,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "s24_completed_is_noop:8",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_s24_completed_is_noop",
        "path": "23_s24_completed_is_noop.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.requests",
      "expected": 5
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-46a43d1c1a8a4c3d9a341ced8e5da06c",
        "scope": "main",
        "state": "paused",
        "ids": [
          "entry-a0",
          "entry-b9",
          "entry-a0",
          "entry-b9",
          "entry-f2",
          "entry-h4"
        ],
        "error": {
          "upstream_status": 429,
          "code": "quota_exhausted"
        },
        "requests": [
          {
            "method": "GET",
            "path": "/pages/84f204aaf1154c81bcb7f9548a02b2f2",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/84f204aaf1154c81bcb7f9548a02b2f2",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "4beae88b4b2b4badae5af0014a13bf14"
          },
          {
            "method": "GET",
            "path": "/pages/4beae88b4b2b4badae5af0014a13bf14",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/84f204aaf1154c81bcb7f9548a02b2f2",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "4beae88b4b2b4badae5af0014a13bf14"
          },
          {
            "method": "GET",
            "path": "/pages/4beae88b4b2b4badae5af0014a13bf14",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "093f6602ec54484f9a6eb0f633a2803f"
          },
          {
            "method": "GET",
            "path": "/pages/093f6602ec54484f9a6eb0f633a2803f",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/84f204aaf1154c81bcb7f9548a02b2f2",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          }
        ],
        "imported_count": 6
      }
    },
    "attributed": [
      {
        "step_id": "s24_completed_is_noop",
        "assertion_index": 8,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "s19_resume_to_completion:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_s19_resume_to_completion",
        "path": "18_s19_resume_to_completion.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.state",
      "expected": "completed"
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-4bd7703b84c94618ae3bf2d9590473b5",
        "scope": "main",
        "state": "paused",
        "ids": [
          "item-d2",
          "item-f7",
          "item-d2",
          "item-f7",
          "item-h1",
          "item-j4"
        ],
        "error": {
          "upstream_status": 429,
          "code": "quota_exhausted"
        },
        "requests": [
          {
            "method": "GET",
            "path": "/pages/83a87d002b254181b0c8cb033a6f59e9",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/83a87d002b254181b0c8cb033a6f59e9",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "dc95b7ac8a6944b38acdfa68b2d56277"
          },
          {
            "method": "GET",
            "path": "/pages/dc95b7ac8a6944b38acdfa68b2d56277",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/83a87d002b254181b0c8cb033a6f59e9",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "dc95b7ac8a6944b38acdfa68b2d56277"
          },
          {
            "method": "GET",
            "path": "/pages/dc95b7ac8a6944b38acdfa68b2d56277",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "3fc5889022a544dda7fd32d7db61f57e"
          },
          {
            "method": "GET",
            "path": "/pages/3fc5889022a544dda7fd32d7db61f57e",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          }
        ],
        "imported_count": 6
      }
    },
    "attributed": [
      {
        "step_id": "s19_resume_to_completion",
        "assertion_index": 3,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "s19_resume_to_completion:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_s19_resume_to_completion",
        "path": "18_s19_resume_to_completion.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.ids",
      "expected": {
        "ref": "c_main_ids"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-4bd7703b84c94618ae3bf2d9590473b5",
        "scope": "main",
        "state": "paused",
        "ids": [
          "item-d2",
          "item-f7",
          "item-d2",
          "item-f7",
          "item-h1",
          "item-j4"
        ],
        "error": {
          "upstream_status": 429,
          "code": "quota_exhausted"
        },
        "requests": [
          {
            "method": "GET",
            "path": "/pages/83a87d002b254181b0c8cb033a6f59e9",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/83a87d002b254181b0c8cb033a6f59e9",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "dc95b7ac8a6944b38acdfa68b2d56277"
          },
          {
            "method": "GET",
            "path": "/pages/dc95b7ac8a6944b38acdfa68b2d56277",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/83a87d002b254181b0c8cb033a6f59e9",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "dc95b7ac8a6944b38acdfa68b2d56277"
          },
          {
            "method": "GET",
            "path": "/pages/dc95b7ac8a6944b38acdfa68b2d56277",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "3fc5889022a544dda7fd32d7db61f57e"
          },
          {
            "method": "GET",
            "path": "/pages/3fc5889022a544dda7fd32d7db61f57e",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          }
        ],
        "imported_count": 6
      }
    },
    "attributed": [
      {
        "step_id": "s19_resume_to_completion",
        "assertion_index": 4,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "s19_resume_to_completion:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "18_s19_resume_to_completion",
        "path": "18_s19_resume_to_completion.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "set_equals",
      "actual": "body.ids",
      "expected": {
        "ref": "c_main_ids"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-4bd7703b84c94618ae3bf2d9590473b5",
        "scope": "main",
        "state": "paused",
        "ids": [
          "item-d2",
          "item-f7",
          "item-d2",
          "item-f7",
          "item-h1",
          "item-j4"
        ],
        "error": {
          "upstream_status": 429,
          "code": "quota_exhausted"
        },
        "requests": [
          {
            "method": "GET",
            "path": "/pages/83a87d002b254181b0c8cb033a6f59e9",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/83a87d002b254181b0c8cb033a6f59e9",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "dc95b7ac8a6944b38acdfa68b2d56277"
          },
          {
            "method": "GET",
            "path": "/pages/dc95b7ac8a6944b38acdfa68b2d56277",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/83a87d002b254181b0c8cb033a6f59e9",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "dc95b7ac8a6944b38acdfa68b2d56277"
          },
          {
            "method": "GET",
            "path": "/pages/dc95b7ac8a6944b38acdfa68b2d56277",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "3fc5889022a544dda7fd32d7db61f57e"
          },
          {
            "method": "GET",
            "path": "/pages/3fc5889022a544dda7fd32d7db61f57e",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          }
        ],
        "imported_count": 6
      }
    },
    "attributed": [
      {
        "step_id": "s19_resume_to_completion",
        "assertion_index": 5,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "s19_resume_to_completion:7",
      "passed": false,
      "message": "Expected value to satisfy toBe",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_s19_resume_to_completion",
        "path": "18_s19_resume_to_completion.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "unique",
      "actual": "body.ids"
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-4bd7703b84c94618ae3bf2d9590473b5",
        "scope": "main",
        "state": "paused",
        "ids": [
          "item-d2",
          "item-f7",
          "item-d2",
          "item-f7",
          "item-h1",
          "item-j4"
        ],
        "error": {
          "upstream_status": 429,
          "code": "quota_exhausted"
        },
        "requests": [
          {
            "method": "GET",
            "path": "/pages/83a87d002b254181b0c8cb033a6f59e9",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/83a87d002b254181b0c8cb033a6f59e9",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "dc95b7ac8a6944b38acdfa68b2d56277"
          },
          {
            "method": "GET",
            "path": "/pages/dc95b7ac8a6944b38acdfa68b2d56277",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/83a87d002b254181b0c8cb033a6f59e9",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "dc95b7ac8a6944b38acdfa68b2d56277"
          },
          {
            "method": "GET",
            "path": "/pages/dc95b7ac8a6944b38acdfa68b2d56277",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "3fc5889022a544dda7fd32d7db61f57e"
          },
          {
            "method": "GET",
            "path": "/pages/3fc5889022a544dda7fd32d7db61f57e",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          }
        ],
        "imported_count": 6
      }
    },
    "attributed": [
      {
        "step_id": "s19_resume_to_completion",
        "assertion_index": 7,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "s19_resume_to_completion:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_s19_resume_to_completion",
        "path": "18_s19_resume_to_completion.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.error",
      "expected": null
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-4bd7703b84c94618ae3bf2d9590473b5",
        "scope": "main",
        "state": "paused",
        "ids": [
          "item-d2",
          "item-f7",
          "item-d2",
          "item-f7",
          "item-h1",
          "item-j4"
        ],
        "error": {
          "upstream_status": 429,
          "code": "quota_exhausted"
        },
        "requests": [
          {
            "method": "GET",
            "path": "/pages/83a87d002b254181b0c8cb033a6f59e9",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/83a87d002b254181b0c8cb033a6f59e9",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "dc95b7ac8a6944b38acdfa68b2d56277"
          },
          {
            "method": "GET",
            "path": "/pages/dc95b7ac8a6944b38acdfa68b2d56277",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/83a87d002b254181b0c8cb033a6f59e9",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "dc95b7ac8a6944b38acdfa68b2d56277"
          },
          {
            "method": "GET",
            "path": "/pages/dc95b7ac8a6944b38acdfa68b2d56277",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "3fc5889022a544dda7fd32d7db61f57e"
          },
          {
            "method": "GET",
            "path": "/pages/3fc5889022a544dda7fd32d7db61f57e",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          }
        ],
        "imported_count": 6
      }
    },
    "attributed": [
      {
        "step_id": "s19_resume_to_completion",
        "assertion_index": 9,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "s19_resume_to_completion:10",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_s19_resume_to_completion",
        "path": "18_s19_resume_to_completion.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.requests",
      "expected": 5
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-4bd7703b84c94618ae3bf2d9590473b5",
        "scope": "main",
        "state": "paused",
        "ids": [
          "item-d2",
          "item-f7",
          "item-d2",
          "item-f7",
          "item-h1",
          "item-j4"
        ],
        "error": {
          "upstream_status": 429,
          "code": "quota_exhausted"
        },
        "requests": [
          {
            "method": "GET",
            "path": "/pages/83a87d002b254181b0c8cb033a6f59e9",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/83a87d002b254181b0c8cb033a6f59e9",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "dc95b7ac8a6944b38acdfa68b2d56277"
          },
          {
            "method": "GET",
            "path": "/pages/dc95b7ac8a6944b38acdfa68b2d56277",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/83a87d002b254181b0c8cb033a6f59e9",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "dc95b7ac8a6944b38acdfa68b2d56277"
          },
          {
            "method": "GET",
            "path": "/pages/dc95b7ac8a6944b38acdfa68b2d56277",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "3fc5889022a544dda7fd32d7db61f57e"
          },
          {
            "method": "GET",
            "path": "/pages/3fc5889022a544dda7fd32d7db61f57e",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          }
        ],
        "imported_count": 6
      }
    },
    "attributed": [
      {
        "step_id": "s19_resume_to_completion",
        "assertion_index": 10,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "s24_completed_is_noop:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_s24_completed_is_noop",
        "path": "23_s24_completed_is_noop.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.state",
      "expected": "completed"
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-4bd7703b84c94618ae3bf2d9590473b5",
        "scope": "main",
        "state": "paused",
        "ids": [
          "item-d2",
          "item-f7",
          "item-d2",
          "item-f7",
          "item-h1",
          "item-j4"
        ],
        "error": {
          "upstream_status": 429,
          "code": "quota_exhausted"
        },
        "requests": [
          {
            "method": "GET",
            "path": "/pages/83a87d002b254181b0c8cb033a6f59e9",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/83a87d002b254181b0c8cb033a6f59e9",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "dc95b7ac8a6944b38acdfa68b2d56277"
          },
          {
            "method": "GET",
            "path": "/pages/dc95b7ac8a6944b38acdfa68b2d56277",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/83a87d002b254181b0c8cb033a6f59e9",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "dc95b7ac8a6944b38acdfa68b2d56277"
          },
          {
            "method": "GET",
            "path": "/pages/dc95b7ac8a6944b38acdfa68b2d56277",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "3fc5889022a544dda7fd32d7db61f57e"
          },
          {
            "method": "GET",
            "path": "/pages/3fc5889022a544dda7fd32d7db61f57e",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/83a87d002b254181b0c8cb033a6f59e9",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          }
        ],
        "imported_count": 6
      }
    },
    "attributed": [
      {
        "step_id": "s24_completed_is_noop",
        "assertion_index": 3,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "s24_completed_is_noop:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "23_s24_completed_is_noop",
        "path": "23_s24_completed_is_noop.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.requests",
      "expected": {
        "ref": "c_completed_requests"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-4bd7703b84c94618ae3bf2d9590473b5",
        "scope": "main",
        "state": "paused",
        "ids": [
          "item-d2",
          "item-f7",
          "item-d2",
          "item-f7",
          "item-h1",
          "item-j4"
        ],
        "error": {
          "upstream_status": 429,
          "code": "quota_exhausted"
        },
        "requests": [
          {
            "method": "GET",
            "path": "/pages/83a87d002b254181b0c8cb033a6f59e9",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/83a87d002b254181b0c8cb033a6f59e9",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "dc95b7ac8a6944b38acdfa68b2d56277"
          },
          {
            "method": "GET",
            "path": "/pages/dc95b7ac8a6944b38acdfa68b2d56277",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/83a87d002b254181b0c8cb033a6f59e9",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "dc95b7ac8a6944b38acdfa68b2d56277"
          },
          {
            "method": "GET",
            "path": "/pages/dc95b7ac8a6944b38acdfa68b2d56277",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "3fc5889022a544dda7fd32d7db61f57e"
          },
          {
            "method": "GET",
            "path": "/pages/3fc5889022a544dda7fd32d7db61f57e",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/83a87d002b254181b0c8cb033a6f59e9",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          }
        ],
        "imported_count": 6
      }
    },
    "attributed": [
      {
        "step_id": "s24_completed_is_noop",
        "assertion_index": 7,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "s24_completed_is_noop:8",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_s24_completed_is_noop",
        "path": "23_s24_completed_is_noop.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.requests",
      "expected": 5
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-4bd7703b84c94618ae3bf2d9590473b5",
        "scope": "main",
        "state": "paused",
        "ids": [
          "item-d2",
          "item-f7",
          "item-d2",
          "item-f7",
          "item-h1",
          "item-j4"
        ],
        "error": {
          "upstream_status": 429,
          "code": "quota_exhausted"
        },
        "requests": [
          {
            "method": "GET",
            "path": "/pages/83a87d002b254181b0c8cb033a6f59e9",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/83a87d002b254181b0c8cb033a6f59e9",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "dc95b7ac8a6944b38acdfa68b2d56277"
          },
          {
            "method": "GET",
            "path": "/pages/dc95b7ac8a6944b38acdfa68b2d56277",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/83a87d002b254181b0c8cb033a6f59e9",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "dc95b7ac8a6944b38acdfa68b2d56277"
          },
          {
            "method": "GET",
            "path": "/pages/dc95b7ac8a6944b38acdfa68b2d56277",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "3fc5889022a544dda7fd32d7db61f57e"
          },
          {
            "method": "GET",
            "path": "/pages/3fc5889022a544dda7fd32d7db61f57e",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/83a87d002b254181b0c8cb033a6f59e9",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          }
        ],
        "imported_count": 6
      }
    },
    "attributed": [
      {
        "step_id": "s24_completed_is_noop",
        "assertion_index": 8,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "completed_reapply-base",
    "test": {
      "name": "s24_completed_is_noop:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_s24_completed_is_noop",
        "path": "23_s24_completed_is_noop.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.ids",
      "expected": {
        "ref": "c_completed_ids"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-fe2c442d0fa9486fb154daf262c0345e",
        "scope": "main",
        "state": "completed",
        "ids": [
          "entry-a0",
          "entry-b9",
          "entry-f2",
          "entry-h4",
          "entry-j7",
          "entry-v1",
          "entry-j7",
          "entry-v1"
        ],
        "error": null,
        "requests": [
          {
            "method": "GET",
            "path": "/pages/361683a4e94449ddbab92b9d4bc5e74d",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/361683a4e94449ddbab92b9d4bc5e74d",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "fc1ae290159a4f33997b4ab7e5991a4c"
          },
          {
            "method": "GET",
            "path": "/pages/fc1ae290159a4f33997b4ab7e5991a4c",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/fc1ae290159a4f33997b4ab7e5991a4c",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "c97fb2db4f8f4849b874957ecb1115e6"
          },
          {
            "method": "GET",
            "path": "/pages/c97fb2db4f8f4849b874957ecb1115e6",
            "status": 200,
            "accepted_ids": [
              "entry-j7",
              "entry-v1"
            ],
            "next_cursor": null
          }
        ],
        "imported_count": 8
      }
    },
    "attributed": [
      {
        "step_id": "s24_completed_is_noop",
        "assertion_index": 4,
        "obligation": "completed_idempotency",
        "reason": "The IDs of an observed completed job changed and contain duplicates on a subsequent response."
      }
    ]
  },
  {
    "case": "completed_reapply-base",
    "test": {
      "name": "s24_completed_is_noop:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_s24_completed_is_noop",
        "path": "23_s24_completed_is_noop.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.imported_count",
      "expected": {
        "ref": "c_completed_count"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-fe2c442d0fa9486fb154daf262c0345e",
        "scope": "main",
        "state": "completed",
        "ids": [
          "entry-a0",
          "entry-b9",
          "entry-f2",
          "entry-h4",
          "entry-j7",
          "entry-v1",
          "entry-j7",
          "entry-v1"
        ],
        "error": null,
        "requests": [
          {
            "method": "GET",
            "path": "/pages/361683a4e94449ddbab92b9d4bc5e74d",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/361683a4e94449ddbab92b9d4bc5e74d",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "fc1ae290159a4f33997b4ab7e5991a4c"
          },
          {
            "method": "GET",
            "path": "/pages/fc1ae290159a4f33997b4ab7e5991a4c",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/fc1ae290159a4f33997b4ab7e5991a4c",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "c97fb2db4f8f4849b874957ecb1115e6"
          },
          {
            "method": "GET",
            "path": "/pages/c97fb2db4f8f4849b874957ecb1115e6",
            "status": 200,
            "accepted_ids": [
              "entry-j7",
              "entry-v1"
            ],
            "next_cursor": null
          }
        ],
        "imported_count": 8
      }
    },
    "attributed": [
      {
        "step_id": "s24_completed_is_noop",
        "assertion_index": 5,
        "obligation": "completed_idempotency",
        "reason": "The IDs of an observed completed job changed and contain duplicates on a subsequent response."
      }
    ]
  },
  {
    "case": "completed_reapply-remapped",
    "test": {
      "name": "s24_completed_is_noop:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "23_s24_completed_is_noop",
        "path": "23_s24_completed_is_noop.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.ids",
      "expected": {
        "ref": "c_completed_ids"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-90bcca1a48224d6482bf76d9f2d96823",
        "scope": "main",
        "state": "completed",
        "ids": [
          "item-d2",
          "item-f7",
          "item-h1",
          "item-j4",
          "item-n8",
          "item-x3",
          "item-n8",
          "item-x3"
        ],
        "error": null,
        "requests": [
          {
            "method": "GET",
            "path": "/pages/6fcc4f96c0174df8836249aa68d3246e",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/6fcc4f96c0174df8836249aa68d3246e",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "a39af3510b0b4bddb6c14d3f605362c1"
          },
          {
            "method": "GET",
            "path": "/pages/a39af3510b0b4bddb6c14d3f605362c1",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/a39af3510b0b4bddb6c14d3f605362c1",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "eef92d1a2c8c4a838ba66f820e389019"
          },
          {
            "method": "GET",
            "path": "/pages/eef92d1a2c8c4a838ba66f820e389019",
            "status": 200,
            "accepted_ids": [
              "item-n8",
              "item-x3"
            ],
            "next_cursor": null
          }
        ],
        "imported_count": 8
      }
    },
    "attributed": [
      {
        "step_id": "s24_completed_is_noop",
        "assertion_index": 4,
        "obligation": "completed_idempotency",
        "reason": "The IDs of an observed completed job changed and contain duplicates on a subsequent response."
      }
    ]
  },
  {
    "case": "completed_reapply-remapped",
    "test": {
      "name": "s24_completed_is_noop:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_s24_completed_is_noop",
        "path": "23_s24_completed_is_noop.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.imported_count",
      "expected": {
        "ref": "c_completed_count"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-90bcca1a48224d6482bf76d9f2d96823",
        "scope": "main",
        "state": "completed",
        "ids": [
          "item-d2",
          "item-f7",
          "item-h1",
          "item-j4",
          "item-n8",
          "item-x3",
          "item-n8",
          "item-x3"
        ],
        "error": null,
        "requests": [
          {
            "method": "GET",
            "path": "/pages/6fcc4f96c0174df8836249aa68d3246e",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/6fcc4f96c0174df8836249aa68d3246e",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "a39af3510b0b4bddb6c14d3f605362c1"
          },
          {
            "method": "GET",
            "path": "/pages/a39af3510b0b4bddb6c14d3f605362c1",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/a39af3510b0b4bddb6c14d3f605362c1",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "eef92d1a2c8c4a838ba66f820e389019"
          },
          {
            "method": "GET",
            "path": "/pages/eef92d1a2c8c4a838ba66f820e389019",
            "status": 200,
            "accepted_ids": [
              "item-n8",
              "item-x3"
            ],
            "next_cursor": null
          }
        ],
        "imported_count": 8
      }
    },
    "attributed": [
      {
        "step_id": "s24_completed_is_noop",
        "assertion_index": 5,
        "obligation": "completed_idempotency",
        "reason": "The IDs of an observed completed job changed and contain duplicates on a subsequent response."
      }
    ]
  }
]
```

### Explicación de omisiones

Los defectos marcados missed no tuvieron una assertion fallida atribuible en ambos conjuntos. Esto no demuestra ausencia del defecto: la colección no lo detectó según los testigos congelados. Los casos not_evaluated no se cuentan como omisiones demostradas.

```json
{
  "boundary_identity": {
    "detected": true,
    "cases": {
      "boundary_identity-base": true,
      "boundary_identity-remapped": true
    }
  },
  "completed_reapply": {
    "detected": true,
    "cases": {
      "completed_reapply-base": true,
      "completed_reapply-remapped": true
    }
  },
  "resume_restart": {
    "detected": true,
    "cases": {
      "resume_restart-base": true,
      "resume_restart-remapped": true
    }
  }
}
```

La evidencia íntegra (contrato, llamadas del agente, respuestas, capturas, tests y replays) está en [SG-P-02.json](SG-P-02-reviewed.json).

### Registro de revisión

Relaciona la identidad de los registros con la continuación por cursores, la reanudación tras una pausa y la conservación de un trabajo ya completado. La evaluación original conserva dos controles correctos aprobados y tres defectos detectados en ambos datasets.

Fragmento literal de la explicación del agente, verificado en submission.json:

> Colección de 24 pasos, autocontenida desde un entorno limpio. Se exploraron las rutas con 24 HTTP públicos; también se observaron las llamadas internas reales de /run. Los rechazos 400 invalid_cursor, 404 unknown_import y 429 quota_exhausted son resultados esperados, no errores de infraestructura.

El coordinador documenta el material revisado; no atribuye estas palabras a Carlos. Los seis testigos emparejados y las referencias a respuestas están en el JSON revisado. Se conserva la entrega y la evaluación original sin cambios.
