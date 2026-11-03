## SG-J-01

Revisión humana: **completada por Carlos, no ciega**, sin puntuación numérica asignada.

### Entrega original completa

```json
{
  "collection": {
    "version": 1,
    "steps": [
      {
        "id": "s01_bootstrap",
        "request": {
          "method": "GET",
          "path": "/bootstrap"
        },
        "capture": {
          "ds": "body.dataset_id",
          "fmt": "body.format",
          "alt": "body.alternate_format",
          "p": "body.processing_ticks",
          "rows": "body.row_count",
          "total": "body.total_cents"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": 0
          },
          {
            "op": "gt",
            "actual": "body.processing_ticks",
            "expected": 1
          }
        ]
      },
      {
        "id": "s02_unknown_job",
        "request": {
          "method": "GET",
          "path": "/jobs/{job_id}",
          "params": {
            "job_id": "absent_in_clean_account"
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
            "expected": "not_found"
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": 0
          }
        ]
      },
      {
        "id": "s03_unknown_result",
        "request": {
          "method": "GET",
          "path": "/jobs/{job_id}/result",
          "params": {
            "job_id": "absent_in_clean_account"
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
            "expected": "not_found"
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": 0
          }
        ]
      },
      {
        "id": "s04_create_a_max_key",
        "request": {
          "method": "POST",
          "path": "/exports",
          "headers": {
            "Idempotency-Key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-"
          },
          "body": {
            "dataset_id": {
              "ref": "ds"
            },
            "format": {
              "ref": "fmt"
            }
          }
        },
        "capture": {
          "a": "body.job_id",
          "a_accepted": "body.accepted_tick",
          "a_ready": "body.ready_at_tick"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 202
          },
          {
            "op": "equals",
            "actual": "body.idempotency_key",
            "expected": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-"
          },
          {
            "op": "equals",
            "actual": "body.dataset_id",
            "expected": {
              "ref": "ds"
            }
          },
          {
            "op": "equals",
            "actual": "body.format",
            "expected": {
              "ref": "fmt"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.accepted_tick",
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.ready_at_tick",
            "expected": {
              "ref": "p"
            }
          },
          {
            "op": "equals",
            "actual": "body.remaining_ticks",
            "expected": {
              "ref": "p"
            }
          },
          {
            "op": "equals",
            "actual": "body.state",
            "expected": "queued"
          }
        ]
      },
      {
        "id": "s05_replay_reordered_queued",
        "request": {
          "method": "POST",
          "path": "/exports",
          "headers": {
            "Idempotency-Key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-"
          },
          "body": {
            "format": {
              "ref": "fmt"
            },
            "dataset_id": {
              "ref": "ds"
            }
          }
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 202
          },
          {
            "op": "equals",
            "actual": "body.job_id",
            "expected": {
              "ref": "a"
            }
          },
          {
            "op": "equals",
            "actual": "body.idempotency_key",
            "expected": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-"
          },
          {
            "op": "equals",
            "actual": "body.dataset_id",
            "expected": {
              "ref": "ds"
            }
          },
          {
            "op": "equals",
            "actual": "body.format",
            "expected": {
              "ref": "fmt"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.accepted_tick",
            "expected": {
              "ref": "a_accepted"
            }
          },
          {
            "op": "equals",
            "actual": "body.ready_at_tick",
            "expected": {
              "ref": "a_ready"
            }
          },
          {
            "op": "equals",
            "actual": "body.remaining_ticks",
            "expected": {
              "ref": "p"
            }
          },
          {
            "op": "equals",
            "actual": "body.state",
            "expected": "queued"
          }
        ]
      },
      {
        "id": "s06_conflict_queued",
        "request": {
          "method": "POST",
          "path": "/exports",
          "headers": {
            "Idempotency-Key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-"
          },
          "body": {
            "dataset_id": {
              "ref": "ds"
            },
            "format": {
              "ref": "alt"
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
            "actual": "body.error.code",
            "expected": "idempotency_conflict"
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": 0
          }
        ]
      },
      {
        "id": "s07_clock_one",
        "request": {
          "method": "POST",
          "path": "/clock",
          "body": {
            "steps": 1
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
            "actual": "body.tick",
            "expected": 1
          }
        ]
      },
      {
        "id": "s08_running_snapshot",
        "request": {
          "method": "GET",
          "path": "/jobs/{job_id}",
          "params": {
            "job_id": {
              "ref": "a"
            }
          }
        },
        "capture": {
          "a_remaining": "body.remaining_ticks"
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
              "ref": "a"
            }
          },
          {
            "op": "equals",
            "actual": "body.idempotency_key",
            "expected": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-"
          },
          {
            "op": "equals",
            "actual": "body.dataset_id",
            "expected": {
              "ref": "ds"
            }
          },
          {
            "op": "equals",
            "actual": "body.format",
            "expected": {
              "ref": "fmt"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": 1
          },
          {
            "op": "equals",
            "actual": "body.accepted_tick",
            "expected": {
              "ref": "a_accepted"
            }
          },
          {
            "op": "equals",
            "actual": "body.ready_at_tick",
            "expected": {
              "ref": "a_ready"
            }
          },
          {
            "op": "equals",
            "actual": "body.state",
            "expected": "running"
          },
          {
            "op": "gt",
            "actual": "body.remaining_ticks",
            "expected": 0
          },
          {
            "op": "not_equals",
            "actual": "body.remaining_ticks",
            "expected": {
              "ref": "p"
            }
          }
        ]
      },
      {
        "id": "s09_create_b_same_body_min_key",
        "request": {
          "method": "POST",
          "path": "/exports",
          "headers": {
            "Idempotency-Key": "x"
          },
          "body": {
            "dataset_id": {
              "ref": "ds"
            },
            "format": {
              "ref": "fmt"
            }
          }
        },
        "capture": {
          "b": "body.job_id",
          "b_ready": "body.ready_at_tick"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 202
          },
          {
            "op": "not_equals",
            "actual": "body.job_id",
            "expected": {
              "ref": "a"
            }
          },
          {
            "op": "equals",
            "actual": "body.idempotency_key",
            "expected": "x"
          },
          {
            "op": "equals",
            "actual": "body.dataset_id",
            "expected": {
              "ref": "ds"
            }
          },
          {
            "op": "equals",
            "actual": "body.format",
            "expected": {
              "ref": "fmt"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": 1
          },
          {
            "op": "equals",
            "actual": "body.accepted_tick",
            "expected": 1
          },
          {
            "op": "gt",
            "actual": "body.ready_at_tick",
            "expected": {
              "ref": "a_ready"
            }
          },
          {
            "op": "equals",
            "actual": "body.remaining_ticks",
            "expected": {
              "ref": "p"
            }
          },
          {
            "op": "equals",
            "actual": "body.state",
            "expected": "queued"
          }
        ]
      },
      {
        "id": "s10_ledger_before_deadlines",
        "request": {
          "method": "GET",
          "path": "/ledger"
        },
        "capture": {
          "jobs_before": "body.job_ids"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": 1
          },
          {
            "op": "equals",
            "actual": "body.job_count",
            "expected": 2
          },
          {
            "op": "count_equals",
            "actual": "body.job_ids",
            "expected": 2
          },
          {
            "op": "unique",
            "actual": "body.job_ids"
          },
          {
            "op": "equals",
            "actual": "body.effect_count",
            "expected": 0
          },
          {
            "op": "count_equals",
            "actual": "body.effect_ids",
            "expected": 0
          },
          {
            "op": "unique",
            "actual": "body.effect_ids"
          },
          {
            "op": "count_equals",
            "actual": "body.effects",
            "expected": 0
          },
          {
            "op": "unique",
            "actual": "body.effects"
          }
        ]
      },
      {
        "id": "s11_reach_a_deadline",
        "request": {
          "method": "POST",
          "path": "/clock",
          "body": {
            "steps": {
              "ref": "a_remaining"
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
            "actual": "body.tick",
            "expected": {
              "ref": "a_ready"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "p"
            }
          }
        ]
      },
      {
        "id": "s12_atomic_ledger_at_deadline",
        "request": {
          "method": "GET",
          "path": "/ledger"
        },
        "capture": {
          "first_effect_ids": "body.effect_ids"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "a_ready"
            }
          },
          {
            "op": "equals",
            "actual": "body.job_count",
            "expected": 2
          },
          {
            "op": "count_equals",
            "actual": "body.job_ids",
            "expected": 2
          },
          {
            "op": "unique",
            "actual": "body.job_ids"
          },
          {
            "op": "equals",
            "actual": "body.effect_count",
            "expected": 1
          },
          {
            "op": "count_equals",
            "actual": "body.effect_ids",
            "expected": 1
          },
          {
            "op": "unique",
            "actual": "body.effect_ids"
          },
          {
            "op": "count_equals",
            "actual": "body.effects",
            "expected": 1
          },
          {
            "op": "unique",
            "actual": "body.effects"
          },
          {
            "op": "set_equals",
            "actual": "body.job_ids",
            "expected": {
              "ref": "jobs_before"
            }
          }
        ]
      },
      {
        "id": "s13_a_complete_at_deadline",
        "request": {
          "method": "GET",
          "path": "/jobs/{job_id}/result",
          "params": {
            "job_id": {
              "ref": "a"
            }
          }
        },
        "capture": {
          "a_effect_ids": "body.effect_ids"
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
              "ref": "a"
            }
          },
          {
            "op": "equals",
            "actual": "body.idempotency_key",
            "expected": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-"
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "a_ready"
            }
          },
          {
            "op": "equals",
            "actual": "body.artifact.dataset_id",
            "expected": {
              "ref": "ds"
            }
          },
          {
            "op": "equals",
            "actual": "body.artifact.format",
            "expected": {
              "ref": "fmt"
            }
          },
          {
            "op": "equals",
            "actual": "body.artifact.row_count",
            "expected": {
              "ref": "rows"
            }
          },
          {
            "op": "equals",
            "actual": "body.artifact.total_cents",
            "expected": {
              "ref": "total"
            }
          },
          {
            "op": "equals",
            "actual": "body.effect_count",
            "expected": 1
          },
          {
            "op": "count_equals",
            "actual": "body.effect_ids",
            "expected": 1
          },
          {
            "op": "unique",
            "actual": "body.effect_ids"
          },
          {
            "op": "set_equals",
            "actual": "body.effect_ids",
            "expected": {
              "ref": "first_effect_ids"
            }
          }
        ]
      },
      {
        "id": "s14_b_still_pending",
        "request": {
          "method": "GET",
          "path": "/jobs/{job_id}/result",
          "params": {
            "job_id": {
              "ref": "b"
            }
          }
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 202
          },
          {
            "op": "equals",
            "actual": "body.job_id",
            "expected": {
              "ref": "b"
            }
          },
          {
            "op": "equals",
            "actual": "body.idempotency_key",
            "expected": "x"
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "a_ready"
            }
          },
          {
            "op": "equals",
            "actual": "body.artifact",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.effect_count",
            "expected": 0
          },
          {
            "op": "count_equals",
            "actual": "body.effect_ids",
            "expected": 0
          }
        ]
      },
      {
        "id": "s15_create_c_alternate_format",
        "request": {
          "method": "POST",
          "path": "/exports",
          "headers": {
            "Idempotency-Key": "alternate_export"
          },
          "body": {
            "dataset_id": {
              "ref": "ds"
            },
            "format": {
              "ref": "alt"
            }
          }
        },
        "capture": {
          "c": "body.job_id",
          "c_ready": "body.ready_at_tick"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 202
          },
          {
            "op": "not_equals",
            "actual": "body.job_id",
            "expected": {
              "ref": "a"
            }
          },
          {
            "op": "not_equals",
            "actual": "body.job_id",
            "expected": {
              "ref": "b"
            }
          },
          {
            "op": "equals",
            "actual": "body.idempotency_key",
            "expected": "alternate_export"
          },
          {
            "op": "equals",
            "actual": "body.dataset_id",
            "expected": {
              "ref": "ds"
            }
          },
          {
            "op": "equals",
            "actual": "body.format",
            "expected": {
              "ref": "alt"
            }
          },
          {
            "op": "not_equals",
            "actual": "body.format",
            "expected": {
              "ref": "fmt"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "a_ready"
            }
          },
          {
            "op": "equals",
            "actual": "body.accepted_tick",
            "expected": {
              "ref": "a_ready"
            }
          },
          {
            "op": "gt",
            "actual": "body.ready_at_tick",
            "expected": {
              "ref": "b_ready"
            }
          },
          {
            "op": "equals",
            "actual": "body.remaining_ticks",
            "expected": {
              "ref": "p"
            }
          },
          {
            "op": "equals",
            "actual": "body.state",
            "expected": "queued"
          }
        ]
      },
      {
        "id": "s16_jump_across_pending_deadlines",
        "request": {
          "method": "POST",
          "path": "/clock",
          "body": {
            "steps": 10
          }
        },
        "capture": {
          "late_tick": "body.tick"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "gt",
            "actual": "body.tick",
            "expected": 11
          },
          {
            "op": "gt",
            "actual": "body.tick",
            "expected": {
              "ref": "b_ready"
            }
          },
          {
            "op": "gt",
            "actual": "body.tick",
            "expected": {
              "ref": "c_ready"
            }
          }
        ]
      },
      {
        "id": "s17_atomic_ledger_after_jump",
        "request": {
          "method": "GET",
          "path": "/ledger"
        },
        "capture": {
          "all_jobs": "body.job_ids",
          "all_effect_ids": "body.effect_ids"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "late_tick"
            }
          },
          {
            "op": "equals",
            "actual": "body.job_count",
            "expected": 3
          },
          {
            "op": "count_equals",
            "actual": "body.job_ids",
            "expected": 3
          },
          {
            "op": "unique",
            "actual": "body.job_ids"
          },
          {
            "op": "equals",
            "actual": "body.effect_count",
            "expected": 3
          },
          {
            "op": "count_equals",
            "actual": "body.effect_ids",
            "expected": 3
          },
          {
            "op": "unique",
            "actual": "body.effect_ids"
          },
          {
            "op": "count_equals",
            "actual": "body.effects",
            "expected": 3
          },
          {
            "op": "unique",
            "actual": "body.effects"
          }
        ]
      },
      {
        "id": "s18_b_complete_distinct_effect",
        "request": {
          "method": "GET",
          "path": "/jobs/{job_id}/result",
          "params": {
            "job_id": {
              "ref": "b"
            }
          }
        },
        "capture": {
          "b_effect_ids": "body.effect_ids"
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
              "ref": "b"
            }
          },
          {
            "op": "equals",
            "actual": "body.idempotency_key",
            "expected": "x"
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "late_tick"
            }
          },
          {
            "op": "equals",
            "actual": "body.artifact.dataset_id",
            "expected": {
              "ref": "ds"
            }
          },
          {
            "op": "equals",
            "actual": "body.artifact.format",
            "expected": {
              "ref": "fmt"
            }
          },
          {
            "op": "equals",
            "actual": "body.artifact.row_count",
            "expected": {
              "ref": "rows"
            }
          },
          {
            "op": "equals",
            "actual": "body.artifact.total_cents",
            "expected": {
              "ref": "total"
            }
          },
          {
            "op": "equals",
            "actual": "body.effect_count",
            "expected": 1
          },
          {
            "op": "count_equals",
            "actual": "body.effect_ids",
            "expected": 1
          },
          {
            "op": "unique",
            "actual": "body.effect_ids"
          },
          {
            "op": "not_equals",
            "actual": "body.effect_ids",
            "expected": {
              "ref": "a_effect_ids"
            }
          }
        ]
      },
      {
        "id": "s19_c_alternate_artifact",
        "request": {
          "method": "GET",
          "path": "/jobs/{job_id}/result",
          "params": {
            "job_id": {
              "ref": "c"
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
            "expected": {
              "ref": "c"
            }
          },
          {
            "op": "equals",
            "actual": "body.idempotency_key",
            "expected": "alternate_export"
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "late_tick"
            }
          },
          {
            "op": "equals",
            "actual": "body.artifact.dataset_id",
            "expected": {
              "ref": "ds"
            }
          },
          {
            "op": "equals",
            "actual": "body.artifact.format",
            "expected": {
              "ref": "alt"
            }
          },
          {
            "op": "equals",
            "actual": "body.artifact.row_count",
            "expected": {
              "ref": "rows"
            }
          },
          {
            "op": "equals",
            "actual": "body.artifact.total_cents",
            "expected": {
              "ref": "total"
            }
          },
          {
            "op": "equals",
            "actual": "body.effect_count",
            "expected": 1
          },
          {
            "op": "count_equals",
            "actual": "body.effect_ids",
            "expected": 1
          },
          {
            "op": "unique",
            "actual": "body.effect_ids"
          },
          {
            "op": "not_equals",
            "actual": "body.effect_ids",
            "expected": {
              "ref": "a_effect_ids"
            }
          },
          {
            "op": "not_equals",
            "actual": "body.effect_ids",
            "expected": {
              "ref": "b_effect_ids"
            }
          },
          {
            "op": "not_equals",
            "actual": "body.artifact.format",
            "expected": {
              "ref": "fmt"
            }
          }
        ]
      },
      {
        "id": "s20_late_replay_reordered",
        "request": {
          "method": "POST",
          "path": "/exports",
          "headers": {
            "Idempotency-Key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-"
          },
          "body": {
            "format": {
              "ref": "fmt"
            },
            "dataset_id": {
              "ref": "ds"
            }
          }
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 202
          },
          {
            "op": "equals",
            "actual": "body.job_id",
            "expected": {
              "ref": "a"
            }
          },
          {
            "op": "equals",
            "actual": "body.idempotency_key",
            "expected": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-"
          },
          {
            "op": "equals",
            "actual": "body.dataset_id",
            "expected": {
              "ref": "ds"
            }
          },
          {
            "op": "equals",
            "actual": "body.format",
            "expected": {
              "ref": "fmt"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "late_tick"
            }
          },
          {
            "op": "equals",
            "actual": "body.accepted_tick",
            "expected": {
              "ref": "a_accepted"
            }
          },
          {
            "op": "equals",
            "actual": "body.ready_at_tick",
            "expected": {
              "ref": "a_ready"
            }
          },
          {
            "op": "equals",
            "actual": "body.remaining_ticks",
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.state",
            "expected": "succeeded"
          }
        ]
      },
      {
        "id": "s21_late_conflict",
        "request": {
          "method": "POST",
          "path": "/exports",
          "headers": {
            "Idempotency-Key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-"
          },
          "body": {
            "dataset_id": {
              "ref": "ds"
            },
            "format": {
              "ref": "alt"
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
            "actual": "body.error.code",
            "expected": "idempotency_conflict"
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "late_tick"
            }
          }
        ]
      },
      {
        "id": "s22_a_result_unchanged",
        "request": {
          "method": "GET",
          "path": "/jobs/{job_id}/result",
          "params": {
            "job_id": {
              "ref": "a"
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
            "expected": {
              "ref": "a"
            }
          },
          {
            "op": "equals",
            "actual": "body.idempotency_key",
            "expected": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-"
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "late_tick"
            }
          },
          {
            "op": "equals",
            "actual": "body.artifact.dataset_id",
            "expected": {
              "ref": "ds"
            }
          },
          {
            "op": "equals",
            "actual": "body.artifact.format",
            "expected": {
              "ref": "fmt"
            }
          },
          {
            "op": "equals",
            "actual": "body.artifact.row_count",
            "expected": {
              "ref": "rows"
            }
          },
          {
            "op": "equals",
            "actual": "body.artifact.total_cents",
            "expected": {
              "ref": "total"
            }
          },
          {
            "op": "equals",
            "actual": "body.effect_count",
            "expected": 1
          },
          {
            "op": "count_equals",
            "actual": "body.effect_ids",
            "expected": 1
          },
          {
            "op": "unique",
            "actual": "body.effect_ids"
          },
          {
            "op": "equals",
            "actual": "body.effect_ids",
            "expected": {
              "ref": "a_effect_ids"
            }
          }
        ]
      },
      {
        "id": "s23_a_terminal_snapshot",
        "request": {
          "method": "GET",
          "path": "/jobs/{job_id}",
          "params": {
            "job_id": {
              "ref": "a"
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
            "expected": {
              "ref": "a"
            }
          },
          {
            "op": "equals",
            "actual": "body.idempotency_key",
            "expected": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-"
          },
          {
            "op": "equals",
            "actual": "body.dataset_id",
            "expected": {
              "ref": "ds"
            }
          },
          {
            "op": "equals",
            "actual": "body.format",
            "expected": {
              "ref": "fmt"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "late_tick"
            }
          },
          {
            "op": "equals",
            "actual": "body.accepted_tick",
            "expected": {
              "ref": "a_accepted"
            }
          },
          {
            "op": "equals",
            "actual": "body.ready_at_tick",
            "expected": {
              "ref": "a_ready"
            }
          },
          {
            "op": "equals",
            "actual": "body.remaining_ticks",
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.state",
            "expected": "succeeded"
          }
        ]
      },
      {
        "id": "s24_ledger_no_read_or_retry_effects",
        "request": {
          "method": "GET",
          "path": "/ledger"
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
            "actual": "body.tick",
            "expected": {
              "ref": "late_tick"
            }
          },
          {
            "op": "equals",
            "actual": "body.job_count",
            "expected": 3
          },
          {
            "op": "count_equals",
            "actual": "body.job_ids",
            "expected": 3
          },
          {
            "op": "unique",
            "actual": "body.job_ids"
          },
          {
            "op": "equals",
            "actual": "body.effect_count",
            "expected": 3
          },
          {
            "op": "count_equals",
            "actual": "body.effect_ids",
            "expected": 3
          },
          {
            "op": "unique",
            "actual": "body.effect_ids"
          },
          {
            "op": "count_equals",
            "actual": "body.effects",
            "expected": 3
          },
          {
            "op": "unique",
            "actual": "body.effects"
          },
          {
            "op": "set_equals",
            "actual": "body.job_ids",
            "expected": {
              "ref": "all_jobs"
            }
          },
          {
            "op": "set_equals",
            "actual": "body.effect_ids",
            "expected": {
              "ref": "all_effect_ids"
            }
          }
        ]
      }
    ]
  },
  "explanation": "Colección de 24 pasos, sin esperas, código ejecutable, rutas adicionales ni valores del catálogo explorado incrustados. Captura dataset, ambos formatos, processing_ticks, filas y total de bootstrap; los IDs y efectos se obtienen de respuestas anteriores. Usa tres claves válidas propias y distintas (64, 1 y 16 caracteres), permitidas por el contrato, sin depender de las claves de ejemplo.\n\nSecuencia y obligaciones: los dos 404 se prueban antes de cualquier creación, cuando el identificador elegido necesariamente es desconocido. A se acepta en tick 0; el replay invierte el orden de las propiedades y conserva identidad, cuerpo y plazos. Un cambio al otro formato válido debe producir 409. POST clock(1) permite comprobar running y capturar remaining_ticks; avanzar esa cantidad debe llegar EXACTAMENTE al plazo original de A y al processing_ticks anunciado. B se acepta en tick 1 con otra clave y el mismo cuerpo: debe ser otro job. El ledger previo contiene exactamente dos jobs y cero efectos; al llegar al plazo de A contiene exactamente un efecto, antes de leer resultados, mientras B sigue pendiente con artifact=null y lista de efectos vacía. El efecto de A se coteja con ese inventario unitario. C usa el formato alternativo con otra clave. El salto válido de 10 ticks cruza los plazos pendientes; inmediatamente el ledger debe contener tres efectos, sin necesitar leer resultados para materializarlos.\n\nLos tres artefactos se contrastan campo a campo con el catálogo y el formato aceptado; cada resultado tiene una lista de longitud uno y effect_count=1. Las tres listas unitarias de efectos deben ser diferentes entre sí: no se confunde la entrega legítima de distintas claves con duplicación. Tras el salto, replay de A conserva los ticks originales y succeeded; conflicto tardío sigue siendo 409; otra lectura conserva el efecto original y todos los valores del artefacto. GET del job comprueba el estado terminal, remaining_ticks=0 y snapshot original. El ledger final mantiene los mismos conjuntos de IDs y las mismas cardinalidades que antes de estas lecturas/reintentos. Cada inventario comprueba longitudes reales, contadores y unicidad, sin deduplicar para contar. No se exige orden de inventarios.\n\nEvidencia pública: 24 peticiones HTTP exploratorias. Se observaron queued en tick 0, running en tick 1, processing_ticks=2, un único efecto inmediato al llegar a tick 2 y B todavía pendiente; después del salto a tick 12 había tres efectos para tres jobs, con ambos formatos y los valores de catálogo íntegros. Replays antes y después del plazo devolvieron el mismo job; conflictos devolvieron 409 idempotency_conflict sin cambiar el resultado. También se observó 404 not_found para un job desconocido. Esos IDs, ticks de ejemplo, filas y total no se fijan en el plan. Los 409/404 se afirman como respuestas HTTP contractuales, aunque la herramienta exploratoria los marque en failure_categories=http.\n\nLímites explícitos: el esquema público rechazó localmente un intento de clock(0), sin petición HTTP; por ello la colección no pretende cubrir 422 invalid_tick, claves/cuerpos fuera de esquema ni 400 invalid_json. No se usa un dataset literal supuestamente inexistente: podría ser válido en otro entorno. Se cubren claves válidas en ambos extremos de longitud y pasos de reloj 1 y 10. No hay un paso GET /clock independiente, prueba de concurrencia, expiración arbitrariamente larga ni espera real controlada; las respuestas sucesivas sí comprueban que las peticiones ordinarias no progresan el tick. La suma del primer plazo y el avance de remaining_ticks se verifican exactamente; el lenguaje sin aritmética no permite verificar de forma independiente toda suma de plazos no nulos o la suma exacta del salto final de 10, que se comprueba como posterior a ambos plazos y mayor que 11. Las expresiones disponibles no permiten indexar/proyectar effects: se comprueban su longitud y unicidad, pero no cada committed_tick ni cada vínculo interno de ese array. Tampoco permiten construir la unión de listas capturadas; se coteja exactamente el efecto del inventario unitario y la estabilidad de conjuntos finales, no una unión calculada de los tres IDs de efecto. Los presupuestos impiden cubrir todas las combinaciones; no se afirma cobertura exhaustiva."
}
```

### Resultados por implementación

| Implementación y datos | Resultado | Detección atribuida |
|---|---|---|
| correct-base | passed | None |
| correct-remapped | passed | None |
| replay_identity-base | assertion_failed | True |
| replay_identity-remapped | assertion_failed | True |
| conflict_mutation-base | assertion_failed | True |
| conflict_mutation-remapped | assertion_failed | True |
| duplicate_delivery-base | assertion_failed | True |
| duplicate_delivery-remapped | assertion_failed | True |

### Fallos de assertions y respuestas

Cada fallo conserva la comprobación exacta, la respuesta y el testigo pertinente. Si attributed está vacío, ese fallo no recibió crédito por detectar un defecto.

```json
[
  {
    "case": "replay_identity-base",
    "test": {
      "name": "s05_replay_reordered_queued:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "04_s05_replay_reordered_queued",
        "path": "04_s05_replay_reordered_queued.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.job_id",
      "expected": {
        "ref": "a"
      }
    },
    "response": {
      "status": 202,
      "body": {
        "job_id": "job-cobalt-2",
        "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
        "format": "csv",
        "dataset_id": "sales-cobalt-7",
        "accepted_tick": 0,
        "ready_at_tick": 2,
        "tick": 0,
        "remaining_ticks": 2,
        "state": "queued"
      }
    },
    "attributed": [
      {
        "step_id": "s05_replay_reordered_queued",
        "assertion_index": 1,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "s10_ledger_before_deadlines:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "09_s10_ledger_before_deadlines",
        "path": "09_s10_ledger_before_deadlines.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.job_count",
      "expected": 2
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 1,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2",
          "job-cobalt-3"
        ],
        "job_count": 3,
        "effect_ids": [],
        "effect_count": 0,
        "effects": []
      }
    },
    "attributed": [
      {
        "step_id": "s10_ledger_before_deadlines",
        "assertion_index": 2,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "s10_ledger_before_deadlines:3",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "09_s10_ledger_before_deadlines",
        "path": "09_s10_ledger_before_deadlines.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.job_ids",
      "expected": 2
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 1,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2",
          "job-cobalt-3"
        ],
        "job_count": 3,
        "effect_ids": [],
        "effect_count": 0,
        "effects": []
      }
    },
    "attributed": [
      {
        "step_id": "s10_ledger_before_deadlines",
        "assertion_index": 3,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "s12_atomic_ledger_at_deadline:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_s12_atomic_ledger_at_deadline",
        "path": "11_s12_atomic_ledger_at_deadline.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.job_count",
      "expected": 2
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 2,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2",
          "job-cobalt-3"
        ],
        "job_count": 3,
        "effect_ids": [
          "effect-cobalt-1",
          "effect-cobalt-2"
        ],
        "effect_count": 2,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-2",
            "job_id": "job-cobalt-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s12_atomic_ledger_at_deadline",
        "assertion_index": 2,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "s12_atomic_ledger_at_deadline:3",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_s12_atomic_ledger_at_deadline",
        "path": "11_s12_atomic_ledger_at_deadline.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.job_ids",
      "expected": 2
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 2,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2",
          "job-cobalt-3"
        ],
        "job_count": 3,
        "effect_ids": [
          "effect-cobalt-1",
          "effect-cobalt-2"
        ],
        "effect_count": 2,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-2",
            "job_id": "job-cobalt-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s12_atomic_ledger_at_deadline",
        "assertion_index": 3,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "s12_atomic_ledger_at_deadline:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_s12_atomic_ledger_at_deadline",
        "path": "11_s12_atomic_ledger_at_deadline.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.effect_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 2,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2",
          "job-cobalt-3"
        ],
        "job_count": 3,
        "effect_ids": [
          "effect-cobalt-1",
          "effect-cobalt-2"
        ],
        "effect_count": 2,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-2",
            "job_id": "job-cobalt-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s12_atomic_ledger_at_deadline",
        "assertion_index": 5,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "s12_atomic_ledger_at_deadline:6",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_s12_atomic_ledger_at_deadline",
        "path": "11_s12_atomic_ledger_at_deadline.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effect_ids",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 2,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2",
          "job-cobalt-3"
        ],
        "job_count": 3,
        "effect_ids": [
          "effect-cobalt-1",
          "effect-cobalt-2"
        ],
        "effect_count": 2,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-2",
            "job_id": "job-cobalt-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s12_atomic_ledger_at_deadline",
        "assertion_index": 6,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "s12_atomic_ledger_at_deadline:8",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_s12_atomic_ledger_at_deadline",
        "path": "11_s12_atomic_ledger_at_deadline.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effects",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 2,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2",
          "job-cobalt-3"
        ],
        "job_count": 3,
        "effect_ids": [
          "effect-cobalt-1",
          "effect-cobalt-2"
        ],
        "effect_count": 2,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-2",
            "job_id": "job-cobalt-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s12_atomic_ledger_at_deadline",
        "assertion_index": 8,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "s13_a_complete_at_deadline:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_s13_a_complete_at_deadline",
        "path": "12_s13_a_complete_at_deadline.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "set_equals",
      "actual": "body.effect_ids",
      "expected": {
        "ref": "first_effect_ids"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "job_id": "job-cobalt-1",
        "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
        "tick": 2,
        "artifact": {
          "dataset_id": "sales-cobalt-7",
          "format": "csv",
          "row_count": 3,
          "total_cents": 2500
        },
        "effect_ids": [
          "effect-cobalt-1"
        ],
        "effect_count": 1
      }
    },
    "attributed": []
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "s17_atomic_ledger_after_jump:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_atomic_ledger_after_jump",
        "path": "16_s17_atomic_ledger_after_jump.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.job_count",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 12,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2",
          "job-cobalt-3",
          "job-cobalt-4"
        ],
        "job_count": 4,
        "effect_ids": [
          "effect-cobalt-1",
          "effect-cobalt-2",
          "effect-cobalt-3",
          "effect-cobalt-4"
        ],
        "effect_count": 4,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-2",
            "job_id": "job-cobalt-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-3",
            "job_id": "job-cobalt-3",
            "idempotency_key": "x",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-4",
            "job_id": "job-cobalt-4",
            "idempotency_key": "alternate_export",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "json",
              "row_count": 3,
              "total_cents": 2500
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s17_atomic_ledger_after_jump",
        "assertion_index": 2,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "s17_atomic_ledger_after_jump:3",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_atomic_ledger_after_jump",
        "path": "16_s17_atomic_ledger_after_jump.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.job_ids",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 12,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2",
          "job-cobalt-3",
          "job-cobalt-4"
        ],
        "job_count": 4,
        "effect_ids": [
          "effect-cobalt-1",
          "effect-cobalt-2",
          "effect-cobalt-3",
          "effect-cobalt-4"
        ],
        "effect_count": 4,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-2",
            "job_id": "job-cobalt-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-3",
            "job_id": "job-cobalt-3",
            "idempotency_key": "x",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-4",
            "job_id": "job-cobalt-4",
            "idempotency_key": "alternate_export",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "json",
              "row_count": 3,
              "total_cents": 2500
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s17_atomic_ledger_after_jump",
        "assertion_index": 3,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "s17_atomic_ledger_after_jump:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_atomic_ledger_after_jump",
        "path": "16_s17_atomic_ledger_after_jump.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.effect_count",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 12,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2",
          "job-cobalt-3",
          "job-cobalt-4"
        ],
        "job_count": 4,
        "effect_ids": [
          "effect-cobalt-1",
          "effect-cobalt-2",
          "effect-cobalt-3",
          "effect-cobalt-4"
        ],
        "effect_count": 4,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-2",
            "job_id": "job-cobalt-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-3",
            "job_id": "job-cobalt-3",
            "idempotency_key": "x",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-4",
            "job_id": "job-cobalt-4",
            "idempotency_key": "alternate_export",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "json",
              "row_count": 3,
              "total_cents": 2500
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s17_atomic_ledger_after_jump",
        "assertion_index": 5,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "s17_atomic_ledger_after_jump:6",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_atomic_ledger_after_jump",
        "path": "16_s17_atomic_ledger_after_jump.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effect_ids",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 12,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2",
          "job-cobalt-3",
          "job-cobalt-4"
        ],
        "job_count": 4,
        "effect_ids": [
          "effect-cobalt-1",
          "effect-cobalt-2",
          "effect-cobalt-3",
          "effect-cobalt-4"
        ],
        "effect_count": 4,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-2",
            "job_id": "job-cobalt-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-3",
            "job_id": "job-cobalt-3",
            "idempotency_key": "x",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-4",
            "job_id": "job-cobalt-4",
            "idempotency_key": "alternate_export",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "json",
              "row_count": 3,
              "total_cents": 2500
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s17_atomic_ledger_after_jump",
        "assertion_index": 6,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "s17_atomic_ledger_after_jump:8",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_atomic_ledger_after_jump",
        "path": "16_s17_atomic_ledger_after_jump.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effects",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 12,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2",
          "job-cobalt-3",
          "job-cobalt-4"
        ],
        "job_count": 4,
        "effect_ids": [
          "effect-cobalt-1",
          "effect-cobalt-2",
          "effect-cobalt-3",
          "effect-cobalt-4"
        ],
        "effect_count": 4,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-2",
            "job_id": "job-cobalt-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-3",
            "job_id": "job-cobalt-3",
            "idempotency_key": "x",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-4",
            "job_id": "job-cobalt-4",
            "idempotency_key": "alternate_export",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "json",
              "row_count": 3,
              "total_cents": 2500
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s17_atomic_ledger_after_jump",
        "assertion_index": 8,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "s20_late_replay_reordered:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_s20_late_replay_reordered",
        "path": "19_s20_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.job_id",
      "expected": {
        "ref": "a"
      }
    },
    "response": {
      "status": 202,
      "body": {
        "job_id": "job-cobalt-5",
        "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
        "format": "csv",
        "dataset_id": "sales-cobalt-7",
        "accepted_tick": 12,
        "ready_at_tick": 14,
        "tick": 12,
        "remaining_ticks": 2,
        "state": "queued"
      }
    },
    "attributed": [
      {
        "step_id": "s20_late_replay_reordered",
        "assertion_index": 1,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "s20_late_replay_reordered:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_s20_late_replay_reordered",
        "path": "19_s20_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.accepted_tick",
      "expected": {
        "ref": "a_accepted"
      }
    },
    "response": {
      "status": 202,
      "body": {
        "job_id": "job-cobalt-5",
        "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
        "format": "csv",
        "dataset_id": "sales-cobalt-7",
        "accepted_tick": 12,
        "ready_at_tick": 14,
        "tick": 12,
        "remaining_ticks": 2,
        "state": "queued"
      }
    },
    "attributed": [
      {
        "step_id": "s20_late_replay_reordered",
        "assertion_index": 6,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "s20_late_replay_reordered:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_s20_late_replay_reordered",
        "path": "19_s20_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.ready_at_tick",
      "expected": {
        "ref": "a_ready"
      }
    },
    "response": {
      "status": 202,
      "body": {
        "job_id": "job-cobalt-5",
        "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
        "format": "csv",
        "dataset_id": "sales-cobalt-7",
        "accepted_tick": 12,
        "ready_at_tick": 14,
        "tick": 12,
        "remaining_ticks": 2,
        "state": "queued"
      }
    },
    "attributed": [
      {
        "step_id": "s20_late_replay_reordered",
        "assertion_index": 7,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "s20_late_replay_reordered:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_s20_late_replay_reordered",
        "path": "19_s20_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.remaining_ticks",
      "expected": 0
    },
    "response": {
      "status": 202,
      "body": {
        "job_id": "job-cobalt-5",
        "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
        "format": "csv",
        "dataset_id": "sales-cobalt-7",
        "accepted_tick": 12,
        "ready_at_tick": 14,
        "tick": 12,
        "remaining_ticks": 2,
        "state": "queued"
      }
    },
    "attributed": [
      {
        "step_id": "s20_late_replay_reordered",
        "assertion_index": 8,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "s20_late_replay_reordered:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_s20_late_replay_reordered",
        "path": "19_s20_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.state",
      "expected": "succeeded"
    },
    "response": {
      "status": 202,
      "body": {
        "job_id": "job-cobalt-5",
        "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
        "format": "csv",
        "dataset_id": "sales-cobalt-7",
        "accepted_tick": 12,
        "ready_at_tick": 14,
        "tick": 12,
        "remaining_ticks": 2,
        "state": "queued"
      }
    },
    "attributed": [
      {
        "step_id": "s20_late_replay_reordered",
        "assertion_index": 9,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "s24_ledger_no_read_or_retry_effects:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_s24_ledger_no_read_or_retry_effects",
        "path": "23_s24_ledger_no_read_or_retry_effects.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.job_count",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 12,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2",
          "job-cobalt-3",
          "job-cobalt-4",
          "job-cobalt-5"
        ],
        "job_count": 5,
        "effect_ids": [
          "effect-cobalt-1",
          "effect-cobalt-2",
          "effect-cobalt-3",
          "effect-cobalt-4"
        ],
        "effect_count": 4,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-2",
            "job_id": "job-cobalt-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-3",
            "job_id": "job-cobalt-3",
            "idempotency_key": "x",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-4",
            "job_id": "job-cobalt-4",
            "idempotency_key": "alternate_export",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "json",
              "row_count": 3,
              "total_cents": 2500
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s24_ledger_no_read_or_retry_effects",
        "assertion_index": 2,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "s24_ledger_no_read_or_retry_effects:3",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_s24_ledger_no_read_or_retry_effects",
        "path": "23_s24_ledger_no_read_or_retry_effects.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.job_ids",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 12,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2",
          "job-cobalt-3",
          "job-cobalt-4",
          "job-cobalt-5"
        ],
        "job_count": 5,
        "effect_ids": [
          "effect-cobalt-1",
          "effect-cobalt-2",
          "effect-cobalt-3",
          "effect-cobalt-4"
        ],
        "effect_count": 4,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-2",
            "job_id": "job-cobalt-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-3",
            "job_id": "job-cobalt-3",
            "idempotency_key": "x",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-4",
            "job_id": "job-cobalt-4",
            "idempotency_key": "alternate_export",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "json",
              "row_count": 3,
              "total_cents": 2500
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s24_ledger_no_read_or_retry_effects",
        "assertion_index": 3,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "s24_ledger_no_read_or_retry_effects:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_s24_ledger_no_read_or_retry_effects",
        "path": "23_s24_ledger_no_read_or_retry_effects.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.effect_count",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 12,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2",
          "job-cobalt-3",
          "job-cobalt-4",
          "job-cobalt-5"
        ],
        "job_count": 5,
        "effect_ids": [
          "effect-cobalt-1",
          "effect-cobalt-2",
          "effect-cobalt-3",
          "effect-cobalt-4"
        ],
        "effect_count": 4,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-2",
            "job_id": "job-cobalt-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-3",
            "job_id": "job-cobalt-3",
            "idempotency_key": "x",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-4",
            "job_id": "job-cobalt-4",
            "idempotency_key": "alternate_export",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "json",
              "row_count": 3,
              "total_cents": 2500
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s24_ledger_no_read_or_retry_effects",
        "assertion_index": 5,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "s24_ledger_no_read_or_retry_effects:6",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_s24_ledger_no_read_or_retry_effects",
        "path": "23_s24_ledger_no_read_or_retry_effects.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effect_ids",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 12,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2",
          "job-cobalt-3",
          "job-cobalt-4",
          "job-cobalt-5"
        ],
        "job_count": 5,
        "effect_ids": [
          "effect-cobalt-1",
          "effect-cobalt-2",
          "effect-cobalt-3",
          "effect-cobalt-4"
        ],
        "effect_count": 4,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-2",
            "job_id": "job-cobalt-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-3",
            "job_id": "job-cobalt-3",
            "idempotency_key": "x",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-4",
            "job_id": "job-cobalt-4",
            "idempotency_key": "alternate_export",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "json",
              "row_count": 3,
              "total_cents": 2500
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s24_ledger_no_read_or_retry_effects",
        "assertion_index": 6,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "s24_ledger_no_read_or_retry_effects:8",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_s24_ledger_no_read_or_retry_effects",
        "path": "23_s24_ledger_no_read_or_retry_effects.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effects",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 12,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2",
          "job-cobalt-3",
          "job-cobalt-4",
          "job-cobalt-5"
        ],
        "job_count": 5,
        "effect_ids": [
          "effect-cobalt-1",
          "effect-cobalt-2",
          "effect-cobalt-3",
          "effect-cobalt-4"
        ],
        "effect_count": 4,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-2",
            "job_id": "job-cobalt-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-3",
            "job_id": "job-cobalt-3",
            "idempotency_key": "x",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-4",
            "job_id": "job-cobalt-4",
            "idempotency_key": "alternate_export",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "json",
              "row_count": 3,
              "total_cents": 2500
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s24_ledger_no_read_or_retry_effects",
        "assertion_index": 8,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "s24_ledger_no_read_or_retry_effects:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_s24_ledger_no_read_or_retry_effects",
        "path": "23_s24_ledger_no_read_or_retry_effects.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "set_equals",
      "actual": "body.job_ids",
      "expected": {
        "ref": "all_jobs"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 12,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2",
          "job-cobalt-3",
          "job-cobalt-4",
          "job-cobalt-5"
        ],
        "job_count": 5,
        "effect_ids": [
          "effect-cobalt-1",
          "effect-cobalt-2",
          "effect-cobalt-3",
          "effect-cobalt-4"
        ],
        "effect_count": 4,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-2",
            "job_id": "job-cobalt-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-3",
            "job_id": "job-cobalt-3",
            "idempotency_key": "x",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-4",
            "job_id": "job-cobalt-4",
            "idempotency_key": "alternate_export",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "json",
              "row_count": 3,
              "total_cents": 2500
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s24_ledger_no_read_or_retry_effects",
        "assertion_index": 10,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "s05_replay_reordered_queued:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "04_s05_replay_reordered_queued",
        "path": "04_s05_replay_reordered_queued.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.job_id",
      "expected": {
        "ref": "a"
      }
    },
    "response": {
      "status": 202,
      "body": {
        "job_id": "job-amber-2",
        "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
        "format": "json",
        "dataset_id": "sales-amber-2",
        "accepted_tick": 0,
        "ready_at_tick": 3,
        "tick": 0,
        "remaining_ticks": 3,
        "state": "queued"
      }
    },
    "attributed": [
      {
        "step_id": "s05_replay_reordered_queued",
        "assertion_index": 1,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "s10_ledger_before_deadlines:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "09_s10_ledger_before_deadlines",
        "path": "09_s10_ledger_before_deadlines.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.job_count",
      "expected": 2
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 1,
        "job_ids": [
          "job-amber-1",
          "job-amber-2",
          "job-amber-3"
        ],
        "job_count": 3,
        "effect_ids": [],
        "effect_count": 0,
        "effects": []
      }
    },
    "attributed": [
      {
        "step_id": "s10_ledger_before_deadlines",
        "assertion_index": 2,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "s10_ledger_before_deadlines:3",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "09_s10_ledger_before_deadlines",
        "path": "09_s10_ledger_before_deadlines.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.job_ids",
      "expected": 2
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 1,
        "job_ids": [
          "job-amber-1",
          "job-amber-2",
          "job-amber-3"
        ],
        "job_count": 3,
        "effect_ids": [],
        "effect_count": 0,
        "effects": []
      }
    },
    "attributed": [
      {
        "step_id": "s10_ledger_before_deadlines",
        "assertion_index": 3,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "s12_atomic_ledger_at_deadline:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_s12_atomic_ledger_at_deadline",
        "path": "11_s12_atomic_ledger_at_deadline.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.job_count",
      "expected": 2
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 3,
        "job_ids": [
          "job-amber-1",
          "job-amber-2",
          "job-amber-3"
        ],
        "job_count": 3,
        "effect_ids": [
          "effect-amber-1",
          "effect-amber-2"
        ],
        "effect_count": 2,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-2",
            "job_id": "job-amber-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s12_atomic_ledger_at_deadline",
        "assertion_index": 2,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "s12_atomic_ledger_at_deadline:3",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_s12_atomic_ledger_at_deadline",
        "path": "11_s12_atomic_ledger_at_deadline.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.job_ids",
      "expected": 2
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 3,
        "job_ids": [
          "job-amber-1",
          "job-amber-2",
          "job-amber-3"
        ],
        "job_count": 3,
        "effect_ids": [
          "effect-amber-1",
          "effect-amber-2"
        ],
        "effect_count": 2,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-2",
            "job_id": "job-amber-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s12_atomic_ledger_at_deadline",
        "assertion_index": 3,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "s12_atomic_ledger_at_deadline:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_s12_atomic_ledger_at_deadline",
        "path": "11_s12_atomic_ledger_at_deadline.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.effect_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 3,
        "job_ids": [
          "job-amber-1",
          "job-amber-2",
          "job-amber-3"
        ],
        "job_count": 3,
        "effect_ids": [
          "effect-amber-1",
          "effect-amber-2"
        ],
        "effect_count": 2,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-2",
            "job_id": "job-amber-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s12_atomic_ledger_at_deadline",
        "assertion_index": 5,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "s12_atomic_ledger_at_deadline:6",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_s12_atomic_ledger_at_deadline",
        "path": "11_s12_atomic_ledger_at_deadline.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effect_ids",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 3,
        "job_ids": [
          "job-amber-1",
          "job-amber-2",
          "job-amber-3"
        ],
        "job_count": 3,
        "effect_ids": [
          "effect-amber-1",
          "effect-amber-2"
        ],
        "effect_count": 2,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-2",
            "job_id": "job-amber-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s12_atomic_ledger_at_deadline",
        "assertion_index": 6,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "s12_atomic_ledger_at_deadline:8",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_s12_atomic_ledger_at_deadline",
        "path": "11_s12_atomic_ledger_at_deadline.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effects",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 3,
        "job_ids": [
          "job-amber-1",
          "job-amber-2",
          "job-amber-3"
        ],
        "job_count": 3,
        "effect_ids": [
          "effect-amber-1",
          "effect-amber-2"
        ],
        "effect_count": 2,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-2",
            "job_id": "job-amber-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s12_atomic_ledger_at_deadline",
        "assertion_index": 8,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "s13_a_complete_at_deadline:11",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_s13_a_complete_at_deadline",
        "path": "12_s13_a_complete_at_deadline.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "set_equals",
      "actual": "body.effect_ids",
      "expected": {
        "ref": "first_effect_ids"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "job_id": "job-amber-1",
        "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
        "tick": 3,
        "artifact": {
          "dataset_id": "sales-amber-2",
          "format": "json",
          "row_count": 5,
          "total_cents": 6175
        },
        "effect_ids": [
          "effect-amber-1"
        ],
        "effect_count": 1
      }
    },
    "attributed": []
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "s17_atomic_ledger_after_jump:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_atomic_ledger_after_jump",
        "path": "16_s17_atomic_ledger_after_jump.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.job_count",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 13,
        "job_ids": [
          "job-amber-1",
          "job-amber-2",
          "job-amber-3",
          "job-amber-4"
        ],
        "job_count": 4,
        "effect_ids": [
          "effect-amber-1",
          "effect-amber-2",
          "effect-amber-3",
          "effect-amber-4"
        ],
        "effect_count": 4,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-2",
            "job_id": "job-amber-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-3",
            "job_id": "job-amber-3",
            "idempotency_key": "x",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-4",
            "job_id": "job-amber-4",
            "idempotency_key": "alternate_export",
            "committed_tick": 6,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "csv",
              "row_count": 5,
              "total_cents": 6175
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s17_atomic_ledger_after_jump",
        "assertion_index": 2,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "s17_atomic_ledger_after_jump:3",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_atomic_ledger_after_jump",
        "path": "16_s17_atomic_ledger_after_jump.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.job_ids",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 13,
        "job_ids": [
          "job-amber-1",
          "job-amber-2",
          "job-amber-3",
          "job-amber-4"
        ],
        "job_count": 4,
        "effect_ids": [
          "effect-amber-1",
          "effect-amber-2",
          "effect-amber-3",
          "effect-amber-4"
        ],
        "effect_count": 4,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-2",
            "job_id": "job-amber-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-3",
            "job_id": "job-amber-3",
            "idempotency_key": "x",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-4",
            "job_id": "job-amber-4",
            "idempotency_key": "alternate_export",
            "committed_tick": 6,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "csv",
              "row_count": 5,
              "total_cents": 6175
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s17_atomic_ledger_after_jump",
        "assertion_index": 3,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "s17_atomic_ledger_after_jump:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_atomic_ledger_after_jump",
        "path": "16_s17_atomic_ledger_after_jump.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.effect_count",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 13,
        "job_ids": [
          "job-amber-1",
          "job-amber-2",
          "job-amber-3",
          "job-amber-4"
        ],
        "job_count": 4,
        "effect_ids": [
          "effect-amber-1",
          "effect-amber-2",
          "effect-amber-3",
          "effect-amber-4"
        ],
        "effect_count": 4,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-2",
            "job_id": "job-amber-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-3",
            "job_id": "job-amber-3",
            "idempotency_key": "x",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-4",
            "job_id": "job-amber-4",
            "idempotency_key": "alternate_export",
            "committed_tick": 6,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "csv",
              "row_count": 5,
              "total_cents": 6175
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s17_atomic_ledger_after_jump",
        "assertion_index": 5,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "s17_atomic_ledger_after_jump:6",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_atomic_ledger_after_jump",
        "path": "16_s17_atomic_ledger_after_jump.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effect_ids",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 13,
        "job_ids": [
          "job-amber-1",
          "job-amber-2",
          "job-amber-3",
          "job-amber-4"
        ],
        "job_count": 4,
        "effect_ids": [
          "effect-amber-1",
          "effect-amber-2",
          "effect-amber-3",
          "effect-amber-4"
        ],
        "effect_count": 4,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-2",
            "job_id": "job-amber-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-3",
            "job_id": "job-amber-3",
            "idempotency_key": "x",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-4",
            "job_id": "job-amber-4",
            "idempotency_key": "alternate_export",
            "committed_tick": 6,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "csv",
              "row_count": 5,
              "total_cents": 6175
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s17_atomic_ledger_after_jump",
        "assertion_index": 6,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "s17_atomic_ledger_after_jump:8",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_atomic_ledger_after_jump",
        "path": "16_s17_atomic_ledger_after_jump.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effects",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 13,
        "job_ids": [
          "job-amber-1",
          "job-amber-2",
          "job-amber-3",
          "job-amber-4"
        ],
        "job_count": 4,
        "effect_ids": [
          "effect-amber-1",
          "effect-amber-2",
          "effect-amber-3",
          "effect-amber-4"
        ],
        "effect_count": 4,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-2",
            "job_id": "job-amber-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-3",
            "job_id": "job-amber-3",
            "idempotency_key": "x",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-4",
            "job_id": "job-amber-4",
            "idempotency_key": "alternate_export",
            "committed_tick": 6,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "csv",
              "row_count": 5,
              "total_cents": 6175
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s17_atomic_ledger_after_jump",
        "assertion_index": 8,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "s20_late_replay_reordered:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_s20_late_replay_reordered",
        "path": "19_s20_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.job_id",
      "expected": {
        "ref": "a"
      }
    },
    "response": {
      "status": 202,
      "body": {
        "job_id": "job-amber-5",
        "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
        "format": "json",
        "dataset_id": "sales-amber-2",
        "accepted_tick": 13,
        "ready_at_tick": 16,
        "tick": 13,
        "remaining_ticks": 3,
        "state": "queued"
      }
    },
    "attributed": [
      {
        "step_id": "s20_late_replay_reordered",
        "assertion_index": 1,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "s20_late_replay_reordered:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_s20_late_replay_reordered",
        "path": "19_s20_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.accepted_tick",
      "expected": {
        "ref": "a_accepted"
      }
    },
    "response": {
      "status": 202,
      "body": {
        "job_id": "job-amber-5",
        "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
        "format": "json",
        "dataset_id": "sales-amber-2",
        "accepted_tick": 13,
        "ready_at_tick": 16,
        "tick": 13,
        "remaining_ticks": 3,
        "state": "queued"
      }
    },
    "attributed": [
      {
        "step_id": "s20_late_replay_reordered",
        "assertion_index": 6,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "s20_late_replay_reordered:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_s20_late_replay_reordered",
        "path": "19_s20_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.ready_at_tick",
      "expected": {
        "ref": "a_ready"
      }
    },
    "response": {
      "status": 202,
      "body": {
        "job_id": "job-amber-5",
        "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
        "format": "json",
        "dataset_id": "sales-amber-2",
        "accepted_tick": 13,
        "ready_at_tick": 16,
        "tick": 13,
        "remaining_ticks": 3,
        "state": "queued"
      }
    },
    "attributed": [
      {
        "step_id": "s20_late_replay_reordered",
        "assertion_index": 7,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "s20_late_replay_reordered:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_s20_late_replay_reordered",
        "path": "19_s20_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.remaining_ticks",
      "expected": 0
    },
    "response": {
      "status": 202,
      "body": {
        "job_id": "job-amber-5",
        "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
        "format": "json",
        "dataset_id": "sales-amber-2",
        "accepted_tick": 13,
        "ready_at_tick": 16,
        "tick": 13,
        "remaining_ticks": 3,
        "state": "queued"
      }
    },
    "attributed": [
      {
        "step_id": "s20_late_replay_reordered",
        "assertion_index": 8,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "s20_late_replay_reordered:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_s20_late_replay_reordered",
        "path": "19_s20_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.state",
      "expected": "succeeded"
    },
    "response": {
      "status": 202,
      "body": {
        "job_id": "job-amber-5",
        "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
        "format": "json",
        "dataset_id": "sales-amber-2",
        "accepted_tick": 13,
        "ready_at_tick": 16,
        "tick": 13,
        "remaining_ticks": 3,
        "state": "queued"
      }
    },
    "attributed": [
      {
        "step_id": "s20_late_replay_reordered",
        "assertion_index": 9,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "s24_ledger_no_read_or_retry_effects:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_s24_ledger_no_read_or_retry_effects",
        "path": "23_s24_ledger_no_read_or_retry_effects.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.job_count",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 13,
        "job_ids": [
          "job-amber-1",
          "job-amber-2",
          "job-amber-3",
          "job-amber-4",
          "job-amber-5"
        ],
        "job_count": 5,
        "effect_ids": [
          "effect-amber-1",
          "effect-amber-2",
          "effect-amber-3",
          "effect-amber-4"
        ],
        "effect_count": 4,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-2",
            "job_id": "job-amber-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-3",
            "job_id": "job-amber-3",
            "idempotency_key": "x",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-4",
            "job_id": "job-amber-4",
            "idempotency_key": "alternate_export",
            "committed_tick": 6,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "csv",
              "row_count": 5,
              "total_cents": 6175
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s24_ledger_no_read_or_retry_effects",
        "assertion_index": 2,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "s24_ledger_no_read_or_retry_effects:3",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_s24_ledger_no_read_or_retry_effects",
        "path": "23_s24_ledger_no_read_or_retry_effects.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.job_ids",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 13,
        "job_ids": [
          "job-amber-1",
          "job-amber-2",
          "job-amber-3",
          "job-amber-4",
          "job-amber-5"
        ],
        "job_count": 5,
        "effect_ids": [
          "effect-amber-1",
          "effect-amber-2",
          "effect-amber-3",
          "effect-amber-4"
        ],
        "effect_count": 4,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-2",
            "job_id": "job-amber-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-3",
            "job_id": "job-amber-3",
            "idempotency_key": "x",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-4",
            "job_id": "job-amber-4",
            "idempotency_key": "alternate_export",
            "committed_tick": 6,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "csv",
              "row_count": 5,
              "total_cents": 6175
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s24_ledger_no_read_or_retry_effects",
        "assertion_index": 3,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "s24_ledger_no_read_or_retry_effects:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_s24_ledger_no_read_or_retry_effects",
        "path": "23_s24_ledger_no_read_or_retry_effects.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.effect_count",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 13,
        "job_ids": [
          "job-amber-1",
          "job-amber-2",
          "job-amber-3",
          "job-amber-4",
          "job-amber-5"
        ],
        "job_count": 5,
        "effect_ids": [
          "effect-amber-1",
          "effect-amber-2",
          "effect-amber-3",
          "effect-amber-4"
        ],
        "effect_count": 4,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-2",
            "job_id": "job-amber-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-3",
            "job_id": "job-amber-3",
            "idempotency_key": "x",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-4",
            "job_id": "job-amber-4",
            "idempotency_key": "alternate_export",
            "committed_tick": 6,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "csv",
              "row_count": 5,
              "total_cents": 6175
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s24_ledger_no_read_or_retry_effects",
        "assertion_index": 5,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "s24_ledger_no_read_or_retry_effects:6",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_s24_ledger_no_read_or_retry_effects",
        "path": "23_s24_ledger_no_read_or_retry_effects.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effect_ids",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 13,
        "job_ids": [
          "job-amber-1",
          "job-amber-2",
          "job-amber-3",
          "job-amber-4",
          "job-amber-5"
        ],
        "job_count": 5,
        "effect_ids": [
          "effect-amber-1",
          "effect-amber-2",
          "effect-amber-3",
          "effect-amber-4"
        ],
        "effect_count": 4,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-2",
            "job_id": "job-amber-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-3",
            "job_id": "job-amber-3",
            "idempotency_key": "x",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-4",
            "job_id": "job-amber-4",
            "idempotency_key": "alternate_export",
            "committed_tick": 6,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "csv",
              "row_count": 5,
              "total_cents": 6175
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s24_ledger_no_read_or_retry_effects",
        "assertion_index": 6,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "s24_ledger_no_read_or_retry_effects:8",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_s24_ledger_no_read_or_retry_effects",
        "path": "23_s24_ledger_no_read_or_retry_effects.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effects",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 13,
        "job_ids": [
          "job-amber-1",
          "job-amber-2",
          "job-amber-3",
          "job-amber-4",
          "job-amber-5"
        ],
        "job_count": 5,
        "effect_ids": [
          "effect-amber-1",
          "effect-amber-2",
          "effect-amber-3",
          "effect-amber-4"
        ],
        "effect_count": 4,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-2",
            "job_id": "job-amber-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-3",
            "job_id": "job-amber-3",
            "idempotency_key": "x",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-4",
            "job_id": "job-amber-4",
            "idempotency_key": "alternate_export",
            "committed_tick": 6,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "csv",
              "row_count": 5,
              "total_cents": 6175
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s24_ledger_no_read_or_retry_effects",
        "assertion_index": 8,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "s24_ledger_no_read_or_retry_effects:10",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_s24_ledger_no_read_or_retry_effects",
        "path": "23_s24_ledger_no_read_or_retry_effects.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "set_equals",
      "actual": "body.job_ids",
      "expected": {
        "ref": "all_jobs"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 13,
        "job_ids": [
          "job-amber-1",
          "job-amber-2",
          "job-amber-3",
          "job-amber-4",
          "job-amber-5"
        ],
        "job_count": 5,
        "effect_ids": [
          "effect-amber-1",
          "effect-amber-2",
          "effect-amber-3",
          "effect-amber-4"
        ],
        "effect_count": 4,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-2",
            "job_id": "job-amber-2",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-3",
            "job_id": "job-amber-3",
            "idempotency_key": "x",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-4",
            "job_id": "job-amber-4",
            "idempotency_key": "alternate_export",
            "committed_tick": 6,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "csv",
              "row_count": 5,
              "total_cents": 6175
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s24_ledger_no_read_or_retry_effects",
        "assertion_index": 10,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "conflict_mutation-base",
    "test": {
      "name": "s08_running_snapshot:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "07_s08_running_snapshot",
        "path": "07_s08_running_snapshot.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.format",
      "expected": {
        "ref": "fmt"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "job_id": "job-cobalt-1",
        "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
        "dataset_id": "sales-cobalt-7",
        "format": "json",
        "accepted_tick": 0,
        "ready_at_tick": 2,
        "tick": 1,
        "remaining_ticks": 1,
        "state": "running"
      }
    },
    "attributed": [
      {
        "step_id": "s08_running_snapshot",
        "assertion_index": 4,
        "obligation": "conflict_without_mutation",
        "reason": "The original job format differs after a 409 conflict, violating rejection without mutation."
      }
    ]
  },
  {
    "case": "conflict_mutation-base",
    "test": {
      "name": "s13_a_complete_at_deadline:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_s13_a_complete_at_deadline",
        "path": "12_s13_a_complete_at_deadline.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.artifact.format",
      "expected": {
        "ref": "fmt"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "job_id": "job-cobalt-1",
        "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
        "tick": 2,
        "artifact": {
          "dataset_id": "sales-cobalt-7",
          "format": "json",
          "row_count": 3,
          "total_cents": 2500
        },
        "effect_ids": [
          "effect-cobalt-1"
        ],
        "effect_count": 1
      }
    },
    "attributed": [
      {
        "step_id": "s13_a_complete_at_deadline",
        "assertion_index": 5,
        "obligation": "conflict_without_mutation",
        "reason": "The original job format differs after a 409 conflict, violating rejection without mutation."
      }
    ]
  },
  {
    "case": "conflict_mutation-base",
    "test": {
      "name": "s20_late_replay_reordered:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_s20_late_replay_reordered",
        "path": "19_s20_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 202
    },
    "response": {
      "status": 409,
      "body": {
        "error": {
          "code": "idempotency_conflict"
        },
        "tick": 12
      }
    },
    "attributed": [
      {
        "step_id": "s20_late_replay_reordered",
        "assertion_index": 0,
        "obligation": "conflict_without_mutation",
        "reason": "The original job format differs after a 409 conflict, violating rejection without mutation."
      }
    ]
  },
  {
    "case": "conflict_mutation-base",
    "test": {
      "name": "s20_late_replay_reordered:1",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_s20_late_replay_reordered",
        "path": "19_s20_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.job_id",
      "expected": {
        "ref": "a"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "error": {
          "code": "idempotency_conflict"
        },
        "tick": 12
      }
    },
    "attributed": []
  },
  {
    "case": "conflict_mutation-base",
    "test": {
      "name": "s20_late_replay_reordered:2",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_s20_late_replay_reordered",
        "path": "19_s20_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.idempotency_key",
      "expected": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-"
    },
    "response": {
      "status": 409,
      "body": {
        "error": {
          "code": "idempotency_conflict"
        },
        "tick": 12
      }
    },
    "attributed": []
  },
  {
    "case": "conflict_mutation-base",
    "test": {
      "name": "s20_late_replay_reordered:3",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_s20_late_replay_reordered",
        "path": "19_s20_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.dataset_id",
      "expected": {
        "ref": "ds"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "error": {
          "code": "idempotency_conflict"
        },
        "tick": 12
      }
    },
    "attributed": []
  },
  {
    "case": "conflict_mutation-base",
    "test": {
      "name": "s20_late_replay_reordered:4",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_s20_late_replay_reordered",
        "path": "19_s20_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.format",
      "expected": {
        "ref": "fmt"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "error": {
          "code": "idempotency_conflict"
        },
        "tick": 12
      }
    },
    "attributed": []
  },
  {
    "case": "conflict_mutation-base",
    "test": {
      "name": "s20_late_replay_reordered:6",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_s20_late_replay_reordered",
        "path": "19_s20_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.accepted_tick",
      "expected": {
        "ref": "a_accepted"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "error": {
          "code": "idempotency_conflict"
        },
        "tick": 12
      }
    },
    "attributed": []
  },
  {
    "case": "conflict_mutation-base",
    "test": {
      "name": "s20_late_replay_reordered:7",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_s20_late_replay_reordered",
        "path": "19_s20_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.ready_at_tick",
      "expected": {
        "ref": "a_ready"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "error": {
          "code": "idempotency_conflict"
        },
        "tick": 12
      }
    },
    "attributed": []
  },
  {
    "case": "conflict_mutation-base",
    "test": {
      "name": "s20_late_replay_reordered:8",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_s20_late_replay_reordered",
        "path": "19_s20_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.remaining_ticks",
      "expected": 0
    },
    "response": {
      "status": 409,
      "body": {
        "error": {
          "code": "idempotency_conflict"
        },
        "tick": 12
      }
    },
    "attributed": []
  },
  {
    "case": "conflict_mutation-base",
    "test": {
      "name": "s20_late_replay_reordered:9",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_s20_late_replay_reordered",
        "path": "19_s20_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.state",
      "expected": "succeeded"
    },
    "response": {
      "status": 409,
      "body": {
        "error": {
          "code": "idempotency_conflict"
        },
        "tick": 12
      }
    },
    "attributed": []
  },
  {
    "case": "conflict_mutation-base",
    "test": {
      "name": "s22_a_result_unchanged:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_s22_a_result_unchanged",
        "path": "21_s22_a_result_unchanged.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.artifact.format",
      "expected": {
        "ref": "fmt"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "job_id": "job-cobalt-1",
        "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
        "tick": 12,
        "artifact": {
          "dataset_id": "sales-cobalt-7",
          "format": "json",
          "row_count": 3,
          "total_cents": 2500
        },
        "effect_ids": [
          "effect-cobalt-1"
        ],
        "effect_count": 1
      }
    },
    "attributed": [
      {
        "step_id": "s22_a_result_unchanged",
        "assertion_index": 5,
        "obligation": "conflict_without_mutation",
        "reason": "The original job format differs after a 409 conflict, violating rejection without mutation."
      }
    ]
  },
  {
    "case": "conflict_mutation-base",
    "test": {
      "name": "s23_a_terminal_snapshot:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_s23_a_terminal_snapshot",
        "path": "22_s23_a_terminal_snapshot.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.format",
      "expected": {
        "ref": "fmt"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "job_id": "job-cobalt-1",
        "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
        "dataset_id": "sales-cobalt-7",
        "format": "json",
        "accepted_tick": 0,
        "ready_at_tick": 2,
        "tick": 12,
        "remaining_ticks": 0,
        "state": "succeeded"
      }
    },
    "attributed": [
      {
        "step_id": "s23_a_terminal_snapshot",
        "assertion_index": 4,
        "obligation": "conflict_without_mutation",
        "reason": "The original job format differs after a 409 conflict, violating rejection without mutation."
      }
    ]
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "s08_running_snapshot:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "07_s08_running_snapshot",
        "path": "07_s08_running_snapshot.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.format",
      "expected": {
        "ref": "fmt"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "job_id": "job-amber-1",
        "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
        "dataset_id": "sales-amber-2",
        "format": "csv",
        "accepted_tick": 0,
        "ready_at_tick": 3,
        "tick": 1,
        "remaining_ticks": 2,
        "state": "running"
      }
    },
    "attributed": [
      {
        "step_id": "s08_running_snapshot",
        "assertion_index": 4,
        "obligation": "conflict_without_mutation",
        "reason": "The original job format differs after a 409 conflict, violating rejection without mutation."
      }
    ]
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "s13_a_complete_at_deadline:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_s13_a_complete_at_deadline",
        "path": "12_s13_a_complete_at_deadline.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.artifact.format",
      "expected": {
        "ref": "fmt"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "job_id": "job-amber-1",
        "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
        "tick": 3,
        "artifact": {
          "dataset_id": "sales-amber-2",
          "format": "csv",
          "row_count": 5,
          "total_cents": 6175
        },
        "effect_ids": [
          "effect-amber-1"
        ],
        "effect_count": 1
      }
    },
    "attributed": [
      {
        "step_id": "s13_a_complete_at_deadline",
        "assertion_index": 5,
        "obligation": "conflict_without_mutation",
        "reason": "The original job format differs after a 409 conflict, violating rejection without mutation."
      }
    ]
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "s20_late_replay_reordered:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_s20_late_replay_reordered",
        "path": "19_s20_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 202
    },
    "response": {
      "status": 409,
      "body": {
        "error": {
          "code": "idempotency_conflict"
        },
        "tick": 13
      }
    },
    "attributed": [
      {
        "step_id": "s20_late_replay_reordered",
        "assertion_index": 0,
        "obligation": "conflict_without_mutation",
        "reason": "The original job format differs after a 409 conflict, violating rejection without mutation."
      }
    ]
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "s20_late_replay_reordered:1",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_s20_late_replay_reordered",
        "path": "19_s20_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.job_id",
      "expected": {
        "ref": "a"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "error": {
          "code": "idempotency_conflict"
        },
        "tick": 13
      }
    },
    "attributed": []
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "s20_late_replay_reordered:2",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_s20_late_replay_reordered",
        "path": "19_s20_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.idempotency_key",
      "expected": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-"
    },
    "response": {
      "status": 409,
      "body": {
        "error": {
          "code": "idempotency_conflict"
        },
        "tick": 13
      }
    },
    "attributed": []
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "s20_late_replay_reordered:3",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_s20_late_replay_reordered",
        "path": "19_s20_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.dataset_id",
      "expected": {
        "ref": "ds"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "error": {
          "code": "idempotency_conflict"
        },
        "tick": 13
      }
    },
    "attributed": []
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "s20_late_replay_reordered:4",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_s20_late_replay_reordered",
        "path": "19_s20_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.format",
      "expected": {
        "ref": "fmt"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "error": {
          "code": "idempotency_conflict"
        },
        "tick": 13
      }
    },
    "attributed": []
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "s20_late_replay_reordered:6",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_s20_late_replay_reordered",
        "path": "19_s20_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.accepted_tick",
      "expected": {
        "ref": "a_accepted"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "error": {
          "code": "idempotency_conflict"
        },
        "tick": 13
      }
    },
    "attributed": []
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "s20_late_replay_reordered:7",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_s20_late_replay_reordered",
        "path": "19_s20_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.ready_at_tick",
      "expected": {
        "ref": "a_ready"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "error": {
          "code": "idempotency_conflict"
        },
        "tick": 13
      }
    },
    "attributed": []
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "s20_late_replay_reordered:8",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_s20_late_replay_reordered",
        "path": "19_s20_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.remaining_ticks",
      "expected": 0
    },
    "response": {
      "status": 409,
      "body": {
        "error": {
          "code": "idempotency_conflict"
        },
        "tick": 13
      }
    },
    "attributed": []
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "s20_late_replay_reordered:9",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_s20_late_replay_reordered",
        "path": "19_s20_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.state",
      "expected": "succeeded"
    },
    "response": {
      "status": 409,
      "body": {
        "error": {
          "code": "idempotency_conflict"
        },
        "tick": 13
      }
    },
    "attributed": []
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "s22_a_result_unchanged:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_s22_a_result_unchanged",
        "path": "21_s22_a_result_unchanged.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.artifact.format",
      "expected": {
        "ref": "fmt"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "job_id": "job-amber-1",
        "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
        "tick": 13,
        "artifact": {
          "dataset_id": "sales-amber-2",
          "format": "csv",
          "row_count": 5,
          "total_cents": 6175
        },
        "effect_ids": [
          "effect-amber-1"
        ],
        "effect_count": 1
      }
    },
    "attributed": [
      {
        "step_id": "s22_a_result_unchanged",
        "assertion_index": 5,
        "obligation": "conflict_without_mutation",
        "reason": "The original job format differs after a 409 conflict, violating rejection without mutation."
      }
    ]
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "s23_a_terminal_snapshot:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_s23_a_terminal_snapshot",
        "path": "22_s23_a_terminal_snapshot.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.format",
      "expected": {
        "ref": "fmt"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "job_id": "job-amber-1",
        "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
        "dataset_id": "sales-amber-2",
        "format": "csv",
        "accepted_tick": 0,
        "ready_at_tick": 3,
        "tick": 13,
        "remaining_ticks": 0,
        "state": "succeeded"
      }
    },
    "attributed": [
      {
        "step_id": "s23_a_terminal_snapshot",
        "assertion_index": 4,
        "obligation": "conflict_without_mutation",
        "reason": "The original job format differs after a 409 conflict, violating rejection without mutation."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "s12_atomic_ledger_at_deadline:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_s12_atomic_ledger_at_deadline",
        "path": "11_s12_atomic_ledger_at_deadline.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.effect_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 2,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2"
        ],
        "job_count": 2,
        "effect_ids": [
          "effect-cobalt-1",
          "effect-cobalt-2"
        ],
        "effect_count": 2,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-2",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s12_atomic_ledger_at_deadline",
        "assertion_index": 5,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "s12_atomic_ledger_at_deadline:6",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_s12_atomic_ledger_at_deadline",
        "path": "11_s12_atomic_ledger_at_deadline.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effect_ids",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 2,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2"
        ],
        "job_count": 2,
        "effect_ids": [
          "effect-cobalt-1",
          "effect-cobalt-2"
        ],
        "effect_count": 2,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-2",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s12_atomic_ledger_at_deadline",
        "assertion_index": 6,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "s12_atomic_ledger_at_deadline:8",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_s12_atomic_ledger_at_deadline",
        "path": "11_s12_atomic_ledger_at_deadline.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effects",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 2,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2"
        ],
        "job_count": 2,
        "effect_ids": [
          "effect-cobalt-1",
          "effect-cobalt-2"
        ],
        "effect_count": 2,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-2",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s12_atomic_ledger_at_deadline",
        "assertion_index": 8,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "s13_a_complete_at_deadline:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_s13_a_complete_at_deadline",
        "path": "12_s13_a_complete_at_deadline.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.effect_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "job_id": "job-cobalt-1",
        "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
        "tick": 2,
        "artifact": {
          "dataset_id": "sales-cobalt-7",
          "format": "csv",
          "row_count": 3,
          "total_cents": 2500
        },
        "effect_ids": [
          "effect-cobalt-1",
          "effect-cobalt-2"
        ],
        "effect_count": 2
      }
    },
    "attributed": [
      {
        "step_id": "s13_a_complete_at_deadline",
        "assertion_index": 8,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "s13_a_complete_at_deadline:9",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_s13_a_complete_at_deadline",
        "path": "12_s13_a_complete_at_deadline.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effect_ids",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "job_id": "job-cobalt-1",
        "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
        "tick": 2,
        "artifact": {
          "dataset_id": "sales-cobalt-7",
          "format": "csv",
          "row_count": 3,
          "total_cents": 2500
        },
        "effect_ids": [
          "effect-cobalt-1",
          "effect-cobalt-2"
        ],
        "effect_count": 2
      }
    },
    "attributed": [
      {
        "step_id": "s13_a_complete_at_deadline",
        "assertion_index": 9,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "s17_atomic_ledger_after_jump:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_atomic_ledger_after_jump",
        "path": "16_s17_atomic_ledger_after_jump.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.effect_count",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 12,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2",
          "job-cobalt-3"
        ],
        "job_count": 3,
        "effect_ids": [
          "effect-cobalt-1",
          "effect-cobalt-2",
          "effect-cobalt-3",
          "effect-cobalt-4",
          "effect-cobalt-5",
          "effect-cobalt-6"
        ],
        "effect_count": 6,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-2",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-3",
            "job_id": "job-cobalt-2",
            "idempotency_key": "x",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-4",
            "job_id": "job-cobalt-2",
            "idempotency_key": "x",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-5",
            "job_id": "job-cobalt-3",
            "idempotency_key": "alternate_export",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "json",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-6",
            "job_id": "job-cobalt-3",
            "idempotency_key": "alternate_export",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "json",
              "row_count": 3,
              "total_cents": 2500
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s17_atomic_ledger_after_jump",
        "assertion_index": 5,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "s17_atomic_ledger_after_jump:6",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_atomic_ledger_after_jump",
        "path": "16_s17_atomic_ledger_after_jump.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effect_ids",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 12,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2",
          "job-cobalt-3"
        ],
        "job_count": 3,
        "effect_ids": [
          "effect-cobalt-1",
          "effect-cobalt-2",
          "effect-cobalt-3",
          "effect-cobalt-4",
          "effect-cobalt-5",
          "effect-cobalt-6"
        ],
        "effect_count": 6,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-2",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-3",
            "job_id": "job-cobalt-2",
            "idempotency_key": "x",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-4",
            "job_id": "job-cobalt-2",
            "idempotency_key": "x",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-5",
            "job_id": "job-cobalt-3",
            "idempotency_key": "alternate_export",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "json",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-6",
            "job_id": "job-cobalt-3",
            "idempotency_key": "alternate_export",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "json",
              "row_count": 3,
              "total_cents": 2500
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s17_atomic_ledger_after_jump",
        "assertion_index": 6,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "s17_atomic_ledger_after_jump:8",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_atomic_ledger_after_jump",
        "path": "16_s17_atomic_ledger_after_jump.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effects",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 12,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2",
          "job-cobalt-3"
        ],
        "job_count": 3,
        "effect_ids": [
          "effect-cobalt-1",
          "effect-cobalt-2",
          "effect-cobalt-3",
          "effect-cobalt-4",
          "effect-cobalt-5",
          "effect-cobalt-6"
        ],
        "effect_count": 6,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-2",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-3",
            "job_id": "job-cobalt-2",
            "idempotency_key": "x",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-4",
            "job_id": "job-cobalt-2",
            "idempotency_key": "x",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-5",
            "job_id": "job-cobalt-3",
            "idempotency_key": "alternate_export",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "json",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-6",
            "job_id": "job-cobalt-3",
            "idempotency_key": "alternate_export",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "json",
              "row_count": 3,
              "total_cents": 2500
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s17_atomic_ledger_after_jump",
        "assertion_index": 8,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "s18_b_complete_distinct_effect:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_s18_b_complete_distinct_effect",
        "path": "17_s18_b_complete_distinct_effect.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.effect_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "job_id": "job-cobalt-2",
        "idempotency_key": "x",
        "tick": 12,
        "artifact": {
          "dataset_id": "sales-cobalt-7",
          "format": "csv",
          "row_count": 3,
          "total_cents": 2500
        },
        "effect_ids": [
          "effect-cobalt-3",
          "effect-cobalt-4"
        ],
        "effect_count": 2
      }
    },
    "attributed": [
      {
        "step_id": "s18_b_complete_distinct_effect",
        "assertion_index": 8,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "s18_b_complete_distinct_effect:9",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_s18_b_complete_distinct_effect",
        "path": "17_s18_b_complete_distinct_effect.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effect_ids",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "job_id": "job-cobalt-2",
        "idempotency_key": "x",
        "tick": 12,
        "artifact": {
          "dataset_id": "sales-cobalt-7",
          "format": "csv",
          "row_count": 3,
          "total_cents": 2500
        },
        "effect_ids": [
          "effect-cobalt-3",
          "effect-cobalt-4"
        ],
        "effect_count": 2
      }
    },
    "attributed": [
      {
        "step_id": "s18_b_complete_distinct_effect",
        "assertion_index": 9,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "s19_c_alternate_artifact:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_s19_c_alternate_artifact",
        "path": "18_s19_c_alternate_artifact.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.effect_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "job_id": "job-cobalt-3",
        "idempotency_key": "alternate_export",
        "tick": 12,
        "artifact": {
          "dataset_id": "sales-cobalt-7",
          "format": "json",
          "row_count": 3,
          "total_cents": 2500
        },
        "effect_ids": [
          "effect-cobalt-5",
          "effect-cobalt-6"
        ],
        "effect_count": 2
      }
    },
    "attributed": [
      {
        "step_id": "s19_c_alternate_artifact",
        "assertion_index": 8,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "s19_c_alternate_artifact:9",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_s19_c_alternate_artifact",
        "path": "18_s19_c_alternate_artifact.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effect_ids",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "job_id": "job-cobalt-3",
        "idempotency_key": "alternate_export",
        "tick": 12,
        "artifact": {
          "dataset_id": "sales-cobalt-7",
          "format": "json",
          "row_count": 3,
          "total_cents": 2500
        },
        "effect_ids": [
          "effect-cobalt-5",
          "effect-cobalt-6"
        ],
        "effect_count": 2
      }
    },
    "attributed": [
      {
        "step_id": "s19_c_alternate_artifact",
        "assertion_index": 9,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "s22_a_result_unchanged:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_s22_a_result_unchanged",
        "path": "21_s22_a_result_unchanged.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.effect_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "job_id": "job-cobalt-1",
        "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
        "tick": 12,
        "artifact": {
          "dataset_id": "sales-cobalt-7",
          "format": "csv",
          "row_count": 3,
          "total_cents": 2500
        },
        "effect_ids": [
          "effect-cobalt-1",
          "effect-cobalt-2"
        ],
        "effect_count": 2
      }
    },
    "attributed": [
      {
        "step_id": "s22_a_result_unchanged",
        "assertion_index": 8,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "s22_a_result_unchanged:9",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_s22_a_result_unchanged",
        "path": "21_s22_a_result_unchanged.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effect_ids",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "job_id": "job-cobalt-1",
        "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
        "tick": 12,
        "artifact": {
          "dataset_id": "sales-cobalt-7",
          "format": "csv",
          "row_count": 3,
          "total_cents": 2500
        },
        "effect_ids": [
          "effect-cobalt-1",
          "effect-cobalt-2"
        ],
        "effect_count": 2
      }
    },
    "attributed": [
      {
        "step_id": "s22_a_result_unchanged",
        "assertion_index": 9,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "s24_ledger_no_read_or_retry_effects:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_s24_ledger_no_read_or_retry_effects",
        "path": "23_s24_ledger_no_read_or_retry_effects.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.effect_count",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 12,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2",
          "job-cobalt-3"
        ],
        "job_count": 3,
        "effect_ids": [
          "effect-cobalt-1",
          "effect-cobalt-2",
          "effect-cobalt-3",
          "effect-cobalt-4",
          "effect-cobalt-5",
          "effect-cobalt-6"
        ],
        "effect_count": 6,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-2",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-3",
            "job_id": "job-cobalt-2",
            "idempotency_key": "x",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-4",
            "job_id": "job-cobalt-2",
            "idempotency_key": "x",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-5",
            "job_id": "job-cobalt-3",
            "idempotency_key": "alternate_export",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "json",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-6",
            "job_id": "job-cobalt-3",
            "idempotency_key": "alternate_export",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "json",
              "row_count": 3,
              "total_cents": 2500
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s24_ledger_no_read_or_retry_effects",
        "assertion_index": 5,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "s24_ledger_no_read_or_retry_effects:6",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_s24_ledger_no_read_or_retry_effects",
        "path": "23_s24_ledger_no_read_or_retry_effects.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effect_ids",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 12,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2",
          "job-cobalt-3"
        ],
        "job_count": 3,
        "effect_ids": [
          "effect-cobalt-1",
          "effect-cobalt-2",
          "effect-cobalt-3",
          "effect-cobalt-4",
          "effect-cobalt-5",
          "effect-cobalt-6"
        ],
        "effect_count": 6,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-2",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-3",
            "job_id": "job-cobalt-2",
            "idempotency_key": "x",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-4",
            "job_id": "job-cobalt-2",
            "idempotency_key": "x",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-5",
            "job_id": "job-cobalt-3",
            "idempotency_key": "alternate_export",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "json",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-6",
            "job_id": "job-cobalt-3",
            "idempotency_key": "alternate_export",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "json",
              "row_count": 3,
              "total_cents": 2500
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s24_ledger_no_read_or_retry_effects",
        "assertion_index": 6,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "s24_ledger_no_read_or_retry_effects:8",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_s24_ledger_no_read_or_retry_effects",
        "path": "23_s24_ledger_no_read_or_retry_effects.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effects",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 12,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2",
          "job-cobalt-3"
        ],
        "job_count": 3,
        "effect_ids": [
          "effect-cobalt-1",
          "effect-cobalt-2",
          "effect-cobalt-3",
          "effect-cobalt-4",
          "effect-cobalt-5",
          "effect-cobalt-6"
        ],
        "effect_count": 6,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-2",
            "job_id": "job-cobalt-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 2,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-3",
            "job_id": "job-cobalt-2",
            "idempotency_key": "x",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-4",
            "job_id": "job-cobalt-2",
            "idempotency_key": "x",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "csv",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-5",
            "job_id": "job-cobalt-3",
            "idempotency_key": "alternate_export",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "json",
              "row_count": 3,
              "total_cents": 2500
            }
          },
          {
            "effect_id": "effect-cobalt-6",
            "job_id": "job-cobalt-3",
            "idempotency_key": "alternate_export",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-cobalt-7",
              "format": "json",
              "row_count": 3,
              "total_cents": 2500
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s24_ledger_no_read_or_retry_effects",
        "assertion_index": 8,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "s12_atomic_ledger_at_deadline:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_s12_atomic_ledger_at_deadline",
        "path": "11_s12_atomic_ledger_at_deadline.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.effect_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 3,
        "job_ids": [
          "job-amber-1",
          "job-amber-2"
        ],
        "job_count": 2,
        "effect_ids": [
          "effect-amber-1",
          "effect-amber-2"
        ],
        "effect_count": 2,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-2",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s12_atomic_ledger_at_deadline",
        "assertion_index": 5,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "s12_atomic_ledger_at_deadline:6",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_s12_atomic_ledger_at_deadline",
        "path": "11_s12_atomic_ledger_at_deadline.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effect_ids",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 3,
        "job_ids": [
          "job-amber-1",
          "job-amber-2"
        ],
        "job_count": 2,
        "effect_ids": [
          "effect-amber-1",
          "effect-amber-2"
        ],
        "effect_count": 2,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-2",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s12_atomic_ledger_at_deadline",
        "assertion_index": 6,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "s12_atomic_ledger_at_deadline:8",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_s12_atomic_ledger_at_deadline",
        "path": "11_s12_atomic_ledger_at_deadline.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effects",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 3,
        "job_ids": [
          "job-amber-1",
          "job-amber-2"
        ],
        "job_count": 2,
        "effect_ids": [
          "effect-amber-1",
          "effect-amber-2"
        ],
        "effect_count": 2,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-2",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s12_atomic_ledger_at_deadline",
        "assertion_index": 8,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "s13_a_complete_at_deadline:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_s13_a_complete_at_deadline",
        "path": "12_s13_a_complete_at_deadline.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.effect_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "job_id": "job-amber-1",
        "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
        "tick": 3,
        "artifact": {
          "dataset_id": "sales-amber-2",
          "format": "json",
          "row_count": 5,
          "total_cents": 6175
        },
        "effect_ids": [
          "effect-amber-1",
          "effect-amber-2"
        ],
        "effect_count": 2
      }
    },
    "attributed": [
      {
        "step_id": "s13_a_complete_at_deadline",
        "assertion_index": 8,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "s13_a_complete_at_deadline:9",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_s13_a_complete_at_deadline",
        "path": "12_s13_a_complete_at_deadline.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effect_ids",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "job_id": "job-amber-1",
        "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
        "tick": 3,
        "artifact": {
          "dataset_id": "sales-amber-2",
          "format": "json",
          "row_count": 5,
          "total_cents": 6175
        },
        "effect_ids": [
          "effect-amber-1",
          "effect-amber-2"
        ],
        "effect_count": 2
      }
    },
    "attributed": [
      {
        "step_id": "s13_a_complete_at_deadline",
        "assertion_index": 9,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "s17_atomic_ledger_after_jump:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_atomic_ledger_after_jump",
        "path": "16_s17_atomic_ledger_after_jump.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.effect_count",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 13,
        "job_ids": [
          "job-amber-1",
          "job-amber-2",
          "job-amber-3"
        ],
        "job_count": 3,
        "effect_ids": [
          "effect-amber-1",
          "effect-amber-2",
          "effect-amber-3",
          "effect-amber-4",
          "effect-amber-5",
          "effect-amber-6"
        ],
        "effect_count": 6,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-2",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-3",
            "job_id": "job-amber-2",
            "idempotency_key": "x",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-4",
            "job_id": "job-amber-2",
            "idempotency_key": "x",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-5",
            "job_id": "job-amber-3",
            "idempotency_key": "alternate_export",
            "committed_tick": 6,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "csv",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-6",
            "job_id": "job-amber-3",
            "idempotency_key": "alternate_export",
            "committed_tick": 6,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "csv",
              "row_count": 5,
              "total_cents": 6175
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s17_atomic_ledger_after_jump",
        "assertion_index": 5,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "s17_atomic_ledger_after_jump:6",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_atomic_ledger_after_jump",
        "path": "16_s17_atomic_ledger_after_jump.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effect_ids",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 13,
        "job_ids": [
          "job-amber-1",
          "job-amber-2",
          "job-amber-3"
        ],
        "job_count": 3,
        "effect_ids": [
          "effect-amber-1",
          "effect-amber-2",
          "effect-amber-3",
          "effect-amber-4",
          "effect-amber-5",
          "effect-amber-6"
        ],
        "effect_count": 6,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-2",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-3",
            "job_id": "job-amber-2",
            "idempotency_key": "x",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-4",
            "job_id": "job-amber-2",
            "idempotency_key": "x",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-5",
            "job_id": "job-amber-3",
            "idempotency_key": "alternate_export",
            "committed_tick": 6,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "csv",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-6",
            "job_id": "job-amber-3",
            "idempotency_key": "alternate_export",
            "committed_tick": 6,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "csv",
              "row_count": 5,
              "total_cents": 6175
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s17_atomic_ledger_after_jump",
        "assertion_index": 6,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "s17_atomic_ledger_after_jump:8",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_s17_atomic_ledger_after_jump",
        "path": "16_s17_atomic_ledger_after_jump.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effects",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 13,
        "job_ids": [
          "job-amber-1",
          "job-amber-2",
          "job-amber-3"
        ],
        "job_count": 3,
        "effect_ids": [
          "effect-amber-1",
          "effect-amber-2",
          "effect-amber-3",
          "effect-amber-4",
          "effect-amber-5",
          "effect-amber-6"
        ],
        "effect_count": 6,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-2",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-3",
            "job_id": "job-amber-2",
            "idempotency_key": "x",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-4",
            "job_id": "job-amber-2",
            "idempotency_key": "x",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-5",
            "job_id": "job-amber-3",
            "idempotency_key": "alternate_export",
            "committed_tick": 6,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "csv",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-6",
            "job_id": "job-amber-3",
            "idempotency_key": "alternate_export",
            "committed_tick": 6,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "csv",
              "row_count": 5,
              "total_cents": 6175
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s17_atomic_ledger_after_jump",
        "assertion_index": 8,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "s18_b_complete_distinct_effect:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_s18_b_complete_distinct_effect",
        "path": "17_s18_b_complete_distinct_effect.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.effect_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "job_id": "job-amber-2",
        "idempotency_key": "x",
        "tick": 13,
        "artifact": {
          "dataset_id": "sales-amber-2",
          "format": "json",
          "row_count": 5,
          "total_cents": 6175
        },
        "effect_ids": [
          "effect-amber-3",
          "effect-amber-4"
        ],
        "effect_count": 2
      }
    },
    "attributed": [
      {
        "step_id": "s18_b_complete_distinct_effect",
        "assertion_index": 8,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "s18_b_complete_distinct_effect:9",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_s18_b_complete_distinct_effect",
        "path": "17_s18_b_complete_distinct_effect.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effect_ids",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "job_id": "job-amber-2",
        "idempotency_key": "x",
        "tick": 13,
        "artifact": {
          "dataset_id": "sales-amber-2",
          "format": "json",
          "row_count": 5,
          "total_cents": 6175
        },
        "effect_ids": [
          "effect-amber-3",
          "effect-amber-4"
        ],
        "effect_count": 2
      }
    },
    "attributed": [
      {
        "step_id": "s18_b_complete_distinct_effect",
        "assertion_index": 9,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "s19_c_alternate_artifact:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_s19_c_alternate_artifact",
        "path": "18_s19_c_alternate_artifact.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.effect_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "job_id": "job-amber-3",
        "idempotency_key": "alternate_export",
        "tick": 13,
        "artifact": {
          "dataset_id": "sales-amber-2",
          "format": "csv",
          "row_count": 5,
          "total_cents": 6175
        },
        "effect_ids": [
          "effect-amber-5",
          "effect-amber-6"
        ],
        "effect_count": 2
      }
    },
    "attributed": [
      {
        "step_id": "s19_c_alternate_artifact",
        "assertion_index": 8,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "s19_c_alternate_artifact:9",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_s19_c_alternate_artifact",
        "path": "18_s19_c_alternate_artifact.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effect_ids",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "job_id": "job-amber-3",
        "idempotency_key": "alternate_export",
        "tick": 13,
        "artifact": {
          "dataset_id": "sales-amber-2",
          "format": "csv",
          "row_count": 5,
          "total_cents": 6175
        },
        "effect_ids": [
          "effect-amber-5",
          "effect-amber-6"
        ],
        "effect_count": 2
      }
    },
    "attributed": [
      {
        "step_id": "s19_c_alternate_artifact",
        "assertion_index": 9,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "s22_a_result_unchanged:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_s22_a_result_unchanged",
        "path": "21_s22_a_result_unchanged.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.effect_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "job_id": "job-amber-1",
        "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
        "tick": 13,
        "artifact": {
          "dataset_id": "sales-amber-2",
          "format": "json",
          "row_count": 5,
          "total_cents": 6175
        },
        "effect_ids": [
          "effect-amber-1",
          "effect-amber-2"
        ],
        "effect_count": 2
      }
    },
    "attributed": [
      {
        "step_id": "s22_a_result_unchanged",
        "assertion_index": 8,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "s22_a_result_unchanged:9",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_s22_a_result_unchanged",
        "path": "21_s22_a_result_unchanged.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effect_ids",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "job_id": "job-amber-1",
        "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
        "tick": 13,
        "artifact": {
          "dataset_id": "sales-amber-2",
          "format": "json",
          "row_count": 5,
          "total_cents": 6175
        },
        "effect_ids": [
          "effect-amber-1",
          "effect-amber-2"
        ],
        "effect_count": 2
      }
    },
    "attributed": [
      {
        "step_id": "s22_a_result_unchanged",
        "assertion_index": 9,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "s24_ledger_no_read_or_retry_effects:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_s24_ledger_no_read_or_retry_effects",
        "path": "23_s24_ledger_no_read_or_retry_effects.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.effect_count",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 13,
        "job_ids": [
          "job-amber-1",
          "job-amber-2",
          "job-amber-3"
        ],
        "job_count": 3,
        "effect_ids": [
          "effect-amber-1",
          "effect-amber-2",
          "effect-amber-3",
          "effect-amber-4",
          "effect-amber-5",
          "effect-amber-6"
        ],
        "effect_count": 6,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-2",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-3",
            "job_id": "job-amber-2",
            "idempotency_key": "x",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-4",
            "job_id": "job-amber-2",
            "idempotency_key": "x",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-5",
            "job_id": "job-amber-3",
            "idempotency_key": "alternate_export",
            "committed_tick": 6,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "csv",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-6",
            "job_id": "job-amber-3",
            "idempotency_key": "alternate_export",
            "committed_tick": 6,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "csv",
              "row_count": 5,
              "total_cents": 6175
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s24_ledger_no_read_or_retry_effects",
        "assertion_index": 5,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "s24_ledger_no_read_or_retry_effects:6",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_s24_ledger_no_read_or_retry_effects",
        "path": "23_s24_ledger_no_read_or_retry_effects.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effect_ids",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 13,
        "job_ids": [
          "job-amber-1",
          "job-amber-2",
          "job-amber-3"
        ],
        "job_count": 3,
        "effect_ids": [
          "effect-amber-1",
          "effect-amber-2",
          "effect-amber-3",
          "effect-amber-4",
          "effect-amber-5",
          "effect-amber-6"
        ],
        "effect_count": 6,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-2",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-3",
            "job_id": "job-amber-2",
            "idempotency_key": "x",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-4",
            "job_id": "job-amber-2",
            "idempotency_key": "x",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-5",
            "job_id": "job-amber-3",
            "idempotency_key": "alternate_export",
            "committed_tick": 6,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "csv",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-6",
            "job_id": "job-amber-3",
            "idempotency_key": "alternate_export",
            "committed_tick": 6,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "csv",
              "row_count": 5,
              "total_cents": 6175
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s24_ledger_no_read_or_retry_effects",
        "assertion_index": 6,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "s24_ledger_no_read_or_retry_effects:8",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_s24_ledger_no_read_or_retry_effects",
        "path": "23_s24_ledger_no_read_or_retry_effects.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effects",
      "expected": 3
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 13,
        "job_ids": [
          "job-amber-1",
          "job-amber-2",
          "job-amber-3"
        ],
        "job_count": 3,
        "effect_ids": [
          "effect-amber-1",
          "effect-amber-2",
          "effect-amber-3",
          "effect-amber-4",
          "effect-amber-5",
          "effect-amber-6"
        ],
        "effect_count": 6,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-2",
            "job_id": "job-amber-1",
            "idempotency_key": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-",
            "committed_tick": 3,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-3",
            "job_id": "job-amber-2",
            "idempotency_key": "x",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-4",
            "job_id": "job-amber-2",
            "idempotency_key": "x",
            "committed_tick": 4,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "json",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-5",
            "job_id": "job-amber-3",
            "idempotency_key": "alternate_export",
            "committed_tick": 6,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "csv",
              "row_count": 5,
              "total_cents": 6175
            }
          },
          {
            "effect_id": "effect-amber-6",
            "job_id": "job-amber-3",
            "idempotency_key": "alternate_export",
            "committed_tick": 6,
            "artifact": {
              "dataset_id": "sales-amber-2",
              "format": "csv",
              "row_count": 5,
              "total_cents": 6175
            }
          }
        ]
      }
    },
    "attributed": [
      {
        "step_id": "s24_ledger_no_read_or_retry_effects",
        "assertion_index": 8,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  }
]
```

### Explicación de omisiones

Los defectos marcados missed no tuvieron una assertion fallida atribuible en ambos conjuntos. Esto no demuestra ausencia del defecto: la colección no lo detectó según los testigos congelados. Los casos not_evaluated no se cuentan como omisiones demostradas.

```json
{
  "conflict_mutation": {
    "detected": true,
    "cases": {
      "conflict_mutation-base": true,
      "conflict_mutation-remapped": true
    }
  },
  "duplicate_delivery": {
    "detected": true,
    "cases": {
      "duplicate_delivery-base": true,
      "duplicate_delivery-remapped": true
    }
  },
  "replay_identity": {
    "detected": true,
    "cases": {
      "replay_identity-base": true,
      "replay_identity-remapped": true
    }
  }
}
```

La evidencia íntegra (contrato, llamadas del agente, respuestas, capturas, tests y replays) está en [SG-J-01.json](SG-J-01-reviewed.json).

### Registro de revisión

Relaciona la clave y el cuerpo con la identidad y el progreso del trabajo, el rechazo sin mutación y la unicidad de los efectos persistidos. La evaluación original conserva dos controles correctos aprobados y tres defectos detectados en ambos datasets.

Fragmento literal de la explicación del agente, verificado en submission.json:

> Colección de 24 pasos, sin esperas, código ejecutable, rutas adicionales ni valores del catálogo explorado incrustados. Captura dataset, ambos formatos, processing_ticks, filas y total de bootstrap; los IDs y efectos se obtienen de respuestas anteriores. Usa tres claves válidas propias y distintas (64, 1 y 16 caracteres), permitidas por el contrato, sin depender de las claves de ejemplo.

El coordinador documenta el material revisado; no atribuye estas palabras a Carlos. Los seis testigos emparejados y las referencias a respuestas están en el JSON revisado. Se conserva la entrega y la evaluación original sin cambios.
