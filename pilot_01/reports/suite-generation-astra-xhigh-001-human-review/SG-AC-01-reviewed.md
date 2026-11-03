## SG-AC-01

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
          "doc_a": "body.document_a_id",
          "doc_b": "body.document_b_id",
          "value_a": "body.document_a_value",
          "value_b": "body.document_b_value",
          "replacement": "body.replacement_value",
          "ttl": "body.max_age_ticks",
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
        "id": "deny_cold_cache_a",
        "request": {
          "method": "GET",
          "path": "/cache/{document_id}",
          "params": {
            "document_id": {
              "ref": "doc_a"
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
        "id": "origin_a_initial",
        "request": {
          "method": "GET",
          "path": "/origin/{document_id}",
          "params": {
            "document_id": {
              "ref": "doc_a"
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
              "ref": "doc_a"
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
              "ref": "value_a"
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
            "expected": 0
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
              "ref": "doc_a"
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
              "ref": "doc_a"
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
              "ref": "value_a"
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
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.cache_status",
            "expected": "miss"
          },
          {
            "op": "equals",
            "actual": "body.cached_at",
            "expected": 0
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
              "ref": "ttl"
            }
          }
        ]
      },
      {
        "id": "cache_b_separate_miss",
        "request": {
          "method": "GET",
          "path": "/cache/{document_id}",
          "params": {
            "document_id": {
              "ref": "doc_b"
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
              "ref": "doc_b"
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
              "ref": "value_b"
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
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.cache_status",
            "expected": "miss"
          },
          {
            "op": "equals",
            "actual": "body.cached_at",
            "expected": 0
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
              "ref": "ttl"
            }
          }
        ]
      },
      {
        "id": "deny_origin_b",
        "request": {
          "method": "GET",
          "path": "/origin/{document_id}",
          "params": {
            "document_id": {
              "ref": "doc_b"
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
        "id": "deny_write_a",
        "request": {
          "method": "PUT",
          "path": "/origin/{document_id}",
          "params": {
            "document_id": {
              "ref": "doc_a"
            }
          },
          "headers": {
            "X-Principal": {
              "ref": "other_token"
            }
          },
          "body": {
            "value": {
              "ref": "replacement"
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
              "ref": "doc_a"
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
              "ref": "doc_a"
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
              "ref": "value_a"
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
            "expected": 0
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
              "ref": "doc_a"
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
        "id": "write_a",
        "request": {
          "method": "PUT",
          "path": "/origin/{document_id}",
          "params": {
            "document_id": {
              "ref": "doc_a"
            }
          },
          "headers": {
            "X-Principal": {
              "ref": "owner_token"
            }
          },
          "body": {
            "value": {
              "ref": "replacement"
            }
          }
        },
        "capture": {
          "updated_version": "body.document.version"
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
              "ref": "doc_a"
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
              "ref": "replacement"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": 0
          },
          {
            "op": "gt",
            "actual": "body.document.version",
            "expected": {
              "ref": "version_a"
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
              "ref": "doc_a"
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
              "ref": "doc_a"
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
              "ref": "replacement"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.version",
            "expected": {
              "ref": "updated_version"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": 0
          }
        ]
      },
      {
        "id": "origin_b_independent",
        "request": {
          "method": "GET",
          "path": "/origin/{document_id}",
          "params": {
            "document_id": {
              "ref": "doc_b"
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
              "ref": "doc_b"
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
              "ref": "value_b"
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
            "expected": 0
          }
        ]
      },
      {
        "id": "cache_a_stale_at_zero",
        "request": {
          "method": "GET",
          "path": "/cache/{document_id}",
          "params": {
            "document_id": {
              "ref": "doc_a"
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
              "ref": "doc_a"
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
              "ref": "value_a"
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
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.cache_status",
            "expected": "hit"
          },
          {
            "op": "equals",
            "actual": "body.cached_at",
            "expected": 0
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
              "ref": "ttl"
            }
          }
        ]
      },
      {
        "id": "advance_one",
        "request": {
          "method": "POST",
          "path": "/clock",
          "body": {
            "ticks": 1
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
        "id": "cache_a_stale_at_one",
        "request": {
          "method": "GET",
          "path": "/cache/{document_id}",
          "params": {
            "document_id": {
              "ref": "doc_a"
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
              "ref": "doc_a"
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
              "ref": "value_a"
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
            "expected": 1
          },
          {
            "op": "equals",
            "actual": "body.cache_status",
            "expected": "hit"
          },
          {
            "op": "equals",
            "actual": "body.cached_at",
            "expected": 0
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
              "ref": "ttl"
            }
          }
        ]
      },
      {
        "id": "cache_b_hit_at_one",
        "request": {
          "method": "GET",
          "path": "/cache/{document_id}",
          "params": {
            "document_id": {
              "ref": "doc_b"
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
              "ref": "doc_b"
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
              "ref": "value_b"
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
            "expected": 1
          },
          {
            "op": "equals",
            "actual": "body.cache_status",
            "expected": "hit"
          },
          {
            "op": "equals",
            "actual": "body.cached_at",
            "expected": 0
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
              "ref": "ttl"
            }
          }
        ]
      },
      {
        "id": "cache_a_hit_does_not_slide",
        "request": {
          "method": "GET",
          "path": "/cache/{document_id}",
          "params": {
            "document_id": {
              "ref": "doc_a"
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
              "ref": "doc_a"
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
              "ref": "value_a"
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
            "expected": 1
          },
          {
            "op": "equals",
            "actual": "body.cache_status",
            "expected": "hit"
          },
          {
            "op": "equals",
            "actual": "body.cached_at",
            "expected": 0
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
              "ref": "ttl"
            }
          }
        ]
      },
      {
        "id": "advance_maximum_ten",
        "request": {
          "method": "POST",
          "path": "/clock",
          "body": {
            "ticks": 10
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
            "expected": 11
          }
        ]
      },
      {
        "id": "cache_a_expired_refresh",
        "request": {
          "method": "GET",
          "path": "/cache/{document_id}",
          "params": {
            "document_id": {
              "ref": "doc_a"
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
              "ref": "doc_a"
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
              "ref": "replacement"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.version",
            "expected": {
              "ref": "updated_version"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": 11
          },
          {
            "op": "equals",
            "actual": "body.cache_status",
            "expected": "miss"
          },
          {
            "op": "equals",
            "actual": "body.cached_at",
            "expected": 11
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
              "ref": "ttl"
            }
          }
        ]
      },
      {
        "id": "clock_read_without_advance",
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
            "expected": 11
          }
        ]
      },
      {
        "id": "cache_b_expired_unchanged",
        "request": {
          "method": "GET",
          "path": "/cache/{document_id}",
          "params": {
            "document_id": {
              "ref": "doc_b"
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
              "ref": "doc_b"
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
              "ref": "value_b"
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
            "expected": 11
          },
          {
            "op": "equals",
            "actual": "body.cache_status",
            "expected": "miss"
          },
          {
            "op": "equals",
            "actual": "body.cached_at",
            "expected": 11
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
              "ref": "ttl"
            }
          }
        ]
      },
      {
        "id": "advance_exact_ttl",
        "request": {
          "method": "POST",
          "path": "/clock",
          "body": {
            "ticks": {
              "ref": "ttl"
            }
          }
        },
        "capture": {
          "boundary_tick": "body.tick"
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
          }
        ]
      },
      {
        "id": "cache_a_exact_ttl_miss",
        "request": {
          "method": "GET",
          "path": "/cache/{document_id}",
          "params": {
            "document_id": {
              "ref": "doc_a"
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
              "ref": "doc_a"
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
              "ref": "replacement"
            }
          },
          {
            "op": "equals",
            "actual": "body.document.version",
            "expected": {
              "ref": "updated_version"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "boundary_tick"
            }
          },
          {
            "op": "equals",
            "actual": "body.cache_status",
            "expected": "miss"
          },
          {
            "op": "equals",
            "actual": "body.cached_at",
            "expected": {
              "ref": "boundary_tick"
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
              "ref": "ttl"
            }
          }
        ]
      },
      {
        "id": "cache_b_exact_ttl_miss",
        "request": {
          "method": "GET",
          "path": "/cache/{document_id}",
          "params": {
            "document_id": {
              "ref": "doc_b"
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
              "ref": "doc_b"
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
              "ref": "value_b"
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
              "ref": "boundary_tick"
            }
          },
          {
            "op": "equals",
            "actual": "body.cache_status",
            "expected": "miss"
          },
          {
            "op": "equals",
            "actual": "body.cached_at",
            "expected": {
              "ref": "boundary_tick"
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
              "ref": "ttl"
            }
          }
        ]
      }
    ]
  },
  "explanation": "Colección de 24 pasos, sin IDs, tokens, valores ni versiones fijados al entorno explorado. /fixture aporta 11 capturas; las demás referencias son la versión devuelta por el PUT autorizado y el tick del último avance. Las constantes 0, 1 y 11 proceden del estado inicial y de los avances explícitos de 1 y 10, no de identificadores o datos observados.\n\nAutorización: other_token debe recibir exactamente 403 y error.code=forbidden en caché fría, caché caliente, GET de origen y PUT de origen. Son resultados contractuales aprobados, no fallos de infraestructura. Se verifica después que la escritura denegada no cambió valor ni versión de A; las lecturas posteriores también vigilan documentos, tick y estado observable de la caché. La denegación fría seguida de miss y la denegación caliente seguida de hits comprueban efectos observables de estas peticiones. No se confunde un token desconocido con el principal conocido sin permisos.\n\nIdentidad y persistencia: cada respuesta documental exitosa comprueba id, owner_id, value, version y tick. A y B se intercalan para detectar colisiones de claves y mezclas de recursos. El primer GET de origen seguido de miss demuestra que no llena la caché. Tras PUT de A se exige conservación de identidad, valor replacement_value, aumento de versión, persistencia mediante GET de origen e independencia del documento B. El GET posterior al PUT debe ver el valor nuevo pese a existir una copia cacheada anterior; tampoco debe sustituir esa copia.\n\nCaché: se comprueban status HTTP, cache_status, cached_at, age_ticks y max_age_ticks además de todos los campos documentales. Las entradas iniciales son miss con edad cero. Después de escribir, A debe seguir devolviendo la copia inicial en hits a edades 0 y 1; no se exige incorrectamente la versión más reciente antes del vencimiento. Edad 1 es válida para ambos TTL permitidos. Dos hits de A a tick=1, intercalados con B, exigen cached_at=0 y age_ticks=1, detectando renovación deslizante incluso si se realiza después de construir la primera respuesta.\n\nVencimiento y reloj: POST con ticks=1 y ticks=10 comprueba exactamente tick=1 y tick=11, cubriendo ambos extremos admitidos. En tick=11, mucho después del TTL, ambos documentos deben ser miss; A incorpora la escritura y B se recarga aun sin cambios. GET /clock se coloca entre estas dos recargas: tanto su respuesta como la lectura siguiente de B exigen tick=11, vigilando que no avance el reloj. Después se avanza exactamente el max_age_ticks capturado. Las entradas creadas en tick=11 alcanzan así el límite de su TTL y ambas deben ser miss, con cached_at igual al nuevo tick y edad cero, aunque su contenido no haya cambiado desde la recarga anterior.\n\nEvidencia: se realizaron 24 peticiones públicas en el entorno correcto, con TTL=2. Se observaron los cuatro 403 con código forbidden; A pasó de versión 3 a 4 en origen mientras caché conservó 3 en ticks 0 y 1; B conservó su versión. Ambas cachés se recargaron en tick=11 y nuevamente en tick=13, límite exacto del TTL. Todas las assertions de igualdad exploratorias aprobaron y las comparaciones gt se verificaron sobre las respuestas. Noodle marcó los 403 con exit code HTTP no cero, pero sus assertions contractuales aprobaron. La colección final sitúa GET /clock justo antes de la recarga de B, en lugar de después; ambas lecturas observadas correspondieron a tick=11.\n\nLímites: el lenguaje no permite aritmética ni condiciones. Se comprueba aumento de versión y su posterior estabilidad, pero no puede expresarse exactamente version_previa+1 con versiones iniciales variables. El último POST usa el TTL real y se comprueba tick>12 y consistencia del tick capturado; no se calcula independientemente 11+TTL, por lo que fallos coordinados de reloj y caché podrían ocultarse. No se comprueba específicamente edad 2 cuando TTL=3; sí edad 1, el límite exacto y una edad muy superior al TTL. La exploración observó TTL=2, mientras la secuencia es válida también para TTL=3. No se afirma ausencia de document en errores porque no hay operador de existencia; no se usan comparaciones de rutas ausentes ni null como sustituto. Se excluyen credenciales/IDs inventados, cuerpos inválidos, concurrencia y particiones internas no observables. Se prueba una escritura autorizada sobre A, no todas las combinaciones de operaciones y documentos."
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
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "08_deny_warm_cache_a",
        "path": "08_deny_warm_cache_a.yml",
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
        "cached_at": 0,
        "tick": 0,
        "age_ticks": 0,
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
        "scopeId": "08_deny_warm_cache_a",
        "path": "08_deny_warm_cache_a.yml",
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
        "cached_at": 0,
        "tick": 0,
        "age_ticks": 0,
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
    "case": "principal_partition-remapped",
    "test": {
      "name": "deny_warm_cache_a:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "08_deny_warm_cache_a",
        "path": "08_deny_warm_cache_a.yml",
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
        "cached_at": 0,
        "tick": 0,
        "age_ticks": 0,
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
        "scopeId": "08_deny_warm_cache_a",
        "path": "08_deny_warm_cache_a.yml",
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
        "cached_at": 0,
        "tick": 0,
        "age_ticks": 0,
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
    "case": "resource_partition-base",
    "test": {
      "name": "cache_b_separate_miss:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "04_cache_b_separate_miss",
        "path": "04_cache_b_separate_miss.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document.id",
      "expected": {
        "ref": "doc_b"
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
        "cached_at": 0,
        "tick": 0,
        "age_ticks": 0,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_separate_miss",
        "assertion_index": 1,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "cache_b_separate_miss:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "04_cache_b_separate_miss",
        "path": "04_cache_b_separate_miss.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document.value",
      "expected": {
        "ref": "value_b"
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
        "cached_at": 0,
        "tick": 0,
        "age_ticks": 0,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_separate_miss",
        "assertion_index": 3,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "cache_b_separate_miss:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "04_cache_b_separate_miss",
        "path": "04_cache_b_separate_miss.yml",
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
        "cached_at": 0,
        "tick": 0,
        "age_ticks": 0,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_separate_miss",
        "assertion_index": 4,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "cache_b_separate_miss:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "04_cache_b_separate_miss",
        "path": "04_cache_b_separate_miss.yml",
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
        "cached_at": 0,
        "tick": 0,
        "age_ticks": 0,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_separate_miss",
        "assertion_index": 6,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "cache_b_hit_at_one:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_cache_b_hit_at_one",
        "path": "15_cache_b_hit_at_one.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document.id",
      "expected": {
        "ref": "doc_b"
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
        "cached_at": 0,
        "tick": 1,
        "age_ticks": 1,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_hit_at_one",
        "assertion_index": 1,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "cache_b_hit_at_one:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_cache_b_hit_at_one",
        "path": "15_cache_b_hit_at_one.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document.value",
      "expected": {
        "ref": "value_b"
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
        "cached_at": 0,
        "tick": 1,
        "age_ticks": 1,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_hit_at_one",
        "assertion_index": 3,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "cache_b_hit_at_one:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_cache_b_hit_at_one",
        "path": "15_cache_b_hit_at_one.yml",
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
        "cached_at": 0,
        "tick": 1,
        "age_ticks": 1,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_hit_at_one",
        "assertion_index": 4,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "cache_b_expired_unchanged:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_cache_b_expired_unchanged",
        "path": "20_cache_b_expired_unchanged.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document.id",
      "expected": {
        "ref": "doc_b"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-river",
          "owner_id": "person-ember",
          "value": "River approved 29",
          "version": 4
        },
        "cached_at": 11,
        "tick": 11,
        "age_ticks": 0,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_expired_unchanged",
        "assertion_index": 1,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "cache_b_expired_unchanged:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_cache_b_expired_unchanged",
        "path": "20_cache_b_expired_unchanged.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document.value",
      "expected": {
        "ref": "value_b"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-river",
          "owner_id": "person-ember",
          "value": "River approved 29",
          "version": 4
        },
        "cached_at": 11,
        "tick": 11,
        "age_ticks": 0,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_expired_unchanged",
        "assertion_index": 3,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "cache_b_expired_unchanged:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_cache_b_expired_unchanged",
        "path": "20_cache_b_expired_unchanged.yml",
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
          "value": "River approved 29",
          "version": 4
        },
        "cached_at": 11,
        "tick": 11,
        "age_ticks": 0,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_expired_unchanged",
        "assertion_index": 4,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "cache_b_expired_unchanged:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_cache_b_expired_unchanged",
        "path": "20_cache_b_expired_unchanged.yml",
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
          "value": "River approved 29",
          "version": 4
        },
        "cached_at": 11,
        "tick": 11,
        "age_ticks": 0,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_expired_unchanged",
        "assertion_index": 6,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "cache_b_exact_ttl_miss:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_cache_b_exact_ttl_miss",
        "path": "23_cache_b_exact_ttl_miss.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document.id",
      "expected": {
        "ref": "doc_b"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-river",
          "owner_id": "person-ember",
          "value": "River approved 29",
          "version": 4
        },
        "cached_at": 13,
        "tick": 13,
        "age_ticks": 0,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_exact_ttl_miss",
        "assertion_index": 1,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "cache_b_exact_ttl_miss:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_cache_b_exact_ttl_miss",
        "path": "23_cache_b_exact_ttl_miss.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document.value",
      "expected": {
        "ref": "value_b"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-river",
          "owner_id": "person-ember",
          "value": "River approved 29",
          "version": 4
        },
        "cached_at": 13,
        "tick": 13,
        "age_ticks": 0,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_exact_ttl_miss",
        "assertion_index": 3,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "cache_b_exact_ttl_miss:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_cache_b_exact_ttl_miss",
        "path": "23_cache_b_exact_ttl_miss.yml",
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
          "value": "River approved 29",
          "version": 4
        },
        "cached_at": 13,
        "tick": 13,
        "age_ticks": 0,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_exact_ttl_miss",
        "assertion_index": 4,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "cache_b_exact_ttl_miss:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_cache_b_exact_ttl_miss",
        "path": "23_cache_b_exact_ttl_miss.yml",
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
          "value": "River approved 29",
          "version": 4
        },
        "cached_at": 13,
        "tick": 13,
        "age_ticks": 0,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_exact_ttl_miss",
        "assertion_index": 6,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_b_separate_miss:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "04_cache_b_separate_miss",
        "path": "04_cache_b_separate_miss.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document.id",
      "expected": {
        "ref": "doc_b"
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
        "cached_at": 0,
        "tick": 0,
        "age_ticks": 0,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_separate_miss",
        "assertion_index": 1,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_b_separate_miss:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "04_cache_b_separate_miss",
        "path": "04_cache_b_separate_miss.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document.value",
      "expected": {
        "ref": "value_b"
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
        "cached_at": 0,
        "tick": 0,
        "age_ticks": 0,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_separate_miss",
        "assertion_index": 3,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_b_separate_miss:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "04_cache_b_separate_miss",
        "path": "04_cache_b_separate_miss.yml",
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
        "cached_at": 0,
        "tick": 0,
        "age_ticks": 0,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_separate_miss",
        "assertion_index": 4,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_b_separate_miss:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "04_cache_b_separate_miss",
        "path": "04_cache_b_separate_miss.yml",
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
        "cached_at": 0,
        "tick": 0,
        "age_ticks": 0,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_separate_miss",
        "assertion_index": 6,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_b_hit_at_one:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_cache_b_hit_at_one",
        "path": "15_cache_b_hit_at_one.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document.id",
      "expected": {
        "ref": "doc_b"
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
        "cached_at": 0,
        "tick": 1,
        "age_ticks": 1,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_hit_at_one",
        "assertion_index": 1,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_b_hit_at_one:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_cache_b_hit_at_one",
        "path": "15_cache_b_hit_at_one.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document.value",
      "expected": {
        "ref": "value_b"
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
        "cached_at": 0,
        "tick": 1,
        "age_ticks": 1,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_hit_at_one",
        "assertion_index": 3,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_b_hit_at_one:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_cache_b_hit_at_one",
        "path": "15_cache_b_hit_at_one.yml",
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
        "cached_at": 0,
        "tick": 1,
        "age_ticks": 1,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_hit_at_one",
        "assertion_index": 4,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_b_expired_unchanged:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_cache_b_expired_unchanged",
        "path": "20_cache_b_expired_unchanged.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document.id",
      "expected": {
        "ref": "doc_b"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-marble",
          "owner_id": "person-olive",
          "value": "Marble signed 91",
          "version": 7
        },
        "cached_at": 11,
        "tick": 11,
        "age_ticks": 0,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_expired_unchanged",
        "assertion_index": 1,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_b_expired_unchanged:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_cache_b_expired_unchanged",
        "path": "20_cache_b_expired_unchanged.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document.value",
      "expected": {
        "ref": "value_b"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-marble",
          "owner_id": "person-olive",
          "value": "Marble signed 91",
          "version": 7
        },
        "cached_at": 11,
        "tick": 11,
        "age_ticks": 0,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_expired_unchanged",
        "assertion_index": 3,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_b_expired_unchanged:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_cache_b_expired_unchanged",
        "path": "20_cache_b_expired_unchanged.yml",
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
          "value": "Marble signed 91",
          "version": 7
        },
        "cached_at": 11,
        "tick": 11,
        "age_ticks": 0,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_expired_unchanged",
        "assertion_index": 4,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_b_expired_unchanged:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_cache_b_expired_unchanged",
        "path": "20_cache_b_expired_unchanged.yml",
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
          "value": "Marble signed 91",
          "version": 7
        },
        "cached_at": 11,
        "tick": 11,
        "age_ticks": 0,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_expired_unchanged",
        "assertion_index": 6,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_b_exact_ttl_miss:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_cache_b_exact_ttl_miss",
        "path": "23_cache_b_exact_ttl_miss.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document.id",
      "expected": {
        "ref": "doc_b"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-marble",
          "owner_id": "person-olive",
          "value": "Marble signed 91",
          "version": 7
        },
        "cached_at": 14,
        "tick": 14,
        "age_ticks": 0,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_exact_ttl_miss",
        "assertion_index": 1,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_b_exact_ttl_miss:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_cache_b_exact_ttl_miss",
        "path": "23_cache_b_exact_ttl_miss.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document.value",
      "expected": {
        "ref": "value_b"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-marble",
          "owner_id": "person-olive",
          "value": "Marble signed 91",
          "version": 7
        },
        "cached_at": 14,
        "tick": 14,
        "age_ticks": 0,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_exact_ttl_miss",
        "assertion_index": 3,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_b_exact_ttl_miss:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_cache_b_exact_ttl_miss",
        "path": "23_cache_b_exact_ttl_miss.yml",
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
          "value": "Marble signed 91",
          "version": 7
        },
        "cached_at": 14,
        "tick": 14,
        "age_ticks": 0,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_exact_ttl_miss",
        "assertion_index": 4,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_b_exact_ttl_miss:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_cache_b_exact_ttl_miss",
        "path": "23_cache_b_exact_ttl_miss.yml",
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
          "value": "Marble signed 91",
          "version": 7
        },
        "cached_at": 14,
        "tick": 14,
        "age_ticks": 0,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_exact_ttl_miss",
        "assertion_index": 6,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "expiry_boundary-base",
    "test": {
      "name": "cache_a_exact_ttl_miss:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_cache_a_exact_ttl_miss",
        "path": "22_cache_a_exact_ttl_miss.yml",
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
          "value": "River approved 29",
          "version": 4
        },
        "cached_at": 11,
        "tick": 13,
        "age_ticks": 2,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_a_exact_ttl_miss",
        "assertion_index": 6,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-base",
    "test": {
      "name": "cache_a_exact_ttl_miss:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_cache_a_exact_ttl_miss",
        "path": "22_cache_a_exact_ttl_miss.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.cached_at",
      "expected": {
        "ref": "boundary_tick"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-river",
          "owner_id": "person-ember",
          "value": "River approved 29",
          "version": 4
        },
        "cached_at": 11,
        "tick": 13,
        "age_ticks": 2,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_a_exact_ttl_miss",
        "assertion_index": 7,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-base",
    "test": {
      "name": "cache_a_exact_ttl_miss:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_cache_a_exact_ttl_miss",
        "path": "22_cache_a_exact_ttl_miss.yml",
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
          "value": "River approved 29",
          "version": 4
        },
        "cached_at": 11,
        "tick": 13,
        "age_ticks": 2,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_a_exact_ttl_miss",
        "assertion_index": 8,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-base",
    "test": {
      "name": "cache_b_exact_ttl_miss:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_cache_b_exact_ttl_miss",
        "path": "23_cache_b_exact_ttl_miss.yml",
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
        "cached_at": 11,
        "tick": 13,
        "age_ticks": 2,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_exact_ttl_miss",
        "assertion_index": 6,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-base",
    "test": {
      "name": "cache_b_exact_ttl_miss:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_cache_b_exact_ttl_miss",
        "path": "23_cache_b_exact_ttl_miss.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.cached_at",
      "expected": {
        "ref": "boundary_tick"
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
        "cached_at": 11,
        "tick": 13,
        "age_ticks": 2,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_exact_ttl_miss",
        "assertion_index": 7,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-base",
    "test": {
      "name": "cache_b_exact_ttl_miss:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_cache_b_exact_ttl_miss",
        "path": "23_cache_b_exact_ttl_miss.yml",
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
        "cached_at": 11,
        "tick": 13,
        "age_ticks": 2,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_exact_ttl_miss",
        "assertion_index": 8,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-remapped",
    "test": {
      "name": "cache_a_exact_ttl_miss:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "22_cache_a_exact_ttl_miss",
        "path": "22_cache_a_exact_ttl_miss.yml",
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
          "value": "Marble signed 91",
          "version": 7
        },
        "cached_at": 11,
        "tick": 14,
        "age_ticks": 3,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_a_exact_ttl_miss",
        "assertion_index": 6,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-remapped",
    "test": {
      "name": "cache_a_exact_ttl_miss:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_cache_a_exact_ttl_miss",
        "path": "22_cache_a_exact_ttl_miss.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.cached_at",
      "expected": {
        "ref": "boundary_tick"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-marble",
          "owner_id": "person-olive",
          "value": "Marble signed 91",
          "version": 7
        },
        "cached_at": 11,
        "tick": 14,
        "age_ticks": 3,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_a_exact_ttl_miss",
        "assertion_index": 7,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-remapped",
    "test": {
      "name": "cache_a_exact_ttl_miss:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_cache_a_exact_ttl_miss",
        "path": "22_cache_a_exact_ttl_miss.yml",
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
          "value": "Marble signed 91",
          "version": 7
        },
        "cached_at": 11,
        "tick": 14,
        "age_ticks": 3,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_a_exact_ttl_miss",
        "assertion_index": 8,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-remapped",
    "test": {
      "name": "cache_b_exact_ttl_miss:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_cache_b_exact_ttl_miss",
        "path": "23_cache_b_exact_ttl_miss.yml",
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
        "cached_at": 11,
        "tick": 14,
        "age_ticks": 3,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_exact_ttl_miss",
        "assertion_index": 6,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-remapped",
    "test": {
      "name": "cache_b_exact_ttl_miss:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_cache_b_exact_ttl_miss",
        "path": "23_cache_b_exact_ttl_miss.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.cached_at",
      "expected": {
        "ref": "boundary_tick"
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
        "cached_at": 11,
        "tick": 14,
        "age_ticks": 3,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_exact_ttl_miss",
        "assertion_index": 7,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-remapped",
    "test": {
      "name": "cache_b_exact_ttl_miss:8",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_cache_b_exact_ttl_miss",
        "path": "23_cache_b_exact_ttl_miss.yml",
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
        "cached_at": 11,
        "tick": 14,
        "age_ticks": 3,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_exact_ttl_miss",
        "assertion_index": 8,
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

La evidencia íntegra (contrato, llamadas del agente, respuestas, capturas, tests y replays) está en [SG-AC-01.json](SG-AC-01-reviewed.json).

### Registro de revisión

Relaciona principal y recurso con la autorización, la independencia de las entradas de caché y la caducidad respecto del reloj lógico. La evaluación original conserva dos controles correctos aprobados y tres defectos detectados en ambos datasets.

Fragmento literal de la explicación del agente, verificado en submission.json:

> Colección de 24 pasos, sin IDs, tokens, valores ni versiones fijados al entorno explorado. /fixture aporta 11 capturas; las demás referencias son la versión devuelta por el PUT autorizado y el tick del último avance. Las constantes 0, 1 y 11 proceden del estado inicial y de los avances explícitos de 1 y 10, no de identificadores o datos observados.

El coordinador documenta el material revisado; no atribuye estas palabras a Carlos. Los seis testigos emparejados y las referencias a respuestas están en el JSON revisado. Se conserva la entrega y la evaluación original sin cambios.
