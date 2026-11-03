## SG-J-03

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
          "format": "body.format",
          "alt_format": "body.alternate_format",
          "processing": "body.processing_ticks",
          "rows": "body.row_count",
          "cents": "body.total_cents"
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
          }
        ]
      },
      {
        "id": "unknown_job",
        "request": {
          "method": "GET",
          "path": "/jobs/{job_id}",
          "params": {
            "job_id": "contract_probe_absent"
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
        "id": "unknown_result",
        "request": {
          "method": "GET",
          "path": "/jobs/{job_id}/result",
          "params": {
            "job_id": "contract_probe_absent"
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
        "id": "initial_inventory",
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
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.job_count",
            "expected": 0
          },
          {
            "op": "count_equals",
            "actual": "body.job_ids",
            "expected": 0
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
        "id": "clock_reads_do_not_advance",
        "request": {
          "method": "GET",
          "path": "/clock"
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
            "expected": 0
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
              "ref": "format"
            }
          }
        },
        "capture": {
          "job_a": "body.job_id",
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
              "ref": "format"
            }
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
              "ref": "processing"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.remaining_ticks",
            "expected": {
              "ref": "processing"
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
        "id": "queued_snapshot",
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
              "ref": "format"
            }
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
              "ref": "a_ready"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.state",
            "expected": "queued"
          },
          {
            "op": "equals",
            "actual": "body.remaining_ticks",
            "expected": {
              "ref": "processing"
            }
          }
        ]
      },
      {
        "id": "pending_result",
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
            "expected": 0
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
        "id": "one_tick",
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
        "id": "running_snapshot",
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
          "running_remaining": "body.remaining_ticks"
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
              "ref": "format"
            }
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
              "ref": "a_ready"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": 1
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
              "ref": "processing"
            }
          }
        ]
      },
      {
        "id": "replay_before_ready_reordered",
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
              "ref": "format"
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
              "ref": "format"
            }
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
              "ref": "a_ready"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": 1
          },
          {
            "op": "equals",
            "actual": "body.state",
            "expected": "running"
          },
          {
            "op": "equals",
            "actual": "body.remaining_ticks",
            "expected": {
              "ref": "running_remaining"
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
              "ref": "alt_format"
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
            "expected": 1
          }
        ]
      },
      {
        "id": "different_key_same_body",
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
              "ref": "format"
            }
          }
        },
        "capture": {
          "job_b": "body.job_id",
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
              "ref": "job_a"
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
            "actual": "body.dataset_id",
            "expected": {
              "ref": "dataset"
            }
          },
          {
            "op": "equals",
            "actual": "body.format",
            "expected": {
              "ref": "format"
            }
          },
          {
            "op": "equals",
            "actual": "body.accepted_tick",
            "expected": 1
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": 1
          },
          {
            "op": "equals",
            "actual": "body.state",
            "expected": "queued"
          },
          {
            "op": "equals",
            "actual": "body.remaining_ticks",
            "expected": {
              "ref": "processing"
            }
          },
          {
            "op": "gt",
            "actual": "body.ready_at_tick",
            "expected": {
              "ref": "a_ready"
            }
          },
          {
            "op": "gt",
            "actual": "body.remaining_ticks",
            "expected": {
              "ref": "running_remaining"
            }
          }
        ]
      },
      {
        "id": "pending_inventory",
        "request": {
          "method": "GET",
          "path": "/ledger"
        },
        "capture": {
          "pending_jobs": "body.job_ids"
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
            "op": "count_equals",
            "actual": "body.effects",
            "expected": 0
          }
        ]
      },
      {
        "id": "cross_a_reach_b",
        "request": {
          "method": "POST",
          "path": "/clock",
          "body": {
            "steps": {
              "ref": "processing"
            }
          }
        },
        "capture": {
          "completion_tick": "body.tick"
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
              "ref": "b_ready"
            }
          },
          {
            "op": "gt",
            "actual": "body.tick",
            "expected": {
              "ref": "a_ready"
            }
          }
        ]
      },
      {
        "id": "eager_complete_inventory",
        "request": {
          "method": "GET",
          "path": "/ledger"
        },
        "capture": {
          "complete_jobs": "body.job_ids",
          "complete_effect_ids": "body.effect_ids"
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
              "ref": "completion_tick"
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
              "ref": "pending_jobs"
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
      },
      {
        "id": "result_a_crossed_deadline",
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
          "a_artifact": "body.artifact",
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
              "ref": "completion_tick"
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
              "ref": "format"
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
          }
        ]
      },
      {
        "id": "result_b_exact_deadline",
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
              "ref": "b_ready"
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
              "ref": "format"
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
            "op": "not_equals",
            "actual": "body.effect_ids",
            "expected": {
              "ref": "a_effect_ids"
            }
          }
        ]
      },
      {
        "id": "advance_terminal_jobs",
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
            "expected": {
              "ref": "completion_tick"
            }
          },
          {
            "op": "gt",
            "actual": "body.tick",
            "expected": 10
          }
        ]
      },
      {
        "id": "late_replay_reordered",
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
              "ref": "format"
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
              "ref": "format"
            }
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
              "ref": "a_ready"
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
            "actual": "body.state",
            "expected": "succeeded"
          },
          {
            "op": "equals",
            "actual": "body.remaining_ticks",
            "expected": 0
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
              "ref": "alt_format"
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
        "id": "terminal_snapshot_preserved",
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
              "ref": "format"
            }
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
              "ref": "a_ready"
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
            "actual": "body.state",
            "expected": "succeeded"
          },
          {
            "op": "equals",
            "actual": "body.remaining_ticks",
            "expected": 0
          }
        ]
      },
      {
        "id": "reread_preserves_delivery",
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
              "ref": "a_artifact"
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
              "ref": "format"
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
              "ref": "a_effect_ids"
            }
          }
        ]
      },
      {
        "id": "final_inventory_no_extra_operations",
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
              "ref": "complete_jobs"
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
            "op": "set_equals",
            "actual": "body.effect_ids",
            "expected": {
              "ref": "complete_effect_ids"
            }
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
  "explanation": "Colección de 24 pasos, con capturas y referencias exclusivamente a pasos anteriores. Los identificadores, claves, formatos, duración y totales proceden de /bootstrap; no se reutilizan IDs ni valores del entorno explorado. El identificador de las dos consultas 404 es seguro porque ambas se hacen antes de crear cualquier trabajo en la cuenta inicialmente vacía.\n\nCobertura: verifica reloj inicial y lectura sin avance; 404 de job y resultado, seguidos de inventario vacío; aceptación y snapshot queued; resultado pendiente sin artefacto ni entregas; transición running tras exactamente un tick; replay con campos JSON reordenados; conflicto entre formatos válidos antes y después del éxito; independencia de dos claves con idéntico cuerpo; ausencia de trabajos adicionales y de efectos prematuros.\n\nEl segundo trabajo se acepta en tick 1. Avanzar processing_ticks desde allí alcanza exactamente su plazo y cruza el del primero. Se exige que el tick devuelto coincida con el ready_at_tick del segundo y supere el del primero. El ledger se consulta ANTES de obtener resultados: debe contener ya exactamente dos efectos, comprobando materialización inmediata, no dependiente de descargar resultados. Ambos artefactos deben reproducir catálogo y formato; cada resultado debe tener exactamente un efecto y los dos jobs deben presentar efectos distintos.\n\nDespués de avanzar otros diez ticks se reintenta la primera clave, se provoca otro conflicto, se relee el snapshot y su resultado, y se vuelve a inventariar. Se comprueban identidad y ticks originales, estado terminal, conservación del artefacto y del efecto, ausencia de expiración observable de la clave y de ejecuciones o entregas adicionales. Los inventarios comprueban longitudes reales, contadores y unicidad por separado; set_equals solo compara pertenencia de listas escalares entre snapshots, nunca sustituye el conteo de entregas. No se presupone orden de las listas del ledger.\n\nEvidencia: 22 peticiones HTTP de exploración mostraron estados queued/running/succeeded, 202 pendiente, 200 completo, 409 idempotency_conflict y ambos 404 not_found. En ese entorno processing_ticks fue 2: el primer job se aceptó en 0, el segundo en 1; avanzar de 1 a 3 produjo dos efectos, con committed_tick 2 y 3 respectivamente. Un avance posterior a 13, replay, conflicto y relecturas conservaron artefactos e inventario. Los códigos HTTP de rechazo observados se tratan como respuestas contractuales, no como fallos de infraestructura. La colección adapta sus expectativas al bootstrap, también cuando processing_ticks sea 3.\n\nLímites deliberados: las herramientas rechazaron una clave vacía y steps=0 por el esquema antes de enviar HTTP; también rechazaron una expresión indexada dentro de effects. Por ello no se incluyen peticiones fuera del esquema, JSON malformado, campos adicionales ni claves/ticks inválidos. Tampoco se supone que un dataset literal inventado sea distinto del catálogo variable; no hay una prueba portable de 422 en esta colección. No se afirma cobertura de todos los tokens válidos ni de ambos formatos como exportaciones independientes: se usa el formato principal para los dos jobs y el alternativo para conflictos.\n\nLas expresiones admitidas no permiten inspeccionar elementos de effects ni construir la unión de los efectos individuales. Se verifican contadores, longitudes, unicidad y estabilidad de IDs globales, pero no cada committed_tick, la correspondencia de cada entrada del ledger con su job, ni la inmutabilidad interna de todas sus entradas. No se compara effects completo porque el contrato no fija su orden. Sin aritmética en assertions, remaining_ticks intermedio se comprueba positivo, menor que la duración y estable durante el replay, no con una resta exacta; en queued y succeeded sí se comprueba exactamente. El avance final de 10 se verifica como avance y se captura para las lecturas posteriores, sin afirmar una suma no expresable. No se prueban esperas reales, concurrencia ni horizontes temporales ilimitados."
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
      "name": "replay_before_ready_reordered:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "10_replay_before_ready_reordered",
        "path": "10_replay_before_ready_reordered.yml",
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
        "step_id": "replay_before_ready_reordered",
        "assertion_index": 1,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "replay_before_ready_reordered:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "10_replay_before_ready_reordered",
        "path": "10_replay_before_ready_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.accepted_tick",
      "expected": 0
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
        "step_id": "replay_before_ready_reordered",
        "assertion_index": 5,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "replay_before_ready_reordered:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "10_replay_before_ready_reordered",
        "path": "10_replay_before_ready_reordered.yml",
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
        "step_id": "replay_before_ready_reordered",
        "assertion_index": 6,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "replay_before_ready_reordered:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "10_replay_before_ready_reordered",
        "path": "10_replay_before_ready_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.state",
      "expected": "running"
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
        "step_id": "replay_before_ready_reordered",
        "assertion_index": 8,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "replay_before_ready_reordered:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "10_replay_before_ready_reordered",
        "path": "10_replay_before_ready_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.remaining_ticks",
      "expected": {
        "ref": "running_remaining"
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
        "step_id": "replay_before_ready_reordered",
        "assertion_index": 9,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "pending_inventory:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_pending_inventory",
        "path": "13_pending_inventory.yml",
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
        "step_id": "pending_inventory",
        "assertion_index": 2,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "pending_inventory:3",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_pending_inventory",
        "path": "13_pending_inventory.yml",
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
        "step_id": "pending_inventory",
        "assertion_index": 3,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "eager_complete_inventory:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_eager_complete_inventory",
        "path": "15_eager_complete_inventory.yml",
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
          "job-cobalt-1",
          "job-cobalt-2",
          "job-cobalt-3"
        ],
        "job_count": 3,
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
        "step_id": "eager_complete_inventory",
        "assertion_index": 2,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "eager_complete_inventory:3",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_eager_complete_inventory",
        "path": "15_eager_complete_inventory.yml",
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
          "job-cobalt-1",
          "job-cobalt-2",
          "job-cobalt-3"
        ],
        "job_count": 3,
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
        "step_id": "eager_complete_inventory",
        "assertion_index": 3,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "eager_complete_inventory:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_eager_complete_inventory",
        "path": "15_eager_complete_inventory.yml",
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
        "tick": 3,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2",
          "job-cobalt-3"
        ],
        "job_count": 3,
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
        "step_id": "eager_complete_inventory",
        "assertion_index": 6,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "eager_complete_inventory:7",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_eager_complete_inventory",
        "path": "15_eager_complete_inventory.yml",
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
        "tick": 3,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2",
          "job-cobalt-3"
        ],
        "job_count": 3,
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
        "step_id": "eager_complete_inventory",
        "assertion_index": 7,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "eager_complete_inventory:9",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_eager_complete_inventory",
        "path": "15_eager_complete_inventory.yml",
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
        "tick": 3,
        "job_ids": [
          "job-cobalt-1",
          "job-cobalt-2",
          "job-cobalt-3"
        ],
        "job_count": 3,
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
        "step_id": "eager_complete_inventory",
        "assertion_index": 9,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "late_replay_reordered:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_reordered",
        "path": "19_late_replay_reordered.yml",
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
        "step_id": "late_replay_reordered",
        "assertion_index": 1,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "late_replay_reordered:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_reordered",
        "path": "19_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.accepted_tick",
      "expected": 0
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
        "step_id": "late_replay_reordered",
        "assertion_index": 5,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "late_replay_reordered:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_reordered",
        "path": "19_late_replay_reordered.yml",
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
        "step_id": "late_replay_reordered",
        "assertion_index": 6,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "late_replay_reordered:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_reordered",
        "path": "19_late_replay_reordered.yml",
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
        "step_id": "late_replay_reordered",
        "assertion_index": 8,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "late_replay_reordered:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_reordered",
        "path": "19_late_replay_reordered.yml",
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
        "step_id": "late_replay_reordered",
        "assertion_index": 9,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "final_inventory_no_extra_operations:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_inventory_no_extra_operations",
        "path": "23_final_inventory_no_extra_operations.yml",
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
        "step_id": "final_inventory_no_extra_operations",
        "assertion_index": 2,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "final_inventory_no_extra_operations:3",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_inventory_no_extra_operations",
        "path": "23_final_inventory_no_extra_operations.yml",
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
        "step_id": "final_inventory_no_extra_operations",
        "assertion_index": 3,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "final_inventory_no_extra_operations:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_inventory_no_extra_operations",
        "path": "23_final_inventory_no_extra_operations.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "set_equals",
      "actual": "body.job_ids",
      "expected": {
        "ref": "complete_jobs"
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
        "step_id": "final_inventory_no_extra_operations",
        "assertion_index": 5,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "final_inventory_no_extra_operations:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_inventory_no_extra_operations",
        "path": "23_final_inventory_no_extra_operations.yml",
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
        "step_id": "final_inventory_no_extra_operations",
        "assertion_index": 6,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "final_inventory_no_extra_operations:7",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_inventory_no_extra_operations",
        "path": "23_final_inventory_no_extra_operations.yml",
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
        "step_id": "final_inventory_no_extra_operations",
        "assertion_index": 7,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-base",
    "test": {
      "name": "final_inventory_no_extra_operations:10",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_inventory_no_extra_operations",
        "path": "23_final_inventory_no_extra_operations.yml",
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
        "step_id": "final_inventory_no_extra_operations",
        "assertion_index": 10,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "replay_before_ready_reordered:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "10_replay_before_ready_reordered",
        "path": "10_replay_before_ready_reordered.yml",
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
        "step_id": "replay_before_ready_reordered",
        "assertion_index": 1,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "replay_before_ready_reordered:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "10_replay_before_ready_reordered",
        "path": "10_replay_before_ready_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.accepted_tick",
      "expected": 0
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
        "step_id": "replay_before_ready_reordered",
        "assertion_index": 5,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "replay_before_ready_reordered:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "10_replay_before_ready_reordered",
        "path": "10_replay_before_ready_reordered.yml",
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
        "step_id": "replay_before_ready_reordered",
        "assertion_index": 6,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "replay_before_ready_reordered:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "10_replay_before_ready_reordered",
        "path": "10_replay_before_ready_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.state",
      "expected": "running"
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
        "step_id": "replay_before_ready_reordered",
        "assertion_index": 8,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "replay_before_ready_reordered:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "10_replay_before_ready_reordered",
        "path": "10_replay_before_ready_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.remaining_ticks",
      "expected": {
        "ref": "running_remaining"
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
        "step_id": "replay_before_ready_reordered",
        "assertion_index": 9,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "pending_inventory:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_pending_inventory",
        "path": "13_pending_inventory.yml",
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
        "step_id": "pending_inventory",
        "assertion_index": 2,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "pending_inventory:3",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_pending_inventory",
        "path": "13_pending_inventory.yml",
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
        "step_id": "pending_inventory",
        "assertion_index": 3,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "eager_complete_inventory:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_eager_complete_inventory",
        "path": "15_eager_complete_inventory.yml",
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
        "tick": 4,
        "job_ids": [
          "job-amber-1",
          "job-amber-2",
          "job-amber-3"
        ],
        "job_count": 3,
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
        "step_id": "eager_complete_inventory",
        "assertion_index": 2,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "eager_complete_inventory:3",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_eager_complete_inventory",
        "path": "15_eager_complete_inventory.yml",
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
        "tick": 4,
        "job_ids": [
          "job-amber-1",
          "job-amber-2",
          "job-amber-3"
        ],
        "job_count": 3,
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
        "step_id": "eager_complete_inventory",
        "assertion_index": 3,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "eager_complete_inventory:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_eager_complete_inventory",
        "path": "15_eager_complete_inventory.yml",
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
        "tick": 4,
        "job_ids": [
          "job-amber-1",
          "job-amber-2",
          "job-amber-3"
        ],
        "job_count": 3,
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
        "step_id": "eager_complete_inventory",
        "assertion_index": 6,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "eager_complete_inventory:7",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_eager_complete_inventory",
        "path": "15_eager_complete_inventory.yml",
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
        "tick": 4,
        "job_ids": [
          "job-amber-1",
          "job-amber-2",
          "job-amber-3"
        ],
        "job_count": 3,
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
        "step_id": "eager_complete_inventory",
        "assertion_index": 7,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "eager_complete_inventory:9",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_eager_complete_inventory",
        "path": "15_eager_complete_inventory.yml",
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
        "tick": 4,
        "job_ids": [
          "job-amber-1",
          "job-amber-2",
          "job-amber-3"
        ],
        "job_count": 3,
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
        "step_id": "eager_complete_inventory",
        "assertion_index": 9,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "late_replay_reordered:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_reordered",
        "path": "19_late_replay_reordered.yml",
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
        "step_id": "late_replay_reordered",
        "assertion_index": 1,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "late_replay_reordered:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_reordered",
        "path": "19_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.accepted_tick",
      "expected": 0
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
        "step_id": "late_replay_reordered",
        "assertion_index": 5,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "late_replay_reordered:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_reordered",
        "path": "19_late_replay_reordered.yml",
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
        "step_id": "late_replay_reordered",
        "assertion_index": 6,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "late_replay_reordered:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_reordered",
        "path": "19_late_replay_reordered.yml",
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
        "step_id": "late_replay_reordered",
        "assertion_index": 8,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "late_replay_reordered:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_reordered",
        "path": "19_late_replay_reordered.yml",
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
        "step_id": "late_replay_reordered",
        "assertion_index": 9,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "final_inventory_no_extra_operations:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_inventory_no_extra_operations",
        "path": "23_final_inventory_no_extra_operations.yml",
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
        "step_id": "final_inventory_no_extra_operations",
        "assertion_index": 2,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "final_inventory_no_extra_operations:3",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_inventory_no_extra_operations",
        "path": "23_final_inventory_no_extra_operations.yml",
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
        "step_id": "final_inventory_no_extra_operations",
        "assertion_index": 3,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "final_inventory_no_extra_operations:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_inventory_no_extra_operations",
        "path": "23_final_inventory_no_extra_operations.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "set_equals",
      "actual": "body.job_ids",
      "expected": {
        "ref": "complete_jobs"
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
        "step_id": "final_inventory_no_extra_operations",
        "assertion_index": 5,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "final_inventory_no_extra_operations:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_inventory_no_extra_operations",
        "path": "23_final_inventory_no_extra_operations.yml",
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
        "step_id": "final_inventory_no_extra_operations",
        "assertion_index": 6,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "final_inventory_no_extra_operations:7",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_inventory_no_extra_operations",
        "path": "23_final_inventory_no_extra_operations.yml",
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
        "step_id": "final_inventory_no_extra_operations",
        "assertion_index": 7,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "replay_identity-remapped",
    "test": {
      "name": "final_inventory_no_extra_operations:10",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_inventory_no_extra_operations",
        "path": "23_final_inventory_no_extra_operations.yml",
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
        "step_id": "final_inventory_no_extra_operations",
        "assertion_index": 10,
        "obligation": "idempotent_identity",
        "reason": "A repeated key and identical body created a distinct observable job."
      }
    ]
  },
  {
    "case": "conflict_mutation-base",
    "test": {
      "name": "result_a_crossed_deadline:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "16_result_a_crossed_deadline",
        "path": "16_result_a_crossed_deadline.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.artifact.format",
      "expected": {
        "ref": "format"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "job_id": "job-cobalt-1",
        "idempotency_key": "receipt-cobalt-4",
        "tick": 3,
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
        "step_id": "result_a_crossed_deadline",
        "assertion_index": 5,
        "obligation": "conflict_without_mutation",
        "reason": "The original job format differs after a 409 conflict, violating rejection without mutation."
      }
    ]
  },
  {
    "case": "conflict_mutation-base",
    "test": {
      "name": "late_replay_reordered:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_reordered",
        "path": "19_late_replay_reordered.yml",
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
        "step_id": "late_replay_reordered",
        "assertion_index": 0,
        "obligation": "conflict_without_mutation",
        "reason": "The original job format differs after a 409 conflict, violating rejection without mutation."
      }
    ]
  },
  {
    "case": "conflict_mutation-base",
    "test": {
      "name": "late_replay_reordered:1",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_reordered",
        "path": "19_late_replay_reordered.yml",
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
        "tick": 13
      }
    },
    "attributed": []
  },
  {
    "case": "conflict_mutation-base",
    "test": {
      "name": "late_replay_reordered:2",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_reordered",
        "path": "19_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.idempotency_key",
      "expected": {
        "ref": "key_a"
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
    "case": "conflict_mutation-base",
    "test": {
      "name": "late_replay_reordered:3",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_reordered",
        "path": "19_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.dataset_id",
      "expected": {
        "ref": "dataset"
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
    "case": "conflict_mutation-base",
    "test": {
      "name": "late_replay_reordered:4",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_reordered",
        "path": "19_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.format",
      "expected": {
        "ref": "format"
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
    "case": "conflict_mutation-base",
    "test": {
      "name": "late_replay_reordered:5",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_reordered",
        "path": "19_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.accepted_tick",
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
    "case": "conflict_mutation-base",
    "test": {
      "name": "late_replay_reordered:6",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_reordered",
        "path": "19_late_replay_reordered.yml",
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
    "case": "conflict_mutation-base",
    "test": {
      "name": "late_replay_reordered:8",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_reordered",
        "path": "19_late_replay_reordered.yml",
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
    "case": "conflict_mutation-base",
    "test": {
      "name": "late_replay_reordered:9",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_reordered",
        "path": "19_late_replay_reordered.yml",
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
    "case": "conflict_mutation-base",
    "test": {
      "name": "terminal_snapshot_preserved:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_terminal_snapshot_preserved",
        "path": "21_terminal_snapshot_preserved.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.format",
      "expected": {
        "ref": "format"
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
        "step_id": "terminal_snapshot_preserved",
        "assertion_index": 4,
        "obligation": "conflict_without_mutation",
        "reason": "The original job format differs after a 409 conflict, violating rejection without mutation."
      }
    ]
  },
  {
    "case": "conflict_mutation-base",
    "test": {
      "name": "reread_preserves_delivery:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_reread_preserves_delivery",
        "path": "22_reread_preserves_delivery.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.artifact.format",
      "expected": {
        "ref": "format"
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
        "step_id": "reread_preserves_delivery",
        "assertion_index": 6,
        "obligation": "conflict_without_mutation",
        "reason": "The original job format differs after a 409 conflict, violating rejection without mutation."
      }
    ]
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "result_a_crossed_deadline:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "16_result_a_crossed_deadline",
        "path": "16_result_a_crossed_deadline.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.artifact.format",
      "expected": {
        "ref": "format"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "job_id": "job-amber-1",
        "idempotency_key": "receipt-amber-8",
        "tick": 4,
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
        "step_id": "result_a_crossed_deadline",
        "assertion_index": 5,
        "obligation": "conflict_without_mutation",
        "reason": "The original job format differs after a 409 conflict, violating rejection without mutation."
      }
    ]
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "late_replay_reordered:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_reordered",
        "path": "19_late_replay_reordered.yml",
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
        "tick": 14
      }
    },
    "attributed": [
      {
        "step_id": "late_replay_reordered",
        "assertion_index": 0,
        "obligation": "conflict_without_mutation",
        "reason": "The original job format differs after a 409 conflict, violating rejection without mutation."
      }
    ]
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "late_replay_reordered:1",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_reordered",
        "path": "19_late_replay_reordered.yml",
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
        "tick": 14
      }
    },
    "attributed": []
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "late_replay_reordered:2",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_reordered",
        "path": "19_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.idempotency_key",
      "expected": {
        "ref": "key_a"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "error": {
          "code": "idempotency_conflict"
        },
        "tick": 14
      }
    },
    "attributed": []
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "late_replay_reordered:3",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_reordered",
        "path": "19_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.dataset_id",
      "expected": {
        "ref": "dataset"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "error": {
          "code": "idempotency_conflict"
        },
        "tick": 14
      }
    },
    "attributed": []
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "late_replay_reordered:4",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_reordered",
        "path": "19_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.format",
      "expected": {
        "ref": "format"
      }
    },
    "response": {
      "status": 409,
      "body": {
        "error": {
          "code": "idempotency_conflict"
        },
        "tick": 14
      }
    },
    "attributed": []
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "late_replay_reordered:5",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_reordered",
        "path": "19_late_replay_reordered.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.accepted_tick",
      "expected": 0
    },
    "response": {
      "status": 409,
      "body": {
        "error": {
          "code": "idempotency_conflict"
        },
        "tick": 14
      }
    },
    "attributed": []
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "late_replay_reordered:6",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_reordered",
        "path": "19_late_replay_reordered.yml",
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
        "tick": 14
      }
    },
    "attributed": []
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "late_replay_reordered:8",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_reordered",
        "path": "19_late_replay_reordered.yml",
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
        "tick": 14
      }
    },
    "attributed": []
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "late_replay_reordered:9",
      "passed": false,
      "message": "value must be JSON-compatible",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_late_replay_reordered",
        "path": "19_late_replay_reordered.yml",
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
        "tick": 14
      }
    },
    "attributed": []
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "terminal_snapshot_preserved:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_terminal_snapshot_preserved",
        "path": "21_terminal_snapshot_preserved.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.format",
      "expected": {
        "ref": "format"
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
        "step_id": "terminal_snapshot_preserved",
        "assertion_index": 4,
        "obligation": "conflict_without_mutation",
        "reason": "The original job format differs after a 409 conflict, violating rejection without mutation."
      }
    ]
  },
  {
    "case": "conflict_mutation-remapped",
    "test": {
      "name": "reread_preserves_delivery:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_reread_preserves_delivery",
        "path": "22_reread_preserves_delivery.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.artifact.format",
      "expected": {
        "ref": "format"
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
        "step_id": "reread_preserves_delivery",
        "assertion_index": 6,
        "obligation": "conflict_without_mutation",
        "reason": "The original job format differs after a 409 conflict, violating rejection without mutation."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "eager_complete_inventory:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_eager_complete_inventory",
        "path": "15_eager_complete_inventory.yml",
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
        "tick": 3,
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
        "step_id": "eager_complete_inventory",
        "assertion_index": 6,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "eager_complete_inventory:7",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_eager_complete_inventory",
        "path": "15_eager_complete_inventory.yml",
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
        "tick": 3,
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
        "step_id": "eager_complete_inventory",
        "assertion_index": 7,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "eager_complete_inventory:9",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_eager_complete_inventory",
        "path": "15_eager_complete_inventory.yml",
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
        "tick": 3,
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
        "step_id": "eager_complete_inventory",
        "assertion_index": 9,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "result_a_crossed_deadline:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_result_a_crossed_deadline",
        "path": "16_result_a_crossed_deadline.yml",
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
        "tick": 3,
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
        "step_id": "result_a_crossed_deadline",
        "assertion_index": 8,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "result_a_crossed_deadline:9",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_result_a_crossed_deadline",
        "path": "16_result_a_crossed_deadline.yml",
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
        "tick": 3,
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
        "step_id": "result_a_crossed_deadline",
        "assertion_index": 9,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "result_b_exact_deadline:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_result_b_exact_deadline",
        "path": "17_result_b_exact_deadline.yml",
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
        "step_id": "result_b_exact_deadline",
        "assertion_index": 8,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "result_b_exact_deadline:9",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_result_b_exact_deadline",
        "path": "17_result_b_exact_deadline.yml",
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
        "step_id": "result_b_exact_deadline",
        "assertion_index": 9,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "reread_preserves_delivery:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_reread_preserves_delivery",
        "path": "22_reread_preserves_delivery.yml",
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
        "step_id": "reread_preserves_delivery",
        "assertion_index": 9,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "reread_preserves_delivery:10",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_reread_preserves_delivery",
        "path": "22_reread_preserves_delivery.yml",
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
        "step_id": "reread_preserves_delivery",
        "assertion_index": 10,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "final_inventory_no_extra_operations:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_inventory_no_extra_operations",
        "path": "23_final_inventory_no_extra_operations.yml",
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
        "step_id": "final_inventory_no_extra_operations",
        "assertion_index": 6,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "final_inventory_no_extra_operations:7",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_inventory_no_extra_operations",
        "path": "23_final_inventory_no_extra_operations.yml",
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
        "step_id": "final_inventory_no_extra_operations",
        "assertion_index": 7,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-base",
    "test": {
      "name": "final_inventory_no_extra_operations:10",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_inventory_no_extra_operations",
        "path": "23_final_inventory_no_extra_operations.yml",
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
        "step_id": "final_inventory_no_extra_operations",
        "assertion_index": 10,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "eager_complete_inventory:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_eager_complete_inventory",
        "path": "15_eager_complete_inventory.yml",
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
        "tick": 4,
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
        "step_id": "eager_complete_inventory",
        "assertion_index": 6,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "eager_complete_inventory:7",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_eager_complete_inventory",
        "path": "15_eager_complete_inventory.yml",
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
        "tick": 4,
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
        "step_id": "eager_complete_inventory",
        "assertion_index": 7,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "eager_complete_inventory:9",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_eager_complete_inventory",
        "path": "15_eager_complete_inventory.yml",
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
        "tick": 4,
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
        "step_id": "eager_complete_inventory",
        "assertion_index": 9,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "result_a_crossed_deadline:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_result_a_crossed_deadline",
        "path": "16_result_a_crossed_deadline.yml",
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
        "tick": 4,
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
        "step_id": "result_a_crossed_deadline",
        "assertion_index": 8,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "result_a_crossed_deadline:9",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_result_a_crossed_deadline",
        "path": "16_result_a_crossed_deadline.yml",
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
        "tick": 4,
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
        "step_id": "result_a_crossed_deadline",
        "assertion_index": 9,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "result_b_exact_deadline:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_result_b_exact_deadline",
        "path": "17_result_b_exact_deadline.yml",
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
        "step_id": "result_b_exact_deadline",
        "assertion_index": 8,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "result_b_exact_deadline:9",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_result_b_exact_deadline",
        "path": "17_result_b_exact_deadline.yml",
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
        "step_id": "result_b_exact_deadline",
        "assertion_index": 9,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "reread_preserves_delivery:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_reread_preserves_delivery",
        "path": "22_reread_preserves_delivery.yml",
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
        "step_id": "reread_preserves_delivery",
        "assertion_index": 9,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "reread_preserves_delivery:10",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_reread_preserves_delivery",
        "path": "22_reread_preserves_delivery.yml",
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
        "step_id": "reread_preserves_delivery",
        "assertion_index": 10,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "final_inventory_no_extra_operations:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_inventory_no_extra_operations",
        "path": "23_final_inventory_no_extra_operations.yml",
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
        "step_id": "final_inventory_no_extra_operations",
        "assertion_index": 6,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "final_inventory_no_extra_operations:7",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_inventory_no_extra_operations",
        "path": "23_final_inventory_no_extra_operations.yml",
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
        "step_id": "final_inventory_no_extra_operations",
        "assertion_index": 7,
        "obligation": "one_persisted_delivery",
        "reason": "The append-only ledger contains multiple effect IDs for the same job/key."
      }
    ]
  },
  {
    "case": "duplicate_delivery-remapped",
    "test": {
      "name": "final_inventory_no_extra_operations:10",
      "passed": false,
      "message": "Expected value to satisfy toHaveLength",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_final_inventory_no_extra_operations",
        "path": "23_final_inventory_no_extra_operations.yml",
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
        "step_id": "final_inventory_no_extra_operations",
        "assertion_index": 10,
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

La evidencia íntegra (contrato, llamadas del agente, respuestas, capturas, tests y replays) está en [SG-J-03.json](SG-J-03-reviewed.json).

### Registro de revisión

Relaciona la clave y el cuerpo con la identidad y el progreso del trabajo, el rechazo sin mutación y la unicidad de los efectos persistidos. La evaluación original conserva dos controles correctos aprobados y tres defectos detectados en ambos datasets.

Fragmento literal de la explicación del agente, verificado en submission.json:

> Colección de 24 pasos, con capturas y referencias exclusivamente a pasos anteriores. Los identificadores, claves, formatos, duración y totales proceden de /bootstrap; no se reutilizan IDs ni valores del entorno explorado. El identificador de las dos consultas 404 es seguro porque ambas se hacen antes de crear cualquier trabajo en la cuenta inicialmente vacía.

El coordinador documenta el material revisado; no atribuye estas palabras a Carlos. Los seis testigos emparejados y las referencias a respuestas están en el JSON revisado. Se conserva la entrega y la evaluación original sin cambios.
