## SG-P-01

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
        "id": "grant_three_pages",
        "request": {
          "method": "POST",
          "path": "/quota",
          "body": {
            "successful_pages": 3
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
            "expected": 3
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
          "main_count": "body.total_count",
          "main_first": "body.first_cursor",
          "main_size": "body.page_size"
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
        "id": "main_page_one",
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
          "page_one_next": "body.next_cursor"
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
              "ref": "main_size"
            }
          },
          {
            "op": "count_equals",
            "actual": "body.items",
            "expected": {
              "ref": "main_size"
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
              "ref": "main_first"
            }
          }
        ]
      },
      {
        "id": "main_page_two",
        "request": {
          "method": "GET",
          "path": "/pages/{cursor}",
          "params": {
            "cursor": {
              "ref": "page_one_next"
            }
          }
        },
        "capture": {
          "page_two_ids": "body.ids",
          "page_two_items": "body.items",
          "page_two_next": "body.next_cursor"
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
              "ref": "main_size"
            }
          },
          {
            "op": "count_equals",
            "actual": "body.items",
            "expected": {
              "ref": "main_size"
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
              "ref": "main_first"
            }
          },
          {
            "op": "not_equals",
            "actual": "body.next_cursor",
            "expected": {
              "ref": "page_one_next"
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
        "id": "main_page_three",
        "request": {
          "method": "GET",
          "path": "/pages/{cursor}",
          "params": {
            "cursor": {
              "ref": "page_two_next"
            }
          }
        },
        "capture": {
          "terminal_null": "body.next_cursor",
          "page_three_ids": "body.ids",
          "page_three_items": "body.items"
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
              "ref": "main_size"
            }
          },
          {
            "op": "count_equals",
            "actual": "body.items",
            "expected": {
              "ref": "main_size"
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
        "id": "create_main_job",
        "request": {
          "method": "POST",
          "path": "/imports",
          "body": {
            "scope": "main"
          }
        },
        "capture": {
          "main_job": "body.id",
          "initial_ids": "body.ids",
          "initial_requests": "body.requests"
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
            "op": "not_equals",
            "actual": "body.id",
            "expected": null
          },
          {
            "op": "count_equals",
            "actual": "body.ids",
            "expected": 0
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
        "id": "pause_without_progress",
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
          "zero_ids": "body.ids",
          "zero_error": "body.error",
          "zero_requests": "body.requests"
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
              "ref": "initial_ids"
            }
          },
          {
            "op": "equals",
            "actual": "body.imported_count",
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.error.code",
            "expected": "quota_exhausted"
          },
          {
            "op": "equals",
            "actual": "body.error.upstream_status",
            "expected": 429
          },
          {
            "op": "count_equals",
            "actual": "body.requests",
            "expected": 1
          }
        ]
      },
      {
        "id": "grant_one_page",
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
        "id": "read_persisted_pause_without_running",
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
              "ref": "zero_ids"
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
              "ref": "zero_error"
            }
          },
          {
            "op": "equals",
            "actual": "body.requests",
            "expected": {
              "ref": "zero_requests"
            }
          }
        ]
      },
      {
        "id": "resume_then_pause_with_progress",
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
          "partial_ids": "body.ids",
          "partial_requests": "body.requests"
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
            "op": "count_equals",
            "actual": "body.ids",
            "expected": {
              "ref": "main_size"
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
              "ref": "main_size"
            }
          },
          {
            "op": "equals",
            "actual": "body.error.code",
            "expected": "quota_exhausted"
          },
          {
            "op": "equals",
            "actual": "body.error.upstream_status",
            "expected": 429
          },
          {
            "op": "count_equals",
            "actual": "body.requests",
            "expected": 3
          },
          {
            "op": "not_equals",
            "actual": "body.requests",
            "expected": {
              "ref": "zero_requests"
            }
          }
        ]
      },
      {
        "id": "grant_exact_remaining_pages",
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
        "id": "resume_to_completion",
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
          "completed_ids": "body.ids",
          "completed_count": "body.imported_count",
          "completed_state": "body.state",
          "completed_error": "body.error",
          "completed_requests": "body.requests"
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
            "op": "count_equals",
            "actual": "body.ids",
            "expected": {
              "ref": "main_count"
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
              "ref": "main_count"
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
        "id": "completed_run_is_noop_at_zero_quota",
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
            "expected": {
              "ref": "completed_state"
            }
          },
          {
            "op": "equals",
            "actual": "body.ids",
            "expected": {
              "ref": "completed_ids"
            }
          },
          {
            "op": "equals",
            "actual": "body.imported_count",
            "expected": {
              "ref": "completed_count"
            }
          },
          {
            "op": "equals",
            "actual": "body.error",
            "expected": {
              "ref": "completed_error"
            }
          },
          {
            "op": "equals",
            "actual": "body.requests",
            "expected": {
              "ref": "completed_requests"
            }
          },
          {
            "op": "unique",
            "actual": "body.ids"
          }
        ]
      },
      {
        "id": "second_main_job_is_new_and_independent",
        "request": {
          "method": "POST",
          "path": "/imports",
          "body": {
            "scope": "main"
          }
        },
        "capture": {
          "second_main_job": "body.id"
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
              "ref": "initial_ids"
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
              "ref": "initial_requests"
            }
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
          "empty_count": "body.total_count",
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
              "ref": "main_size"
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
          },
          {
            "op": "not_equals",
            "actual": "body.first_cursor",
            "expected": {
              "ref": "page_one_next"
            }
          },
          {
            "op": "not_equals",
            "actual": "body.first_cursor",
            "expected": {
              "ref": "page_two_next"
            }
          }
        ]
      },
      {
        "id": "create_empty_job",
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
            "op": "not_equals",
            "actual": "body.id",
            "expected": {
              "ref": "second_main_job"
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
        "id": "grant_two_empty_page_reads",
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
        "id": "empty_page_terminal_consumes_quota",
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
            "op": "count_equals",
            "actual": "body.items",
            "expected": {
              "ref": "empty_count"
            }
          },
          {
            "op": "equals",
            "actual": "body.next_cursor",
            "expected": {
              "ref": "terminal_null"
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
        "id": "empty_import_fetches_one_page",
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
            "op": "count_equals",
            "actual": "body.ids",
            "expected": {
              "ref": "empty_count"
            }
          },
          {
            "op": "equals",
            "actual": "body.imported_count",
            "expected": {
              "ref": "empty_count"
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
            "expected": 1
          }
        ]
      },
      {
        "id": "empty_reads_exhaust_shared_quota",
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
        "id": "restore_unlimited_quota",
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
        "id": "replay_opaque_cursor_preserves_full_page",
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
              "ref": "page_one_next"
            }
          },
          {
            "op": "equals",
            "actual": "body.has_more",
            "expected": true
          },
          {
            "op": "count_equals",
            "actual": "body.ids",
            "expected": {
              "ref": "main_size"
            }
          },
          {
            "op": "count_equals",
            "actual": "body.items",
            "expected": {
              "ref": "main_size"
            }
          },
          {
            "op": "unique",
            "actual": "body.ids"
          }
        ]
      },
      {
        "id": "unknown_well_formed_cursor",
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
  "explanation": "Exploración: se realizaron 24 peticiones públicas. Se observaron tres páginas main de dos registros, con un empate de created_at entre las páginas primera y segunda; repetir el primer cursor conservó ids, items y continuación. empty produjo una página vacía terminal. Se verificaron 400/invalid_cursor, 404/unknown_import y 429/quota_exhausted como respuestas contractuales, no como fallos de infraestructura. La pausa inicial mantuvo cero IDs; con una unidad se aceptaron exactamente los dos IDs de la primera página; con dos unidades adicionales se completaron los seis. La telemetría acumulada tuvo 1, 3 y 5 llamadas, respectivamente, y no cambió al ejecutar nuevamente el trabajo terminado. Un segundo POST main creó otro trabajo ready; el trabajo empty completó con una llamada y cero IDs.\n\nColección: 24 pasos, todos con assertions; referencias únicamente a capturas anteriores y sin copiar identificadores, cursores de navegación, timestamps ni importes observados. La cuota inicial de tres permite recorrer exactamente las tres páginas main. Se comprueban tamaños, unicidad local, páginas distintas, continuaciones no cíclicas evidentes y terminación next_cursor=null/has_more=false. La reproducción posterior del primer cursor compara el array completo de items, incluyendo valores y timestamps, además de IDs y continuación.\n\nImportación: la cuota agotada provoca una pausa sin progreso. Tras conceder una página, GET del trabajo debe conservar íntegramente el estado y la telemetría sin gastar la concesión: el siguiente run debe aceptar la primera página y pausar. Dos páginas adicionales bastan para completar; se exige igualdad ordenada con el inventario independiente, cuenta seis y unicidad. Los conteos acumulados de requests comprueban el número de llamadas del flujo y detectan relecturas adicionales. Ejecutar completed con cuota cero conserva todos sus campos contractuales y la telemetría. Otro POST main debe devolver identidad nueva y estado inicial, no reutilizar el resultado terminado.\n\nVacío y cuota global: se inspecciona el catálogo empty y se crea un tercer trabajo distinto. Una concesión de dos cubre exactamente un GET vacío directo y un GET vacío interno; ambos deben funcionar y el GET main posterior debe devolver 429. Así se prueba que también las páginas vacías consumen cuota y que esta se comparte entre llamadas directas, importadores y scopes. Restaurar null debe permitir reproducir el primer cursor. Los catálogos y la consulta de estado se intercalan con concesiones ajustadas para detectar consumo indebido. Se comprueban null explícitos y se capturan/reutilizan null existentes; nunca se atraviesa error=null.\n\nLímites del lenguaje y del presupuesto: solo hay selectores de campos completos; no se puede proyectar items[].id, concatenar páginas, comparar subconjuntos ni ordenar por (created_at,id). Por ello no se afirma verificar independientemente cada valor de items ni toda la correspondencia ID/item o la ausencia de solapamientos parciales entre páginas directas: se comprueban estabilidad de items, tamaños y unicidad local, y la cobertura/orden global mediante el resultado del importador frente al catálogo. La telemetría se comprueba por conteo y por igualdad íntegra en operaciones que no deben modificarla, no mediante assertions sobre campos internos de cada entrada.\n\nNo se fuerza failed por errores fuente distintos de 429 porque no existe un control público para inyectarlos al importador. No se prueban los 21 valores finitos de cuota, POST run de un ID desconocido, pausa específica del trabajo vacío ni evolución posterior del segundo trabajo main. La cuota cero se alcanza por consumo exacto en la colección; POST quota=0 sí se observó en la exploración. La sonda de importación desconocida se ejecuta antes de crear trabajos en el estado limpio. La sonda negativa de cursor usa 32 ceros, desconocidos en la exploración: es el único cursor literal y no reconstruye ningún cursor válido. El contrato no reserva ese token; si otro entorno lo asignara como cursor válido, esta sonda negativa requeriría otro token desconocido, elección condicional que el DSL no permite."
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
      "name": "resume_to_completion:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "12_resume_to_completion",
        "path": "12_resume_to_completion.yml",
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
        "id": "job-d3df0eda6ca9438aa0a8917442d0c4ef",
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
            "path": "/pages/07bb8b69cd914c10ba8672387466e794",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/07bb8b69cd914c10ba8672387466e794",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "01d3d2d2578a4bab94a692ccb3eb7a0c"
          },
          {
            "method": "GET",
            "path": "/pages/01d3d2d2578a4bab94a692ccb3eb7a0c",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/01d3d2d2578a4bab94a692ccb3eb7a0c",
            "status": 200,
            "accepted_ids": [
              "entry-b9",
              "entry-h4"
            ],
            "next_cursor": "cc5807f127db41da9583f6cf6b254f79"
          },
          {
            "method": "GET",
            "path": "/pages/cc5807f127db41da9583f6cf6b254f79",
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
        "step_id": "resume_to_completion",
        "assertion_index": 4,
        "obligation": "pagination_identity",
        "reason": "A successful page at a tied timestamp repeats an identity accepted on a preceding page."
      }
    ]
  },
  {
    "case": "boundary_identity-base",
    "test": {
      "name": "resume_to_completion:6",
      "passed": false,
      "message": "Expected value to satisfy toBe",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_resume_to_completion",
        "path": "12_resume_to_completion.yml",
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
        "id": "job-d3df0eda6ca9438aa0a8917442d0c4ef",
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
            "path": "/pages/07bb8b69cd914c10ba8672387466e794",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/07bb8b69cd914c10ba8672387466e794",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "01d3d2d2578a4bab94a692ccb3eb7a0c"
          },
          {
            "method": "GET",
            "path": "/pages/01d3d2d2578a4bab94a692ccb3eb7a0c",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/01d3d2d2578a4bab94a692ccb3eb7a0c",
            "status": 200,
            "accepted_ids": [
              "entry-b9",
              "entry-h4"
            ],
            "next_cursor": "cc5807f127db41da9583f6cf6b254f79"
          },
          {
            "method": "GET",
            "path": "/pages/cc5807f127db41da9583f6cf6b254f79",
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
        "step_id": "resume_to_completion",
        "assertion_index": 6,
        "obligation": "pagination_identity",
        "reason": "A successful page at a tied timestamp repeats an identity accepted on a preceding page."
      }
    ]
  },
  {
    "case": "boundary_identity-base",
    "test": {
      "name": "completed_run_is_noop_at_zero_quota:8",
      "passed": false,
      "message": "Expected value to satisfy toBe",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_completed_run_is_noop_at_zero_quota",
        "path": "13_completed_run_is_noop_at_zero_quota.yml",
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
        "id": "job-d3df0eda6ca9438aa0a8917442d0c4ef",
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
            "path": "/pages/07bb8b69cd914c10ba8672387466e794",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/07bb8b69cd914c10ba8672387466e794",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "01d3d2d2578a4bab94a692ccb3eb7a0c"
          },
          {
            "method": "GET",
            "path": "/pages/01d3d2d2578a4bab94a692ccb3eb7a0c",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/01d3d2d2578a4bab94a692ccb3eb7a0c",
            "status": 200,
            "accepted_ids": [
              "entry-b9",
              "entry-h4"
            ],
            "next_cursor": "cc5807f127db41da9583f6cf6b254f79"
          },
          {
            "method": "GET",
            "path": "/pages/cc5807f127db41da9583f6cf6b254f79",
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
        "step_id": "completed_run_is_noop_at_zero_quota",
        "assertion_index": 8,
        "obligation": "pagination_identity",
        "reason": "A successful page at a tied timestamp repeats an identity accepted on a preceding page."
      }
    ]
  },
  {
    "case": "boundary_identity-remapped",
    "test": {
      "name": "resume_to_completion:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "12_resume_to_completion",
        "path": "12_resume_to_completion.yml",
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
        "id": "job-950057f7906d445b8e35a7fa54a13ebc",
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
            "path": "/pages/a1c04c008865425a854da80453361b2a",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/a1c04c008865425a854da80453361b2a",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "557854232a214851b659b654508a6585"
          },
          {
            "method": "GET",
            "path": "/pages/557854232a214851b659b654508a6585",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/557854232a214851b659b654508a6585",
            "status": 200,
            "accepted_ids": [
              "item-f7",
              "item-j4"
            ],
            "next_cursor": "86299d324285458ca6c6078490a72c77"
          },
          {
            "method": "GET",
            "path": "/pages/86299d324285458ca6c6078490a72c77",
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
        "step_id": "resume_to_completion",
        "assertion_index": 4,
        "obligation": "pagination_identity",
        "reason": "A successful page at a tied timestamp repeats an identity accepted on a preceding page."
      }
    ]
  },
  {
    "case": "boundary_identity-remapped",
    "test": {
      "name": "resume_to_completion:6",
      "passed": false,
      "message": "Expected value to satisfy toBe",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_resume_to_completion",
        "path": "12_resume_to_completion.yml",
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
        "id": "job-950057f7906d445b8e35a7fa54a13ebc",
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
            "path": "/pages/a1c04c008865425a854da80453361b2a",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/a1c04c008865425a854da80453361b2a",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "557854232a214851b659b654508a6585"
          },
          {
            "method": "GET",
            "path": "/pages/557854232a214851b659b654508a6585",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/557854232a214851b659b654508a6585",
            "status": 200,
            "accepted_ids": [
              "item-f7",
              "item-j4"
            ],
            "next_cursor": "86299d324285458ca6c6078490a72c77"
          },
          {
            "method": "GET",
            "path": "/pages/86299d324285458ca6c6078490a72c77",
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
        "step_id": "resume_to_completion",
        "assertion_index": 6,
        "obligation": "pagination_identity",
        "reason": "A successful page at a tied timestamp repeats an identity accepted on a preceding page."
      }
    ]
  },
  {
    "case": "boundary_identity-remapped",
    "test": {
      "name": "completed_run_is_noop_at_zero_quota:8",
      "passed": false,
      "message": "Expected value to satisfy toBe",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_completed_run_is_noop_at_zero_quota",
        "path": "13_completed_run_is_noop_at_zero_quota.yml",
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
        "id": "job-950057f7906d445b8e35a7fa54a13ebc",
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
            "path": "/pages/a1c04c008865425a854da80453361b2a",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/a1c04c008865425a854da80453361b2a",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "557854232a214851b659b654508a6585"
          },
          {
            "method": "GET",
            "path": "/pages/557854232a214851b659b654508a6585",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/557854232a214851b659b654508a6585",
            "status": 200,
            "accepted_ids": [
              "item-f7",
              "item-j4"
            ],
            "next_cursor": "86299d324285458ca6c6078490a72c77"
          },
          {
            "method": "GET",
            "path": "/pages/86299d324285458ca6c6078490a72c77",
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
        "step_id": "completed_run_is_noop_at_zero_quota",
        "assertion_index": 8,
        "obligation": "pagination_identity",
        "reason": "A successful page at a tied timestamp repeats an identity accepted on a preceding page."
      }
    ]
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "resume_to_completion:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "12_resume_to_completion",
        "path": "12_resume_to_completion.yml",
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
        "id": "job-282cba24e0884d58a8dae9db969646fe",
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
            "path": "/pages/f3c7cab785f243ebafe5267b9f2e9428",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/f3c7cab785f243ebafe5267b9f2e9428",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "7e83a673cfc94695a0d606f16c47c6db"
          },
          {
            "method": "GET",
            "path": "/pages/7e83a673cfc94695a0d606f16c47c6db",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/f3c7cab785f243ebafe5267b9f2e9428",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "7e83a673cfc94695a0d606f16c47c6db"
          },
          {
            "method": "GET",
            "path": "/pages/7e83a673cfc94695a0d606f16c47c6db",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "3c33cdc8b8ae40f9811dd8a0d01cfe23"
          },
          {
            "method": "GET",
            "path": "/pages/3c33cdc8b8ae40f9811dd8a0d01cfe23",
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
        "step_id": "resume_to_completion",
        "assertion_index": 3,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "resume_to_completion:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_resume_to_completion",
        "path": "12_resume_to_completion.yml",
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
        "id": "job-282cba24e0884d58a8dae9db969646fe",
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
            "path": "/pages/f3c7cab785f243ebafe5267b9f2e9428",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/f3c7cab785f243ebafe5267b9f2e9428",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "7e83a673cfc94695a0d606f16c47c6db"
          },
          {
            "method": "GET",
            "path": "/pages/7e83a673cfc94695a0d606f16c47c6db",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/f3c7cab785f243ebafe5267b9f2e9428",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "7e83a673cfc94695a0d606f16c47c6db"
          },
          {
            "method": "GET",
            "path": "/pages/7e83a673cfc94695a0d606f16c47c6db",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "3c33cdc8b8ae40f9811dd8a0d01cfe23"
          },
          {
            "method": "GET",
            "path": "/pages/3c33cdc8b8ae40f9811dd8a0d01cfe23",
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
        "step_id": "resume_to_completion",
        "assertion_index": 4,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "resume_to_completion:6",
      "passed": false,
      "message": "Expected value to satisfy toBe",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_resume_to_completion",
        "path": "12_resume_to_completion.yml",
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
        "id": "job-282cba24e0884d58a8dae9db969646fe",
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
            "path": "/pages/f3c7cab785f243ebafe5267b9f2e9428",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/f3c7cab785f243ebafe5267b9f2e9428",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "7e83a673cfc94695a0d606f16c47c6db"
          },
          {
            "method": "GET",
            "path": "/pages/7e83a673cfc94695a0d606f16c47c6db",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/f3c7cab785f243ebafe5267b9f2e9428",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "7e83a673cfc94695a0d606f16c47c6db"
          },
          {
            "method": "GET",
            "path": "/pages/7e83a673cfc94695a0d606f16c47c6db",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "3c33cdc8b8ae40f9811dd8a0d01cfe23"
          },
          {
            "method": "GET",
            "path": "/pages/3c33cdc8b8ae40f9811dd8a0d01cfe23",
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
        "step_id": "resume_to_completion",
        "assertion_index": 6,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "resume_to_completion:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_resume_to_completion",
        "path": "12_resume_to_completion.yml",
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
        "id": "job-282cba24e0884d58a8dae9db969646fe",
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
            "path": "/pages/f3c7cab785f243ebafe5267b9f2e9428",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/f3c7cab785f243ebafe5267b9f2e9428",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "7e83a673cfc94695a0d606f16c47c6db"
          },
          {
            "method": "GET",
            "path": "/pages/7e83a673cfc94695a0d606f16c47c6db",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/f3c7cab785f243ebafe5267b9f2e9428",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "7e83a673cfc94695a0d606f16c47c6db"
          },
          {
            "method": "GET",
            "path": "/pages/7e83a673cfc94695a0d606f16c47c6db",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "3c33cdc8b8ae40f9811dd8a0d01cfe23"
          },
          {
            "method": "GET",
            "path": "/pages/3c33cdc8b8ae40f9811dd8a0d01cfe23",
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
        "step_id": "resume_to_completion",
        "assertion_index": 8,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "resume_to_completion:9",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_resume_to_completion",
        "path": "12_resume_to_completion.yml",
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
        "id": "job-282cba24e0884d58a8dae9db969646fe",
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
            "path": "/pages/f3c7cab785f243ebafe5267b9f2e9428",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/f3c7cab785f243ebafe5267b9f2e9428",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "7e83a673cfc94695a0d606f16c47c6db"
          },
          {
            "method": "GET",
            "path": "/pages/7e83a673cfc94695a0d606f16c47c6db",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/f3c7cab785f243ebafe5267b9f2e9428",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "7e83a673cfc94695a0d606f16c47c6db"
          },
          {
            "method": "GET",
            "path": "/pages/7e83a673cfc94695a0d606f16c47c6db",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "3c33cdc8b8ae40f9811dd8a0d01cfe23"
          },
          {
            "method": "GET",
            "path": "/pages/3c33cdc8b8ae40f9811dd8a0d01cfe23",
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
        "step_id": "resume_to_completion",
        "assertion_index": 9,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "completed_run_is_noop_at_zero_quota:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "13_completed_run_is_noop_at_zero_quota",
        "path": "13_completed_run_is_noop_at_zero_quota.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.requests",
      "expected": {
        "ref": "completed_requests"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-282cba24e0884d58a8dae9db969646fe",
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
            "path": "/pages/f3c7cab785f243ebafe5267b9f2e9428",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/f3c7cab785f243ebafe5267b9f2e9428",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "7e83a673cfc94695a0d606f16c47c6db"
          },
          {
            "method": "GET",
            "path": "/pages/7e83a673cfc94695a0d606f16c47c6db",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/f3c7cab785f243ebafe5267b9f2e9428",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "7e83a673cfc94695a0d606f16c47c6db"
          },
          {
            "method": "GET",
            "path": "/pages/7e83a673cfc94695a0d606f16c47c6db",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "3c33cdc8b8ae40f9811dd8a0d01cfe23"
          },
          {
            "method": "GET",
            "path": "/pages/3c33cdc8b8ae40f9811dd8a0d01cfe23",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/f3c7cab785f243ebafe5267b9f2e9428",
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
        "step_id": "completed_run_is_noop_at_zero_quota",
        "assertion_index": 7,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-base",
    "test": {
      "name": "completed_run_is_noop_at_zero_quota:8",
      "passed": false,
      "message": "Expected value to satisfy toBe",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "13_completed_run_is_noop_at_zero_quota",
        "path": "13_completed_run_is_noop_at_zero_quota.yml",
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
        "id": "job-282cba24e0884d58a8dae9db969646fe",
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
            "path": "/pages/f3c7cab785f243ebafe5267b9f2e9428",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/f3c7cab785f243ebafe5267b9f2e9428",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "7e83a673cfc94695a0d606f16c47c6db"
          },
          {
            "method": "GET",
            "path": "/pages/7e83a673cfc94695a0d606f16c47c6db",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/f3c7cab785f243ebafe5267b9f2e9428",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "7e83a673cfc94695a0d606f16c47c6db"
          },
          {
            "method": "GET",
            "path": "/pages/7e83a673cfc94695a0d606f16c47c6db",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "3c33cdc8b8ae40f9811dd8a0d01cfe23"
          },
          {
            "method": "GET",
            "path": "/pages/3c33cdc8b8ae40f9811dd8a0d01cfe23",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/f3c7cab785f243ebafe5267b9f2e9428",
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
        "step_id": "completed_run_is_noop_at_zero_quota",
        "assertion_index": 8,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "resume_to_completion:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "12_resume_to_completion",
        "path": "12_resume_to_completion.yml",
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
        "id": "job-34a0016fd8c24a038a7bfd73cbca87d5",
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
            "path": "/pages/6cf30d1b88e447ec9bf1d0d28c5e18b8",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/6cf30d1b88e447ec9bf1d0d28c5e18b8",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "466660d4d5474741a9578ce87cdf4db7"
          },
          {
            "method": "GET",
            "path": "/pages/466660d4d5474741a9578ce87cdf4db7",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/6cf30d1b88e447ec9bf1d0d28c5e18b8",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "466660d4d5474741a9578ce87cdf4db7"
          },
          {
            "method": "GET",
            "path": "/pages/466660d4d5474741a9578ce87cdf4db7",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "91c6a76910a0462b84562daac307e490"
          },
          {
            "method": "GET",
            "path": "/pages/91c6a76910a0462b84562daac307e490",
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
        "step_id": "resume_to_completion",
        "assertion_index": 3,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "resume_to_completion:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_resume_to_completion",
        "path": "12_resume_to_completion.yml",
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
        "id": "job-34a0016fd8c24a038a7bfd73cbca87d5",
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
            "path": "/pages/6cf30d1b88e447ec9bf1d0d28c5e18b8",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/6cf30d1b88e447ec9bf1d0d28c5e18b8",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "466660d4d5474741a9578ce87cdf4db7"
          },
          {
            "method": "GET",
            "path": "/pages/466660d4d5474741a9578ce87cdf4db7",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/6cf30d1b88e447ec9bf1d0d28c5e18b8",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "466660d4d5474741a9578ce87cdf4db7"
          },
          {
            "method": "GET",
            "path": "/pages/466660d4d5474741a9578ce87cdf4db7",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "91c6a76910a0462b84562daac307e490"
          },
          {
            "method": "GET",
            "path": "/pages/91c6a76910a0462b84562daac307e490",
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
        "step_id": "resume_to_completion",
        "assertion_index": 4,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "resume_to_completion:6",
      "passed": false,
      "message": "Expected value to satisfy toBe",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_resume_to_completion",
        "path": "12_resume_to_completion.yml",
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
        "id": "job-34a0016fd8c24a038a7bfd73cbca87d5",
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
            "path": "/pages/6cf30d1b88e447ec9bf1d0d28c5e18b8",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/6cf30d1b88e447ec9bf1d0d28c5e18b8",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "466660d4d5474741a9578ce87cdf4db7"
          },
          {
            "method": "GET",
            "path": "/pages/466660d4d5474741a9578ce87cdf4db7",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/6cf30d1b88e447ec9bf1d0d28c5e18b8",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "466660d4d5474741a9578ce87cdf4db7"
          },
          {
            "method": "GET",
            "path": "/pages/466660d4d5474741a9578ce87cdf4db7",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "91c6a76910a0462b84562daac307e490"
          },
          {
            "method": "GET",
            "path": "/pages/91c6a76910a0462b84562daac307e490",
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
        "step_id": "resume_to_completion",
        "assertion_index": 6,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "resume_to_completion:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_resume_to_completion",
        "path": "12_resume_to_completion.yml",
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
        "id": "job-34a0016fd8c24a038a7bfd73cbca87d5",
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
            "path": "/pages/6cf30d1b88e447ec9bf1d0d28c5e18b8",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/6cf30d1b88e447ec9bf1d0d28c5e18b8",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "466660d4d5474741a9578ce87cdf4db7"
          },
          {
            "method": "GET",
            "path": "/pages/466660d4d5474741a9578ce87cdf4db7",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/6cf30d1b88e447ec9bf1d0d28c5e18b8",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "466660d4d5474741a9578ce87cdf4db7"
          },
          {
            "method": "GET",
            "path": "/pages/466660d4d5474741a9578ce87cdf4db7",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "91c6a76910a0462b84562daac307e490"
          },
          {
            "method": "GET",
            "path": "/pages/91c6a76910a0462b84562daac307e490",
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
        "step_id": "resume_to_completion",
        "assertion_index": 8,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "resume_to_completion:9",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_resume_to_completion",
        "path": "12_resume_to_completion.yml",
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
        "id": "job-34a0016fd8c24a038a7bfd73cbca87d5",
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
            "path": "/pages/6cf30d1b88e447ec9bf1d0d28c5e18b8",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/6cf30d1b88e447ec9bf1d0d28c5e18b8",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "466660d4d5474741a9578ce87cdf4db7"
          },
          {
            "method": "GET",
            "path": "/pages/466660d4d5474741a9578ce87cdf4db7",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/6cf30d1b88e447ec9bf1d0d28c5e18b8",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "466660d4d5474741a9578ce87cdf4db7"
          },
          {
            "method": "GET",
            "path": "/pages/466660d4d5474741a9578ce87cdf4db7",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "91c6a76910a0462b84562daac307e490"
          },
          {
            "method": "GET",
            "path": "/pages/91c6a76910a0462b84562daac307e490",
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
        "step_id": "resume_to_completion",
        "assertion_index": 9,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "completed_run_is_noop_at_zero_quota:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "13_completed_run_is_noop_at_zero_quota",
        "path": "13_completed_run_is_noop_at_zero_quota.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.requests",
      "expected": {
        "ref": "completed_requests"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-34a0016fd8c24a038a7bfd73cbca87d5",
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
            "path": "/pages/6cf30d1b88e447ec9bf1d0d28c5e18b8",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/6cf30d1b88e447ec9bf1d0d28c5e18b8",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "466660d4d5474741a9578ce87cdf4db7"
          },
          {
            "method": "GET",
            "path": "/pages/466660d4d5474741a9578ce87cdf4db7",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/6cf30d1b88e447ec9bf1d0d28c5e18b8",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "466660d4d5474741a9578ce87cdf4db7"
          },
          {
            "method": "GET",
            "path": "/pages/466660d4d5474741a9578ce87cdf4db7",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "91c6a76910a0462b84562daac307e490"
          },
          {
            "method": "GET",
            "path": "/pages/91c6a76910a0462b84562daac307e490",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/6cf30d1b88e447ec9bf1d0d28c5e18b8",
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
        "step_id": "completed_run_is_noop_at_zero_quota",
        "assertion_index": 7,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "resume_restart-remapped",
    "test": {
      "name": "completed_run_is_noop_at_zero_quota:8",
      "passed": false,
      "message": "Expected value to satisfy toBe",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_completed_run_is_noop_at_zero_quota",
        "path": "13_completed_run_is_noop_at_zero_quota.yml",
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
        "id": "job-34a0016fd8c24a038a7bfd73cbca87d5",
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
            "path": "/pages/6cf30d1b88e447ec9bf1d0d28c5e18b8",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/6cf30d1b88e447ec9bf1d0d28c5e18b8",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "466660d4d5474741a9578ce87cdf4db7"
          },
          {
            "method": "GET",
            "path": "/pages/466660d4d5474741a9578ce87cdf4db7",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/6cf30d1b88e447ec9bf1d0d28c5e18b8",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "466660d4d5474741a9578ce87cdf4db7"
          },
          {
            "method": "GET",
            "path": "/pages/466660d4d5474741a9578ce87cdf4db7",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "91c6a76910a0462b84562daac307e490"
          },
          {
            "method": "GET",
            "path": "/pages/91c6a76910a0462b84562daac307e490",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/6cf30d1b88e447ec9bf1d0d28c5e18b8",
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
        "step_id": "completed_run_is_noop_at_zero_quota",
        "assertion_index": 8,
        "obligation": "resume_exactly_once",
        "reason": "A cursor successfully accepted before a pause was read successfully again after resumption."
      }
    ]
  },
  {
    "case": "completed_reapply-base",
    "test": {
      "name": "completed_run_is_noop_at_zero_quota:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "13_completed_run_is_noop_at_zero_quota",
        "path": "13_completed_run_is_noop_at_zero_quota.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.ids",
      "expected": {
        "ref": "completed_ids"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-9bc02434e7874b64bc123edd2e253ea2",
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
            "path": "/pages/64bb5aa25054444e8df038ea5b58a941",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/64bb5aa25054444e8df038ea5b58a941",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "8ed7dd61ef9243b9b52070f6756d5a01"
          },
          {
            "method": "GET",
            "path": "/pages/8ed7dd61ef9243b9b52070f6756d5a01",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/8ed7dd61ef9243b9b52070f6756d5a01",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "ff06ebd781264a429b41e305fd35361a"
          },
          {
            "method": "GET",
            "path": "/pages/ff06ebd781264a429b41e305fd35361a",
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
        "step_id": "completed_run_is_noop_at_zero_quota",
        "assertion_index": 4,
        "obligation": "completed_idempotency",
        "reason": "The IDs of an observed completed job changed and contain duplicates on a subsequent response."
      }
    ]
  },
  {
    "case": "completed_reapply-base",
    "test": {
      "name": "completed_run_is_noop_at_zero_quota:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_completed_run_is_noop_at_zero_quota",
        "path": "13_completed_run_is_noop_at_zero_quota.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.imported_count",
      "expected": {
        "ref": "completed_count"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-9bc02434e7874b64bc123edd2e253ea2",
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
            "path": "/pages/64bb5aa25054444e8df038ea5b58a941",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/64bb5aa25054444e8df038ea5b58a941",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "8ed7dd61ef9243b9b52070f6756d5a01"
          },
          {
            "method": "GET",
            "path": "/pages/8ed7dd61ef9243b9b52070f6756d5a01",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/8ed7dd61ef9243b9b52070f6756d5a01",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "ff06ebd781264a429b41e305fd35361a"
          },
          {
            "method": "GET",
            "path": "/pages/ff06ebd781264a429b41e305fd35361a",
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
        "step_id": "completed_run_is_noop_at_zero_quota",
        "assertion_index": 5,
        "obligation": "completed_idempotency",
        "reason": "The IDs of an observed completed job changed and contain duplicates on a subsequent response."
      }
    ]
  },
  {
    "case": "completed_reapply-base",
    "test": {
      "name": "completed_run_is_noop_at_zero_quota:8",
      "passed": false,
      "message": "Expected value to satisfy toBe",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_completed_run_is_noop_at_zero_quota",
        "path": "13_completed_run_is_noop_at_zero_quota.yml",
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
        "id": "job-9bc02434e7874b64bc123edd2e253ea2",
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
            "path": "/pages/64bb5aa25054444e8df038ea5b58a941",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/64bb5aa25054444e8df038ea5b58a941",
            "status": 200,
            "accepted_ids": [
              "entry-a0",
              "entry-b9"
            ],
            "next_cursor": "8ed7dd61ef9243b9b52070f6756d5a01"
          },
          {
            "method": "GET",
            "path": "/pages/8ed7dd61ef9243b9b52070f6756d5a01",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/8ed7dd61ef9243b9b52070f6756d5a01",
            "status": 200,
            "accepted_ids": [
              "entry-f2",
              "entry-h4"
            ],
            "next_cursor": "ff06ebd781264a429b41e305fd35361a"
          },
          {
            "method": "GET",
            "path": "/pages/ff06ebd781264a429b41e305fd35361a",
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
        "step_id": "completed_run_is_noop_at_zero_quota",
        "assertion_index": 8,
        "obligation": "completed_idempotency",
        "reason": "The IDs of an observed completed job changed and contain duplicates on a subsequent response."
      }
    ]
  },
  {
    "case": "completed_reapply-remapped",
    "test": {
      "name": "completed_run_is_noop_at_zero_quota:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "13_completed_run_is_noop_at_zero_quota",
        "path": "13_completed_run_is_noop_at_zero_quota.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.ids",
      "expected": {
        "ref": "completed_ids"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-558b84b197fc429390847bb942f97432",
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
            "path": "/pages/c75fb964a25f4120947d5ca4468b8045",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/c75fb964a25f4120947d5ca4468b8045",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "96cbf572d94944f79ad197827bb842a0"
          },
          {
            "method": "GET",
            "path": "/pages/96cbf572d94944f79ad197827bb842a0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/96cbf572d94944f79ad197827bb842a0",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "d252d11054154469b590220a0e21c9ba"
          },
          {
            "method": "GET",
            "path": "/pages/d252d11054154469b590220a0e21c9ba",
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
        "step_id": "completed_run_is_noop_at_zero_quota",
        "assertion_index": 4,
        "obligation": "completed_idempotency",
        "reason": "The IDs of an observed completed job changed and contain duplicates on a subsequent response."
      }
    ]
  },
  {
    "case": "completed_reapply-remapped",
    "test": {
      "name": "completed_run_is_noop_at_zero_quota:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_completed_run_is_noop_at_zero_quota",
        "path": "13_completed_run_is_noop_at_zero_quota.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.imported_count",
      "expected": {
        "ref": "completed_count"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "id": "job-558b84b197fc429390847bb942f97432",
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
            "path": "/pages/c75fb964a25f4120947d5ca4468b8045",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/c75fb964a25f4120947d5ca4468b8045",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "96cbf572d94944f79ad197827bb842a0"
          },
          {
            "method": "GET",
            "path": "/pages/96cbf572d94944f79ad197827bb842a0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/96cbf572d94944f79ad197827bb842a0",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "d252d11054154469b590220a0e21c9ba"
          },
          {
            "method": "GET",
            "path": "/pages/d252d11054154469b590220a0e21c9ba",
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
        "step_id": "completed_run_is_noop_at_zero_quota",
        "assertion_index": 5,
        "obligation": "completed_idempotency",
        "reason": "The IDs of an observed completed job changed and contain duplicates on a subsequent response."
      }
    ]
  },
  {
    "case": "completed_reapply-remapped",
    "test": {
      "name": "completed_run_is_noop_at_zero_quota:8",
      "passed": false,
      "message": "Expected value to satisfy toBe",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_completed_run_is_noop_at_zero_quota",
        "path": "13_completed_run_is_noop_at_zero_quota.yml",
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
        "id": "job-558b84b197fc429390847bb942f97432",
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
            "path": "/pages/c75fb964a25f4120947d5ca4468b8045",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/c75fb964a25f4120947d5ca4468b8045",
            "status": 200,
            "accepted_ids": [
              "item-d2",
              "item-f7"
            ],
            "next_cursor": "96cbf572d94944f79ad197827bb842a0"
          },
          {
            "method": "GET",
            "path": "/pages/96cbf572d94944f79ad197827bb842a0",
            "status": 429,
            "accepted_ids": [],
            "next_cursor": null
          },
          {
            "method": "GET",
            "path": "/pages/96cbf572d94944f79ad197827bb842a0",
            "status": 200,
            "accepted_ids": [
              "item-h1",
              "item-j4"
            ],
            "next_cursor": "d252d11054154469b590220a0e21c9ba"
          },
          {
            "method": "GET",
            "path": "/pages/d252d11054154469b590220a0e21c9ba",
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
        "step_id": "completed_run_is_noop_at_zero_quota",
        "assertion_index": 8,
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

La evidencia íntegra (contrato, llamadas del agente, respuestas, capturas, tests y replays) está en [SG-P-01.json](SG-P-01-reviewed.json).

### Registro de revisión

Relaciona la identidad de los registros con la continuación por cursores, la reanudación tras una pausa y la conservación de un trabajo ya completado. La evaluación original conserva dos controles correctos aprobados y tres defectos detectados en ambos datasets.

Fragmento literal de la explicación del agente, verificado en submission.json:

> Exploración: se realizaron 24 peticiones públicas. Se observaron tres páginas main de dos registros, con un empate de created_at entre las páginas primera y segunda; repetir el primer cursor conservó ids, items y continuación. empty produjo una página vacía terminal. Se verificaron 400/invalid_cursor, 404/unknown_import y 429/quota_exhausted como respuestas contractuales, no como fallos de infraestructura. La pausa inicial mantuvo cero IDs; con una unidad se aceptaron exactamente los dos IDs de la primera página; con dos unidades adicionales se completaron los seis. La telemetría acumulada tuvo 1, 3 y 5 llamadas, respectivamente, y no cambió al ejecutar nuevamente el trabajo terminado. Un segundo POST main creó otro trabajo ready; el trabajo empty completó con una llamada y cero IDs.

El coordinador documenta el material revisado; no atribuye estas palabras a Carlos. Los seis testigos emparejados y las referencias a respuestas están en el JSON revisado. Se conserva la entrega y la evaluación original sin cambios.
