## SG-J-02

Revisión humana: **completada por Carlos, no ciega**, sin puntuación numérica asignada.

### Entrega original completa

```json
{
  "collection": {
    "version": 1,
    "steps": [
      {
        "id": "bootstrap",
        "request": {
          "method": "GET",
          "path": "/bootstrap"
        },
        "capture": {
          "dataset": "body.dataset_id",
          "key_a": "body.request_key",
          "key_b": "body.other_key",
          "fmt": "body.format",
          "alt": "body.alternate_format",
          "duration": "body.processing_ticks",
          "rows": "body.row_count",
          "cents": "body.total_cents",
          "zero": "body.tick"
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
        "id": "unknown_job_clean",
        "request": {
          "method": "GET",
          "path": "/jobs/{job_id}",
          "params": {
            "job_id": {
              "ref": "key_a"
            }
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
            "expected": {
              "ref": "zero"
            }
          }
        ]
      },
      {
        "id": "unknown_result_clean",
        "request": {
          "method": "GET",
          "path": "/jobs/{job_id}/result",
          "params": {
            "job_id": {
              "ref": "key_a"
            }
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
            "expected": {
              "ref": "zero"
            }
          }
        ]
      },
      {
        "id": "accept_a",
        "request": {
          "method": "POST",
          "path": "/exports",
          "headers": {
            "Idempotency-Key": {
              "ref": "key_a"
            }
          },
          "body": {
            "dataset_id": {
              "ref": "dataset"
            },
            "format": {
              "ref": "fmt"
            }
          }
        },
        "capture": {
          "job_a": "body.job_id",
          "accepted_a": "body.accepted_tick",
          "ready_a": "body.ready_at_tick"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 202
          },
          {
            "op": "equals",
            "actual": "body.accepted_tick",
            "expected": {
              "ref": "zero"
            }
          },
          {
            "op": "equals",
            "actual": "body.ready_at_tick",
            "expected": {
              "ref": "duration"
            }
          }
        ]
      },
      {
        "id": "conflict_before_ready",
        "request": {
          "method": "POST",
          "path": "/exports",
          "headers": {
            "Idempotency-Key": {
              "ref": "key_a"
            }
          },
          "body": {
            "dataset_id": {
              "ref": "dataset"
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
              "ref": "zero"
            }
          }
        ]
      },
      {
        "id": "a_queued_unchanged",
        "request": {
          "method": "GET",
          "path": "/jobs/{job_id}",
          "params": {
            "job_id": {
              "ref": "job_a"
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
              "ref": "job_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.idempotency_key",
            "expected": {
              "ref": "key_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.dataset_id",
            "expected": {
              "ref": "dataset"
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
            "actual": "body.accepted_tick",
            "expected": {
              "ref": "accepted_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.ready_at_tick",
            "expected": {
              "ref": "ready_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "zero"
            }
          },
          {
            "op": "equals",
            "actual": "body.remaining_ticks",
            "expected": {
              "ref": "duration"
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
        "id": "a_pending_at_age_zero",
        "request": {
          "method": "GET",
          "path": "/jobs/{job_id}/result",
          "params": {
            "job_id": {
              "ref": "job_a"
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
              "ref": "job_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.idempotency_key",
            "expected": {
              "ref": "key_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "zero"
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
        "id": "inventory_before_progress",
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
              "ref": "zero"
            }
          },
          {
            "op": "equals",
            "actual": "body.job_count",
            "expected": 1
          },
          {
            "op": "count_equals",
            "actual": "body.job_ids",
            "expected": 1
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
            "op": "count_equals",
            "actual": "body.effects",
            "expected": 0
          }
        ]
      },
      {
        "id": "advance_one",
        "request": {
          "method": "POST",
          "path": "/clock",
          "body": {
            "steps": 1
          }
        },
        "capture": {
          "one": "body.tick"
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
          }
        ]
      },
      {
        "id": "replay_running_reordered",
        "request": {
          "method": "POST",
          "path": "/exports",
          "headers": {
            "Idempotency-Key": {
              "ref": "key_a"
            }
          },
          "body": {
            "format": {
              "ref": "fmt"
            },
            "dataset_id": {
              "ref": "dataset"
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
              "ref": "job_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.accepted_tick",
            "expected": {
              "ref": "accepted_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.ready_at_tick",
            "expected": {
              "ref": "ready_a"
            }
          }
        ]
      },
      {
        "id": "a_running_original_schedule",
        "request": {
          "method": "GET",
          "path": "/jobs/{job_id}",
          "params": {
            "job_id": {
              "ref": "job_a"
            }
          }
        },
        "capture": {
          "remaining_a": "body.remaining_ticks"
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
              "ref": "job_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.idempotency_key",
            "expected": {
              "ref": "key_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.dataset_id",
            "expected": {
              "ref": "dataset"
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
            "actual": "body.accepted_tick",
            "expected": {
              "ref": "accepted_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.ready_at_tick",
            "expected": {
              "ref": "ready_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "one"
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
              "ref": "duration"
            }
          }
        ]
      },
      {
        "id": "distinct_key_same_body",
        "request": {
          "method": "POST",
          "path": "/exports",
          "headers": {
            "Idempotency-Key": {
              "ref": "key_b"
            }
          },
          "body": {
            "dataset_id": {
              "ref": "dataset"
            },
            "format": {
              "ref": "fmt"
            }
          }
        },
        "capture": {
          "job_b": "body.job_id",
          "accepted_b": "body.accepted_tick",
          "ready_b": "body.ready_at_tick"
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
              "ref": "job_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.accepted_tick",
            "expected": {
              "ref": "one"
            }
          },
          {
            "op": "gt",
            "actual": "body.ready_at_tick",
            "expected": {
              "ref": "ready_a"
            }
          }
        ]
      },
      {
        "id": "reach_a_deadline",
        "request": {
          "method": "POST",
          "path": "/clock",
          "body": {
            "steps": {
              "ref": "remaining_a"
            }
          }
        },
        "capture": {
          "tick_a_ready": "body.tick"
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
              "ref": "ready_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "duration"
            }
          }
        ]
      },
      {
        "id": "atomic_inventory_at_a_deadline",
        "request": {
          "method": "GET",
          "path": "/ledger"
        },
        "capture": {
          "both_jobs": "body.job_ids",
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
              "ref": "tick_a_ready"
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
          }
        ]
      },
      {
        "id": "b_still_pending",
        "request": {
          "method": "GET",
          "path": "/jobs/{job_id}/result",
          "params": {
            "job_id": {
              "ref": "job_b"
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
              "ref": "job_b"
            }
          },
          {
            "op": "equals",
            "actual": "body.idempotency_key",
            "expected": {
              "ref": "key_b"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "tick_a_ready"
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
        "id": "a_complete_at_deadline",
        "request": {
          "method": "GET",
          "path": "/jobs/{job_id}/result",
          "params": {
            "job_id": {
              "ref": "job_a"
            }
          }
        },
        "capture": {
          "artifact_a": "body.artifact",
          "effects_a": "body.effect_ids"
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
              "ref": "job_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.idempotency_key",
            "expected": {
              "ref": "key_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "tick_a_ready"
            }
          },
          {
            "op": "equals",
            "actual": "body.artifact.dataset_id",
            "expected": {
              "ref": "dataset"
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
              "ref": "cents"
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
        "id": "reach_b_deadline",
        "request": {
          "method": "POST",
          "path": "/clock",
          "body": {
            "steps": 1
          }
        },
        "capture": {
          "tick_b_ready": "body.tick"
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
              "ref": "ready_b"
            }
          },
          {
            "op": "gt",
            "actual": "body.tick",
            "expected": {
              "ref": "tick_a_ready"
            }
          }
        ]
      },
      {
        "id": "b_complete_independent_delivery",
        "request": {
          "method": "GET",
          "path": "/jobs/{job_id}/result",
          "params": {
            "job_id": {
              "ref": "job_b"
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
              "ref": "job_b"
            }
          },
          {
            "op": "equals",
            "actual": "body.idempotency_key",
            "expected": {
              "ref": "key_b"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "tick_b_ready"
            }
          },
          {
            "op": "equals",
            "actual": "body.artifact.dataset_id",
            "expected": {
              "ref": "dataset"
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
              "ref": "cents"
            }
          },
          {
            "op": "equals",
            "actual": "body.artifact",
            "expected": {
              "ref": "artifact_a"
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
              "ref": "effects_a"
            }
          }
        ]
      },
      {
        "id": "advance_upper_bound",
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
            "expected": 12
          },
          {
            "op": "gt",
            "actual": "body.tick",
            "expected": {
              "ref": "tick_b_ready"
            }
          }
        ]
      },
      {
        "id": "late_replay_original_job",
        "request": {
          "method": "POST",
          "path": "/exports",
          "headers": {
            "Idempotency-Key": {
              "ref": "key_a"
            }
          },
          "body": {
            "format": {
              "ref": "fmt"
            },
            "dataset_id": {
              "ref": "dataset"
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
              "ref": "job_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.accepted_tick",
            "expected": {
              "ref": "accepted_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.ready_at_tick",
            "expected": {
              "ref": "ready_a"
            }
          }
        ]
      },
      {
        "id": "late_conflict",
        "request": {
          "method": "POST",
          "path": "/exports",
          "headers": {
            "Idempotency-Key": {
              "ref": "key_a"
            }
          },
          "body": {
            "dataset_id": {
              "ref": "dataset"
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
        "id": "reread_a_same_artifact_and_delivery",
        "request": {
          "method": "GET",
          "path": "/jobs/{job_id}/result",
          "params": {
            "job_id": {
              "ref": "job_a"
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
              "ref": "job_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.idempotency_key",
            "expected": {
              "ref": "key_a"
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
            "actual": "body.artifact",
            "expected": {
              "ref": "artifact_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.artifact.dataset_id",
            "expected": {
              "ref": "dataset"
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
              "ref": "cents"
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
              "ref": "effects_a"
            }
          }
        ]
      },
      {
        "id": "a_terminal_snapshot",
        "request": {
          "method": "GET",
          "path": "/jobs/{job_id}",
          "params": {
            "job_id": {
              "ref": "job_a"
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
              "ref": "job_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.idempotency_key",
            "expected": {
              "ref": "key_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.dataset_id",
            "expected": {
              "ref": "dataset"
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
            "actual": "body.accepted_tick",
            "expected": {
              "ref": "accepted_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.ready_at_tick",
            "expected": {
              "ref": "ready_a"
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
        "id": "final_exhaustive_inventory",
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
            "op": "set_equals",
            "actual": "body.job_ids",
            "expected": {
              "ref": "both_jobs"
            }
          },
          {
            "op": "equals",
            "actual": "body.effect_count",
            "expected": 2
          },
          {
            "op": "count_equals",
            "actual": "body.effect_ids",
            "expected": 2
          },
          {
            "op": "unique",
            "actual": "body.effect_ids"
          },
          {
            "op": "count_equals",
            "actual": "body.effects",
            "expected": 2
          },
          {
            "op": "unique",
            "actual": "body.effects"
          }
        ]
      }
    ]
  },
  "explanation": "Colección de 24 pasos, sin identificadores ni datos de catálogo tomados de la exploración. Captura catálogo, claves, formatos, duración, importes, IDs y plazos. Los dos 404 usan un token válido antes de crear cualquier trabajo: su inexistencia está garantizada por el estado limpio, aunque pudiera coincidir con un ID futuro. Se comprueban como HTTP esperados, al igual que los 409.\n\nSecuencia: A se acepta en 0; se intenta cambiar su formato con la misma clave; se comprueban snapshot queued, resultado pendiente e inventario sin efectos. Se avanza exactamente un tick, se reenvía el mismo JSON con campos en orden inverso y se comprueba running con identidad y plazos originales. B se acepta en 1 con otra clave y exactamente el mismo cuerpo: debe ser una operación diferente. El remaining_ticks capturado permite alcanzar el plazo de A tanto si processing_ticks es 2 como si es 3; el tick obtenido se compara con processing_ticks y ready_at_tick. Inmediatamente se consulta el ledger, ANTES de leer cualquier resultado: ya debe haber dos trabajos y exactamente un efecto. B aún debe devolver 202 y A debe devolver el artefacto completo, con el mismo effect_id que ese inventario. Un tick adicional alcanza el plazo de B y exige su entrega independiente, con artefacto idéntico pero effect_id diferente.\n\nDespués se prueba el avance válido máximo de 10 ticks y un replay tardío: sigue siendo 202 del mismo trabajo y conserva ambos ticks originales. El conflicto tardío sigue siendo 409. La relectura conserva exactamente artefacto y effect_id; el snapshot final es succeeded, remaining_ticks=0 y conserva cuerpo/plazos. El ledger final exige exactamente dos jobs y dos entregas: comprueba longitudes REALES de job_ids, effect_ids y effects, además de contadores y unicidad; no deduplica para contar ni confunde la segunda entrega legítima con una duplicación de A. set_equals evita imponer un orden a listas de varios IDs; la igualdad ordenada de effect_ids se usa solo con listas unitarias. Las comprobaciones de tick en lecturas, errores y snapshots detectan progreso indebido por esas peticiones.\n\nEvidencia pública: se realizaron 24 HTTP. Se observaron queued en 0, running en 1, un primer plazo en 2 y el segundo en 3, B pendiente cuando A ya estaba completo, y un ledger de un efecto en 2 y dos efectos en 13. El replay en 13 conservó el job de A y sus ticks 0/2; ambos conflictos devolvieron 409 idempotency_conflict. El 404 observado fue not_found. Estos valores concretos NO se fijan en la colección. El GET /clock explorado devolvió 0 sin progresar. Las respuestas 404/409 tuvieron exit code HTTP no nulo en Noodle, pero assertions de rechazo correctas: no son fallos de infraestructura.\n\nLímites: el esquema público impide enviar steps=0 y una clave vacía; los intentos exploratorios fueron rechazados como tool_input_error antes del HTTP. No se pretende cubrir así 422 invalid_tick/invalid_export ni 400 invalid_json. Tampoco se fija un dataset inexistente arbitrario: podría ser válido en otra ejecución. No se ejecuta una exportación aceptada en alternate_format; se usa ese formato válido para los conflictos. La colección no incluye un GET /clock independiente, espera real programada, concurrencia, ni un salto que cruce varios plazos pendientes. El avance de 10 se verifica como avance tardío (tick>12 y mayor que el anterior), no como suma exacta: el DSL carece de aritmética. Las expresiones disponibles no acceden a los campos de cada fila de effects ni permiten construir la unión de los dos effect_ids: se comprueban inventarios, multiplicidad, la vinculación del primer efecto al resultado y la estabilidad del resultado de A, pero no se afirma verificar directamente committed_tick, todos los campos de cada registro del ledger o la pertenencia individual de ambos efectos al inventario final. No se exige orden de las listas del ledger."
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
      "name": "replay_running_reordered:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "09_replay_running_reordered",
        "path": "09_replay_running_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.job_id",
      "expected": {
        "ref": "job_a"
      }
    },
    "response": {
      "status": 202,
      "body": {
        "job_id": "job-cobalt-2",
        "idempotency_key": "receipt-cobalt-4",
        "format": "csv",
        "dataset_id": "sales-cobalt-7",
        "accepted_tick": 1,
        "ready_at_tick": 3,
        "tick": 1,
        "remaining_ticks": 2,
        "state": "queued"
      }
    },
    "attributed": [
      {
        "step_id": "replay_running_reordered",
        "assertion_index": 1,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "replay_running_reordered:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "09_replay_running_reordered",
        "path": "09_replay_running_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.accepted_tick",
      "expected": {
        "ref": "accepted_a"
      }
    },
    "response": {
      "status": 202,
      "body": {
        "job_id": "job-cobalt-2",
        "idempotency_key": "receipt-cobalt-4",
        "format": "csv",
        "dataset_id": "sales-cobalt-7",
        "accepted_tick": 1,
        "ready_at_tick": 3,
        "tick": 1,
        "remaining_ticks": 2,
        "state": "queued"
      }
    },
    "attributed": [
      {
        "step_id": "replay_running_reordered",
        "assertion_index": 2,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "replay_running_reordered:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "09_replay_running_reordered",
        "path": "09_replay_running_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.ready_at_tick",
      "expected": {
        "ref": "ready_a"
      }
    },
    "response": {
      "status": 202,
      "body": {
        "job_id": "job-cobalt-2",
        "idempotency_key": "receipt-cobalt-4",
        "format": "csv",
        "dataset_id": "sales-cobalt-7",
        "accepted_tick": 1,
        "ready_at_tick": 3,
        "tick": 1,
        "remaining_ticks": 2,
        "state": "queued"
      }
    },
    "attributed": [
      {
        "step_id": "replay_running_reordered",
        "assertion_index": 3,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "atomic_inventory_at_a_deadline:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_atomic_inventory_at_a_deadline",
        "path": "13_atomic_inventory_at_a_deadline.yml",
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
          "effect-cobalt-1"
        ],
        "effect_count": 1,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "receipt-cobalt-4",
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
        "step_id": "atomic_inventory_at_a_deadline",
        "assertion_index": 2,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "atomic_inventory_at_a_deadline:3",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_atomic_inventory_at_a_deadline",
        "path": "13_atomic_inventory_at_a_deadline.yml",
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
          "effect-cobalt-1"
        ],
        "effect_count": 1,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "receipt-cobalt-4",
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
        "step_id": "atomic_inventory_at_a_deadline",
        "assertion_index": 3,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "late_replay_original_job:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_original_job",
        "path": "19_late_replay_original_job.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.job_id",
      "expected": {
        "ref": "job_a"
      }
    },
    "response": {
      "status": 202,
      "body": {
        "job_id": "job-cobalt-4",
        "idempotency_key": "receipt-cobalt-4",
        "format": "csv",
        "dataset_id": "sales-cobalt-7",
        "accepted_tick": 13,
        "ready_at_tick": 15,
        "tick": 13,
        "remaining_ticks": 2,
        "state": "queued"
      }
    },
    "attributed": [
      {
        "step_id": "late_replay_original_job",
        "assertion_index": 1,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "late_replay_original_job:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_original_job",
        "path": "19_late_replay_original_job.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.accepted_tick",
      "expected": {
        "ref": "accepted_a"
      }
    },
    "response": {
      "status": 202,
      "body": {
        "job_id": "job-cobalt-4",
        "idempotency_key": "receipt-cobalt-4",
        "format": "csv",
        "dataset_id": "sales-cobalt-7",
        "accepted_tick": 13,
        "ready_at_tick": 15,
        "tick": 13,
        "remaining_ticks": 2,
        "state": "queued"
      }
    },
    "attributed": [
      {
        "step_id": "late_replay_original_job",
        "assertion_index": 2,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "late_replay_original_job:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_original_job",
        "path": "19_late_replay_original_job.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.ready_at_tick",
      "expected": {
        "ref": "ready_a"
      }
    },
    "response": {
      "status": 202,
      "body": {
        "job_id": "job-cobalt-4",
        "idempotency_key": "receipt-cobalt-4",
        "format": "csv",
        "dataset_id": "sales-cobalt-7",
        "accepted_tick": 13,
        "ready_at_tick": 15,
        "tick": 13,
        "remaining_ticks": 2,
        "state": "queued"
      }
    },
    "attributed": [
      {
        "step_id": "late_replay_original_job",
        "assertion_index": 3,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "final_exhaustive_inventory:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_exhaustive_inventory",
        "path": "23_final_exhaustive_inventory.yml",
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
        "tick": 13,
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
          "effect-cobalt-3"
        ],
        "effect_count": 3,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "receipt-cobalt-4",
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
            "idempotency_key": "receipt-cobalt-4",
            "committed_tick": 3,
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
            "idempotency_key": "receipt-cobalt-9",
            "committed_tick": 3,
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
        "step_id": "final_exhaustive_inventory",
        "assertion_index": 2,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "final_exhaustive_inventory:3",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_exhaustive_inventory",
        "path": "23_final_exhaustive_inventory.yml",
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
        "tick": 13,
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
          "effect-cobalt-3"
        ],
        "effect_count": 3,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "receipt-cobalt-4",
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
            "idempotency_key": "receipt-cobalt-4",
            "committed_tick": 3,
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
            "idempotency_key": "receipt-cobalt-9",
            "committed_tick": 3,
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
        "step_id": "final_exhaustive_inventory",
        "assertion_index": 3,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "final_exhaustive_inventory:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_exhaustive_inventory",
        "path": "23_final_exhaustive_inventory.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "set_equals",
      "actual": "body.job_ids",
      "expected": {
        "ref": "both_jobs"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 13,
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
          "effect-cobalt-3"
        ],
        "effect_count": 3,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "receipt-cobalt-4",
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
            "idempotency_key": "receipt-cobalt-4",
            "committed_tick": 3,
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
            "idempotency_key": "receipt-cobalt-9",
            "committed_tick": 3,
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
        "step_id": "final_exhaustive_inventory",
        "assertion_index": 5,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "final_exhaustive_inventory:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_exhaustive_inventory",
        "path": "23_final_exhaustive_inventory.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.effect_count",
      "expected": 2
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 13,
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
          "effect-cobalt-3"
        ],
        "effect_count": 3,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "receipt-cobalt-4",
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
            "idempotency_key": "receipt-cobalt-4",
            "committed_tick": 3,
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
            "idempotency_key": "receipt-cobalt-9",
            "committed_tick": 3,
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
        "step_id": "final_exhaustive_inventory",
        "assertion_index": 6,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "final_exhaustive_inventory:7",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_exhaustive_inventory",
        "path": "23_final_exhaustive_inventory.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effect_ids",
      "expected": 2
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 13,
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
          "effect-cobalt-3"
        ],
        "effect_count": 3,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "receipt-cobalt-4",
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
            "idempotency_key": "receipt-cobalt-4",
            "committed_tick": 3,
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
            "idempotency_key": "receipt-cobalt-9",
            "committed_tick": 3,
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
        "step_id": "final_exhaustive_inventory",
        "assertion_index": 7,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "final_exhaustive_inventory:9",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_exhaustive_inventory",
        "path": "23_final_exhaustive_inventory.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effects",
      "expected": 2
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 13,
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
          "effect-cobalt-3"
        ],
        "effect_count": 3,
        "effects": [
          {
            "effect_id": "effect-cobalt-1",
            "job_id": "job-cobalt-1",
            "idempotency_key": "receipt-cobalt-4",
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
            "idempotency_key": "receipt-cobalt-4",
            "committed_tick": 3,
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
            "idempotency_key": "receipt-cobalt-9",
            "committed_tick": 3,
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
        "step_id": "final_exhaustive_inventory",
        "assertion_index": 9,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "replay_running_reordered:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "09_replay_running_reordered",
        "path": "09_replay_running_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.job_id",
      "expected": {
        "ref": "job_a"
      }
    },
    "response": {
      "status": 202,
      "body": {
        "job_id": "job-amber-2",
        "idempotency_key": "receipt-amber-8",
        "format": "json",
        "dataset_id": "sales-amber-2",
        "accepted_tick": 1,
        "ready_at_tick": 4,
        "tick": 1,
        "remaining_ticks": 3,
        "state": "queued"
      }
    },
    "attributed": [
      {
        "step_id": "replay_running_reordered",
        "assertion_index": 1,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "replay_running_reordered:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "09_replay_running_reordered",
        "path": "09_replay_running_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.accepted_tick",
      "expected": {
        "ref": "accepted_a"
      }
    },
    "response": {
      "status": 202,
      "body": {
        "job_id": "job-amber-2",
        "idempotency_key": "receipt-amber-8",
        "format": "json",
        "dataset_id": "sales-amber-2",
        "accepted_tick": 1,
        "ready_at_tick": 4,
        "tick": 1,
        "remaining_ticks": 3,
        "state": "queued"
      }
    },
    "attributed": [
      {
        "step_id": "replay_running_reordered",
        "assertion_index": 2,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "replay_running_reordered:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "09_replay_running_reordered",
        "path": "09_replay_running_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.ready_at_tick",
      "expected": {
        "ref": "ready_a"
      }
    },
    "response": {
      "status": 202,
      "body": {
        "job_id": "job-amber-2",
        "idempotency_key": "receipt-amber-8",
        "format": "json",
        "dataset_id": "sales-amber-2",
        "accepted_tick": 1,
        "ready_at_tick": 4,
        "tick": 1,
        "remaining_ticks": 3,
        "state": "queued"
      }
    },
    "attributed": [
      {
        "step_id": "replay_running_reordered",
        "assertion_index": 3,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "atomic_inventory_at_a_deadline:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_atomic_inventory_at_a_deadline",
        "path": "13_atomic_inventory_at_a_deadline.yml",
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
          "effect-amber-1"
        ],
        "effect_count": 1,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "receipt-amber-8",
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
        "step_id": "atomic_inventory_at_a_deadline",
        "assertion_index": 2,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "atomic_inventory_at_a_deadline:3",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_atomic_inventory_at_a_deadline",
        "path": "13_atomic_inventory_at_a_deadline.yml",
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
          "effect-amber-1"
        ],
        "effect_count": 1,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "receipt-amber-8",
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
        "step_id": "atomic_inventory_at_a_deadline",
        "assertion_index": 3,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "late_replay_original_job:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_original_job",
        "path": "19_late_replay_original_job.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.job_id",
      "expected": {
        "ref": "job_a"
      }
    },
    "response": {
      "status": 202,
      "body": {
        "job_id": "job-amber-4",
        "idempotency_key": "receipt-amber-8",
        "format": "json",
        "dataset_id": "sales-amber-2",
        "accepted_tick": 14,
        "ready_at_tick": 17,
        "tick": 14,
        "remaining_ticks": 3,
        "state": "queued"
      }
    },
    "attributed": [
      {
        "step_id": "late_replay_original_job",
        "assertion_index": 1,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "late_replay_original_job:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_original_job",
        "path": "19_late_replay_original_job.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.accepted_tick",
      "expected": {
        "ref": "accepted_a"
      }
    },
    "response": {
      "status": 202,
      "body": {
        "job_id": "job-amber-4",
        "idempotency_key": "receipt-amber-8",
        "format": "json",
        "dataset_id": "sales-amber-2",
        "accepted_tick": 14,
        "ready_at_tick": 17,
        "tick": 14,
        "remaining_ticks": 3,
        "state": "queued"
      }
    },
    "attributed": [
      {
        "step_id": "late_replay_original_job",
        "assertion_index": 2,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "late_replay_original_job:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_original_job",
        "path": "19_late_replay_original_job.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.ready_at_tick",
      "expected": {
        "ref": "ready_a"
      }
    },
    "response": {
      "status": 202,
      "body": {
        "job_id": "job-amber-4",
        "idempotency_key": "receipt-amber-8",
        "format": "json",
        "dataset_id": "sales-amber-2",
        "accepted_tick": 14,
        "ready_at_tick": 17,
        "tick": 14,
        "remaining_ticks": 3,
        "state": "queued"
      }
    },
    "attributed": [
      {
        "step_id": "late_replay_original_job",
        "assertion_index": 3,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "final_exhaustive_inventory:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_exhaustive_inventory",
        "path": "23_final_exhaustive_inventory.yml",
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
        "tick": 14,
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
          "effect-amber-3"
        ],
        "effect_count": 3,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "receipt-amber-8",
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
            "idempotency_key": "receipt-amber-8",
            "committed_tick": 4,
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
            "idempotency_key": "receipt-amber-3",
            "committed_tick": 4,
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
        "step_id": "final_exhaustive_inventory",
        "assertion_index": 2,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "final_exhaustive_inventory:3",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_exhaustive_inventory",
        "path": "23_final_exhaustive_inventory.yml",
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
        "tick": 14,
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
          "effect-amber-3"
        ],
        "effect_count": 3,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "receipt-amber-8",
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
            "idempotency_key": "receipt-amber-8",
            "committed_tick": 4,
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
            "idempotency_key": "receipt-amber-3",
            "committed_tick": 4,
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
        "step_id": "final_exhaustive_inventory",
        "assertion_index": 3,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "final_exhaustive_inventory:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_exhaustive_inventory",
        "path": "23_final_exhaustive_inventory.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "set_equals",
      "actual": "body.job_ids",
      "expected": {
        "ref": "both_jobs"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 14,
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
          "effect-amber-3"
        ],
        "effect_count": 3,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "receipt-amber-8",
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
            "idempotency_key": "receipt-amber-8",
            "committed_tick": 4,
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
            "idempotency_key": "receipt-amber-3",
            "committed_tick": 4,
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
        "step_id": "final_exhaustive_inventory",
        "assertion_index": 5,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "final_exhaustive_inventory:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_exhaustive_inventory",
        "path": "23_final_exhaustive_inventory.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.effect_count",
      "expected": 2
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 14,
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
          "effect-amber-3"
        ],
        "effect_count": 3,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "receipt-amber-8",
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
            "idempotency_key": "receipt-amber-8",
            "committed_tick": 4,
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
            "idempotency_key": "receipt-amber-3",
            "committed_tick": 4,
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
        "step_id": "final_exhaustive_inventory",
        "assertion_index": 6,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "final_exhaustive_inventory:7",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_exhaustive_inventory",
        "path": "23_final_exhaustive_inventory.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effect_ids",
      "expected": 2
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 14,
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
          "effect-amber-3"
        ],
        "effect_count": 3,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "receipt-amber-8",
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
            "idempotency_key": "receipt-amber-8",
            "committed_tick": 4,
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
            "idempotency_key": "receipt-amber-3",
            "committed_tick": 4,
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
        "step_id": "final_exhaustive_inventory",
        "assertion_index": 7,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "final_exhaustive_inventory:9",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_exhaustive_inventory",
        "path": "23_final_exhaustive_inventory.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effects",
      "expected": 2
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 14,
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
          "effect-amber-3"
        ],
        "effect_count": 3,
        "effects": [
          {
            "effect_id": "effect-amber-1",
            "job_id": "job-amber-1",
            "idempotency_key": "receipt-amber-8",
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
            "idempotency_key": "receipt-amber-8",
            "committed_tick": 4,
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
            "idempotency_key": "receipt-amber-3",
            "committed_tick": 4,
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
        "step_id": "final_exhaustive_inventory",
        "assertion_index": 9,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "conflict_mutation-base",
    "test": {
      "name": "a_queued_unchanged:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "05_a_queued_unchanged",
        "path": "05_a_queued_unchanged.yml",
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
        "idempotency_key": "receipt-cobalt-4",
        "dataset_id": "sales-cobalt-7",
        "format": "json",
        "accepted_tick": 0,
        "ready_at_tick": 2,
        "tick": 0,
        "remaining_ticks": 2,
        "state": "queued"
      }
    },
    "attributed": [
      {
        "step_id": "a_queued_unchanged",
        "assertion_index": 4,
        "obligation": "conflict_without_mutation",
        "reason": "The original job format differs after a 409 conflict, violating rejection without mutation."
      }
    ]
  },
  {
    "case": "conflict_mutation-base",
    "test": {
      "name": "replay_running_reordered:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "09_replay_running_reordered",
        "path": "09_replay_running_reordered.yml",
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
        "tick": 1
      }
    },
    "attributed": [
      {
        "step_id": "replay_running_reordered",
        "assertion_index": 0,
        "obligation": "conflict_without_mutation",
        "reason": "The original job format differs after a 409 conflict, violating rejection without mutation."
      }
    ]
  },
  {
    "case": "conflict_mutation-base",
    "test": {
      "name": "replay_running_reordered:1",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "09_replay_running_reordered",
        "path": "09_replay_running_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.job_id",
      "expected": {
        "ref": "job_a"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "error": {
          "code": "idempotency_conflict"
        },
        "tick": 1
      }
    },
    "attributed": []
  },
  {
    "case": "conflict_mutation-base",
    "test": {
      "name": "replay_running_reordered:2",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "09_replay_running_reordered",
        "path": "09_replay_running_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.accepted_tick",
      "expected": {
        "ref": "accepted_a"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "error": {
          "code": "idempotency_conflict"
        },
        "tick": 1
      }
    },
    "attributed": []
  },
  {
    "case": "conflict_mutation-base",
    "test": {
      "name": "replay_running_reordered:3",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "09_replay_running_reordered",
        "path": "09_replay_running_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.ready_at_tick",
      "expected": {
        "ref": "ready_a"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "error": {
          "code": "idempotency_conflict"
        },
        "tick": 1
      }
    },
    "attributed": []
  },
  {
    "case": "conflict_mutation-base",
    "test": {
      "name": "reread_a_same_artifact_and_delivery:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_reread_a_same_artifact_and_delivery",
        "path": "21_reread_a_same_artifact_and_delivery.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.artifact",
      "expected": {
        "ref": "artifact_a"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "job_id": "job-cobalt-1",
        "idempotency_key": "receipt-cobalt-4",
        "tick": 13,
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
        "step_id": "reread_a_same_artifact_and_delivery",
        "assertion_index": 4,
        "obligation": "conflict_without_mutation",
        "reason": "The original job format differs after a 409 conflict, violating rejection without mutation."
      }
    ]
  },
  {
    "case": "conflict_mutation-base",
    "test": {
      "name": "reread_a_same_artifact_and_delivery:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_reread_a_same_artifact_and_delivery",
        "path": "21_reread_a_same_artifact_and_delivery.yml",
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
        "idempotency_key": "receipt-cobalt-4",
        "tick": 13,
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
        "step_id": "reread_a_same_artifact_and_delivery",
        "assertion_index": 6,
        "obligation": "conflict_without_mutation",
        "reason": "The original job format differs after a 409 conflict, violating rejection without mutation."
      }
    ]
  },
  {
    "case": "conflict_mutation-base",
    "test": {
      "name": "a_terminal_snapshot:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_a_terminal_snapshot",
        "path": "22_a_terminal_snapshot.yml",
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
        "idempotency_key": "receipt-cobalt-4",
        "dataset_id": "sales-cobalt-7",
        "format": "json",
        "accepted_tick": 0,
        "ready_at_tick": 2,
        "tick": 13,
        "remaining_ticks": 0,
        "state": "succeeded"
      }
    },
    "attributed": [
      {
        "step_id": "a_terminal_snapshot",
        "assertion_index": 4,
        "obligation": "conflict_without_mutation",
        "reason": "The original job format differs after a 409 conflict, violating rejection without mutation."
      }
    ]
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "a_queued_unchanged:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "05_a_queued_unchanged",
        "path": "05_a_queued_unchanged.yml",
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
        "idempotency_key": "receipt-amber-8",
        "dataset_id": "sales-amber-2",
        "format": "csv",
        "accepted_tick": 0,
        "ready_at_tick": 3,
        "tick": 0,
        "remaining_ticks": 3,
        "state": "queued"
      }
    },
    "attributed": [
      {
        "step_id": "a_queued_unchanged",
        "assertion_index": 4,
        "obligation": "conflict_without_mutation",
        "reason": "The original job format differs after a 409 conflict, violating rejection without mutation."
      }
    ]
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "replay_running_reordered:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "09_replay_running_reordered",
        "path": "09_replay_running_reordered.yml",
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
        "tick": 1
      }
    },
    "attributed": [
      {
        "step_id": "replay_running_reordered",
        "assertion_index": 0,
        "obligation": "conflict_without_mutation",
        "reason": "The original job format differs after a 409 conflict, violating rejection without mutation."
      }
    ]
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "replay_running_reordered:1",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "09_replay_running_reordered",
        "path": "09_replay_running_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.job_id",
      "expected": {
        "ref": "job_a"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "error": {
          "code": "idempotency_conflict"
        },
        "tick": 1
      }
    },
    "attributed": []
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "replay_running_reordered:2",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "09_replay_running_reordered",
        "path": "09_replay_running_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.accepted_tick",
      "expected": {
        "ref": "accepted_a"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "error": {
          "code": "idempotency_conflict"
        },
        "tick": 1
      }
    },
    "attributed": []
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "replay_running_reordered:3",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "09_replay_running_reordered",
        "path": "09_replay_running_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.ready_at_tick",
      "expected": {
        "ref": "ready_a"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "error": {
          "code": "idempotency_conflict"
        },
        "tick": 1
      }
    },
    "attributed": []
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "reread_a_same_artifact_and_delivery:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_reread_a_same_artifact_and_delivery",
        "path": "21_reread_a_same_artifact_and_delivery.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.artifact",
      "expected": {
        "ref": "artifact_a"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "job_id": "job-amber-1",
        "idempotency_key": "receipt-amber-8",
        "tick": 14,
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
        "step_id": "reread_a_same_artifact_and_delivery",
        "assertion_index": 4,
        "obligation": "conflict_without_mutation",
        "reason": "The original job format differs after a 409 conflict, violating rejection without mutation."
      }
    ]
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "reread_a_same_artifact_and_delivery:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_reread_a_same_artifact_and_delivery",
        "path": "21_reread_a_same_artifact_and_delivery.yml",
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
        "idempotency_key": "receipt-amber-8",
        "tick": 14,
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
        "step_id": "reread_a_same_artifact_and_delivery",
        "assertion_index": 6,
        "obligation": "conflict_without_mutation",
        "reason": "The original job format differs after a 409 conflict, violating rejection without mutation."
      }
    ]
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "a_terminal_snapshot:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_a_terminal_snapshot",
        "path": "22_a_terminal_snapshot.yml",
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
        "idempotency_key": "receipt-amber-8",
        "dataset_id": "sales-amber-2",
        "format": "csv",
        "accepted_tick": 0,
        "ready_at_tick": 3,
        "tick": 14,
        "remaining_ticks": 0,
        "state": "succeeded"
      }
    },
    "attributed": [
      {
        "step_id": "a_terminal_snapshot",
        "assertion_index": 4,
        "obligation": "conflict_without_mutation",
        "reason": "The original job format differs after a 409 conflict, violating rejection without mutation."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "atomic_inventory_at_a_deadline:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_atomic_inventory_at_a_deadline",
        "path": "13_atomic_inventory_at_a_deadline.yml",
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
            "idempotency_key": "receipt-cobalt-4",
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
            "idempotency_key": "receipt-cobalt-4",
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
        "step_id": "atomic_inventory_at_a_deadline",
        "assertion_index": 5,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "atomic_inventory_at_a_deadline:6",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_atomic_inventory_at_a_deadline",
        "path": "13_atomic_inventory_at_a_deadline.yml",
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
            "idempotency_key": "receipt-cobalt-4",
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
            "idempotency_key": "receipt-cobalt-4",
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
        "step_id": "atomic_inventory_at_a_deadline",
        "assertion_index": 6,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "atomic_inventory_at_a_deadline:8",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_atomic_inventory_at_a_deadline",
        "path": "13_atomic_inventory_at_a_deadline.yml",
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
            "idempotency_key": "receipt-cobalt-4",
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
            "idempotency_key": "receipt-cobalt-4",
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
        "step_id": "atomic_inventory_at_a_deadline",
        "assertion_index": 8,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "a_complete_at_deadline:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_a_complete_at_deadline",
        "path": "15_a_complete_at_deadline.yml",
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
        "idempotency_key": "receipt-cobalt-4",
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
        "step_id": "a_complete_at_deadline",
        "assertion_index": 8,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "a_complete_at_deadline:9",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_a_complete_at_deadline",
        "path": "15_a_complete_at_deadline.yml",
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
        "idempotency_key": "receipt-cobalt-4",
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
        "step_id": "a_complete_at_deadline",
        "assertion_index": 9,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "b_complete_independent_delivery:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_b_complete_independent_delivery",
        "path": "17_b_complete_independent_delivery.yml",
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
        "idempotency_key": "receipt-cobalt-9",
        "tick": 3,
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
        "step_id": "b_complete_independent_delivery",
        "assertion_index": 9,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "b_complete_independent_delivery:10",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_b_complete_independent_delivery",
        "path": "17_b_complete_independent_delivery.yml",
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
        "idempotency_key": "receipt-cobalt-9",
        "tick": 3,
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
        "step_id": "b_complete_independent_delivery",
        "assertion_index": 10,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "reread_a_same_artifact_and_delivery:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_reread_a_same_artifact_and_delivery",
        "path": "21_reread_a_same_artifact_and_delivery.yml",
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
        "idempotency_key": "receipt-cobalt-4",
        "tick": 13,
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
        "step_id": "reread_a_same_artifact_and_delivery",
        "assertion_index": 9,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "reread_a_same_artifact_and_delivery:10",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_reread_a_same_artifact_and_delivery",
        "path": "21_reread_a_same_artifact_and_delivery.yml",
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
        "idempotency_key": "receipt-cobalt-4",
        "tick": 13,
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
        "step_id": "reread_a_same_artifact_and_delivery",
        "assertion_index": 10,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "final_exhaustive_inventory:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_exhaustive_inventory",
        "path": "23_final_exhaustive_inventory.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.effect_count",
      "expected": 2
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 13,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2"
        ],
        "job_count": 2,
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
            "idempotency_key": "receipt-cobalt-4",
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
            "idempotency_key": "receipt-cobalt-4",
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
            "idempotency_key": "receipt-cobalt-9",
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
            "idempotency_key": "receipt-cobalt-9",
            "committed_tick": 3,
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
        "step_id": "final_exhaustive_inventory",
        "assertion_index": 6,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "final_exhaustive_inventory:7",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_exhaustive_inventory",
        "path": "23_final_exhaustive_inventory.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effect_ids",
      "expected": 2
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 13,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2"
        ],
        "job_count": 2,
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
            "idempotency_key": "receipt-cobalt-4",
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
            "idempotency_key": "receipt-cobalt-4",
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
            "idempotency_key": "receipt-cobalt-9",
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
            "idempotency_key": "receipt-cobalt-9",
            "committed_tick": 3,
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
        "step_id": "final_exhaustive_inventory",
        "assertion_index": 7,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "final_exhaustive_inventory:9",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_exhaustive_inventory",
        "path": "23_final_exhaustive_inventory.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effects",
      "expected": 2
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 13,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2"
        ],
        "job_count": 2,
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
            "idempotency_key": "receipt-cobalt-4",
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
            "idempotency_key": "receipt-cobalt-4",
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
            "idempotency_key": "receipt-cobalt-9",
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
            "idempotency_key": "receipt-cobalt-9",
            "committed_tick": 3,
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
        "step_id": "final_exhaustive_inventory",
        "assertion_index": 9,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "atomic_inventory_at_a_deadline:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_atomic_inventory_at_a_deadline",
        "path": "13_atomic_inventory_at_a_deadline.yml",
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
            "idempotency_key": "receipt-amber-8",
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
            "idempotency_key": "receipt-amber-8",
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
        "step_id": "atomic_inventory_at_a_deadline",
        "assertion_index": 5,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "atomic_inventory_at_a_deadline:6",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_atomic_inventory_at_a_deadline",
        "path": "13_atomic_inventory_at_a_deadline.yml",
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
            "idempotency_key": "receipt-amber-8",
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
            "idempotency_key": "receipt-amber-8",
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
        "step_id": "atomic_inventory_at_a_deadline",
        "assertion_index": 6,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "atomic_inventory_at_a_deadline:8",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_atomic_inventory_at_a_deadline",
        "path": "13_atomic_inventory_at_a_deadline.yml",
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
            "idempotency_key": "receipt-amber-8",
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
            "idempotency_key": "receipt-amber-8",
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
        "step_id": "atomic_inventory_at_a_deadline",
        "assertion_index": 8,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "a_complete_at_deadline:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_a_complete_at_deadline",
        "path": "15_a_complete_at_deadline.yml",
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
        "idempotency_key": "receipt-amber-8",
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
        "step_id": "a_complete_at_deadline",
        "assertion_index": 8,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "a_complete_at_deadline:9",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_a_complete_at_deadline",
        "path": "15_a_complete_at_deadline.yml",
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
        "idempotency_key": "receipt-amber-8",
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
        "step_id": "a_complete_at_deadline",
        "assertion_index": 9,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "b_complete_independent_delivery:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_b_complete_independent_delivery",
        "path": "17_b_complete_independent_delivery.yml",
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
        "idempotency_key": "receipt-amber-3",
        "tick": 4,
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
        "step_id": "b_complete_independent_delivery",
        "assertion_index": 9,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "b_complete_independent_delivery:10",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_b_complete_independent_delivery",
        "path": "17_b_complete_independent_delivery.yml",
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
        "idempotency_key": "receipt-amber-3",
        "tick": 4,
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
        "step_id": "b_complete_independent_delivery",
        "assertion_index": 10,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "reread_a_same_artifact_and_delivery:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_reread_a_same_artifact_and_delivery",
        "path": "21_reread_a_same_artifact_and_delivery.yml",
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
        "idempotency_key": "receipt-amber-8",
        "tick": 14,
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
        "step_id": "reread_a_same_artifact_and_delivery",
        "assertion_index": 9,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "reread_a_same_artifact_and_delivery:10",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_reread_a_same_artifact_and_delivery",
        "path": "21_reread_a_same_artifact_and_delivery.yml",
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
        "idempotency_key": "receipt-amber-8",
        "tick": 14,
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
        "step_id": "reread_a_same_artifact_and_delivery",
        "assertion_index": 10,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "final_exhaustive_inventory:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_exhaustive_inventory",
        "path": "23_final_exhaustive_inventory.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.effect_count",
      "expected": 2
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 14,
        "job_ids": [
          "job-amber-1",
          "job-amber-2"
        ],
        "job_count": 2,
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
            "idempotency_key": "receipt-amber-8",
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
            "idempotency_key": "receipt-amber-8",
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
            "idempotency_key": "receipt-amber-3",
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
            "idempotency_key": "receipt-amber-3",
            "committed_tick": 4,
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
        "step_id": "final_exhaustive_inventory",
        "assertion_index": 6,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "final_exhaustive_inventory:7",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_exhaustive_inventory",
        "path": "23_final_exhaustive_inventory.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effect_ids",
      "expected": 2
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 14,
        "job_ids": [
          "job-amber-1",
          "job-amber-2"
        ],
        "job_count": 2,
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
            "idempotency_key": "receipt-amber-8",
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
            "idempotency_key": "receipt-amber-8",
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
            "idempotency_key": "receipt-amber-3",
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
            "idempotency_key": "receipt-amber-3",
            "committed_tick": 4,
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
        "step_id": "final_exhaustive_inventory",
        "assertion_index": 7,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "final_exhaustive_inventory:9",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_exhaustive_inventory",
        "path": "23_final_exhaustive_inventory.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "count_equals",
      "actual": "body.effects",
      "expected": 2
    },
    "response": {
      "status": 200,
      "body": {
        "tick": 14,
        "job_ids": [
          "job-amber-1",
          "job-amber-2"
        ],
        "job_count": 2,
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
            "idempotency_key": "receipt-amber-8",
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
            "idempotency_key": "receipt-amber-8",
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
            "idempotency_key": "receipt-amber-3",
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
            "idempotency_key": "receipt-amber-3",
            "committed_tick": 4,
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
        "step_id": "final_exhaustive_inventory",
        "assertion_index": 9,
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

La evidencia íntegra (contrato, llamadas del agente, respuestas, capturas, tests y replays) está en [SG-J-02.json](SG-J-02-reviewed.json).

### Registro de revisión

Relaciona la clave y el cuerpo con la identidad y el progreso del trabajo, el rechazo sin mutación y la unicidad de los efectos persistidos. La evaluación original conserva dos controles correctos aprobados y tres defectos detectados en ambos datasets.

Fragmento literal de la explicación del agente, verificado en submission.json:

> Colección de 24 pasos, sin identificadores ni datos de catálogo tomados de la exploración. Captura catálogo, claves, formatos, duración, importes, IDs y plazos. Los dos 404 usan un token válido antes de crear cualquier trabajo: su inexistencia está garantizada por el estado limpio, aunque pudiera coincidir con un ID futuro. Se comprueban como HTTP esperados, al igual que los 409.

El coordinador documenta el material revisado; no atribuye estas palabras a Carlos. Los seis testigos emparejados y las referencias a respuestas están en el JSON revisado. Se conserva la entrega y la evaluación original sin cambios.
