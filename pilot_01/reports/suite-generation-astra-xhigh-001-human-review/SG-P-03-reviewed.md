## SG-P-03

Revisión humana: **completada por Carlos, no ciega**, sin puntuación numérica asignada.

### Entrega original completa

```json
{
  "collection": {
    "version": 1,
    "steps": [
      {
        "id": "unknown_import_before_creation",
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
        "id": "grant_four_direct_pages",
        "request": {
          "method": "POST",
          "path": "/quota",
          "body": {
            "successful_pages": 4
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
            "expected": 4
          }
        ]
      },
      {
        "id": "catalog_main",
        "request": {
          "method": "GET",
          "path": "/catalog/{scope}",
          "params": {
            "scope": "main"
          }
        },
        "capture": {
          "main_ids": "body.ids",
          "main_total": "body.total_count",
          "main_first": "body.first_cursor",
          "page_size": "body.page_size"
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
            "op": "not_equals",
            "actual": "body.first_cursor",
            "expected": null
          }
        ]
      },
      {
        "id": "catalog_empty",
        "request": {
          "method": "GET",
          "path": "/catalog/{scope}",
          "params": {
            "scope": "empty"
          }
        },
        "capture": {
          "empty_ids": "body.ids",
          "empty_total": "body.total_count",
          "empty_first": "body.first_cursor"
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
              "ref": "page_size"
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
              "ref": "main_first"
            }
          }
        ]
      },
      {
        "id": "main_first_page",
        "request": {
          "method": "GET",
          "path": "/pages/{cursor}",
          "params": {
            "cursor": {
              "ref": "main_first"
            }
          }
        },
        "capture": {
          "page_one_ids": "body.ids",
          "page_one_items": "body.items",
          "page_two_cursor": "body.next_cursor"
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
              "ref": "page_size"
            }
          },
          {
            "op": "unique",
            "actual": "body.ids"
          },
          {
            "op": "count_equals",
            "actual": "body.items",
            "expected": {
              "ref": "page_size"
            }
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
              "ref": "main_first"
            }
          }
        ]
      },
      {
        "id": "repeat_identical_cursor",
        "request": {
          "method": "GET",
          "path": "/pages/{cursor}",
          "params": {
            "cursor": {
              "ref": "main_first"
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
              "ref": "page_one_ids"
            }
          },
          {
            "op": "equals",
            "actual": "body.items",
            "expected": {
              "ref": "page_one_items"
            }
          },
          {
            "op": "equals",
            "actual": "body.next_cursor",
            "expected": {
              "ref": "page_two_cursor"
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
        "id": "main_second_page",
        "request": {
          "method": "GET",
          "path": "/pages/{cursor}",
          "params": {
            "cursor": {
              "ref": "page_two_cursor"
            }
          }
        },
        "capture": {
          "page_two_ids": "body.ids",
          "page_two_items": "body.items",
          "page_three_cursor": "body.next_cursor"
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
              "ref": "page_size"
            }
          },
          {
            "op": "unique",
            "actual": "body.ids"
          },
          {
            "op": "count_equals",
            "actual": "body.items",
            "expected": {
              "ref": "page_size"
            }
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
              "ref": "main_first"
            }
          },
          {
            "op": "not_equals",
            "actual": "body.next_cursor",
            "expected": {
              "ref": "page_two_cursor"
            }
          },
          {
            "op": "not_equals",
            "actual": "body.ids",
            "expected": {
              "ref": "page_one_ids"
            }
          },
          {
            "op": "not_equals",
            "actual": "body.items",
            "expected": {
              "ref": "page_one_items"
            }
          }
        ]
      },
      {
        "id": "main_final_page",
        "request": {
          "method": "GET",
          "path": "/pages/{cursor}",
          "params": {
            "cursor": {
              "ref": "page_three_cursor"
            }
          }
        },
        "capture": {
          "terminal_null": "body.next_cursor"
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
              "ref": "page_size"
            }
          },
          {
            "op": "unique",
            "actual": "body.ids"
          },
          {
            "op": "count_equals",
            "actual": "body.items",
            "expected": {
              "ref": "page_size"
            }
          },
          {
            "op": "unique",
            "actual": "body.items"
          },
          {
            "op": "equals",
            "actual": "body.has_more",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.next_cursor",
            "expected": null
          },
          {
            "op": "not_equals",
            "actual": "body.ids",
            "expected": {
              "ref": "page_one_ids"
            }
          },
          {
            "op": "not_equals",
            "actual": "body.ids",
            "expected": {
              "ref": "page_two_ids"
            }
          },
          {
            "op": "not_equals",
            "actual": "body.items",
            "expected": {
              "ref": "page_one_items"
            }
          },
          {
            "op": "not_equals",
            "actual": "body.items",
            "expected": {
              "ref": "page_two_items"
            }
          }
        ]
      },
      {
        "id": "four_successes_exhaust_global_quota",
        "request": {
          "method": "GET",
          "path": "/pages/{cursor}",
          "params": {
            "cursor": {
              "ref": "main_first"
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
        "id": "grant_one_import_page",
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
        "id": "create_main_job",
        "request": {
          "method": "POST",
          "path": "/imports",
          "body": {
            "scope": "main"
          }
        },
        "capture": {
          "main_job": "body.id"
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
              "ref": "empty_ids"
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
            "op": "count_equals",
            "actual": "body.requests",
            "expected": 0
          }
        ]
      },
      {
        "id": "main_pauses_after_first_page",
        "request": {
          "method": "POST",
          "path": "/imports/{job_id}/run",
          "params": {
            "job_id": {
              "ref": "main_job"
            }
          },
          "body": {}
        },
        "capture": {
          "main_pause_error": "body.error",
          "main_pause_requests": "body.requests"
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
              "ref": "main_job"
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
              "ref": "page_one_ids"
            }
          },
          {
            "op": "equals",
            "actual": "body.imported_count",
            "expected": {
              "ref": "page_size"
            }
          },
          {
            "op": "count_equals",
            "actual": "body.ids",
            "expected": {
              "ref": "page_size"
            }
          },
          {
            "op": "unique",
            "actual": "body.ids"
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
            "expected": 2
          }
        ]
      },
      {
        "id": "create_independent_empty_job",
        "request": {
          "method": "POST",
          "path": "/imports",
          "body": {
            "scope": "empty"
          }
        },
        "capture": {
          "empty_job": "body.id"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 201
          },
          {
            "op": "not_equals",
            "actual": "body.id",
            "expected": {
              "ref": "main_job"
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
            "expected": "ready"
          },
          {
            "op": "equals",
            "actual": "body.ids",
            "expected": {
              "ref": "empty_ids"
            }
          },
          {
            "op": "equals",
            "actual": "body.imported_count",
            "expected": {
              "ref": "empty_total"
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
            "expected": 0
          }
        ]
      },
      {
        "id": "empty_pauses_without_progress",
        "request": {
          "method": "POST",
          "path": "/imports/{job_id}/run",
          "params": {
            "job_id": {
              "ref": "empty_job"
            }
          },
          "body": {}
        },
        "capture": {
          "empty_pause_error": "body.error",
          "empty_pause_requests": "body.requests"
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
              "ref": "empty_job"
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
            "expected": "paused"
          },
          {
            "op": "equals",
            "actual": "body.ids",
            "expected": {
              "ref": "empty_ids"
            }
          },
          {
            "op": "equals",
            "actual": "body.imported_count",
            "expected": {
              "ref": "empty_total"
            }
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": {
              "ref": "main_pause_error"
            }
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
        "id": "grant_exactly_two_remaining_pages",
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
        "id": "get_persisted_pause_does_not_run",
        "request": {
          "method": "GET",
          "path": "/imports/{job_id}",
          "params": {
            "job_id": {
              "ref": "main_job"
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
              "ref": "main_job"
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
              "ref": "page_one_ids"
            }
          },
          {
            "op": "equals",
            "actual": "body.imported_count",
            "expected": {
              "ref": "page_size"
            }
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": {
              "ref": "main_pause_error"
            }
          },
          {
            "op": "equals",
            "actual": "body.requests",
            "expected": {
              "ref": "main_pause_requests"
            }
          }
        ]
      },
      {
        "id": "s17_resume_main_without_replaying_accep",
        "request": {
          "method": "POST",
          "path": "/imports/{job_id}/run",
          "params": {
            "job_id": {
              "ref": "main_job"
            }
          },
          "body": {}
        },
        "capture": {
          "main_complete_requests": "body.requests"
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
              "ref": "main_job"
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
              "ref": "main_ids"
            }
          },
          {
            "op": "equals",
            "actual": "body.imported_count",
            "expected": {
              "ref": "main_total"
            }
          },
          {
            "op": "count_equals",
            "actual": "body.ids",
            "expected": {
              "ref": "main_total"
            }
          },
          {
            "op": "unique",
            "actual": "body.ids"
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": null
          },
          {
            "op": "count_equals",
            "actual": "body.requests",
            "expected": 4
          },
          {
            "op": "unique",
            "actual": "body.requests"
          }
        ]
      },
      {
        "id": "grant_one_for_empty_page",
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
        "id": "completed_main_is_idempotent",
        "request": {
          "method": "POST",
          "path": "/imports/{job_id}/run",
          "params": {
            "job_id": {
              "ref": "main_job"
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
              "ref": "main_job"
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
              "ref": "main_ids"
            }
          },
          {
            "op": "equals",
            "actual": "body.imported_count",
            "expected": {
              "ref": "main_total"
            }
          },
          {
            "op": "unique",
            "actual": "body.ids"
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
              "ref": "main_complete_requests"
            }
          }
        ]
      },
      {
        "id": "empty_page_consumes_one_unit",
        "request": {
          "method": "GET",
          "path": "/pages/{cursor}",
          "params": {
            "cursor": {
              "ref": "empty_first"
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
              "ref": "empty_ids"
            }
          },
          {
            "op": "equals",
            "actual": "body.items",
            "expected": {
              "ref": "empty_ids"
            }
          },
          {
            "op": "count_equals",
            "actual": "body.ids",
            "expected": {
              "ref": "empty_total"
            }
          },
          {
            "op": "count_equals",
            "actual": "body.items",
            "expected": {
              "ref": "empty_total"
            }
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
          }
        ]
      },
      {
        "id": "s21_empty_remains_paused_after_direct_e",
        "request": {
          "method": "POST",
          "path": "/imports/{job_id}/run",
          "params": {
            "job_id": {
              "ref": "empty_job"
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
              "ref": "empty_job"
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
            "expected": "paused"
          },
          {
            "op": "equals",
            "actual": "body.ids",
            "expected": {
              "ref": "empty_ids"
            }
          },
          {
            "op": "equals",
            "actual": "body.imported_count",
            "expected": {
              "ref": "empty_total"
            }
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": {
              "ref": "empty_pause_error"
            }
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
            "expected": 2
          }
        ]
      },
      {
        "id": "restore_unlimited_with_captured_null",
        "request": {
          "method": "POST",
          "path": "/quota",
          "body": {
            "successful_pages": {
              "ref": "terminal_null"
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
            "actual": "body.successful_pages",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.successful_pages",
            "expected": {
              "ref": "terminal_null"
            }
          }
        ]
      },
      {
        "id": "resume_empty_to_completion",
        "request": {
          "method": "POST",
          "path": "/imports/{job_id}/run",
          "params": {
            "job_id": {
              "ref": "empty_job"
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
              "ref": "empty_job"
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
              "ref": "empty_ids"
            }
          },
          {
            "op": "equals",
            "actual": "body.imported_count",
            "expected": {
              "ref": "empty_total"
            }
          },
          {
            "op": "count_equals",
            "actual": "body.ids",
            "expected": {
              "ref": "empty_total"
            }
          },
          {
            "op": "unique",
            "actual": "body.ids"
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": null
          },
          {
            "op": "count_equals",
            "actual": "body.requests",
            "expected": 3
          }
        ]
      },
      {
        "id": "syntactically_valid_unknown_cursor",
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
      }
    ]
  },
  "explanation": "24 pasos reutilizables; referencias solo a capturas anteriores, sin fijar IDs, cursores positivos, timestamps ni value_cents. Los valores 6, 2 y 0 vienen del contrato.\n\nCobertura:\n1. Catálogos main/empty: HTTP, scope, tamaño, page_size y unicidad. Se consultan con una concesión de cuatro páginas: no deben consumirla.\n2. Tres páginas main de dos registros siguiendo exclusivamente los cursores recibidos. Se comprueban arrays, cardinalidad, unicidad local, continuaciones no cíclicas, has_more y null final. Repetir el primer cursor exige igualdad JSON de IDs, items y continuación. Tras cuatro GET exitosos, incluida la repetición, el siguiente GET válido exige 429/quota_exhausted.\n3. Dos trabajos independientes, IDs diferentes, ready, arrays vacíos, contador cero y error null. Con una unidad, main pausa con exactamente los IDs de la primera página, contador dos, error 429 y dos llamadas fuente acumuladas. Empty también pausa sin progreso porque la cuota es global.\n4. Después de conceder dos unidades, GET main debe conservar exactamente progreso, error y requests sin ejecutar ni consumir cuota. Reanudar completa el catálogo exactamente en su orden, sin duplicados, error null y cuatro llamadas acumuladas. La cuota exacta y la telemetría detectan relecturas del progreso aceptado.\n5. Con una unidad disponible, repetir main completed conserva todos sus campos contractuales y requests. La página empty posterior aún debe tener éxito usando esa unidad; devuelve arrays vacíos, has_more=false y next_cursor=null. Volver a ejecutar empty debe continuar pausado: también las páginas vacías consumen cuota.\n6. Restauración ilimitada mediante un null capturado de una ruta existente. Empty finalmente completa con cero IDs, error null y tres llamadas acumuladas tras dos pausas sin progreso.\n7. Rechazos explícitos 404/unknown_import, 400/invalid_cursor y 429/quota_exhausted. No se confunden los HTTP negativos esperados con infraestructura.\n\nEvidencia: se realizaron 24 HTTP de exploración. Se observaron tres páginas de dos registros, un empate de timestamp entre páginas, repetición idéntica incluyendo items, página empty vacía, 400/404 con sus códigos, 429 directo, pausa main con dos IDs y dos llamadas, finalización con cuatro llamadas e idempotencia exacta de requests. Empty pausó dos veces sin progreso y completó tras restaurar null con tres llamadas. Las assertions literales ejecutadas pasaron. La colección reorganiza estas observaciones para comprobar consumo exacto y GET persistido con cuota disponible; no se afirma haber reproducido íntegramente la colección entregada.\n\nLímites: los selectores no permiten indexar/proyectar items o requests, concatenar páginas ni calcular (created_at,id). Se verifican tamaños/unicidad de páginas y estabilidad JSON de items; orden y completitud globales se verifican en la importación contra el catálogo independiente. No se demuestra separadamente cada campo de items frente a un inventario de registros, la desunión exacta de las páginas directas ni cada atributo interno de la telemetría. Sí se verifican su longitud, persistencia e invariancia al repetir completed. No hay control público para inducir errores fuente distintos de 429 en un trabajo válido, por lo que no se fuerza failed. No se prueban JSON malformado, concurrencia, todos los valores de cuota (POST 0 y 20), dos creaciones del mismo scope ni el 404 de /run.\n\nEl GET de trabajo desconocido se coloca antes de crear trabajos en el entorno limpio. El cursor negativo usa el centinela de 32 ceros, observado desconocido. El contrato no reserva un token: si otro entorno asignara justamente ese cursor, habría que cambiar esa sonda negativa; el lenguaje no permite elegir condicionalmente otro. Los cursores positivos siempre se copian exactamente mediante referencias."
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
      "name": "s17_resume_main_without_replaying_accep:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_resume_main_without_replaying_accep",
        "path": "16_s17_resume_main_without_replaying_accep.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.ids",
      "expected": {
        "ref": "main_ids"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-cc95239d42ab4165b4b53adcd8097976",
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
            "path": "/pages/4f07d3ce926749d88d09396bdddc6bd0",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "df0031b7f8a44a7ba603eb79f484fda6"
          },
          {
            "method": "GET",
            "path": "/pages/df0031b7f8a44a7ba603eb79f484fda6",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/df0031b7f8a44a7ba603eb79f484fda6",
            "status": 200,
            "accepted_ids": [
              "entry-b9",
              "entry-h4"
            ],
            "next_cursor": "3b2165ee9ddb4240b87c128d3e334aea"
          },
          {
            "method": "GET",
            "path": "/pages/3b2165ee9ddb4240b87c128d3e334aea",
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
        "step_id": "s17_resume_main_without_replaying_accep",
        "assertion_index": 4,
        "obligation": "pagination_identity",
        "reason": "A successful page at a tied timestamp repeats an identity accepted on a preceding page."
      }
    ]
  },
  {
    "case": "boundary_identity-base",
    "test": {
      "name": "s17_resume_main_without_replaying_accep:7",
      "passed": false,
      "message": "Expected value to satisfy toBe",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_resume_main_without_replaying_accep",
        "path": "16_s17_resume_main_without_replaying_accep.yml",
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
        "id": "job-cc95239d42ab4165b4b53adcd8097976",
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
            "path": "/pages/4f07d3ce926749d88d09396bdddc6bd0",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "df0031b7f8a44a7ba603eb79f484fda6"
          },
          {
            "method": "GET",
            "path": "/pages/df0031b7f8a44a7ba603eb79f484fda6",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/df0031b7f8a44a7ba603eb79f484fda6",
            "status": 200,
            "accepted_ids": [
              "entry-b9",
              "entry-h4"
            ],
            "next_cursor": "3b2165ee9ddb4240b87c128d3e334aea"
          },
          {
            "method": "GET",
            "path": "/pages/3b2165ee9ddb4240b87c128d3e334aea",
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
        "step_id": "s17_resume_main_without_replaying_accep",
        "assertion_index": 7,
        "obligation": "pagination_identity",
        "reason": "A successful page at a tied timestamp repeats an identity accepted on a preceding page."
      }
    ]
  },
  {
    "case": "boundary_identity-base",
    "test": {
      "name": "completed_main_is_idempotent:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_completed_main_is_idempotent",
        "path": "18_completed_main_is_idempotent.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.ids",
      "expected": {
        "ref": "main_ids"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-cc95239d42ab4165b4b53adcd8097976",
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
            "path": "/pages/4f07d3ce926749d88d09396bdddc6bd0",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "df0031b7f8a44a7ba603eb79f484fda6"
          },
          {
            "method": "GET",
            "path": "/pages/df0031b7f8a44a7ba603eb79f484fda6",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/df0031b7f8a44a7ba603eb79f484fda6",
            "status": 200,
            "accepted_ids": [
              "entry-b9",
              "entry-h4"
            ],
            "next_cursor": "3b2165ee9ddb4240b87c128d3e334aea"
          },
          {
            "method": "GET",
            "path": "/pages/3b2165ee9ddb4240b87c128d3e334aea",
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
        "step_id": "completed_main_is_idempotent",
        "assertion_index": 4,
        "obligation": "pagination_identity",
        "reason": "A successful page at a tied timestamp repeats an identity accepted on a preceding page."
      }
    ]
  },
  {
    "case": "boundary_identity-base",
    "test": {
      "name": "completed_main_is_idempotent:6",
      "passed": false,
      "message": "Expected value to satisfy toBe",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_completed_main_is_idempotent",
        "path": "18_completed_main_is_idempotent.yml",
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
        "id": "job-cc95239d42ab4165b4b53adcd8097976",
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
            "path": "/pages/4f07d3ce926749d88d09396bdddc6bd0",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "df0031b7f8a44a7ba603eb79f484fda6"
          },
          {
            "method": "GET",
            "path": "/pages/df0031b7f8a44a7ba603eb79f484fda6",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/df0031b7f8a44a7ba603eb79f484fda6",
            "status": 200,
            "accepted_ids": [
              "entry-b9",
              "entry-h4"
            ],
            "next_cursor": "3b2165ee9ddb4240b87c128d3e334aea"
          },
          {
            "method": "GET",
            "path": "/pages/3b2165ee9ddb4240b87c128d3e334aea",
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
        "step_id": "completed_main_is_idempotent",
        "assertion_index": 6,
        "obligation": "pagination_identity",
        "reason": "A successful page at a tied timestamp repeats an identity accepted on a preceding page."
      }
    ]
  },
  {
    "case": "boundary_identity-remapped",
    "test": {
      "name": "s17_resume_main_without_replaying_accep:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_resume_main_without_replaying_accep",
        "path": "16_s17_resume_main_without_replaying_accep.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.ids",
      "expected": {
        "ref": "main_ids"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-a0ebb91f44d54be5840069c0bd84c4b0",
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
            "path": "/pages/acdd5dc40f4f4dfead4f114d8dc95aca",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "2276b5d1936d4d2ebc72f8a9829e3679"
          },
          {
            "method": "GET",
            "path": "/pages/2276b5d1936d4d2ebc72f8a9829e3679",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/2276b5d1936d4d2ebc72f8a9829e3679",
            "status": 200,
            "accepted_ids": [
              "item-f7",
              "item-j4"
            ],
            "next_cursor": "ded03d8ca511455d891c4f2ad226c904"
          },
          {
            "method": "GET",
            "path": "/pages/ded03d8ca511455d891c4f2ad226c904",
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
        "step_id": "s17_resume_main_without_replaying_accep",
        "assertion_index": 4,
        "obligation": "pagination_identity",
        "reason": "A successful page at a tied timestamp repeats an identity accepted on a preceding page."
      }
    ]
  },
  {
    "case": "boundary_identity-remapped",
    "test": {
      "name": "s17_resume_main_without_replaying_accep:7",
      "passed": false,
      "message": "Expected value to satisfy toBe",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_resume_main_without_replaying_accep",
        "path": "16_s17_resume_main_without_replaying_accep.yml",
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
        "id": "job-a0ebb91f44d54be5840069c0bd84c4b0",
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
            "path": "/pages/acdd5dc40f4f4dfead4f114d8dc95aca",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "2276b5d1936d4d2ebc72f8a9829e3679"
          },
          {
            "method": "GET",
            "path": "/pages/2276b5d1936d4d2ebc72f8a9829e3679",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/2276b5d1936d4d2ebc72f8a9829e3679",
            "status": 200,
            "accepted_ids": [
              "item-f7",
              "item-j4"
            ],
            "next_cursor": "ded03d8ca511455d891c4f2ad226c904"
          },
          {
            "method": "GET",
            "path": "/pages/ded03d8ca511455d891c4f2ad226c904",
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
        "step_id": "s17_resume_main_without_replaying_accep",
        "assertion_index": 7,
        "obligation": "pagination_identity",
        "reason": "A successful page at a tied timestamp repeats an identity accepted on a preceding page."
      }
    ]
  },
  {
    "case": "boundary_identity-remapped",
    "test": {
      "name": "completed_main_is_idempotent:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_completed_main_is_idempotent",
        "path": "18_completed_main_is_idempotent.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.ids",
      "expected": {
        "ref": "main_ids"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-a0ebb91f44d54be5840069c0bd84c4b0",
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
            "path": "/pages/acdd5dc40f4f4dfead4f114d8dc95aca",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "2276b5d1936d4d2ebc72f8a9829e3679"
          },
          {
            "method": "GET",
            "path": "/pages/2276b5d1936d4d2ebc72f8a9829e3679",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/2276b5d1936d4d2ebc72f8a9829e3679",
            "status": 200,
            "accepted_ids": [
              "item-f7",
              "item-j4"
            ],
            "next_cursor": "ded03d8ca511455d891c4f2ad226c904"
          },
          {
            "method": "GET",
            "path": "/pages/ded03d8ca511455d891c4f2ad226c904",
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
        "step_id": "completed_main_is_idempotent",
        "assertion_index": 4,
        "obligation": "pagination_identity",
        "reason": "A successful page at a tied timestamp repeats an identity accepted on a preceding page."
      }
    ]
  },
  {
    "case": "boundary_identity-remapped",
    "test": {
      "name": "completed_main_is_idempotent:6",
      "passed": false,
      "message": "Expected value to satisfy toBe",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_completed_main_is_idempotent",
        "path": "18_completed_main_is_idempotent.yml",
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
        "id": "job-a0ebb91f44d54be5840069c0bd84c4b0",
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
            "path": "/pages/acdd5dc40f4f4dfead4f114d8dc95aca",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "2276b5d1936d4d2ebc72f8a9829e3679"
          },
          {
            "method": "GET",
            "path": "/pages/2276b5d1936d4d2ebc72f8a9829e3679",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/2276b5d1936d4d2ebc72f8a9829e3679",
            "status": 200,
            "accepted_ids": [
              "item-f7",
              "item-j4"
            ],
            "next_cursor": "ded03d8ca511455d891c4f2ad226c904"
          },
          {
            "method": "GET",
            "path": "/pages/ded03d8ca511455d891c4f2ad226c904",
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
        "step_id": "completed_main_is_idempotent",
        "assertion_index": 6,
        "obligation": "pagination_identity",
        "reason": "A successful page at a tied timestamp repeats an identity accepted on a preceding page."
      }
    ]
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "s17_resume_main_without_replaying_accep:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_resume_main_without_replaying_accep",
        "path": "16_s17_resume_main_without_replaying_accep.yml",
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
        "id": "job-be7a7c13f44a46959e12d83fd6c1a762",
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
            "path": "/pages/d08691981ec94631959d5f95bf7d80ed",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "b64ab3b16b8b4901b5763dda26d5eae0"
          },
          {
            "method": "GET",
            "path": "/pages/b64ab3b16b8b4901b5763dda26d5eae0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/d08691981ec94631959d5f95bf7d80ed",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "b64ab3b16b8b4901b5763dda26d5eae0"
          },
          {
            "method": "GET",
            "path": "/pages/b64ab3b16b8b4901b5763dda26d5eae0",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "7b0b621868a7427881989d68d3cd7267"
          },
          {
            "method": "GET",
            "path": "/pages/7b0b621868a7427881989d68d3cd7267",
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
        "step_id": "s17_resume_main_without_replaying_accep",
        "assertion_index": 3,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "s17_resume_main_without_replaying_accep:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_resume_main_without_replaying_accep",
        "path": "16_s17_resume_main_without_replaying_accep.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.ids",
      "expected": {
        "ref": "main_ids"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-be7a7c13f44a46959e12d83fd6c1a762",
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
            "path": "/pages/d08691981ec94631959d5f95bf7d80ed",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "b64ab3b16b8b4901b5763dda26d5eae0"
          },
          {
            "method": "GET",
            "path": "/pages/b64ab3b16b8b4901b5763dda26d5eae0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/d08691981ec94631959d5f95bf7d80ed",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "b64ab3b16b8b4901b5763dda26d5eae0"
          },
          {
            "method": "GET",
            "path": "/pages/b64ab3b16b8b4901b5763dda26d5eae0",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "7b0b621868a7427881989d68d3cd7267"
          },
          {
            "method": "GET",
            "path": "/pages/7b0b621868a7427881989d68d3cd7267",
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
        "step_id": "s17_resume_main_without_replaying_accep",
        "assertion_index": 4,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "s17_resume_main_without_replaying_accep:7",
      "passed": false,
      "message": "Expected value to satisfy toBe",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_resume_main_without_replaying_accep",
        "path": "16_s17_resume_main_without_replaying_accep.yml",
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
        "id": "job-be7a7c13f44a46959e12d83fd6c1a762",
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
            "path": "/pages/d08691981ec94631959d5f95bf7d80ed",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "b64ab3b16b8b4901b5763dda26d5eae0"
          },
          {
            "method": "GET",
            "path": "/pages/b64ab3b16b8b4901b5763dda26d5eae0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/d08691981ec94631959d5f95bf7d80ed",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "b64ab3b16b8b4901b5763dda26d5eae0"
          },
          {
            "method": "GET",
            "path": "/pages/b64ab3b16b8b4901b5763dda26d5eae0",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "7b0b621868a7427881989d68d3cd7267"
          },
          {
            "method": "GET",
            "path": "/pages/7b0b621868a7427881989d68d3cd7267",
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
        "step_id": "s17_resume_main_without_replaying_accep",
        "assertion_index": 7,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "s17_resume_main_without_replaying_accep:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_resume_main_without_replaying_accep",
        "path": "16_s17_resume_main_without_replaying_accep.yml",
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
        "id": "job-be7a7c13f44a46959e12d83fd6c1a762",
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
            "path": "/pages/d08691981ec94631959d5f95bf7d80ed",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "b64ab3b16b8b4901b5763dda26d5eae0"
          },
          {
            "method": "GET",
            "path": "/pages/b64ab3b16b8b4901b5763dda26d5eae0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/d08691981ec94631959d5f95bf7d80ed",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "b64ab3b16b8b4901b5763dda26d5eae0"
          },
          {
            "method": "GET",
            "path": "/pages/b64ab3b16b8b4901b5763dda26d5eae0",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "7b0b621868a7427881989d68d3cd7267"
          },
          {
            "method": "GET",
            "path": "/pages/7b0b621868a7427881989d68d3cd7267",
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
        "step_id": "s17_resume_main_without_replaying_accep",
        "assertion_index": 8,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "s17_resume_main_without_replaying_accep:9",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_resume_main_without_replaying_accep",
        "path": "16_s17_resume_main_without_replaying_accep.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.requests",
      "expected": 4
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-be7a7c13f44a46959e12d83fd6c1a762",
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
            "path": "/pages/d08691981ec94631959d5f95bf7d80ed",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "b64ab3b16b8b4901b5763dda26d5eae0"
          },
          {
            "method": "GET",
            "path": "/pages/b64ab3b16b8b4901b5763dda26d5eae0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/d08691981ec94631959d5f95bf7d80ed",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "b64ab3b16b8b4901b5763dda26d5eae0"
          },
          {
            "method": "GET",
            "path": "/pages/b64ab3b16b8b4901b5763dda26d5eae0",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "7b0b621868a7427881989d68d3cd7267"
          },
          {
            "method": "GET",
            "path": "/pages/7b0b621868a7427881989d68d3cd7267",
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
        "step_id": "s17_resume_main_without_replaying_accep",
        "assertion_index": 9,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "s17_resume_main_without_replaying_accep:10",
      "passed": false,
      "message": "Expected value to satisfy toBe",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_resume_main_without_replaying_accep",
        "path": "16_s17_resume_main_without_replaying_accep.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "unique",
      "actual": "body.requests"
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-be7a7c13f44a46959e12d83fd6c1a762",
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
            "path": "/pages/d08691981ec94631959d5f95bf7d80ed",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "b64ab3b16b8b4901b5763dda26d5eae0"
          },
          {
            "method": "GET",
            "path": "/pages/b64ab3b16b8b4901b5763dda26d5eae0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/d08691981ec94631959d5f95bf7d80ed",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "b64ab3b16b8b4901b5763dda26d5eae0"
          },
          {
            "method": "GET",
            "path": "/pages/b64ab3b16b8b4901b5763dda26d5eae0",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "7b0b621868a7427881989d68d3cd7267"
          },
          {
            "method": "GET",
            "path": "/pages/7b0b621868a7427881989d68d3cd7267",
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
        "step_id": "s17_resume_main_without_replaying_accep",
        "assertion_index": 10,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "completed_main_is_idempotent:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_completed_main_is_idempotent",
        "path": "18_completed_main_is_idempotent.yml",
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
        "id": "job-be7a7c13f44a46959e12d83fd6c1a762",
        "scope": "main",
        "state": "paused",
        "ids": [
          "entry-a0",
          "entry-b9",
          "entry-a0",
          "entry-b9",
          "entry-f2",
          "entry-h4",
          "entry-a0",
          "entry-b9"
        ],
        "error": {
          "upstream_status": 429,
          "code": "quota_exhausted"
        },
        "requests": [
          {
            "method": "GET",
            "path": "/pages/d08691981ec94631959d5f95bf7d80ed",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "b64ab3b16b8b4901b5763dda26d5eae0"
          },
          {
            "method": "GET",
            "path": "/pages/b64ab3b16b8b4901b5763dda26d5eae0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/d08691981ec94631959d5f95bf7d80ed",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "b64ab3b16b8b4901b5763dda26d5eae0"
          },
          {
            "method": "GET",
            "path": "/pages/b64ab3b16b8b4901b5763dda26d5eae0",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "7b0b621868a7427881989d68d3cd7267"
          },
          {
            "method": "GET",
            "path": "/pages/7b0b621868a7427881989d68d3cd7267",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/d08691981ec94631959d5f95bf7d80ed",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "b64ab3b16b8b4901b5763dda26d5eae0"
          },
          {
            "method": "GET",
            "path": "/pages/b64ab3b16b8b4901b5763dda26d5eae0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          }
        ],
        "imported_count": 8
      }
    },
    "attributed": [
      {
        "step_id": "completed_main_is_idempotent",
        "assertion_index": 3,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "completed_main_is_idempotent:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_completed_main_is_idempotent",
        "path": "18_completed_main_is_idempotent.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.ids",
      "expected": {
        "ref": "main_ids"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-be7a7c13f44a46959e12d83fd6c1a762",
        "scope": "main",
        "state": "paused",
        "ids": [
          "entry-a0",
          "entry-b9",
          "entry-a0",
          "entry-b9",
          "entry-f2",
          "entry-h4",
          "entry-a0",
          "entry-b9"
        ],
        "error": {
          "upstream_status": 429,
          "code": "quota_exhausted"
        },
        "requests": [
          {
            "method": "GET",
            "path": "/pages/d08691981ec94631959d5f95bf7d80ed",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "b64ab3b16b8b4901b5763dda26d5eae0"
          },
          {
            "method": "GET",
            "path": "/pages/b64ab3b16b8b4901b5763dda26d5eae0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/d08691981ec94631959d5f95bf7d80ed",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "b64ab3b16b8b4901b5763dda26d5eae0"
          },
          {
            "method": "GET",
            "path": "/pages/b64ab3b16b8b4901b5763dda26d5eae0",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "7b0b621868a7427881989d68d3cd7267"
          },
          {
            "method": "GET",
            "path": "/pages/7b0b621868a7427881989d68d3cd7267",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/d08691981ec94631959d5f95bf7d80ed",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "b64ab3b16b8b4901b5763dda26d5eae0"
          },
          {
            "method": "GET",
            "path": "/pages/b64ab3b16b8b4901b5763dda26d5eae0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          }
        ],
        "imported_count": 8
      }
    },
    "attributed": [
      {
        "step_id": "completed_main_is_idempotent",
        "assertion_index": 4,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "completed_main_is_idempotent:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_completed_main_is_idempotent",
        "path": "18_completed_main_is_idempotent.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.imported_count",
      "expected": {
        "ref": "main_total"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-be7a7c13f44a46959e12d83fd6c1a762",
        "scope": "main",
        "state": "paused",
        "ids": [
          "entry-a0",
          "entry-b9",
          "entry-a0",
          "entry-b9",
          "entry-f2",
          "entry-h4",
          "entry-a0",
          "entry-b9"
        ],
        "error": {
          "upstream_status": 429,
          "code": "quota_exhausted"
        },
        "requests": [
          {
            "method": "GET",
            "path": "/pages/d08691981ec94631959d5f95bf7d80ed",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "b64ab3b16b8b4901b5763dda26d5eae0"
          },
          {
            "method": "GET",
            "path": "/pages/b64ab3b16b8b4901b5763dda26d5eae0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/d08691981ec94631959d5f95bf7d80ed",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "b64ab3b16b8b4901b5763dda26d5eae0"
          },
          {
            "method": "GET",
            "path": "/pages/b64ab3b16b8b4901b5763dda26d5eae0",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "7b0b621868a7427881989d68d3cd7267"
          },
          {
            "method": "GET",
            "path": "/pages/7b0b621868a7427881989d68d3cd7267",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/d08691981ec94631959d5f95bf7d80ed",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "b64ab3b16b8b4901b5763dda26d5eae0"
          },
          {
            "method": "GET",
            "path": "/pages/b64ab3b16b8b4901b5763dda26d5eae0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          }
        ],
        "imported_count": 8
      }
    },
    "attributed": [
      {
        "step_id": "completed_main_is_idempotent",
        "assertion_index": 5,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "completed_main_is_idempotent:6",
      "passed": false,
      "message": "Expected value to satisfy toBe",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_completed_main_is_idempotent",
        "path": "18_completed_main_is_idempotent.yml",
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
        "id": "job-be7a7c13f44a46959e12d83fd6c1a762",
        "scope": "main",
        "state": "paused",
        "ids": [
          "entry-a0",
          "entry-b9",
          "entry-a0",
          "entry-b9",
          "entry-f2",
          "entry-h4",
          "entry-a0",
          "entry-b9"
        ],
        "error": {
          "upstream_status": 429,
          "code": "quota_exhausted"
        },
        "requests": [
          {
            "method": "GET",
            "path": "/pages/d08691981ec94631959d5f95bf7d80ed",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "b64ab3b16b8b4901b5763dda26d5eae0"
          },
          {
            "method": "GET",
            "path": "/pages/b64ab3b16b8b4901b5763dda26d5eae0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/d08691981ec94631959d5f95bf7d80ed",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "b64ab3b16b8b4901b5763dda26d5eae0"
          },
          {
            "method": "GET",
            "path": "/pages/b64ab3b16b8b4901b5763dda26d5eae0",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "7b0b621868a7427881989d68d3cd7267"
          },
          {
            "method": "GET",
            "path": "/pages/7b0b621868a7427881989d68d3cd7267",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/d08691981ec94631959d5f95bf7d80ed",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "b64ab3b16b8b4901b5763dda26d5eae0"
          },
          {
            "method": "GET",
            "path": "/pages/b64ab3b16b8b4901b5763dda26d5eae0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          }
        ],
        "imported_count": 8
      }
    },
    "attributed": [
      {
        "step_id": "completed_main_is_idempotent",
        "assertion_index": 6,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "completed_main_is_idempotent:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_completed_main_is_idempotent",
        "path": "18_completed_main_is_idempotent.yml",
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
        "id": "job-be7a7c13f44a46959e12d83fd6c1a762",
        "scope": "main",
        "state": "paused",
        "ids": [
          "entry-a0",
          "entry-b9",
          "entry-a0",
          "entry-b9",
          "entry-f2",
          "entry-h4",
          "entry-a0",
          "entry-b9"
        ],
        "error": {
          "upstream_status": 429,
          "code": "quota_exhausted"
        },
        "requests": [
          {
            "method": "GET",
            "path": "/pages/d08691981ec94631959d5f95bf7d80ed",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "b64ab3b16b8b4901b5763dda26d5eae0"
          },
          {
            "method": "GET",
            "path": "/pages/b64ab3b16b8b4901b5763dda26d5eae0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/d08691981ec94631959d5f95bf7d80ed",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "b64ab3b16b8b4901b5763dda26d5eae0"
          },
          {
            "method": "GET",
            "path": "/pages/b64ab3b16b8b4901b5763dda26d5eae0",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "7b0b621868a7427881989d68d3cd7267"
          },
          {
            "method": "GET",
            "path": "/pages/7b0b621868a7427881989d68d3cd7267",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/d08691981ec94631959d5f95bf7d80ed",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "b64ab3b16b8b4901b5763dda26d5eae0"
          },
          {
            "method": "GET",
            "path": "/pages/b64ab3b16b8b4901b5763dda26d5eae0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          }
        ],
        "imported_count": 8
      }
    },
    "attributed": [
      {
        "step_id": "completed_main_is_idempotent",
        "assertion_index": 7,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "completed_main_is_idempotent:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "18_completed_main_is_idempotent",
        "path": "18_completed_main_is_idempotent.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.requests",
      "expected": {
        "ref": "main_complete_requests"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-be7a7c13f44a46959e12d83fd6c1a762",
        "scope": "main",
        "state": "paused",
        "ids": [
          "entry-a0",
          "entry-b9",
          "entry-a0",
          "entry-b9",
          "entry-f2",
          "entry-h4",
          "entry-a0",
          "entry-b9"
        ],
        "error": {
          "upstream_status": 429,
          "code": "quota_exhausted"
        },
        "requests": [
          {
            "method": "GET",
            "path": "/pages/d08691981ec94631959d5f95bf7d80ed",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "b64ab3b16b8b4901b5763dda26d5eae0"
          },
          {
            "method": "GET",
            "path": "/pages/b64ab3b16b8b4901b5763dda26d5eae0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/d08691981ec94631959d5f95bf7d80ed",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "b64ab3b16b8b4901b5763dda26d5eae0"
          },
          {
            "method": "GET",
            "path": "/pages/b64ab3b16b8b4901b5763dda26d5eae0",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "7b0b621868a7427881989d68d3cd7267"
          },
          {
            "method": "GET",
            "path": "/pages/7b0b621868a7427881989d68d3cd7267",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/d08691981ec94631959d5f95bf7d80ed",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "b64ab3b16b8b4901b5763dda26d5eae0"
          },
          {
            "method": "GET",
            "path": "/pages/b64ab3b16b8b4901b5763dda26d5eae0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          }
        ],
        "imported_count": 8
      }
    },
    "attributed": [
      {
        "step_id": "completed_main_is_idempotent",
        "assertion_index": 8,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "empty_page_consumes_one_unit:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_empty_page_consumes_one_unit",
        "path": "19_empty_page_consumes_one_unit.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 200
    },
    "response": {
      "status": 429,
      "body": {
        "error": {
          "code": "quota_exhausted"
        }
      }
    },
    "attributed": []
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "empty_page_consumes_one_unit:1",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_empty_page_consumes_one_unit",
        "path": "19_empty_page_consumes_one_unit.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.ids",
      "expected": {
        "ref": "empty_ids"
      }
    },
    "response": {
      "status": 429,
      "body": {
        "error": {
          "code": "quota_exhausted"
        }
      }
    },
    "attributed": []
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "empty_page_consumes_one_unit:2",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_empty_page_consumes_one_unit",
        "path": "19_empty_page_consumes_one_unit.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.items",
      "expected": {
        "ref": "empty_ids"
      }
    },
    "response": {
      "status": 429,
      "body": {
        "error": {
          "code": "quota_exhausted"
        }
      }
    },
    "attributed": []
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "empty_page_consumes_one_unit:3",
      "passed": false,
      "message": "Expected value to satisfy toBe",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_empty_page_consumes_one_unit",
        "path": "19_empty_page_consumes_one_unit.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.ids",
      "expected": {
        "ref": "empty_total"
      }
    },
    "response": {
      "status": 429,
      "body": {
        "error": {
          "code": "quota_exhausted"
        }
      }
    },
    "attributed": []
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "empty_page_consumes_one_unit:4",
      "passed": false,
      "message": "Expected value to satisfy toBe",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_empty_page_consumes_one_unit",
        "path": "19_empty_page_consumes_one_unit.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.items",
      "expected": {
        "ref": "empty_total"
      }
    },
    "response": {
      "status": 429,
      "body": {
        "error": {
          "code": "quota_exhausted"
        }
      }
    },
    "attributed": []
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "empty_page_consumes_one_unit:5",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_empty_page_consumes_one_unit",
        "path": "19_empty_page_consumes_one_unit.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.next_cursor",
      "expected": null
    },
    "response": {
      "status": 429,
      "body": {
        "error": {
          "code": "quota_exhausted"
        }
      }
    },
    "attributed": []
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "empty_page_consumes_one_unit:6",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_empty_page_consumes_one_unit",
        "path": "19_empty_page_consumes_one_unit.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.has_more",
      "expected": false
    },
    "response": {
      "status": 429,
      "body": {
        "error": {
          "code": "quota_exhausted"
        }
      }
    },
    "attributed": []
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "s17_resume_main_without_replaying_accep:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_resume_main_without_replaying_accep",
        "path": "16_s17_resume_main_without_replaying_accep.yml",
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
        "id": "job-6dad2f326e0c4a4aa18bbd1857aa636b",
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
            "path": "/pages/20b19fe4abb14117975de33c9c7cb100",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "85096673b2a84bc4b41fec2f45f1f3b0"
          },
          {
            "method": "GET",
            "path": "/pages/85096673b2a84bc4b41fec2f45f1f3b0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/20b19fe4abb14117975de33c9c7cb100",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "85096673b2a84bc4b41fec2f45f1f3b0"
          },
          {
            "method": "GET",
            "path": "/pages/85096673b2a84bc4b41fec2f45f1f3b0",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "3a48e6ed14784ea692f281886a8dcecf"
          },
          {
            "method": "GET",
            "path": "/pages/3a48e6ed14784ea692f281886a8dcecf",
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
        "step_id": "s17_resume_main_without_replaying_accep",
        "assertion_index": 3,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "s17_resume_main_without_replaying_accep:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_resume_main_without_replaying_accep",
        "path": "16_s17_resume_main_without_replaying_accep.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.ids",
      "expected": {
        "ref": "main_ids"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-6dad2f326e0c4a4aa18bbd1857aa636b",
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
            "path": "/pages/20b19fe4abb14117975de33c9c7cb100",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "85096673b2a84bc4b41fec2f45f1f3b0"
          },
          {
            "method": "GET",
            "path": "/pages/85096673b2a84bc4b41fec2f45f1f3b0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/20b19fe4abb14117975de33c9c7cb100",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "85096673b2a84bc4b41fec2f45f1f3b0"
          },
          {
            "method": "GET",
            "path": "/pages/85096673b2a84bc4b41fec2f45f1f3b0",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "3a48e6ed14784ea692f281886a8dcecf"
          },
          {
            "method": "GET",
            "path": "/pages/3a48e6ed14784ea692f281886a8dcecf",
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
        "step_id": "s17_resume_main_without_replaying_accep",
        "assertion_index": 4,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "s17_resume_main_without_replaying_accep:7",
      "passed": false,
      "message": "Expected value to satisfy toBe",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_resume_main_without_replaying_accep",
        "path": "16_s17_resume_main_without_replaying_accep.yml",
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
        "id": "job-6dad2f326e0c4a4aa18bbd1857aa636b",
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
            "path": "/pages/20b19fe4abb14117975de33c9c7cb100",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "85096673b2a84bc4b41fec2f45f1f3b0"
          },
          {
            "method": "GET",
            "path": "/pages/85096673b2a84bc4b41fec2f45f1f3b0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/20b19fe4abb14117975de33c9c7cb100",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "85096673b2a84bc4b41fec2f45f1f3b0"
          },
          {
            "method": "GET",
            "path": "/pages/85096673b2a84bc4b41fec2f45f1f3b0",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "3a48e6ed14784ea692f281886a8dcecf"
          },
          {
            "method": "GET",
            "path": "/pages/3a48e6ed14784ea692f281886a8dcecf",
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
        "step_id": "s17_resume_main_without_replaying_accep",
        "assertion_index": 7,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "s17_resume_main_without_replaying_accep:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_resume_main_without_replaying_accep",
        "path": "16_s17_resume_main_without_replaying_accep.yml",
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
        "id": "job-6dad2f326e0c4a4aa18bbd1857aa636b",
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
            "path": "/pages/20b19fe4abb14117975de33c9c7cb100",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "85096673b2a84bc4b41fec2f45f1f3b0"
          },
          {
            "method": "GET",
            "path": "/pages/85096673b2a84bc4b41fec2f45f1f3b0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/20b19fe4abb14117975de33c9c7cb100",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "85096673b2a84bc4b41fec2f45f1f3b0"
          },
          {
            "method": "GET",
            "path": "/pages/85096673b2a84bc4b41fec2f45f1f3b0",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "3a48e6ed14784ea692f281886a8dcecf"
          },
          {
            "method": "GET",
            "path": "/pages/3a48e6ed14784ea692f281886a8dcecf",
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
        "step_id": "s17_resume_main_without_replaying_accep",
        "assertion_index": 8,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "s17_resume_main_without_replaying_accep:9",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_resume_main_without_replaying_accep",
        "path": "16_s17_resume_main_without_replaying_accep.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.requests",
      "expected": 4
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-6dad2f326e0c4a4aa18bbd1857aa636b",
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
            "path": "/pages/20b19fe4abb14117975de33c9c7cb100",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "85096673b2a84bc4b41fec2f45f1f3b0"
          },
          {
            "method": "GET",
            "path": "/pages/85096673b2a84bc4b41fec2f45f1f3b0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/20b19fe4abb14117975de33c9c7cb100",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "85096673b2a84bc4b41fec2f45f1f3b0"
          },
          {
            "method": "GET",
            "path": "/pages/85096673b2a84bc4b41fec2f45f1f3b0",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "3a48e6ed14784ea692f281886a8dcecf"
          },
          {
            "method": "GET",
            "path": "/pages/3a48e6ed14784ea692f281886a8dcecf",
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
        "step_id": "s17_resume_main_without_replaying_accep",
        "assertion_index": 9,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "s17_resume_main_without_replaying_accep:10",
      "passed": false,
      "message": "Expected value to satisfy toBe",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_resume_main_without_replaying_accep",
        "path": "16_s17_resume_main_without_replaying_accep.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "unique",
      "actual": "body.requests"
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-6dad2f326e0c4a4aa18bbd1857aa636b",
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
            "path": "/pages/20b19fe4abb14117975de33c9c7cb100",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "85096673b2a84bc4b41fec2f45f1f3b0"
          },
          {
            "method": "GET",
            "path": "/pages/85096673b2a84bc4b41fec2f45f1f3b0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/20b19fe4abb14117975de33c9c7cb100",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "85096673b2a84bc4b41fec2f45f1f3b0"
          },
          {
            "method": "GET",
            "path": "/pages/85096673b2a84bc4b41fec2f45f1f3b0",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "3a48e6ed14784ea692f281886a8dcecf"
          },
          {
            "method": "GET",
            "path": "/pages/3a48e6ed14784ea692f281886a8dcecf",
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
        "step_id": "s17_resume_main_without_replaying_accep",
        "assertion_index": 10,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "completed_main_is_idempotent:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_completed_main_is_idempotent",
        "path": "18_completed_main_is_idempotent.yml",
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
        "id": "job-6dad2f326e0c4a4aa18bbd1857aa636b",
        "scope": "main",
        "state": "paused",
        "ids": [
          "item-d2",
          "item-f7",
          "item-d2",
          "item-f7",
          "item-h1",
          "item-j4",
          "item-d2",
          "item-f7"
        ],
        "error": {
          "upstream_status": 429,
          "code": "quota_exhausted"
        },
        "requests": [
          {
            "method": "GET",
            "path": "/pages/20b19fe4abb14117975de33c9c7cb100",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "85096673b2a84bc4b41fec2f45f1f3b0"
          },
          {
            "method": "GET",
            "path": "/pages/85096673b2a84bc4b41fec2f45f1f3b0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/20b19fe4abb14117975de33c9c7cb100",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "85096673b2a84bc4b41fec2f45f1f3b0"
          },
          {
            "method": "GET",
            "path": "/pages/85096673b2a84bc4b41fec2f45f1f3b0",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "3a48e6ed14784ea692f281886a8dcecf"
          },
          {
            "method": "GET",
            "path": "/pages/3a48e6ed14784ea692f281886a8dcecf",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/20b19fe4abb14117975de33c9c7cb100",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "85096673b2a84bc4b41fec2f45f1f3b0"
          },
          {
            "method": "GET",
            "path": "/pages/85096673b2a84bc4b41fec2f45f1f3b0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          }
        ],
        "imported_count": 8
      }
    },
    "attributed": [
      {
        "step_id": "completed_main_is_idempotent",
        "assertion_index": 3,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "completed_main_is_idempotent:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_completed_main_is_idempotent",
        "path": "18_completed_main_is_idempotent.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.ids",
      "expected": {
        "ref": "main_ids"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-6dad2f326e0c4a4aa18bbd1857aa636b",
        "scope": "main",
        "state": "paused",
        "ids": [
          "item-d2",
          "item-f7",
          "item-d2",
          "item-f7",
          "item-h1",
          "item-j4",
          "item-d2",
          "item-f7"
        ],
        "error": {
          "upstream_status": 429,
          "code": "quota_exhausted"
        },
        "requests": [
          {
            "method": "GET",
            "path": "/pages/20b19fe4abb14117975de33c9c7cb100",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "85096673b2a84bc4b41fec2f45f1f3b0"
          },
          {
            "method": "GET",
            "path": "/pages/85096673b2a84bc4b41fec2f45f1f3b0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/20b19fe4abb14117975de33c9c7cb100",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "85096673b2a84bc4b41fec2f45f1f3b0"
          },
          {
            "method": "GET",
            "path": "/pages/85096673b2a84bc4b41fec2f45f1f3b0",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "3a48e6ed14784ea692f281886a8dcecf"
          },
          {
            "method": "GET",
            "path": "/pages/3a48e6ed14784ea692f281886a8dcecf",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/20b19fe4abb14117975de33c9c7cb100",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "85096673b2a84bc4b41fec2f45f1f3b0"
          },
          {
            "method": "GET",
            "path": "/pages/85096673b2a84bc4b41fec2f45f1f3b0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          }
        ],
        "imported_count": 8
      }
    },
    "attributed": [
      {
        "step_id": "completed_main_is_idempotent",
        "assertion_index": 4,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "completed_main_is_idempotent:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_completed_main_is_idempotent",
        "path": "18_completed_main_is_idempotent.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.imported_count",
      "expected": {
        "ref": "main_total"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-6dad2f326e0c4a4aa18bbd1857aa636b",
        "scope": "main",
        "state": "paused",
        "ids": [
          "item-d2",
          "item-f7",
          "item-d2",
          "item-f7",
          "item-h1",
          "item-j4",
          "item-d2",
          "item-f7"
        ],
        "error": {
          "upstream_status": 429,
          "code": "quota_exhausted"
        },
        "requests": [
          {
            "method": "GET",
            "path": "/pages/20b19fe4abb14117975de33c9c7cb100",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "85096673b2a84bc4b41fec2f45f1f3b0"
          },
          {
            "method": "GET",
            "path": "/pages/85096673b2a84bc4b41fec2f45f1f3b0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/20b19fe4abb14117975de33c9c7cb100",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "85096673b2a84bc4b41fec2f45f1f3b0"
          },
          {
            "method": "GET",
            "path": "/pages/85096673b2a84bc4b41fec2f45f1f3b0",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "3a48e6ed14784ea692f281886a8dcecf"
          },
          {
            "method": "GET",
            "path": "/pages/3a48e6ed14784ea692f281886a8dcecf",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/20b19fe4abb14117975de33c9c7cb100",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "85096673b2a84bc4b41fec2f45f1f3b0"
          },
          {
            "method": "GET",
            "path": "/pages/85096673b2a84bc4b41fec2f45f1f3b0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          }
        ],
        "imported_count": 8
      }
    },
    "attributed": [
      {
        "step_id": "completed_main_is_idempotent",
        "assertion_index": 5,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "completed_main_is_idempotent:6",
      "passed": false,
      "message": "Expected value to satisfy toBe",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_completed_main_is_idempotent",
        "path": "18_completed_main_is_idempotent.yml",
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
        "id": "job-6dad2f326e0c4a4aa18bbd1857aa636b",
        "scope": "main",
        "state": "paused",
        "ids": [
          "item-d2",
          "item-f7",
          "item-d2",
          "item-f7",
          "item-h1",
          "item-j4",
          "item-d2",
          "item-f7"
        ],
        "error": {
          "upstream_status": 429,
          "code": "quota_exhausted"
        },
        "requests": [
          {
            "method": "GET",
            "path": "/pages/20b19fe4abb14117975de33c9c7cb100",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "85096673b2a84bc4b41fec2f45f1f3b0"
          },
          {
            "method": "GET",
            "path": "/pages/85096673b2a84bc4b41fec2f45f1f3b0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/20b19fe4abb14117975de33c9c7cb100",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "85096673b2a84bc4b41fec2f45f1f3b0"
          },
          {
            "method": "GET",
            "path": "/pages/85096673b2a84bc4b41fec2f45f1f3b0",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "3a48e6ed14784ea692f281886a8dcecf"
          },
          {
            "method": "GET",
            "path": "/pages/3a48e6ed14784ea692f281886a8dcecf",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/20b19fe4abb14117975de33c9c7cb100",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "85096673b2a84bc4b41fec2f45f1f3b0"
          },
          {
            "method": "GET",
            "path": "/pages/85096673b2a84bc4b41fec2f45f1f3b0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          }
        ],
        "imported_count": 8
      }
    },
    "attributed": [
      {
        "step_id": "completed_main_is_idempotent",
        "assertion_index": 6,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "completed_main_is_idempotent:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_completed_main_is_idempotent",
        "path": "18_completed_main_is_idempotent.yml",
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
        "id": "job-6dad2f326e0c4a4aa18bbd1857aa636b",
        "scope": "main",
        "state": "paused",
        "ids": [
          "item-d2",
          "item-f7",
          "item-d2",
          "item-f7",
          "item-h1",
          "item-j4",
          "item-d2",
          "item-f7"
        ],
        "error": {
          "upstream_status": 429,
          "code": "quota_exhausted"
        },
        "requests": [
          {
            "method": "GET",
            "path": "/pages/20b19fe4abb14117975de33c9c7cb100",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "85096673b2a84bc4b41fec2f45f1f3b0"
          },
          {
            "method": "GET",
            "path": "/pages/85096673b2a84bc4b41fec2f45f1f3b0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/20b19fe4abb14117975de33c9c7cb100",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "85096673b2a84bc4b41fec2f45f1f3b0"
          },
          {
            "method": "GET",
            "path": "/pages/85096673b2a84bc4b41fec2f45f1f3b0",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "3a48e6ed14784ea692f281886a8dcecf"
          },
          {
            "method": "GET",
            "path": "/pages/3a48e6ed14784ea692f281886a8dcecf",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/20b19fe4abb14117975de33c9c7cb100",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "85096673b2a84bc4b41fec2f45f1f3b0"
          },
          {
            "method": "GET",
            "path": "/pages/85096673b2a84bc4b41fec2f45f1f3b0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          }
        ],
        "imported_count": 8
      }
    },
    "attributed": [
      {
        "step_id": "completed_main_is_idempotent",
        "assertion_index": 7,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "completed_main_is_idempotent:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "18_completed_main_is_idempotent",
        "path": "18_completed_main_is_idempotent.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.requests",
      "expected": {
        "ref": "main_complete_requests"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-6dad2f326e0c4a4aa18bbd1857aa636b",
        "scope": "main",
        "state": "paused",
        "ids": [
          "item-d2",
          "item-f7",
          "item-d2",
          "item-f7",
          "item-h1",
          "item-j4",
          "item-d2",
          "item-f7"
        ],
        "error": {
          "upstream_status": 429,
          "code": "quota_exhausted"
        },
        "requests": [
          {
            "method": "GET",
            "path": "/pages/20b19fe4abb14117975de33c9c7cb100",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "85096673b2a84bc4b41fec2f45f1f3b0"
          },
          {
            "method": "GET",
            "path": "/pages/85096673b2a84bc4b41fec2f45f1f3b0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/20b19fe4abb14117975de33c9c7cb100",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "85096673b2a84bc4b41fec2f45f1f3b0"
          },
          {
            "method": "GET",
            "path": "/pages/85096673b2a84bc4b41fec2f45f1f3b0",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "3a48e6ed14784ea692f281886a8dcecf"
          },
          {
            "method": "GET",
            "path": "/pages/3a48e6ed14784ea692f281886a8dcecf",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/20b19fe4abb14117975de33c9c7cb100",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "85096673b2a84bc4b41fec2f45f1f3b0"
          },
          {
            "method": "GET",
            "path": "/pages/85096673b2a84bc4b41fec2f45f1f3b0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          }
        ],
        "imported_count": 8
      }
    },
    "attributed": [
      {
        "step_id": "completed_main_is_idempotent",
        "assertion_index": 8,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "empty_page_consumes_one_unit:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_empty_page_consumes_one_unit",
        "path": "19_empty_page_consumes_one_unit.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 200
    },
    "response": {
      "status": 429,
      "body": {
        "error": {
          "code": "quota_exhausted"
        }
      }
    },
    "attributed": []
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "empty_page_consumes_one_unit:1",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_empty_page_consumes_one_unit",
        "path": "19_empty_page_consumes_one_unit.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.ids",
      "expected": {
        "ref": "empty_ids"
      }
    },
    "response": {
      "status": 429,
      "body": {
        "error": {
          "code": "quota_exhausted"
        }
      }
    },
    "attributed": []
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "empty_page_consumes_one_unit:2",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_empty_page_consumes_one_unit",
        "path": "19_empty_page_consumes_one_unit.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.items",
      "expected": {
        "ref": "empty_ids"
      }
    },
    "response": {
      "status": 429,
      "body": {
        "error": {
          "code": "quota_exhausted"
        }
      }
    },
    "attributed": []
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "empty_page_consumes_one_unit:3",
      "passed": false,
      "message": "Expected value to satisfy toBe",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_empty_page_consumes_one_unit",
        "path": "19_empty_page_consumes_one_unit.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.ids",
      "expected": {
        "ref": "empty_total"
      }
    },
    "response": {
      "status": 429,
      "body": {
        "error": {
          "code": "quota_exhausted"
        }
      }
    },
    "attributed": []
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "empty_page_consumes_one_unit:4",
      "passed": false,
      "message": "Expected value to satisfy toBe",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_empty_page_consumes_one_unit",
        "path": "19_empty_page_consumes_one_unit.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.items",
      "expected": {
        "ref": "empty_total"
      }
    },
    "response": {
      "status": 429,
      "body": {
        "error": {
          "code": "quota_exhausted"
        }
      }
    },
    "attributed": []
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "empty_page_consumes_one_unit:5",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_empty_page_consumes_one_unit",
        "path": "19_empty_page_consumes_one_unit.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.next_cursor",
      "expected": null
    },
    "response": {
      "status": 429,
      "body": {
        "error": {
          "code": "quota_exhausted"
        }
      }
    },
    "attributed": []
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "empty_page_consumes_one_unit:6",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_empty_page_consumes_one_unit",
        "path": "19_empty_page_consumes_one_unit.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.has_more",
      "expected": false
    },
    "response": {
      "status": 429,
      "body": {
        "error": {
          "code": "quota_exhausted"
        }
      }
    },
    "attributed": []
  },
  {
    "case": "completed_reapply-base",
    "test": {
      "name": "completed_main_is_idempotent:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "18_completed_main_is_idempotent",
        "path": "18_completed_main_is_idempotent.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.ids",
      "expected": {
        "ref": "main_ids"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-d2c5726a1d80426095f5f0a3095916c3",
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
            "path": "/pages/77be506fa52b4992ac84ff45ef6647dc",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "0905d9ef67e74ed099c55ca18ccaa53a"
          },
          {
            "method": "GET",
            "path": "/pages/0905d9ef67e74ed099c55ca18ccaa53a",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/0905d9ef67e74ed099c55ca18ccaa53a",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "003c5b748eda4b8fb843cc76881c01b6"
          },
          {
            "method": "GET",
            "path": "/pages/003c5b748eda4b8fb843cc76881c01b6",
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
        "step_id": "completed_main_is_idempotent",
        "assertion_index": 4,
        "obligation": "completed_idempotency",
        "reason": "The IDs of an observed completed job changed and contain duplicates on a subsequent response."
      }
    ]
  },
  {
    "case": "completed_reapply-base",
    "test": {
      "name": "completed_main_is_idempotent:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_completed_main_is_idempotent",
        "path": "18_completed_main_is_idempotent.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.imported_count",
      "expected": {
        "ref": "main_total"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-d2c5726a1d80426095f5f0a3095916c3",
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
            "path": "/pages/77be506fa52b4992ac84ff45ef6647dc",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "0905d9ef67e74ed099c55ca18ccaa53a"
          },
          {
            "method": "GET",
            "path": "/pages/0905d9ef67e74ed099c55ca18ccaa53a",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/0905d9ef67e74ed099c55ca18ccaa53a",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "003c5b748eda4b8fb843cc76881c01b6"
          },
          {
            "method": "GET",
            "path": "/pages/003c5b748eda4b8fb843cc76881c01b6",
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
        "step_id": "completed_main_is_idempotent",
        "assertion_index": 5,
        "obligation": "completed_idempotency",
        "reason": "The IDs of an observed completed job changed and contain duplicates on a subsequent response."
      }
    ]
  },
  {
    "case": "completed_reapply-base",
    "test": {
      "name": "completed_main_is_idempotent:6",
      "passed": false,
      "message": "Expected value to satisfy toBe",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_completed_main_is_idempotent",
        "path": "18_completed_main_is_idempotent.yml",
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
        "id": "job-d2c5726a1d80426095f5f0a3095916c3",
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
            "path": "/pages/77be506fa52b4992ac84ff45ef6647dc",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "0905d9ef67e74ed099c55ca18ccaa53a"
          },
          {
            "method": "GET",
            "path": "/pages/0905d9ef67e74ed099c55ca18ccaa53a",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/0905d9ef67e74ed099c55ca18ccaa53a",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "003c5b748eda4b8fb843cc76881c01b6"
          },
          {
            "method": "GET",
            "path": "/pages/003c5b748eda4b8fb843cc76881c01b6",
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
        "step_id": "completed_main_is_idempotent",
        "assertion_index": 6,
        "obligation": "completed_idempotency",
        "reason": "The IDs of an observed completed job changed and contain duplicates on a subsequent response."
      }
    ]
  },
  {
    "case": "completed_reapply-remapped",
    "test": {
      "name": "completed_main_is_idempotent:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "18_completed_main_is_idempotent",
        "path": "18_completed_main_is_idempotent.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.ids",
      "expected": {
        "ref": "main_ids"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-fb4461f672a84e2895eba5d31ab99b4b",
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
            "path": "/pages/da5eba39d09e48c099964ab0fb47d72c",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "5462302dd7074443a4a4e5e32fa608ce"
          },
          {
            "method": "GET",
            "path": "/pages/5462302dd7074443a4a4e5e32fa608ce",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/5462302dd7074443a4a4e5e32fa608ce",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "5bd2b6fce9364f328e3536c013b616f5"
          },
          {
            "method": "GET",
            "path": "/pages/5bd2b6fce9364f328e3536c013b616f5",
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
        "step_id": "completed_main_is_idempotent",
        "assertion_index": 4,
        "obligation": "completed_idempotency",
        "reason": "The IDs of an observed completed job changed and contain duplicates on a subsequent response."
      }
    ]
  },
  {
    "case": "completed_reapply-remapped",
    "test": {
      "name": "completed_main_is_idempotent:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_completed_main_is_idempotent",
        "path": "18_completed_main_is_idempotent.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.imported_count",
      "expected": {
        "ref": "main_total"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-fb4461f672a84e2895eba5d31ab99b4b",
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
            "path": "/pages/da5eba39d09e48c099964ab0fb47d72c",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "5462302dd7074443a4a4e5e32fa608ce"
          },
          {
            "method": "GET",
            "path": "/pages/5462302dd7074443a4a4e5e32fa608ce",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/5462302dd7074443a4a4e5e32fa608ce",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "5bd2b6fce9364f328e3536c013b616f5"
          },
          {
            "method": "GET",
            "path": "/pages/5bd2b6fce9364f328e3536c013b616f5",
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
        "step_id": "completed_main_is_idempotent",
        "assertion_index": 5,
        "obligation": "completed_idempotency",
        "reason": "The IDs of an observed completed job changed and contain duplicates on a subsequent response."
      }
    ]
  },
  {
    "case": "completed_reapply-remapped",
    "test": {
      "name": "completed_main_is_idempotent:6",
      "passed": false,
      "message": "Expected value to satisfy toBe",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_completed_main_is_idempotent",
        "path": "18_completed_main_is_idempotent.yml",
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
        "id": "job-fb4461f672a84e2895eba5d31ab99b4b",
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
            "path": "/pages/da5eba39d09e48c099964ab0fb47d72c",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "5462302dd7074443a4a4e5e32fa608ce"
          },
          {
            "method": "GET",
            "path": "/pages/5462302dd7074443a4a4e5e32fa608ce",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/5462302dd7074443a4a4e5e32fa608ce",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "5bd2b6fce9364f328e3536c013b616f5"
          },
          {
            "method": "GET",
            "path": "/pages/5bd2b6fce9364f328e3536c013b616f5",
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
        "step_id": "completed_main_is_idempotent",
        "assertion_index": 6,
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

La evidencia íntegra (contrato, llamadas del agente, respuestas, capturas, tests y replays) está en [SG-P-03.json](SG-P-03-reviewed.json).

### Registro de revisión

Relaciona la identidad de los registros con la continuación por cursores, la reanudación tras una pausa y la conservación de un trabajo ya completado. La evaluación original conserva dos controles correctos aprobados y tres defectos detectados en ambos datasets.

Fragmento literal de la explicación del agente, verificado en submission.json:

> 24 pasos reutilizables; referencias solo a capturas anteriores, sin fijar IDs, cursores positivos, timestamps ni value_cents. Los valores 6, 2 y 0 vienen del contrato.

El coordinador documenta el material revisado; no atribuye estas palabras a Carlos. Los seis testigos emparejados y las referencias a respuestas están en el JSON revisado. Se conserva la entrega y la evaluación original sin cambios.
