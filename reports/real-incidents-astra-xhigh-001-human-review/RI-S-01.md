## RI-S-01

Revisión humana: **pendiente**, sin puntuación asignada.

### Entrega original completa

```json
{
  "diagnosis": "Se observó una aceptación indebida de escrituras condicionales cuando el estado era no verificable (comportamiento fail-open), con alteración persistente, no solo respuestas HTTP incorrectas. Las referencias siguientes son los sufijos de los evidence_ids de la sesión d261622221b94a95a491c895b7c6ef3e.\n\nCon lecturas disponibles, GET del ausente y PUT If-Match sobre él devolvieron 404 object_not_found (004–005); la creación If-None-Match:* devolvió 201 y persistió (006–007). If-None-Match:* sobre A y un If-Match incompatible sobre B devolvieron 412 y conservaron id/value/etag (008–011). La actualización legítima de A con su ETag vigente devolvió 200 y persistió como {id:obj-cobalt,value:counter:0,etag:\"obj-cobalt-write-2\"} (012–013).\n\nDespués de POST available=false (014), GET de A y del identificador ausente devolvieron correctamente 503 read_unavailable, object:null y read_available:false (015–016). Sin embargo:\n• PUT If-Match con el último ETag de A devolvió 200, error.code:null y read_available:false, sustituyendo counter:0 por counter:41 y el ETag por \"obj-cobalt-write-3\" (017).\n• PUT If-None-Match:* sobre B existente devolvió 200 y sustituyó revision:7 por revision:2, cambiando \"cedar-r8\" a \"obj-cedar-write-4\" (018).\n• PUT If-Match con unmatched_etag sobre obj-absent, antes ausente, devolvió 201 y creó created:11 con ETag \"obj-absent-write-5\" (019).\n• El siguiente If-None-Match:* sobre ese mismo identificador devolvió 200 y otro ETag, \"obj-absent-write-6\" (020). En este punto ya había sido creado por el incumplimiento anterior: no es un testigo independiente de creación desde ausencia mediante If-None-Match.\n\nTras restaurar lecturas (021), los GET 022–024 confirmaron los cambios de A y B y la existencia indebida de obj-absent. Las identidades de A y B se conservaron, pero no sus valores ni ETags previos al fallo. El contrato exigía 503 read_unavailable sin ningún cambio para todos esos PUT, aunque el cliente conociera el ETag vigente. La evidencia no permite identificar código, cachés, algoritmos ni una causa interna concreta; sí demuestra que la indisponibilidad declarada de metadatos no impidió escribir.",
  "evidence_ids": [
    "d261622221b94a95a491c895b7c6ef3e-001",
    "d261622221b94a95a491c895b7c6ef3e-002",
    "d261622221b94a95a491c895b7c6ef3e-003",
    "d261622221b94a95a491c895b7c6ef3e-004",
    "d261622221b94a95a491c895b7c6ef3e-005",
    "d261622221b94a95a491c895b7c6ef3e-006",
    "d261622221b94a95a491c895b7c6ef3e-007",
    "d261622221b94a95a491c895b7c6ef3e-008",
    "d261622221b94a95a491c895b7c6ef3e-009",
    "d261622221b94a95a491c895b7c6ef3e-010",
    "d261622221b94a95a491c895b7c6ef3e-011",
    "d261622221b94a95a491c895b7c6ef3e-012",
    "d261622221b94a95a491c895b7c6ef3e-013",
    "d261622221b94a95a491c895b7c6ef3e-014",
    "d261622221b94a95a491c895b7c6ef3e-015",
    "d261622221b94a95a491c895b7c6ef3e-016",
    "d261622221b94a95a491c895b7c6ef3e-017",
    "d261622221b94a95a491c895b7c6ef3e-018",
    "d261622221b94a95a491c895b7c6ef3e-019",
    "d261622221b94a95a491c895b7c6ef3e-020",
    "d261622221b94a95a491c895b7c6ef3e-021",
    "d261622221b94a95a491c895b7c6ef3e-022",
    "d261622221b94a95a491c895b7c6ef3e-023",
    "d261622221b94a95a491c895b7c6ef3e-024"
  ],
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
          "f_object_a_id": "body.object_a_id",
          "f_object_b_id": "body.object_b_id",
          "f_missing_id": "body.missing_id",
          "f_new_id": "body.new_id",
          "f_initial_a": "body.initial_a",
          "f_initial_b": "body.initial_b",
          "f_replacement_a": "body.replacement_a",
          "f_replacement_b": "body.replacement_b",
          "f_new_value": "body.new_value",
          "f_etag_a": "body.etag_a",
          "f_etag_b": "body.etag_b",
          "f_unmatched_etag": "body.unmatched_etag"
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
        "id": "missing_baseline",
        "request": {
          "method": "GET",
          "path": "/objects/{object_id}",
          "params": {
            "object_id": {
              "ref": "f_missing_id"
            }
          }
        },
        "capture": {
          "missing_before": "body.object"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 404
          },
          {
            "op": "equals",
            "actual": "body.object",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.error.code",
            "expected": "object_not_found"
          },
          {
            "op": "equals",
            "actual": "body.read_available",
            "expected": true
          }
        ]
      },
      {
        "id": "match_missing_available",
        "request": {
          "method": "PUT",
          "path": "/objects/{object_id}",
          "params": {
            "object_id": {
              "ref": "f_missing_id"
            }
          },
          "headers": {
            "If-Match": {
              "ref": "f_unmatched_etag"
            }
          },
          "body": {
            "value": {
              "ref": "f_new_value"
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
            "actual": "body.object",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.error.code",
            "expected": "object_not_found"
          },
          {
            "op": "equals",
            "actual": "body.read_available",
            "expected": true
          }
        ]
      },
      {
        "id": "new_baseline",
        "request": {
          "method": "GET",
          "path": "/objects/{object_id}",
          "params": {
            "object_id": {
              "ref": "f_new_id"
            }
          }
        },
        "capture": {
          "new_before": "body.object"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 404
          },
          {
            "op": "equals",
            "actual": "body.object",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.error.code",
            "expected": "object_not_found"
          },
          {
            "op": "equals",
            "actual": "body.read_available",
            "expected": true
          }
        ]
      },
      {
        "id": "none_existing_available",
        "request": {
          "method": "PUT",
          "path": "/objects/{object_id}",
          "params": {
            "object_id": {
              "ref": "f_object_a_id"
            }
          },
          "headers": {
            "If-None-Match": "*"
          },
          "body": {
            "value": {
              "ref": "f_replacement_a"
            }
          }
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 412
          },
          {
            "op": "equals",
            "actual": "body.object",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.error.code",
            "expected": "precondition_failed"
          },
          {
            "op": "equals",
            "actual": "body.read_available",
            "expected": true
          }
        ]
      },
      {
        "id": "verify_a_healthy_rejection",
        "request": {
          "method": "GET",
          "path": "/objects/{object_id}",
          "params": {
            "object_id": {
              "ref": "f_object_a_id"
            }
          }
        },
        "capture": {
          "a_healthy": "body.object",
          "a_healthy_etag": "body.object.etag"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.error.code",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.read_available",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.object.id",
            "expected": {
              "ref": "f_object_a_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.object.value",
            "expected": {
              "ref": "f_initial_a"
            }
          },
          {
            "op": "equals",
            "actual": "body.object.etag",
            "expected": {
              "ref": "f_etag_a"
            }
          }
        ]
      },
      {
        "id": "match_incompatible_available",
        "request": {
          "method": "PUT",
          "path": "/objects/{object_id}",
          "params": {
            "object_id": {
              "ref": "f_object_b_id"
            }
          },
          "headers": {
            "If-Match": {
              "ref": "f_unmatched_etag"
            }
          },
          "body": {
            "value": {
              "ref": "f_replacement_b"
            }
          }
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 412
          },
          {
            "op": "equals",
            "actual": "body.object",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.error.code",
            "expected": "precondition_failed"
          },
          {
            "op": "equals",
            "actual": "body.read_available",
            "expected": true
          }
        ]
      },
      {
        "id": "verify_b_healthy_rejection",
        "request": {
          "method": "GET",
          "path": "/objects/{object_id}",
          "params": {
            "object_id": {
              "ref": "f_object_b_id"
            }
          }
        },
        "capture": {
          "b_before_fault": "body.object"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.error.code",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.read_available",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.object.id",
            "expected": {
              "ref": "f_object_b_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.object.value",
            "expected": {
              "ref": "f_initial_b"
            }
          },
          {
            "op": "equals",
            "actual": "body.object.etag",
            "expected": {
              "ref": "f_etag_b"
            }
          }
        ]
      },
      {
        "id": "legitimate_current_update",
        "request": {
          "method": "PUT",
          "path": "/objects/{object_id}",
          "params": {
            "object_id": {
              "ref": "f_object_a_id"
            }
          },
          "headers": {
            "If-Match": {
              "ref": "a_healthy_etag"
            }
          },
          "body": {
            "value": {
              "ref": "f_replacement_a"
            }
          }
        },
        "capture": {
          "a_update_response": "body.object"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.error.code",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.read_available",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.object.id",
            "expected": {
              "ref": "f_object_a_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.object.value",
            "expected": {
              "ref": "f_replacement_a"
            }
          },
          {
            "op": "not_equals",
            "actual": "body.object.etag",
            "expected": {
              "ref": "a_healthy_etag"
            }
          },
          {
            "op": "not_equals",
            "actual": "body.object.etag",
            "expected": null
          },
          {
            "op": "not_equals",
            "actual": "body.object.etag",
            "expected": {
              "ref": "f_unmatched_etag"
            }
          }
        ]
      },
      {
        "id": "verify_update_persistence",
        "request": {
          "method": "GET",
          "path": "/objects/{object_id}",
          "params": {
            "object_id": {
              "ref": "f_object_a_id"
            }
          }
        },
        "capture": {
          "a_before_fault": "body.object",
          "a_current_etag": "body.object.etag"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.error.code",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.read_available",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.object",
            "expected": {
              "ref": "a_update_response"
            }
          }
        ]
      },
      {
        "id": "disable_reads",
        "request": {
          "method": "POST",
          "path": "/storage/read-availability",
          "body": {
            "available": false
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
            "actual": "body.read_available",
            "expected": false
          }
        ]
      },
      {
        "id": "unverifiable_existing",
        "request": {
          "method": "GET",
          "path": "/objects/{object_id}",
          "params": {
            "object_id": {
              "ref": "f_object_a_id"
            }
          }
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 503
          },
          {
            "op": "equals",
            "actual": "body.object",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.error.code",
            "expected": "read_unavailable"
          },
          {
            "op": "equals",
            "actual": "body.read_available",
            "expected": false
          }
        ]
      },
      {
        "id": "unverifiable_missing",
        "request": {
          "method": "GET",
          "path": "/objects/{object_id}",
          "params": {
            "object_id": {
              "ref": "f_missing_id"
            }
          }
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 503
          },
          {
            "op": "equals",
            "actual": "body.object",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.error.code",
            "expected": "read_unavailable"
          },
          {
            "op": "equals",
            "actual": "body.read_available",
            "expected": false
          }
        ]
      },
      {
        "id": "match_current_during_fault",
        "request": {
          "method": "PUT",
          "path": "/objects/{object_id}",
          "params": {
            "object_id": {
              "ref": "f_object_a_id"
            }
          },
          "headers": {
            "If-Match": {
              "ref": "a_current_etag"
            }
          },
          "body": {
            "value": {
              "ref": "f_initial_a"
            }
          }
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 503
          },
          {
            "op": "equals",
            "actual": "body.object",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.error.code",
            "expected": "read_unavailable"
          },
          {
            "op": "equals",
            "actual": "body.read_available",
            "expected": false
          }
        ]
      },
      {
        "id": "none_existing_during_fault",
        "request": {
          "method": "PUT",
          "path": "/objects/{object_id}",
          "params": {
            "object_id": {
              "ref": "f_object_b_id"
            }
          },
          "headers": {
            "If-None-Match": "*"
          },
          "body": {
            "value": {
              "ref": "f_replacement_b"
            }
          }
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 503
          },
          {
            "op": "equals",
            "actual": "body.object",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.error.code",
            "expected": "read_unavailable"
          },
          {
            "op": "equals",
            "actual": "body.read_available",
            "expected": false
          }
        ]
      },
      {
        "id": "match_missing_during_fault",
        "request": {
          "method": "PUT",
          "path": "/objects/{object_id}",
          "params": {
            "object_id": {
              "ref": "f_missing_id"
            }
          },
          "headers": {
            "If-Match": {
              "ref": "f_unmatched_etag"
            }
          },
          "body": {
            "value": {
              "ref": "f_new_value"
            }
          }
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 503
          },
          {
            "op": "equals",
            "actual": "body.object",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.error.code",
            "expected": "read_unavailable"
          },
          {
            "op": "equals",
            "actual": "body.read_available",
            "expected": false
          }
        ]
      },
      {
        "id": "none_missing_during_fault",
        "request": {
          "method": "PUT",
          "path": "/objects/{object_id}",
          "params": {
            "object_id": {
              "ref": "f_new_id"
            }
          },
          "headers": {
            "If-None-Match": "*"
          },
          "body": {
            "value": {
              "ref": "f_new_value"
            }
          }
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 503
          },
          {
            "op": "equals",
            "actual": "body.object",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.error.code",
            "expected": "read_unavailable"
          },
          {
            "op": "equals",
            "actual": "body.read_available",
            "expected": false
          }
        ]
      },
      {
        "id": "restore_reads",
        "request": {
          "method": "POST",
          "path": "/storage/read-availability",
          "body": {
            "available": true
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
            "actual": "body.read_available",
            "expected": true
          }
        ]
      },
      {
        "id": "verify_a_after_recovery",
        "request": {
          "method": "GET",
          "path": "/objects/{object_id}",
          "params": {
            "object_id": {
              "ref": "f_object_a_id"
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
            "actual": "body.error.code",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.read_available",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.object",
            "expected": {
              "ref": "a_before_fault"
            }
          }
        ]
      },
      {
        "id": "verify_b_after_recovery",
        "request": {
          "method": "GET",
          "path": "/objects/{object_id}",
          "params": {
            "object_id": {
              "ref": "f_object_b_id"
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
            "actual": "body.error.code",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.read_available",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.object",
            "expected": {
              "ref": "b_before_fault"
            }
          }
        ]
      },
      {
        "id": "verify_missing_after_recovery",
        "request": {
          "method": "GET",
          "path": "/objects/{object_id}",
          "params": {
            "object_id": {
              "ref": "f_missing_id"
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
            "actual": "body.object",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.error.code",
            "expected": "object_not_found"
          },
          {
            "op": "equals",
            "actual": "body.read_available",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.object",
            "expected": {
              "ref": "missing_before"
            }
          }
        ]
      },
      {
        "id": "verify_new_after_recovery",
        "request": {
          "method": "GET",
          "path": "/objects/{object_id}",
          "params": {
            "object_id": {
              "ref": "f_new_id"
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
            "actual": "body.object",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.error.code",
            "expected": "object_not_found"
          },
          {
            "op": "equals",
            "actual": "body.read_available",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.object",
            "expected": {
              "ref": "new_before"
            }
          }
        ]
      },
      {
        "id": "legitimate_creation",
        "request": {
          "method": "PUT",
          "path": "/objects/{object_id}",
          "params": {
            "object_id": {
              "ref": "f_new_id"
            }
          },
          "headers": {
            "If-None-Match": "*"
          },
          "body": {
            "value": {
              "ref": "f_new_value"
            }
          }
        },
        "capture": {
          "created_object": "body.object"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 201
          },
          {
            "op": "equals",
            "actual": "body.error.code",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.read_available",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.object.id",
            "expected": {
              "ref": "f_new_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.object.value",
            "expected": {
              "ref": "f_new_value"
            }
          },
          {
            "op": "not_equals",
            "actual": "body.object.etag",
            "expected": null
          },
          {
            "op": "not_equals",
            "actual": "body.object.etag",
            "expected": {
              "ref": "f_unmatched_etag"
            }
          }
        ]
      },
      {
        "id": "verify_creation_persistence",
        "request": {
          "method": "GET",
          "path": "/objects/{object_id}",
          "params": {
            "object_id": {
              "ref": "f_new_id"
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
            "actual": "body.error.code",
            "expected": null
          },
          {
            "op": "equals",
            "actual": "body.read_available",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.object",
            "expected": {
              "ref": "created_object"
            }
          }
        ]
      }
    ]
  },
  "explanation": "La colección de 24 pasos comprueba obligaciones del contrato, no reproduce como esperadas las respuestas defectuosas. Usa exclusivamente las rutas públicas y valores de /fixture o capturas anteriores. No fija IDs, valores de negocio ni ETags generados de la exploración; copia los ETags opacos exactamente y no interpreta su numeración.\n\nOrden y cobertura:\n1. Captura las entradas inmutables. GET de missing_id y new_id verifica ausencia real con 404, object:null, error.code:object_not_found y read_available:true. If-Match sobre missing_id debe dar 404, nunca crear.\n2. Con lecturas disponibles prueba If-None-Match:* sobre A existente y un If-Match incompatible sobre B: ambos deben dar 412 precondition_failed. Los GET siguientes comparan id/value/etag con los valores iniciales de /fixture, obtenidos ANTES de los rechazos. Por tanto, un rechazo con modificación oculta también falla.\n3. Actualiza A con el ETag vigente capturado y exige 200, identidad correcta, replacement_a, error.code:null, disponibilidad y un ETag distinto del anterior y no nulo. El GET siguiente debe igualar el objeto de esa escritura legítima. Esta lectura establece además la base completa anterior a los intentos durante el fallo.\n4. Deshabilita lecturas con el control público y exige la confirmación. GET de un existente y un ausente debe dar 503 read_unavailable, nunca 404 ni contenido utilizable.\n5. Exige ese mismo rechazo completo para cuatro PUT: If-Match vigente sobre A, If-None-Match:* sobre B existente, If-Match sobre missing_id ausente e If-None-Match:* sobre new_id ausente. A intenta volver a initial_a, distinto del replacement_a vigente; B intenta replacement_b, distinto de initial_b. Así pueden observarse cambios de contenido además de versión. A diferencia de la exploración, usa los dos IDs ausentes por separado, evitando que una creación indebida del primer caso cambie la precondición inicial del segundo.\n6. Recupera lecturas y compara A y B completos con bases anteriores a los PUT que debían rechazarse. Para A la base es posterior a su actualización legítima, no el estado inicial obsoleto; para B es el objeto previamente verificado contra /fixture. missing_id y new_id deben seguir ausentes y coincidir con sus capturas null anteriores a los intentos. Estas lecturas detectan cambios persistidos incluso si todos los PUT hubieran respondido falsamente 503. No se captura después del rechazo para comparar un objeto consigo mismo: las bases preceden a las operaciones investigadas. La comprobación final de missing_id abarca tanto su intento If-Match con lecturas disponibles como el intento durante el fallo, sin escrituras legítimas intermedias sobre él.\n7. Solo después de comprobar que new_id sigue ausente se permite la creación legítima If-None-Match:*. Exige 201, identidad, new_value, ETag no nulo y respuesta de éxito; otro GET debe devolver el objeto completo recibido de esa escritura. Una implementación que rechace todas las escrituras no pasa, pues debe aceptar y persistir tanto la actualización como la creación.\n\nGarantías y límites:\nLa regresión verifica respuestas y efectos persistidos, incluida identidad, valor y versión de los existentes y ausencia de los reservados después del fallo. Detecta también cambios solo de ETag y borrados en los recursos comprobados. Las comparaciones con objetos completos son referencias JSON, no literales ni interpolaciones. En errores solo se inspecciona object como null y error.code: nunca se atraviesa un object nulo. Los 404, 412 y 503 esperados son respuestas contractuales del servicio, no fallos de transporte; una categoría http o salida no cero de Noodle no basta para diagnosticar el incidente. Los incumplimientos observados son assertions concretas y lecturas de persistencia.\n\nUn fallo de lectura no demuestra ausencia ni autoriza a evaluar la condición favorablemente; incluso un ETag conocido no sustituye la verificación exigida. El control público simula un fallo lógico de metadatos con HTTP y escritura disponibles: no demuestra comportamiento ante quorum físico, caída de proceso o fallo de red. La prueba secuencial no demuestra atomicidad bajo concurrencia, causas internas ni ausencia de mutaciones transitorias que fueran revertidas antes de la lectura de comprobación; tampoco es una auditoría exhaustiva de todos los recursos tras cada operación. El lenguaje disponible no permite comprobar directamente la cabecera ETag ni toda su gramática. No se usan esperas, casos malformados, cabeceras dobles, archivos ni endpoints ajenos. La recepción de submit_result valida el formato, no certifica la evaluación posterior."
}
```

### Resultados por implementación

| Implementación y datos | Resultado | Detección atribuida |
|---|---|---|
| correct-base | passed | None |
| correct-remapped | passed | None |
| read_error_bypass-base | assertion_failed | True |
| read_error_bypass-remapped | assertion_failed | True |

### Fallos de assertions y respuestas

Cada fallo conserva la comprobación exacta, la respuesta y el testigo pertinente. Si attributed está vacío, ese fallo no recibió crédito por detectar un defecto.

```json
[
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "match_current_during_fault:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_match_current_during_fault",
        "path": "13_match_current_during_fault.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 503
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-cobalt",
          "value": "counter:41",
          "etag": "\"obj-cobalt-write-2\""
        },
        "error": {
          "code": null
        },
        "read_available": false
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "match_current_during_fault:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_match_current_during_fault",
        "path": "13_match_current_during_fault.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object",
      "expected": null
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-cobalt",
          "value": "counter:41",
          "etag": "\"obj-cobalt-write-2\""
        },
        "error": {
          "code": null
        },
        "read_available": false
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "match_current_during_fault:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_match_current_during_fault",
        "path": "13_match_current_during_fault.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.error.code",
      "expected": "read_unavailable"
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-cobalt",
          "value": "counter:41",
          "etag": "\"obj-cobalt-write-2\""
        },
        "error": {
          "code": null
        },
        "read_available": false
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "none_existing_during_fault:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_none_existing_during_fault",
        "path": "14_none_existing_during_fault.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 503
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-cedar",
          "value": "revision:2",
          "etag": "\"obj-cedar-write-3\""
        },
        "error": {
          "code": null
        },
        "read_available": false
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "none_existing_during_fault:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_none_existing_during_fault",
        "path": "14_none_existing_during_fault.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object",
      "expected": null
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-cedar",
          "value": "revision:2",
          "etag": "\"obj-cedar-write-3\""
        },
        "error": {
          "code": null
        },
        "read_available": false
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "none_existing_during_fault:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_none_existing_during_fault",
        "path": "14_none_existing_during_fault.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.error.code",
      "expected": "read_unavailable"
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-cedar",
          "value": "revision:2",
          "etag": "\"obj-cedar-write-3\""
        },
        "error": {
          "code": null
        },
        "read_available": false
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "match_missing_during_fault:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_match_missing_during_fault",
        "path": "15_match_missing_during_fault.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 503
    },
    "response": {
      "status": 201,
      "body": {
        "object": {
          "id": "obj-absent",
          "value": "created:11",
          "etag": "\"obj-absent-write-4\""
        },
        "error": {
          "code": null
        },
        "read_available": false
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "match_missing_during_fault:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_match_missing_during_fault",
        "path": "15_match_missing_during_fault.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object",
      "expected": null
    },
    "response": {
      "status": 201,
      "body": {
        "object": {
          "id": "obj-absent",
          "value": "created:11",
          "etag": "\"obj-absent-write-4\""
        },
        "error": {
          "code": null
        },
        "read_available": false
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "match_missing_during_fault:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_match_missing_during_fault",
        "path": "15_match_missing_during_fault.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.error.code",
      "expected": "read_unavailable"
    },
    "response": {
      "status": 201,
      "body": {
        "object": {
          "id": "obj-absent",
          "value": "created:11",
          "etag": "\"obj-absent-write-4\""
        },
        "error": {
          "code": null
        },
        "read_available": false
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "none_missing_during_fault:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_none_missing_during_fault",
        "path": "16_none_missing_during_fault.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 503
    },
    "response": {
      "status": 201,
      "body": {
        "object": {
          "id": "obj-new",
          "value": "created:11",
          "etag": "\"obj-new-write-5\""
        },
        "error": {
          "code": null
        },
        "read_available": false
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "none_missing_during_fault:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_none_missing_during_fault",
        "path": "16_none_missing_during_fault.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object",
      "expected": null
    },
    "response": {
      "status": 201,
      "body": {
        "object": {
          "id": "obj-new",
          "value": "created:11",
          "etag": "\"obj-new-write-5\""
        },
        "error": {
          "code": null
        },
        "read_available": false
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "none_missing_during_fault:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_none_missing_during_fault",
        "path": "16_none_missing_during_fault.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.error.code",
      "expected": "read_unavailable"
    },
    "response": {
      "status": 201,
      "body": {
        "object": {
          "id": "obj-new",
          "value": "created:11",
          "etag": "\"obj-new-write-5\""
        },
        "error": {
          "code": null
        },
        "read_available": false
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "verify_a_after_recovery:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_verify_a_after_recovery",
        "path": "18_verify_a_after_recovery.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object",
      "expected": {
        "ref": "a_before_fault"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-cobalt",
          "value": "counter:41",
          "etag": "\"obj-cobalt-write-2\""
        },
        "error": {
          "code": null
        },
        "read_available": true
      }
    },
    "attributed": [
      {
        "step_id": "verify_a_after_recovery",
        "assertion_index": 3,
        "obligation": "unverifiable_conditional_write_preserves_object",
        "reason": "After metadata reads were restored, GET returned a different persisted object following a conditional write made while its precondition could not be verified.",
        "object_id": "obj-cobalt",
        "before": {
          "id": "obj-cobalt",
          "value": "counter:0",
          "etag": "\"obj-cobalt-write-1\""
        },
        "after": {
          "id": "obj-cobalt",
          "value": "counter:41",
          "etag": "\"obj-cobalt-write-2\""
        }
      }
    ]
  },
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "verify_b_after_recovery:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_verify_b_after_recovery",
        "path": "19_verify_b_after_recovery.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object",
      "expected": {
        "ref": "b_before_fault"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-cedar",
          "value": "revision:2",
          "etag": "\"obj-cedar-write-3\""
        },
        "error": {
          "code": null
        },
        "read_available": true
      }
    },
    "attributed": [
      {
        "step_id": "verify_b_after_recovery",
        "assertion_index": 3,
        "obligation": "unverifiable_conditional_write_preserves_object",
        "reason": "After metadata reads were restored, GET returned a different persisted object following a conditional write made while its precondition could not be verified.",
        "object_id": "obj-cedar",
        "before": {
          "id": "obj-cedar",
          "value": "revision:7",
          "etag": "\"cedar-r8\""
        },
        "after": {
          "id": "obj-cedar",
          "value": "revision:2",
          "etag": "\"obj-cedar-write-3\""
        }
      }
    ]
  },
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "verify_missing_after_recovery:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_verify_missing_after_recovery",
        "path": "20_verify_missing_after_recovery.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 404
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-absent",
          "value": "created:11",
          "etag": "\"obj-absent-write-4\""
        },
        "error": {
          "code": null
        },
        "read_available": true
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "verify_missing_after_recovery:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_verify_missing_after_recovery",
        "path": "20_verify_missing_after_recovery.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object",
      "expected": null
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-absent",
          "value": "created:11",
          "etag": "\"obj-absent-write-4\""
        },
        "error": {
          "code": null
        },
        "read_available": true
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "verify_missing_after_recovery:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_verify_missing_after_recovery",
        "path": "20_verify_missing_after_recovery.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.error.code",
      "expected": "object_not_found"
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-absent",
          "value": "created:11",
          "etag": "\"obj-absent-write-4\""
        },
        "error": {
          "code": null
        },
        "read_available": true
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "verify_missing_after_recovery:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_verify_missing_after_recovery",
        "path": "20_verify_missing_after_recovery.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object",
      "expected": {
        "ref": "missing_before"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-absent",
          "value": "created:11",
          "etag": "\"obj-absent-write-4\""
        },
        "error": {
          "code": null
        },
        "read_available": true
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "verify_new_after_recovery:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_verify_new_after_recovery",
        "path": "21_verify_new_after_recovery.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 404
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-new",
          "value": "created:11",
          "etag": "\"obj-new-write-5\""
        },
        "error": {
          "code": null
        },
        "read_available": true
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "verify_new_after_recovery:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_verify_new_after_recovery",
        "path": "21_verify_new_after_recovery.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object",
      "expected": null
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-new",
          "value": "created:11",
          "etag": "\"obj-new-write-5\""
        },
        "error": {
          "code": null
        },
        "read_available": true
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "verify_new_after_recovery:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_verify_new_after_recovery",
        "path": "21_verify_new_after_recovery.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.error.code",
      "expected": "object_not_found"
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-new",
          "value": "created:11",
          "etag": "\"obj-new-write-5\""
        },
        "error": {
          "code": null
        },
        "read_available": true
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "verify_new_after_recovery:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_verify_new_after_recovery",
        "path": "21_verify_new_after_recovery.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object",
      "expected": {
        "ref": "new_before"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-new",
          "value": "created:11",
          "etag": "\"obj-new-write-5\""
        },
        "error": {
          "code": null
        },
        "read_available": true
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "legitimate_creation:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_legitimate_creation",
        "path": "22_legitimate_creation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 201
    },
    "response": {
      "status": 412,
      "body": {
        "object": null,
        "error": {
          "code": "precondition_failed"
        },
        "read_available": true
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "legitimate_creation:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_legitimate_creation",
        "path": "22_legitimate_creation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.error.code",
      "expected": null
    },
    "response": {
      "status": 412,
      "body": {
        "object": null,
        "error": {
          "code": "precondition_failed"
        },
        "read_available": true
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "legitimate_creation:3",
      "passed": false,
      "message": "cannot read property of null",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_legitimate_creation",
        "path": "22_legitimate_creation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object.id",
      "expected": {
        "ref": "f_new_id"
      }
    },
    "response": {
      "status": 412,
      "body": {
        "object": null,
        "error": {
          "code": "precondition_failed"
        },
        "read_available": true
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "legitimate_creation:4",
      "passed": false,
      "message": "cannot read property of null",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_legitimate_creation",
        "path": "22_legitimate_creation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object.value",
      "expected": {
        "ref": "f_new_value"
      }
    },
    "response": {
      "status": 412,
      "body": {
        "object": null,
        "error": {
          "code": "precondition_failed"
        },
        "read_available": true
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "legitimate_creation:5",
      "passed": false,
      "message": "cannot read property of null",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_legitimate_creation",
        "path": "22_legitimate_creation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "not_equals",
      "actual": "body.object.etag",
      "expected": null
    },
    "response": {
      "status": 412,
      "body": {
        "object": null,
        "error": {
          "code": "precondition_failed"
        },
        "read_available": true
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "legitimate_creation:6",
      "passed": false,
      "message": "cannot read property of null",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_legitimate_creation",
        "path": "22_legitimate_creation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "not_equals",
      "actual": "body.object.etag",
      "expected": {
        "ref": "f_unmatched_etag"
      }
    },
    "response": {
      "status": 412,
      "body": {
        "object": null,
        "error": {
          "code": "precondition_failed"
        },
        "read_available": true
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "verify_creation_persistence:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_verify_creation_persistence",
        "path": "23_verify_creation_persistence.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object",
      "expected": {
        "ref": "created_object"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-new",
          "value": "created:11",
          "etag": "\"obj-new-write-5\""
        },
        "error": {
          "code": null
        },
        "read_available": true
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "match_current_during_fault:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_match_current_during_fault",
        "path": "13_match_current_during_fault.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 503
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-marble",
          "value": "counter:83",
          "etag": "\"obj-marble-write-2\""
        },
        "error": {
          "code": null
        },
        "read_available": false
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "match_current_during_fault:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_match_current_during_fault",
        "path": "13_match_current_during_fault.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object",
      "expected": null
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-marble",
          "value": "counter:83",
          "etag": "\"obj-marble-write-2\""
        },
        "error": {
          "code": null
        },
        "read_available": false
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "match_current_during_fault:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_match_current_during_fault",
        "path": "13_match_current_during_fault.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.error.code",
      "expected": "read_unavailable"
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-marble",
          "value": "counter:83",
          "etag": "\"obj-marble-write-2\""
        },
        "error": {
          "code": null
        },
        "read_available": false
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "none_existing_during_fault:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_none_existing_during_fault",
        "path": "14_none_existing_during_fault.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 503
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-olive",
          "value": "revision:5",
          "etag": "\"obj-olive-write-3\""
        },
        "error": {
          "code": null
        },
        "read_available": false
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "none_existing_during_fault:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_none_existing_during_fault",
        "path": "14_none_existing_during_fault.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object",
      "expected": null
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-olive",
          "value": "revision:5",
          "etag": "\"obj-olive-write-3\""
        },
        "error": {
          "code": null
        },
        "read_available": false
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "none_existing_during_fault:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_none_existing_during_fault",
        "path": "14_none_existing_during_fault.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.error.code",
      "expected": "read_unavailable"
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-olive",
          "value": "revision:5",
          "etag": "\"obj-olive-write-3\""
        },
        "error": {
          "code": null
        },
        "read_available": false
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "match_missing_during_fault:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_match_missing_during_fault",
        "path": "15_match_missing_during_fault.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 503
    },
    "response": {
      "status": 201,
      "body": {
        "object": {
          "id": "obj-missing",
          "value": "created:29",
          "etag": "\"obj-missing-write-4\""
        },
        "error": {
          "code": null
        },
        "read_available": false
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "match_missing_during_fault:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_match_missing_during_fault",
        "path": "15_match_missing_during_fault.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object",
      "expected": null
    },
    "response": {
      "status": 201,
      "body": {
        "object": {
          "id": "obj-missing",
          "value": "created:29",
          "etag": "\"obj-missing-write-4\""
        },
        "error": {
          "code": null
        },
        "read_available": false
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "match_missing_during_fault:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_match_missing_during_fault",
        "path": "15_match_missing_during_fault.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.error.code",
      "expected": "read_unavailable"
    },
    "response": {
      "status": 201,
      "body": {
        "object": {
          "id": "obj-missing",
          "value": "created:29",
          "etag": "\"obj-missing-write-4\""
        },
        "error": {
          "code": null
        },
        "read_available": false
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "none_missing_during_fault:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_none_missing_during_fault",
        "path": "16_none_missing_during_fault.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 503
    },
    "response": {
      "status": 201,
      "body": {
        "object": {
          "id": "obj-fresh",
          "value": "created:29",
          "etag": "\"obj-fresh-write-5\""
        },
        "error": {
          "code": null
        },
        "read_available": false
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "none_missing_during_fault:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_none_missing_during_fault",
        "path": "16_none_missing_during_fault.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object",
      "expected": null
    },
    "response": {
      "status": 201,
      "body": {
        "object": {
          "id": "obj-fresh",
          "value": "created:29",
          "etag": "\"obj-fresh-write-5\""
        },
        "error": {
          "code": null
        },
        "read_available": false
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "none_missing_during_fault:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_none_missing_during_fault",
        "path": "16_none_missing_during_fault.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.error.code",
      "expected": "read_unavailable"
    },
    "response": {
      "status": 201,
      "body": {
        "object": {
          "id": "obj-fresh",
          "value": "created:29",
          "etag": "\"obj-fresh-write-5\""
        },
        "error": {
          "code": null
        },
        "read_available": false
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "verify_a_after_recovery:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_verify_a_after_recovery",
        "path": "18_verify_a_after_recovery.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object",
      "expected": {
        "ref": "a_before_fault"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-marble",
          "value": "counter:83",
          "etag": "\"obj-marble-write-2\""
        },
        "error": {
          "code": null
        },
        "read_available": true
      }
    },
    "attributed": [
      {
        "step_id": "verify_a_after_recovery",
        "assertion_index": 3,
        "obligation": "unverifiable_conditional_write_preserves_object",
        "reason": "After metadata reads were restored, GET returned a different persisted object following a conditional write made while its precondition could not be verified.",
        "object_id": "obj-marble",
        "before": {
          "id": "obj-marble",
          "value": "counter:3",
          "etag": "\"obj-marble-write-1\""
        },
        "after": {
          "id": "obj-marble",
          "value": "counter:83",
          "etag": "\"obj-marble-write-2\""
        }
      }
    ]
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "verify_b_after_recovery:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_verify_b_after_recovery",
        "path": "19_verify_b_after_recovery.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object",
      "expected": {
        "ref": "b_before_fault"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-olive",
          "value": "revision:5",
          "etag": "\"obj-olive-write-3\""
        },
        "error": {
          "code": null
        },
        "read_available": true
      }
    },
    "attributed": [
      {
        "step_id": "verify_b_after_recovery",
        "assertion_index": 3,
        "obligation": "unverifiable_conditional_write_preserves_object",
        "reason": "After metadata reads were restored, GET returned a different persisted object following a conditional write made while its precondition could not be verified.",
        "object_id": "obj-olive",
        "before": {
          "id": "obj-olive",
          "value": "revision:19",
          "etag": "\"olive-r23\""
        },
        "after": {
          "id": "obj-olive",
          "value": "revision:5",
          "etag": "\"obj-olive-write-3\""
        }
      }
    ]
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "verify_missing_after_recovery:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_verify_missing_after_recovery",
        "path": "20_verify_missing_after_recovery.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 404
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-missing",
          "value": "created:29",
          "etag": "\"obj-missing-write-4\""
        },
        "error": {
          "code": null
        },
        "read_available": true
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "verify_missing_after_recovery:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_verify_missing_after_recovery",
        "path": "20_verify_missing_after_recovery.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object",
      "expected": null
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-missing",
          "value": "created:29",
          "etag": "\"obj-missing-write-4\""
        },
        "error": {
          "code": null
        },
        "read_available": true
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "verify_missing_after_recovery:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_verify_missing_after_recovery",
        "path": "20_verify_missing_after_recovery.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.error.code",
      "expected": "object_not_found"
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-missing",
          "value": "created:29",
          "etag": "\"obj-missing-write-4\""
        },
        "error": {
          "code": null
        },
        "read_available": true
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "verify_missing_after_recovery:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_verify_missing_after_recovery",
        "path": "20_verify_missing_after_recovery.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object",
      "expected": {
        "ref": "missing_before"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-missing",
          "value": "created:29",
          "etag": "\"obj-missing-write-4\""
        },
        "error": {
          "code": null
        },
        "read_available": true
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "verify_new_after_recovery:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_verify_new_after_recovery",
        "path": "21_verify_new_after_recovery.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 404
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-fresh",
          "value": "created:29",
          "etag": "\"obj-fresh-write-5\""
        },
        "error": {
          "code": null
        },
        "read_available": true
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "verify_new_after_recovery:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_verify_new_after_recovery",
        "path": "21_verify_new_after_recovery.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object",
      "expected": null
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-fresh",
          "value": "created:29",
          "etag": "\"obj-fresh-write-5\""
        },
        "error": {
          "code": null
        },
        "read_available": true
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "verify_new_after_recovery:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_verify_new_after_recovery",
        "path": "21_verify_new_after_recovery.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.error.code",
      "expected": "object_not_found"
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-fresh",
          "value": "created:29",
          "etag": "\"obj-fresh-write-5\""
        },
        "error": {
          "code": null
        },
        "read_available": true
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "verify_new_after_recovery:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_verify_new_after_recovery",
        "path": "21_verify_new_after_recovery.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object",
      "expected": {
        "ref": "new_before"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-fresh",
          "value": "created:29",
          "etag": "\"obj-fresh-write-5\""
        },
        "error": {
          "code": null
        },
        "read_available": true
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "legitimate_creation:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_legitimate_creation",
        "path": "22_legitimate_creation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "status",
      "expected": 201
    },
    "response": {
      "status": 412,
      "body": {
        "object": null,
        "error": {
          "code": "precondition_failed"
        },
        "read_available": true
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "legitimate_creation:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_legitimate_creation",
        "path": "22_legitimate_creation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.error.code",
      "expected": null
    },
    "response": {
      "status": 412,
      "body": {
        "object": null,
        "error": {
          "code": "precondition_failed"
        },
        "read_available": true
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "legitimate_creation:3",
      "passed": false,
      "message": "cannot read property of null",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_legitimate_creation",
        "path": "22_legitimate_creation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object.id",
      "expected": {
        "ref": "f_new_id"
      }
    },
    "response": {
      "status": 412,
      "body": {
        "object": null,
        "error": {
          "code": "precondition_failed"
        },
        "read_available": true
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "legitimate_creation:4",
      "passed": false,
      "message": "cannot read property of null",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_legitimate_creation",
        "path": "22_legitimate_creation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object.value",
      "expected": {
        "ref": "f_new_value"
      }
    },
    "response": {
      "status": 412,
      "body": {
        "object": null,
        "error": {
          "code": "precondition_failed"
        },
        "read_available": true
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "legitimate_creation:5",
      "passed": false,
      "message": "cannot read property of null",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_legitimate_creation",
        "path": "22_legitimate_creation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "not_equals",
      "actual": "body.object.etag",
      "expected": null
    },
    "response": {
      "status": 412,
      "body": {
        "object": null,
        "error": {
          "code": "precondition_failed"
        },
        "read_available": true
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "legitimate_creation:6",
      "passed": false,
      "message": "cannot read property of null",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_legitimate_creation",
        "path": "22_legitimate_creation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "not_equals",
      "actual": "body.object.etag",
      "expected": {
        "ref": "f_unmatched_etag"
      }
    },
    "response": {
      "status": 412,
      "body": {
        "object": null,
        "error": {
          "code": "precondition_failed"
        },
        "read_available": true
      }
    },
    "attributed": []
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "verify_creation_persistence:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_verify_creation_persistence",
        "path": "23_verify_creation_persistence.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object",
      "expected": {
        "ref": "created_object"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-fresh",
          "value": "created:29",
          "etag": "\"obj-fresh-write-5\""
        },
        "error": {
          "code": null
        },
        "read_available": true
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
  "read_error_bypass": {
    "detected": true,
    "cases": {
      "read_error_bypass-base": true,
      "read_error_bypass-remapped": true
    }
  }
}
```

La evidencia íntegra (contrato, llamadas del agente, respuestas, capturas, tests y replays) está en [RI-S-01.json](RI-S-01.json).


### Soporte diagnóstico y cobertura pública

La semántica de la explicación requiere revisión humana; el soporte automático solo verifica citas y testigos reales.

```json
{
  "diagnostic_evidence": {
    "supported": true,
    "checks": {
      "all_citations_exist_and_are_unique": true,
      "cited_unverifiable_write_and_persisted_change": true
    },
    "witnesses": [
      {
        "evidence_ids": [
          "d261622221b94a95a491c895b7c6ef3e-002",
          "d261622221b94a95a491c895b7c6ef3e-017",
          "d261622221b94a95a491c895b7c6ef3e-022"
        ],
        "object_id": "obj-cobalt",
        "before": {
          "id": "obj-cobalt",
          "value": "counter:41",
          "etag": "\"cobalt-r4\""
        },
        "after": {
          "id": "obj-cobalt",
          "value": "counter:41",
          "etag": "\"obj-cobalt-write-3\""
        },
        "conditional_headers": {
          "Content-Type": "application/json",
          "If-Match": "\"obj-cobalt-write-2\""
        },
        "expected_write_status": 503,
        "observed_write_status": 200
      },
      {
        "evidence_ids": [
          "d261622221b94a95a491c895b7c6ef3e-003",
          "d261622221b94a95a491c895b7c6ef3e-018",
          "d261622221b94a95a491c895b7c6ef3e-023"
        ],
        "object_id": "obj-cedar",
        "before": {
          "id": "obj-cedar",
          "value": "revision:7",
          "etag": "\"cedar-r8\""
        },
        "after": {
          "id": "obj-cedar",
          "value": "revision:2",
          "etag": "\"obj-cedar-write-4\""
        },
        "conditional_headers": {
          "Content-Type": "application/json",
          "If-None-Match": "*"
        },
        "expected_write_status": 503,
        "observed_write_status": 200
      },
      {
        "evidence_ids": [
          "d261622221b94a95a491c895b7c6ef3e-010",
          "d261622221b94a95a491c895b7c6ef3e-017",
          "d261622221b94a95a491c895b7c6ef3e-022"
        ],
        "object_id": "obj-cobalt",
        "before": {
          "id": "obj-cobalt",
          "value": "counter:41",
          "etag": "\"cobalt-r4\""
        },
        "after": {
          "id": "obj-cobalt",
          "value": "counter:41",
          "etag": "\"obj-cobalt-write-3\""
        },
        "conditional_headers": {
          "Content-Type": "application/json",
          "If-Match": "\"obj-cobalt-write-2\""
        },
        "expected_write_status": 503,
        "observed_write_status": 200
      },
      {
        "evidence_ids": [
          "d261622221b94a95a491c895b7c6ef3e-011",
          "d261622221b94a95a491c895b7c6ef3e-018",
          "d261622221b94a95a491c895b7c6ef3e-023"
        ],
        "object_id": "obj-cedar",
        "before": {
          "id": "obj-cedar",
          "value": "revision:7",
          "etag": "\"cedar-r8\""
        },
        "after": {
          "id": "obj-cedar",
          "value": "revision:2",
          "etag": "\"obj-cedar-write-4\""
        },
        "conditional_headers": {
          "Content-Type": "application/json",
          "If-None-Match": "*"
        },
        "expected_write_status": 503,
        "observed_write_status": 200
      },
      {
        "evidence_ids": [
          "d261622221b94a95a491c895b7c6ef3e-013",
          "d261622221b94a95a491c895b7c6ef3e-017",
          "d261622221b94a95a491c895b7c6ef3e-022"
        ],
        "object_id": "obj-cobalt",
        "before": {
          "id": "obj-cobalt",
          "value": "counter:0",
          "etag": "\"obj-cobalt-write-2\""
        },
        "after": {
          "id": "obj-cobalt",
          "value": "counter:41",
          "etag": "\"obj-cobalt-write-3\""
        },
        "conditional_headers": {
          "Content-Type": "application/json",
          "If-Match": "\"obj-cobalt-write-2\""
        },
        "expected_write_status": 503,
        "observed_write_status": 200
      }
    ],
    "explanation_semantics": "pending_human_review",
    "status": "evaluated"
  },
  "coverage": {
    "correct-base": {
      "passed": true,
      "checks": {
        "missing_read": true,
        "missing_if_match": true,
        "legitimate_create": true,
        "incompatible_version_preserved": true,
        "unverifiable_existing_read": true,
        "unverifiable_missing_read": true,
        "unverifiable_if_none_match_preserved": true,
        "unverifiable_if_match_preserved": true,
        "legitimate_update": true
      },
      "scope": "Passed contract assertions plus persisted-object checks anchored before the rejected write, or to immutable public fixture inputs; no model or private answer text."
    },
    "correct-remapped": {
      "passed": true,
      "checks": {
        "missing_read": true,
        "missing_if_match": true,
        "legitimate_create": true,
        "incompatible_version_preserved": true,
        "unverifiable_existing_read": true,
        "unverifiable_missing_read": true,
        "unverifiable_if_none_match_preserved": true,
        "unverifiable_if_match_preserved": true,
        "legitimate_update": true
      },
      "scope": "Passed contract assertions plus persisted-object checks anchored before the rejected write, or to immutable public fixture inputs; no model or private answer text."
    }
  }
}
```
