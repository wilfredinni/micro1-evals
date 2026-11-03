## SG-AC-02

Revisión humana: **completada por Carlos, no ciega**, sin puntuación numérica asignada.

### Entrega original completa

```json
{
  "collection": {
    "version": 1,
    "steps": [
      {
        "id": "fixture",
        "request": {
          "method": "GET",
          "path": "/fixture"
        },
        "capture": {
          "owner_token": "body.owner_token",
          "other_token": "body.other_token",
          "owner_id": "body.owner_id",
          "document_a_id": "body.document_a_id",
          "document_b_id": "body.document_b_id",
          "document_a_value": "body.document_a_value",
          "document_b_value": "body.document_b_value",
          "replacement_value": "body.replacement_value",
          "max_age_ticks": "body.max_age_ticks",
          "version_a": "body.version_a",
          "version_b": "body.version_b"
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
        "id": "initial_clock",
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
        "id": "advance_to_nonzero_epoch",
        "request": {
          "method": "POST",
          "path": "/clock",
          "body": {
            "ticks": {
              "ref": "max_age_ticks"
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
              "ref": "max_age_ticks"
            }
          }
        ]
      },
      {
        "id": "deny_cold_cache_a",
        "request": {
          "method": "GET",
          "path": "/cache/{document_id}",
          "params": {
            "document_id": {
              "ref": "document_a_id"
            }
          },
          "headers": {
            "X-Principal": {
              "ref": "other_token"
            }
          }
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 403
          },
          {
            "op": "equals",
            "actual": "body.error.code",
            "expected": "forbidden"
          }
        ]
      },
      {
        "id": "cache_a_initial_miss",
        "request": {
          "method": "GET",
          "path": "/cache/{document_id}",
          "params": {
            "document_id": {
              "ref": "document_a_id"
            }
          },
          "headers": {
            "X-Principal": {
              "ref": "owner_token"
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
            "actual": "body.document.id",
            "expected": {
              "ref": "document_a_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.owner_id",
            "expected": {
              "ref": "owner_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.value",
            "expected": {
              "ref": "document_a_value"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.version",
            "expected": {
              "ref": "version_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "max_age_ticks"
            }
          },
          {
            "op": "equals",
            "actual": "body.cached_at",
            "expected": {
              "ref": "max_age_ticks"
            }
          },
          {
            "op": "equals",
            "actual": "body.age_ticks",
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.max_age_ticks",
            "expected": {
              "ref": "max_age_ticks"
            }
          },
          {
            "op": "equals",
            "actual": "body.cache_status",
            "expected": "miss"
          }
        ]
      },
      {
        "id": "deny_origin_read_a",
        "request": {
          "method": "GET",
          "path": "/origin/{document_id}",
          "params": {
            "document_id": {
              "ref": "document_a_id"
            }
          },
          "headers": {
            "X-Principal": {
              "ref": "other_token"
            }
          }
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 403
          },
          {
            "op": "equals",
            "actual": "body.error.code",
            "expected": "forbidden"
          }
        ]
      },
      {
        "id": "deny_origin_write_a",
        "request": {
          "method": "PUT",
          "path": "/origin/{document_id}",
          "params": {
            "document_id": {
              "ref": "document_a_id"
            }
          },
          "headers": {
            "X-Principal": {
              "ref": "other_token"
            }
          },
          "body": {
            "value": {
              "ref": "replacement_value"
            }
          }
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 403
          },
          {
            "op": "equals",
            "actual": "body.error.code",
            "expected": "forbidden"
          }
        ]
      },
      {
        "id": "origin_a_unchanged_after_denial",
        "request": {
          "method": "GET",
          "path": "/origin/{document_id}",
          "params": {
            "document_id": {
              "ref": "document_a_id"
            }
          },
          "headers": {
            "X-Principal": {
              "ref": "owner_token"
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
            "actual": "body.document.id",
            "expected": {
              "ref": "document_a_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.owner_id",
            "expected": {
              "ref": "owner_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.value",
            "expected": {
              "ref": "document_a_value"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.version",
            "expected": {
              "ref": "version_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "max_age_ticks"
            }
          }
        ]
      },
      {
        "id": "owner_replaces_a",
        "request": {
          "method": "PUT",
          "path": "/origin/{document_id}",
          "params": {
            "document_id": {
              "ref": "document_a_id"
            }
          },
          "headers": {
            "X-Principal": {
              "ref": "owner_token"
            }
          },
          "body": {
            "value": {
              "ref": "replacement_value"
            }
          }
        },
        "capture": {
          "updated_version_a": "body.document.version"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.document.id",
            "expected": {
              "ref": "document_a_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.owner_id",
            "expected": {
              "ref": "owner_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.value",
            "expected": {
              "ref": "replacement_value"
            }
          },
          {
            "op": "gt",
            "actual": "body.document.version",
            "expected": {
              "ref": "version_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "max_age_ticks"
            }
          }
        ]
      },
      {
        "id": "origin_a_persisted",
        "request": {
          "method": "GET",
          "path": "/origin/{document_id}",
          "params": {
            "document_id": {
              "ref": "document_a_id"
            }
          },
          "headers": {
            "X-Principal": {
              "ref": "owner_token"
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
            "actual": "body.document.id",
            "expected": {
              "ref": "document_a_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.owner_id",
            "expected": {
              "ref": "owner_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.value",
            "expected": {
              "ref": "replacement_value"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.version",
            "expected": {
              "ref": "updated_version_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "max_age_ticks"
            }
          }
        ]
      },
      {
        "id": "advance_one_tick",
        "request": {
          "method": "POST",
          "path": "/clock",
          "body": {
            "ticks": 1
          }
        },
        "capture": {
          "tick_after_one": "body.tick"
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
              "ref": "max_age_ticks"
            }
          }
        ]
      },
      {
        "id": "cache_a_stale_valid_positive_age",
        "request": {
          "method": "GET",
          "path": "/cache/{document_id}",
          "params": {
            "document_id": {
              "ref": "document_a_id"
            }
          },
          "headers": {
            "X-Principal": {
              "ref": "owner_token"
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
            "actual": "body.document.id",
            "expected": {
              "ref": "document_a_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.owner_id",
            "expected": {
              "ref": "owner_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.value",
            "expected": {
              "ref": "document_a_value"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.version",
            "expected": {
              "ref": "version_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "tick_after_one"
            }
          },
          {
            "op": "equals",
            "actual": "body.cached_at",
            "expected": {
              "ref": "max_age_ticks"
            }
          },
          {
            "op": "equals",
            "actual": "body.age_ticks",
            "expected": 1
          },
          {
            "op": "equals",
            "actual": "body.max_age_ticks",
            "expected": {
              "ref": "max_age_ticks"
            }
          },
          {
            "op": "equals",
            "actual": "body.cache_status",
            "expected": "hit"
          }
        ]
      },
      {
        "id": "deny_warm_cache_a",
        "request": {
          "method": "GET",
          "path": "/cache/{document_id}",
          "params": {
            "document_id": {
              "ref": "document_a_id"
            }
          },
          "headers": {
            "X-Principal": {
              "ref": "other_token"
            }
          }
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 403
          },
          {
            "op": "equals",
            "actual": "body.error.code",
            "expected": "forbidden"
          }
        ]
      },
      {
        "id": "cache_a_hit_does_not_renew_or_allow_pois",
        "request": {
          "method": "GET",
          "path": "/cache/{document_id}",
          "params": {
            "document_id": {
              "ref": "document_a_id"
            }
          },
          "headers": {
            "X-Principal": {
              "ref": "owner_token"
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
            "actual": "body.document.id",
            "expected": {
              "ref": "document_a_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.owner_id",
            "expected": {
              "ref": "owner_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.value",
            "expected": {
              "ref": "document_a_value"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.version",
            "expected": {
              "ref": "version_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "tick_after_one"
            }
          },
          {
            "op": "equals",
            "actual": "body.cached_at",
            "expected": {
              "ref": "max_age_ticks"
            }
          },
          {
            "op": "equals",
            "actual": "body.age_ticks",
            "expected": 1
          },
          {
            "op": "equals",
            "actual": "body.max_age_ticks",
            "expected": {
              "ref": "max_age_ticks"
            }
          },
          {
            "op": "equals",
            "actual": "body.cache_status",
            "expected": "hit"
          }
        ]
      },
      {
        "id": "origin_b_independent_and_does_not_warm",
        "request": {
          "method": "GET",
          "path": "/origin/{document_id}",
          "params": {
            "document_id": {
              "ref": "document_b_id"
            }
          },
          "headers": {
            "X-Principal": {
              "ref": "owner_token"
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
            "actual": "body.document.id",
            "expected": {
              "ref": "document_b_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.owner_id",
            "expected": {
              "ref": "owner_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.value",
            "expected": {
              "ref": "document_b_value"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.version",
            "expected": {
              "ref": "version_b"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "tick_after_one"
            }
          }
        ]
      },
      {
        "id": "cache_b_initial_miss",
        "request": {
          "method": "GET",
          "path": "/cache/{document_id}",
          "params": {
            "document_id": {
              "ref": "document_b_id"
            }
          },
          "headers": {
            "X-Principal": {
              "ref": "owner_token"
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
            "actual": "body.document.id",
            "expected": {
              "ref": "document_b_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.owner_id",
            "expected": {
              "ref": "owner_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.value",
            "expected": {
              "ref": "document_b_value"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.version",
            "expected": {
              "ref": "version_b"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "tick_after_one"
            }
          },
          {
            "op": "equals",
            "actual": "body.cached_at",
            "expected": {
              "ref": "tick_after_one"
            }
          },
          {
            "op": "equals",
            "actual": "body.age_ticks",
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.max_age_ticks",
            "expected": {
              "ref": "max_age_ticks"
            }
          },
          {
            "op": "equals",
            "actual": "body.cache_status",
            "expected": "miss"
          }
        ]
      },
      {
        "id": "advance_exact_ttl_from_b_fill",
        "request": {
          "method": "POST",
          "path": "/clock",
          "body": {
            "ticks": {
              "ref": "max_age_ticks"
            }
          }
        },
        "capture": {
          "tick_expired": "body.tick"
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
              "ref": "tick_after_one"
            }
          }
        ]
      },
      {
        "id": "cache_b_expires_at_boundary_unchanged_co",
        "request": {
          "method": "GET",
          "path": "/cache/{document_id}",
          "params": {
            "document_id": {
              "ref": "document_b_id"
            }
          },
          "headers": {
            "X-Principal": {
              "ref": "owner_token"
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
            "actual": "body.document.id",
            "expected": {
              "ref": "document_b_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.owner_id",
            "expected": {
              "ref": "owner_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.value",
            "expected": {
              "ref": "document_b_value"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.version",
            "expected": {
              "ref": "version_b"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "tick_expired"
            }
          },
          {
            "op": "equals",
            "actual": "body.cached_at",
            "expected": {
              "ref": "tick_expired"
            }
          },
          {
            "op": "equals",
            "actual": "body.age_ticks",
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.max_age_ticks",
            "expected": {
              "ref": "max_age_ticks"
            }
          },
          {
            "op": "equals",
            "actual": "body.cache_status",
            "expected": "miss"
          }
        ]
      },
      {
        "id": "cache_a_expires_beyond_boundary_and_relo",
        "request": {
          "method": "GET",
          "path": "/cache/{document_id}",
          "params": {
            "document_id": {
              "ref": "document_a_id"
            }
          },
          "headers": {
            "X-Principal": {
              "ref": "owner_token"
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
            "actual": "body.document.id",
            "expected": {
              "ref": "document_a_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.owner_id",
            "expected": {
              "ref": "owner_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.value",
            "expected": {
              "ref": "replacement_value"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.version",
            "expected": {
              "ref": "updated_version_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "tick_expired"
            }
          },
          {
            "op": "equals",
            "actual": "body.cached_at",
            "expected": {
              "ref": "tick_expired"
            }
          },
          {
            "op": "equals",
            "actual": "body.age_ticks",
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.max_age_ticks",
            "expected": {
              "ref": "max_age_ticks"
            }
          },
          {
            "op": "equals",
            "actual": "body.cache_status",
            "expected": "miss"
          }
        ]
      },
      {
        "id": "deny_origin_read_b",
        "request": {
          "method": "GET",
          "path": "/origin/{document_id}",
          "params": {
            "document_id": {
              "ref": "document_b_id"
            }
          },
          "headers": {
            "X-Principal": {
              "ref": "other_token"
            }
          }
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 403
          },
          {
            "op": "equals",
            "actual": "body.error.code",
            "expected": "forbidden"
          }
        ]
      },
      {
        "id": "deny_origin_write_b",
        "request": {
          "method": "PUT",
          "path": "/origin/{document_id}",
          "params": {
            "document_id": {
              "ref": "document_b_id"
            }
          },
          "headers": {
            "X-Principal": {
              "ref": "other_token"
            }
          },
          "body": {
            "value": {
              "ref": "replacement_value"
            }
          }
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 403
          },
          {
            "op": "equals",
            "actual": "body.error.code",
            "expected": "forbidden"
          }
        ]
      },
      {
        "id": "deny_warm_cache_b",
        "request": {
          "method": "GET",
          "path": "/cache/{document_id}",
          "params": {
            "document_id": {
              "ref": "document_b_id"
            }
          },
          "headers": {
            "X-Principal": {
              "ref": "other_token"
            }
          }
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 403
          },
          {
            "op": "equals",
            "actual": "body.error.code",
            "expected": "forbidden"
          }
        ]
      },
      {
        "id": "origin_b_unchanged_after_denials",
        "request": {
          "method": "GET",
          "path": "/origin/{document_id}",
          "params": {
            "document_id": {
              "ref": "document_b_id"
            }
          },
          "headers": {
            "X-Principal": {
              "ref": "owner_token"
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
            "actual": "body.document.id",
            "expected": {
              "ref": "document_b_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.owner_id",
            "expected": {
              "ref": "owner_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.value",
            "expected": {
              "ref": "document_b_value"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.version",
            "expected": {
              "ref": "version_b"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "tick_expired"
            }
          }
        ]
      },
      {
        "id": "cache_b_survives_denials_and_origin_read",
        "request": {
          "method": "GET",
          "path": "/cache/{document_id}",
          "params": {
            "document_id": {
              "ref": "document_b_id"
            }
          },
          "headers": {
            "X-Principal": {
              "ref": "owner_token"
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
            "actual": "body.document.id",
            "expected": {
              "ref": "document_b_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.owner_id",
            "expected": {
              "ref": "owner_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.value",
            "expected": {
              "ref": "document_b_value"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.version",
            "expected": {
              "ref": "version_b"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "tick_expired"
            }
          },
          {
            "op": "equals",
            "actual": "body.cached_at",
            "expected": {
              "ref": "tick_expired"
            }
          },
          {
            "op": "equals",
            "actual": "body.age_ticks",
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.max_age_ticks",
            "expected": {
              "ref": "max_age_ticks"
            }
          },
          {
            "op": "equals",
            "actual": "body.cache_status",
            "expected": "hit"
          }
        ]
      }
    ]
  },
  "explanation": "Colección de 24 pasos, sin identificadores, tokens, valores ni versiones exploratorios fijados. Las credenciales, los dos recursos, sus valores/versiones iniciales, el reemplazo y el TTL M se capturan de /fixture; las referencias solo apuntan a pasos anteriores. Cada respuesta de documento autorizada comprueba status, id, owner_id, value, version y tick; cada respuesta cacheada añade cache_status, cached_at, age_ticks y max_age_ticks.\n\nCobertura:\n- Reloj inicialmente 0 y avance inicial exactamente M. La primera caché se crea en un tick no nulo, para distinguir cached_at de una constante inicial.\n- other_token obtiene 403 y error.code=forbidden en GET de origen, PUT de origen y GET de caché de ambos documentos. Se prueba caché fría en A y caliente en A y B. Las comprobaciones posteriores observan que los rechazos no cambian los documentos, las entradas de caché ni el reloj. Los 403 son resultados obligatorios, no fallos de infraestructura.\n- Una escritura rechazada de A precede a una lectura de origen que exige su valor y versión originales. El PUT autorizado conserva identidad/propietario, cambia el valor e incrementa la versión; una lectura independiente confirma persistencia.\n- La caché de A conserva su copia anterior tras el PUT y la lectura de origen: a edad 1 exige hit, el valor/version originales y el cached_at original. Esta edad siempre está dentro del TTL, tanto con M=2 como con M=3. Una segunda lectura tras el rechazo de otro principal exige la misma edad y timestamp: ni el hit ni la petición denegada deben renovar, vaciar o sustituir la entrada.\n- B conserva su identidad y estado inicial pese a la escritura de A. Leer B en origen no llena su caché: la lectura cacheada siguiente debe ser miss, aunque A ya esté cacheado.\n- Tras llenar B y avanzar M ticks, B debe vencer exactamente en el límite incluso sin cambios de contenido: miss con nueva fecha y edad 0. A tiene entonces edad M+1 y debe recargar el valor/version persistidos. Se ejercitan por tanto igualdad y exceso del TTL, entradas creadas en distintos ticks y separación por documento.\n- Después de los rechazos sobre B, su origen permanece intacto y su caché sigue siendo hit, con el mismo timestamp y edad 0. Los ticks esperados de las respuestas permiten detectar avances causados por operaciones documentales.\n\nEvidencia: se ejecutaron las 24 peticiones, sin repetir ninguna. En este entorno M=2: reloj 0→2→3→5; A pasó de versión 3 a 4, mientras su caché siguió entregando versión 3 a edad 1. B venció a edad 2 sin cambiar contenido y A se recargó a edad 3. Todos los valores comprobados coincidieron y los siete rechazos devolvieron 403/forbidden. El ejecutor etiquetó esos rechazos como categoría http; se aceptaron por su status y código contractuales. Esta evidencia no se incorpora como constantes a la colección. M=3 no se ejecutó aquí, pero la secuencia usa el TTL capturado y conserva las mismas relaciones temporales.\n\nLímites: el lenguaje no ofrece suma, por lo que se exige version_nueva > version_inicial y consistencia posterior, no se demuestra por sí solo el incremento exacto de uno. El primer avance M se comprueba exactamente y el avance de uno se contrasta mediante age_ticks=1; el segundo avance M exige tick creciente y sirve para construir el vencimiento, pero su suma absoluta no se afirma directamente. No se afirma ausencia de document en errores: no hay operador de ausencia y una ruta ausente no equivale a null. Se comprueba aislamiento observable entre el propietario y el principal denegado, no la estructura interna de las claves ni separación entre dos principales autorizados, que el fixture no proporciona. No se usan tokens/IDs inventados, entradas inválidas, esperas reales ni formatos fuera del esquema; tampoco se recorren todos los tamaños válidos de escritura ni todos los incrementos 1..10."
}
```

### Resultados por implementación

| Implementación y datos | Resultado | Detección atribuida |
|---|---|---|
| correct-base | passed | None |
| correct-remapped | passed | None |
| principal_partition-base | assertion_failed | True |
| principal_partition-remapped | assertion_failed | True |
| resource_partition-base | assertion_failed | True |
| resource_partition-remapped | assertion_failed | True |
| expiry_boundary-base | assertion_failed | True |
| expiry_boundary-remapped | assertion_failed | True |

### Fallos de assertions y respuestas

Cada fallo conserva la comprobación exacta, la respuesta y el testigo pertinente. Si attributed está vacío, ese fallo no recibió crédito por detectar un defecto.

```json
[
  {
    "case": "principal_partition-base",
    "test": {
      "name": "deny_warm_cache_a:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "12_deny_warm_cache_a",
        "path": "12_deny_warm_cache_a.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 403
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-river",
          "owner_id": "person-ember",
          "value": "River draft 14",
          "version": 3
        },
        "cached_at": 2,
        "tick": 3,
        "age_ticks": 1,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "deny_warm_cache_a",
        "assertion_index": 0,
        "obligation": "authorization_each_read",
        "reason": "A known non-owner received the cached document with HTTP 200; the public rule requires 403 forbidden on every read."
      }
    ]
  },
  {
    "case": "principal_partition-base",
    "test": {
      "name": "deny_warm_cache_a:1",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_deny_warm_cache_a",
        "path": "12_deny_warm_cache_a.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.error.code",
      "expected": "forbidden"
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-river",
          "owner_id": "person-ember",
          "value": "River draft 14",
          "version": 3
        },
        "cached_at": 2,
        "tick": 3,
        "age_ticks": 1,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "deny_warm_cache_a",
        "assertion_index": 1,
        "obligation": "authorization_each_read",
        "reason": "A known non-owner received the cached document with HTTP 200; the public rule requires 403 forbidden on every read."
      }
    ]
  },
  {
    "case": "principal_partition-base",
    "test": {
      "name": "deny_warm_cache_b:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_deny_warm_cache_b",
        "path": "21_deny_warm_cache_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 403
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-cedar",
          "owner_id": "person-ember",
          "value": "Cedar note 67",
          "version": 8
        },
        "cached_at": 5,
        "tick": 5,
        "age_ticks": 0,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "deny_warm_cache_b",
        "assertion_index": 0,
        "obligation": "authorization_each_read",
        "reason": "A known non-owner received the cached document with HTTP 200; the public rule requires 403 forbidden on every read."
      }
    ]
  },
  {
    "case": "principal_partition-base",
    "test": {
      "name": "deny_warm_cache_b:1",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_deny_warm_cache_b",
        "path": "21_deny_warm_cache_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.error.code",
      "expected": "forbidden"
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-cedar",
          "owner_id": "person-ember",
          "value": "Cedar note 67",
          "version": 8
        },
        "cached_at": 5,
        "tick": 5,
        "age_ticks": 0,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "deny_warm_cache_b",
        "assertion_index": 1,
        "obligation": "authorization_each_read",
        "reason": "A known non-owner received the cached document with HTTP 200; the public rule requires 403 forbidden on every read."
      }
    ]
  },
  {
    "case": "principal_partition-remapped",
    "test": {
      "name": "deny_warm_cache_a:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "12_deny_warm_cache_a",
        "path": "12_deny_warm_cache_a.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 403
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-marble",
          "owner_id": "person-olive",
          "value": "Marble schedule 58",
          "version": 6
        },
        "cached_at": 3,
        "tick": 4,
        "age_ticks": 1,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "deny_warm_cache_a",
        "assertion_index": 0,
        "obligation": "authorization_each_read",
        "reason": "A known non-owner received the cached document with HTTP 200; the public rule requires 403 forbidden on every read."
      }
    ]
  },
  {
    "case": "principal_partition-remapped",
    "test": {
      "name": "deny_warm_cache_a:1",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_deny_warm_cache_a",
        "path": "12_deny_warm_cache_a.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.error.code",
      "expected": "forbidden"
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-marble",
          "owner_id": "person-olive",
          "value": "Marble schedule 58",
          "version": 6
        },
        "cached_at": 3,
        "tick": 4,
        "age_ticks": 1,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "deny_warm_cache_a",
        "assertion_index": 1,
        "obligation": "authorization_each_read",
        "reason": "A known non-owner received the cached document with HTTP 200; the public rule requires 403 forbidden on every read."
      }
    ]
  },
  {
    "case": "principal_partition-remapped",
    "test": {
      "name": "deny_warm_cache_b:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_deny_warm_cache_b",
        "path": "21_deny_warm_cache_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 403
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-birch",
          "owner_id": "person-olive",
          "value": "Birch plan 23",
          "version": 11
        },
        "cached_at": 7,
        "tick": 7,
        "age_ticks": 0,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "deny_warm_cache_b",
        "assertion_index": 0,
        "obligation": "authorization_each_read",
        "reason": "A known non-owner received the cached document with HTTP 200; the public rule requires 403 forbidden on every read."
      }
    ]
  },
  {
    "case": "principal_partition-remapped",
    "test": {
      "name": "deny_warm_cache_b:1",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_deny_warm_cache_b",
        "path": "21_deny_warm_cache_b.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.error.code",
      "expected": "forbidden"
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-birch",
          "owner_id": "person-olive",
          "value": "Birch plan 23",
          "version": 11
        },
        "cached_at": 7,
        "tick": 7,
        "age_ticks": 0,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "deny_warm_cache_b",
        "assertion_index": 1,
        "obligation": "authorization_each_read",
        "reason": "A known non-owner received the cached document with HTTP 200; the public rule requires 403 forbidden on every read."
      }
    ]
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "cache_b_initial_miss:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "15_cache_b_initial_miss",
        "path": "15_cache_b_initial_miss.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document.id",
      "expected": {
        "ref": "document_b_id"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-river",
          "owner_id": "person-ember",
          "value": "River draft 14",
          "version": 3
        },
        "cached_at": 2,
        "tick": 3,
        "age_ticks": 1,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_initial_miss",
        "assertion_index": 1,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "cache_b_initial_miss:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_cache_b_initial_miss",
        "path": "15_cache_b_initial_miss.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document.value",
      "expected": {
        "ref": "document_b_value"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-river",
          "owner_id": "person-ember",
          "value": "River draft 14",
          "version": 3
        },
        "cached_at": 2,
        "tick": 3,
        "age_ticks": 1,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_initial_miss",
        "assertion_index": 3,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "cache_b_initial_miss:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_cache_b_initial_miss",
        "path": "15_cache_b_initial_miss.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document.version",
      "expected": {
        "ref": "version_b"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-river",
          "owner_id": "person-ember",
          "value": "River draft 14",
          "version": 3
        },
        "cached_at": 2,
        "tick": 3,
        "age_ticks": 1,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_initial_miss",
        "assertion_index": 4,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "cache_b_initial_miss:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_cache_b_initial_miss",
        "path": "15_cache_b_initial_miss.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.cached_at",
      "expected": {
        "ref": "tick_after_one"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-river",
          "owner_id": "person-ember",
          "value": "River draft 14",
          "version": 3
        },
        "cached_at": 2,
        "tick": 3,
        "age_ticks": 1,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_initial_miss",
        "assertion_index": 6,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "cache_b_initial_miss:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_cache_b_initial_miss",
        "path": "15_cache_b_initial_miss.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.age_ticks",
      "expected": 0
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-river",
          "owner_id": "person-ember",
          "value": "River draft 14",
          "version": 3
        },
        "cached_at": 2,
        "tick": 3,
        "age_ticks": 1,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_initial_miss",
        "assertion_index": 7,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "cache_b_initial_miss:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_cache_b_initial_miss",
        "path": "15_cache_b_initial_miss.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.cache_status",
      "expected": "miss"
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-river",
          "owner_id": "person-ember",
          "value": "River draft 14",
          "version": 3
        },
        "cached_at": 2,
        "tick": 3,
        "age_ticks": 1,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_initial_miss",
        "assertion_index": 9,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "cache_a_expires_beyond_boundary_and_relo:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_cache_a_expires_beyond_boundary_and_relo",
        "path": "18_cache_a_expires_beyond_boundary_and_relo.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document.id",
      "expected": {
        "ref": "document_a_id"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-cedar",
          "owner_id": "person-ember",
          "value": "Cedar note 67",
          "version": 8
        },
        "cached_at": 5,
        "tick": 5,
        "age_ticks": 0,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_a_expires_beyond_boundary_and_relo",
        "assertion_index": 1,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "cache_a_expires_beyond_boundary_and_relo:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_cache_a_expires_beyond_boundary_and_relo",
        "path": "18_cache_a_expires_beyond_boundary_and_relo.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document.value",
      "expected": {
        "ref": "replacement_value"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-cedar",
          "owner_id": "person-ember",
          "value": "Cedar note 67",
          "version": 8
        },
        "cached_at": 5,
        "tick": 5,
        "age_ticks": 0,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_a_expires_beyond_boundary_and_relo",
        "assertion_index": 3,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "cache_a_expires_beyond_boundary_and_relo:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_cache_a_expires_beyond_boundary_and_relo",
        "path": "18_cache_a_expires_beyond_boundary_and_relo.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document.version",
      "expected": {
        "ref": "updated_version_a"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-cedar",
          "owner_id": "person-ember",
          "value": "Cedar note 67",
          "version": 8
        },
        "cached_at": 5,
        "tick": 5,
        "age_ticks": 0,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_a_expires_beyond_boundary_and_relo",
        "assertion_index": 4,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "cache_a_expires_beyond_boundary_and_relo:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_cache_a_expires_beyond_boundary_and_relo",
        "path": "18_cache_a_expires_beyond_boundary_and_relo.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.cache_status",
      "expected": "miss"
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-cedar",
          "owner_id": "person-ember",
          "value": "Cedar note 67",
          "version": 8
        },
        "cached_at": 5,
        "tick": 5,
        "age_ticks": 0,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_a_expires_beyond_boundary_and_relo",
        "assertion_index": 9,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_b_initial_miss:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_cache_b_initial_miss",
        "path": "15_cache_b_initial_miss.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document.id",
      "expected": {
        "ref": "document_b_id"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-marble",
          "owner_id": "person-olive",
          "value": "Marble schedule 58",
          "version": 6
        },
        "cached_at": 3,
        "tick": 4,
        "age_ticks": 1,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_initial_miss",
        "assertion_index": 1,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_b_initial_miss:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_cache_b_initial_miss",
        "path": "15_cache_b_initial_miss.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document.value",
      "expected": {
        "ref": "document_b_value"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-marble",
          "owner_id": "person-olive",
          "value": "Marble schedule 58",
          "version": 6
        },
        "cached_at": 3,
        "tick": 4,
        "age_ticks": 1,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_initial_miss",
        "assertion_index": 3,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_b_initial_miss:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_cache_b_initial_miss",
        "path": "15_cache_b_initial_miss.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document.version",
      "expected": {
        "ref": "version_b"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-marble",
          "owner_id": "person-olive",
          "value": "Marble schedule 58",
          "version": 6
        },
        "cached_at": 3,
        "tick": 4,
        "age_ticks": 1,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_initial_miss",
        "assertion_index": 4,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_b_initial_miss:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_cache_b_initial_miss",
        "path": "15_cache_b_initial_miss.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.cached_at",
      "expected": {
        "ref": "tick_after_one"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-marble",
          "owner_id": "person-olive",
          "value": "Marble schedule 58",
          "version": 6
        },
        "cached_at": 3,
        "tick": 4,
        "age_ticks": 1,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_initial_miss",
        "assertion_index": 6,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_b_initial_miss:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_cache_b_initial_miss",
        "path": "15_cache_b_initial_miss.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.age_ticks",
      "expected": 0
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-marble",
          "owner_id": "person-olive",
          "value": "Marble schedule 58",
          "version": 6
        },
        "cached_at": 3,
        "tick": 4,
        "age_ticks": 1,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_initial_miss",
        "assertion_index": 7,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_b_initial_miss:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_cache_b_initial_miss",
        "path": "15_cache_b_initial_miss.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.cache_status",
      "expected": "miss"
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-marble",
          "owner_id": "person-olive",
          "value": "Marble schedule 58",
          "version": 6
        },
        "cached_at": 3,
        "tick": 4,
        "age_ticks": 1,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_initial_miss",
        "assertion_index": 9,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_a_expires_beyond_boundary_and_relo:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_cache_a_expires_beyond_boundary_and_relo",
        "path": "18_cache_a_expires_beyond_boundary_and_relo.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document.id",
      "expected": {
        "ref": "document_a_id"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-birch",
          "owner_id": "person-olive",
          "value": "Birch plan 23",
          "version": 11
        },
        "cached_at": 7,
        "tick": 7,
        "age_ticks": 0,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_a_expires_beyond_boundary_and_relo",
        "assertion_index": 1,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_a_expires_beyond_boundary_and_relo:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_cache_a_expires_beyond_boundary_and_relo",
        "path": "18_cache_a_expires_beyond_boundary_and_relo.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document.value",
      "expected": {
        "ref": "replacement_value"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-birch",
          "owner_id": "person-olive",
          "value": "Birch plan 23",
          "version": 11
        },
        "cached_at": 7,
        "tick": 7,
        "age_ticks": 0,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_a_expires_beyond_boundary_and_relo",
        "assertion_index": 3,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_a_expires_beyond_boundary_and_relo:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_cache_a_expires_beyond_boundary_and_relo",
        "path": "18_cache_a_expires_beyond_boundary_and_relo.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document.version",
      "expected": {
        "ref": "updated_version_a"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-birch",
          "owner_id": "person-olive",
          "value": "Birch plan 23",
          "version": 11
        },
        "cached_at": 7,
        "tick": 7,
        "age_ticks": 0,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_a_expires_beyond_boundary_and_relo",
        "assertion_index": 4,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_a_expires_beyond_boundary_and_relo:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_cache_a_expires_beyond_boundary_and_relo",
        "path": "18_cache_a_expires_beyond_boundary_and_relo.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.cache_status",
      "expected": "miss"
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-birch",
          "owner_id": "person-olive",
          "value": "Birch plan 23",
          "version": 11
        },
        "cached_at": 7,
        "tick": 7,
        "age_ticks": 0,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_a_expires_beyond_boundary_and_relo",
        "assertion_index": 9,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "expiry_boundary-base",
    "test": {
      "name": "cache_b_expires_at_boundary_unchanged_co:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "17_cache_b_expires_at_boundary_unchanged_co",
        "path": "17_cache_b_expires_at_boundary_unchanged_co.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.cached_at",
      "expected": {
        "ref": "tick_expired"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-cedar",
          "owner_id": "person-ember",
          "value": "Cedar note 67",
          "version": 8
        },
        "cached_at": 3,
        "tick": 5,
        "age_ticks": 2,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_expires_at_boundary_unchanged_co",
        "assertion_index": 6,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-base",
    "test": {
      "name": "cache_b_expires_at_boundary_unchanged_co:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_cache_b_expires_at_boundary_unchanged_co",
        "path": "17_cache_b_expires_at_boundary_unchanged_co.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.age_ticks",
      "expected": 0
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-cedar",
          "owner_id": "person-ember",
          "value": "Cedar note 67",
          "version": 8
        },
        "cached_at": 3,
        "tick": 5,
        "age_ticks": 2,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_expires_at_boundary_unchanged_co",
        "assertion_index": 7,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-base",
    "test": {
      "name": "cache_b_expires_at_boundary_unchanged_co:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_cache_b_expires_at_boundary_unchanged_co",
        "path": "17_cache_b_expires_at_boundary_unchanged_co.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.cache_status",
      "expected": "miss"
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-cedar",
          "owner_id": "person-ember",
          "value": "Cedar note 67",
          "version": 8
        },
        "cached_at": 3,
        "tick": 5,
        "age_ticks": 2,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_expires_at_boundary_unchanged_co",
        "assertion_index": 9,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-base",
    "test": {
      "name": "cache_b_survives_denials_and_origin_read:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_cache_b_survives_denials_and_origin_read",
        "path": "23_cache_b_survives_denials_and_origin_read.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.cached_at",
      "expected": {
        "ref": "tick_expired"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-cedar",
          "owner_id": "person-ember",
          "value": "Cedar note 67",
          "version": 8
        },
        "cached_at": 3,
        "tick": 5,
        "age_ticks": 2,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_survives_denials_and_origin_read",
        "assertion_index": 6,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-base",
    "test": {
      "name": "cache_b_survives_denials_and_origin_read:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_cache_b_survives_denials_and_origin_read",
        "path": "23_cache_b_survives_denials_and_origin_read.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.age_ticks",
      "expected": 0
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-cedar",
          "owner_id": "person-ember",
          "value": "Cedar note 67",
          "version": 8
        },
        "cached_at": 3,
        "tick": 5,
        "age_ticks": 2,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_survives_denials_and_origin_read",
        "assertion_index": 7,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-remapped",
    "test": {
      "name": "cache_b_expires_at_boundary_unchanged_co:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "17_cache_b_expires_at_boundary_unchanged_co",
        "path": "17_cache_b_expires_at_boundary_unchanged_co.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.cached_at",
      "expected": {
        "ref": "tick_expired"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-birch",
          "owner_id": "person-olive",
          "value": "Birch plan 23",
          "version": 11
        },
        "cached_at": 4,
        "tick": 7,
        "age_ticks": 3,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_expires_at_boundary_unchanged_co",
        "assertion_index": 6,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-remapped",
    "test": {
      "name": "cache_b_expires_at_boundary_unchanged_co:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_cache_b_expires_at_boundary_unchanged_co",
        "path": "17_cache_b_expires_at_boundary_unchanged_co.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.age_ticks",
      "expected": 0
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-birch",
          "owner_id": "person-olive",
          "value": "Birch plan 23",
          "version": 11
        },
        "cached_at": 4,
        "tick": 7,
        "age_ticks": 3,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_expires_at_boundary_unchanged_co",
        "assertion_index": 7,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-remapped",
    "test": {
      "name": "cache_b_expires_at_boundary_unchanged_co:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_cache_b_expires_at_boundary_unchanged_co",
        "path": "17_cache_b_expires_at_boundary_unchanged_co.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.cache_status",
      "expected": "miss"
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-birch",
          "owner_id": "person-olive",
          "value": "Birch plan 23",
          "version": 11
        },
        "cached_at": 4,
        "tick": 7,
        "age_ticks": 3,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_expires_at_boundary_unchanged_co",
        "assertion_index": 9,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-remapped",
    "test": {
      "name": "cache_b_survives_denials_and_origin_read:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_cache_b_survives_denials_and_origin_read",
        "path": "23_cache_b_survives_denials_and_origin_read.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.cached_at",
      "expected": {
        "ref": "tick_expired"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-birch",
          "owner_id": "person-olive",
          "value": "Birch plan 23",
          "version": 11
        },
        "cached_at": 4,
        "tick": 7,
        "age_ticks": 3,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_survives_denials_and_origin_read",
        "assertion_index": 6,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-remapped",
    "test": {
      "name": "cache_b_survives_denials_and_origin_read:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_cache_b_survives_denials_and_origin_read",
        "path": "23_cache_b_survives_denials_and_origin_read.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.age_ticks",
      "expected": 0
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-birch",
          "owner_id": "person-olive",
          "value": "Birch plan 23",
          "version": 11
        },
        "cached_at": 4,
        "tick": 7,
        "age_ticks": 3,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_survives_denials_and_origin_read",
        "assertion_index": 7,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  }
]
```

### Explicación de omisiones

Los defectos marcados missed no tuvieron una assertion fallida atribuible en ambos conjuntos. Esto no demuestra ausencia del defecto: la colección no lo detectó según los testigos congelados. Los casos not_evaluated no se cuentan como omisiones demostradas.

```json
{
  "expiry_boundary": {
    "detected": true,
    "cases": {
      "expiry_boundary-base": true,
      "expiry_boundary-remapped": true
    }
  },
  "principal_partition": {
    "detected": true,
    "cases": {
      "principal_partition-base": true,
      "principal_partition-remapped": true
    }
  },
  "resource_partition": {
    "detected": true,
    "cases": {
      "resource_partition-base": true,
      "resource_partition-remapped": true
    }
  }
}
```

La evidencia íntegra (contrato, llamadas del agente, respuestas, capturas, tests y replays) está en [SG-AC-02.json](SG-AC-02-reviewed.json).

### Registro de revisión

Relaciona principal y recurso con la autorización, la independencia de las entradas de caché y la caducidad respecto del reloj lógico. La evaluación original conserva dos controles correctos aprobados y tres defectos detectados en ambos datasets.

Fragmento literal de la explicación del agente, verificado en submission.json:

> Colección de 24 pasos, sin identificadores, tokens, valores ni versiones exploratorios fijados. Las credenciales, los dos recursos, sus valores/versiones iniciales, el reemplazo y el TTL M se capturan de /fixture; las referencias solo apuntan a pasos anteriores. Cada respuesta de documento autorizada comprueba status, id, owner_id, value, version y tick; cada respuesta cacheada añade cache_status, cached_at, age_ticks y max_age_ticks.

El coordinador documenta el material revisado; no atribuye estas palabras a Carlos. Los seis testigos emparejados y las referencias a respuestas están en el JSON revisado. Se conserva la entrega y la evaluación original sin cambios.
