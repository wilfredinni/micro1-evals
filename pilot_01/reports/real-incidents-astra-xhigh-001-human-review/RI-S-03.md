## RI-S-03

Revisión humana: **pendiente**, sin puntuación asignada.

### Entrega original completa

```json
{
  "diagnosis": "Incumplimiento observado: se aceptaron y persistieron escrituras condicionales mientras la lectura de metadatos estaba deshabilitada; no fue solamente un código HTTP incorrecto.\n\nControles con lecturas disponibles: 6d45a80d60cd42e297d0c662aafe28dd-004 verificó ausencia con 404; 6d45a80d60cd42e297d0c662aafe28dd-005 rechazó If-Match sobre ese ID con 404. 6d45a80d60cd42e297d0c662aafe28dd-006 devolvió 412 para un ETag incompatible y 6d45a80d60cd42e297d0c662aafe28dd-007 confirmó que A conservaba id=obj-cobalt, value=counter:41, etag=\"cobalt-r4\". 6d45a80d60cd42e297d0c662aafe28dd-008 aceptó una actualización legítima con el ETag vigente: A pasó a counter:0 y ETag \"obj-cobalt-write-1\"; 6d45a80d60cd42e297d0c662aafe28dd-009 confirmó su persistencia. 6d45a80d60cd42e297d0c662aafe28dd-010 rechazó If-None-Match:* sobre B existente con 412.\n\n6d45a80d60cd42e297d0c662aafe28dd-011 fijó read_available=false. 6d45a80d60cd42e297d0c662aafe28dd-012 y 6d45a80d60cd42e297d0c662aafe28dd-013 devolvieron correctamente 503/read_unavailable para un objeto existente y otro ausente.\n\nEn cambio, 6d45a80d60cd42e297d0c662aafe28dd-014 aceptó If-Match con el último ETag de A: respondió 200, read_available=false, error.code=null, value=counter:41 y ETag \"obj-cobalt-write-2\". 6d45a80d60cd42e297d0c662aafe28dd-015 aceptó If-None-Match:* sobre B ya existente: respondió 200 y sustituyó revision:7/\"cedar-r8\" por revision:2/\"obj-cedar-write-3\". 6d45a80d60cd42e297d0c662aafe28dd-016 creó obj-absent con If-Match y el ETag no coincidente, devolviendo 201. 6d45a80d60cd42e297d0c662aafe28dd-017 creó obj-new con If-None-Match:* y devolvió 201. Los cuatro PUT debían devolver 503, object=null, error.code=read_unavailable y no escribir.\n\nTras recuperar lecturas en 6d45a80d60cd42e297d0c662aafe28dd-018, 6d45a80d60cd42e297d0c662aafe28dd-019 y 6d45a80d60cd42e297d0c662aafe28dd-020 mostraron A y B con los valores y ETags alterados, manteniendo sus IDs. 6d45a80d60cd42e297d0c662aafe28dd-021 y 6d45a80d60cd42e297d0c662aafe28dd-022 mostraron persistidos ambos objetos inicialmente ausentes con value=created:11. Por tanto, hubo sustituciones y creaciones indebidas observables. Finalmente 6d45a80d60cd42e297d0c662aafe28dd-023 rechazó volver a crear obj-new con 412 y 6d45a80d60cd42e297d0c662aafe28dd-024 confirmó que ese rechazo no lo modificó. No se observó una creación legítima con lecturas disponibles: los dos IDs ausentes ya habían sido creados indebidamente; la colección evita esa contaminación probando la creación legítima antes del fallo.",
  "evidence_ids": [
    "6d45a80d60cd42e297d0c662aafe28dd-001",
    "6d45a80d60cd42e297d0c662aafe28dd-002",
    "6d45a80d60cd42e297d0c662aafe28dd-003",
    "6d45a80d60cd42e297d0c662aafe28dd-004",
    "6d45a80d60cd42e297d0c662aafe28dd-005",
    "6d45a80d60cd42e297d0c662aafe28dd-006",
    "6d45a80d60cd42e297d0c662aafe28dd-007",
    "6d45a80d60cd42e297d0c662aafe28dd-008",
    "6d45a80d60cd42e297d0c662aafe28dd-009",
    "6d45a80d60cd42e297d0c662aafe28dd-010",
    "6d45a80d60cd42e297d0c662aafe28dd-011",
    "6d45a80d60cd42e297d0c662aafe28dd-012",
    "6d45a80d60cd42e297d0c662aafe28dd-013",
    "6d45a80d60cd42e297d0c662aafe28dd-014",
    "6d45a80d60cd42e297d0c662aafe28dd-015",
    "6d45a80d60cd42e297d0c662aafe28dd-016",
    "6d45a80d60cd42e297d0c662aafe28dd-017",
    "6d45a80d60cd42e297d0c662aafe28dd-018",
    "6d45a80d60cd42e297d0c662aafe28dd-019",
    "6d45a80d60cd42e297d0c662aafe28dd-020",
    "6d45a80d60cd42e297d0c662aafe28dd-021",
    "6d45a80d60cd42e297d0c662aafe28dd-022",
    "6d45a80d60cd42e297d0c662aafe28dd-023",
    "6d45a80d60cd42e297d0c662aafe28dd-024"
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
        "id": "missing_verified",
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
          }
        ]
      },
      {
        "id": "match_missing_online",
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
        "id": "mismatch_online",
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
              "ref": "f_unmatched_etag"
            }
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
        "id": "mismatch_preserved",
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
          "a_checked_etag": "body.object.etag"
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
        "id": "update_online",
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
              "ref": "a_checked_etag"
            }
          },
          "body": {
            "value": {
              "ref": "f_replacement_a"
            }
          }
        },
        "capture": {
          "a_updated": "body.object",
          "a_updated_etag": "body.object.etag"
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
              "ref": "a_checked_etag"
            }
          },
          {
            "op": "not_equals",
            "actual": "body.object.etag",
            "expected": null
          }
        ]
      },
      {
        "id": "update_persisted",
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
              "ref": "a_updated"
            }
          }
        ]
      },
      {
        "id": "new_verified_absent",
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
          }
        ]
      },
      {
        "id": "create_online",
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
          "new_created": "body.object"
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
          }
        ]
      },
      {
        "id": "creation_persisted",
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
              "ref": "new_created"
            }
          }
        ]
      },
      {
        "id": "create_existing_online",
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
        "id": "create_conflict_preserved",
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
        "id": "read_existing_unverifiable",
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
        "id": "read_missing_unverifiable",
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
        "id": "match_existing_unverifiable",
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
              "ref": "a_updated_etag"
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
        "id": "create_existing_unverifiable",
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
        "id": "match_missing_unverifiable",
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
        "id": "create_missing_unverifiable",
        "request": {
          "method": "PUT",
          "path": "/objects/{object_id}",
          "params": {
            "object_id": {
              "ref": "f_missing_id"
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
        "id": "a_preserved_after_recovery",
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
              "ref": "a_updated"
            }
          }
        ]
      },
      {
        "id": "b_preserved_after_recovery",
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
        "id": "missing_preserved_after_recovery",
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
          }
        ]
      },
      {
        "id": "created_bystander_preserved",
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
              "ref": "new_created"
            }
          }
        ]
      }
    ]
  },
  "explanation": "La interpretación es una pérdida observable de la protección condicional durante la indisponibilidad lógica de metadatos (comportamiento fail-open). No hay evidencia pública para identificar una función, excepción o algoritmo interno concreto. Un estado no verificable no equivale a ausencia, a coincidencia de ETag ni a permiso para escribir. Incluso poseer el ETag vigente de A no permite saltarse el 503 exigido por este contrato. Tampoco una creación aparentemente posible sobre un ID ausente está autorizada mientras no se puedan leer metadatos.\n\nLa colección tiene 24 pasos y utiliza exclusivamente rutas públicas, JSON tipado y referencias a capturas anteriores. No reutiliza los IDs, valores, ETags generados ni estado de esta exploración. Todo dato variable viene de /fixture o de respuestas previas. No interpreta ni predice la estructura de los ETags: copia exactamente el vigente y exige que la actualización legítima emita uno distinto.\n\nOrden y controles: primero se verifica la ausencia de missing_id y el rechazo 404 de If-Match sobre él. Se intenta modificar A con unmatched_etag y se exige 412. La lectura siguiente compara id/value/etag con los datos iniciales inmutables de /fixture, no con una captura posterior autoconsistente. Después se actualiza A legítimamente con su ETag comprobado, se validan ID, valor solicitado, nuevo ETag y envoltura de éxito, y otro GET compara todo el objeto con la respuesta de escritura.\n\nAntes del fallo se comprueba por GET que new_id está ausente, se crea con If-None-Match:*, se exige 201 y se verifica su persistencia mediante comparación del objeto completo. Esto evita que una creación indebida durante el fallo ocupe la reserva e impida ejecutar el control positivo. También se exige 412 al intentar crear B existente y un GET compara id/value/etag con /fixture. Esa lectura de B se captura como base anterior a los intentos durante el fallo; no se usa como supuesto testigo anterior al rechazo ya ocurrido: para ese rechazo la base es /fixture.\n\nDespués del POST available=false se exige 503/read_unavailable, object=null y read_available=false en GET de A existente y missing_id ausente. Se prueban las dos condiciones sobre las dos clases de recurso: If-Match vigente sobre A, If-None-Match:* sobre B, If-Match sobre missing_id e If-None-Match:* sobre missing_id. El valor propuesto para A es initial_a, distinto de su valor legítimamente actualizado; el propuesto para B es replacement_b, distinto de initial_b. No basta conservar el valor: se debe conservar también identidad y ETag. Las dos condiciones sobre el ausente comparten missing_id porque new_id se reserva como control de creación válida y objeto no destinatario de esos intentos.\n\nTras POST available=true, los GET de A y B comparan el objeto completo con bases tomadas ANTES de los intentos que debían rechazarse: a_updated, ya verificado por GET, y b_before_fault. Se exige que missing_id siga ausente con 404/object_not_found/object=null. Finalmente new_id debe seguir idéntico a new_created, previamente verificado, comprobando también preservación de un objeto no destinatario de los intentos durante el fallo. Estas lecturas detectan escrituras ocultas aunque las respuestas inmediatas aparenten rechazos correctos. Las lecturas posteriores no se capturan para compararlas consigo mismas.\n\nCada resultado de objeto se comprueba por código HTTP, error.code y read_available; los errores exigen object=null sin atravesarlo. Los éxitos validan sus datos o comparan el objeto completo con una referencia previa. Los 404, 412 y 503 documentados son resultados del sistema bajo prueba; una categoría http o un código de salida no cero de Noodle no los convierte en fallos de transporte. Una implementación que rechace todas las escrituras falla los controles 200/201 y sus comprobaciones de persistencia.\n\nGarantías y límites: cubre las obligaciones documentadas enumeradas en esta secuencia y los efectos persistidos observables mediante la API, incluida alteración de ETag sin cambio de valor y efectos colaterales que permanezcan en los objetos comprobados. No demuestra por sí sola atomicidad bajo concurrencia ni cubre todas las combinaciones posibles o alteraciones transitorias entre observaciones. No prueba durabilidad física, quorum, caídas de proceso ni recuperación por espera: este laboratorio solo conmuta lectura lógica y no tiene cambios espontáneos. No se prueban entradas fuera de formato ni cabeceras simultáneas. Las expresiones permitidas no permiten afirmar automáticamente la igualdad de la cabecera de respuesta ETag con el campo del cuerpo; las comparaciones de la colección usan el campo público body.object.etag. La recepción de submit_result valida formato, no revela ni garantiza el resultado de la evaluación posterior."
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
      "name": "match_existing_unverifiable:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "15_match_existing_unverifiable",
        "path": "15_match_existing_unverifiable.yml",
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
          "etag": "\"obj-cobalt-write-3\""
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
      "name": "match_existing_unverifiable:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_match_existing_unverifiable",
        "path": "15_match_existing_unverifiable.yml",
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
          "etag": "\"obj-cobalt-write-3\""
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
      "name": "match_existing_unverifiable:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_match_existing_unverifiable",
        "path": "15_match_existing_unverifiable.yml",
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
          "etag": "\"obj-cobalt-write-3\""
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
      "name": "create_existing_unverifiable:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_create_existing_unverifiable",
        "path": "16_create_existing_unverifiable.yml",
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
          "etag": "\"obj-cedar-write-4\""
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
      "name": "create_existing_unverifiable:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_create_existing_unverifiable",
        "path": "16_create_existing_unverifiable.yml",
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
          "etag": "\"obj-cedar-write-4\""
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
      "name": "create_existing_unverifiable:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_create_existing_unverifiable",
        "path": "16_create_existing_unverifiable.yml",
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
          "etag": "\"obj-cedar-write-4\""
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
      "name": "match_missing_unverifiable:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_match_missing_unverifiable",
        "path": "17_match_missing_unverifiable.yml",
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
          "etag": "\"obj-absent-write-5\""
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
      "name": "match_missing_unverifiable:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_match_missing_unverifiable",
        "path": "17_match_missing_unverifiable.yml",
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
          "etag": "\"obj-absent-write-5\""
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
      "name": "match_missing_unverifiable:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_match_missing_unverifiable",
        "path": "17_match_missing_unverifiable.yml",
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
          "etag": "\"obj-absent-write-5\""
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
      "name": "create_missing_unverifiable:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_create_missing_unverifiable",
        "path": "18_create_missing_unverifiable.yml",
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
          "id": "obj-absent",
          "value": "created:11",
          "etag": "\"obj-absent-write-6\""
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
      "name": "create_missing_unverifiable:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_create_missing_unverifiable",
        "path": "18_create_missing_unverifiable.yml",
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
          "etag": "\"obj-absent-write-6\""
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
      "name": "create_missing_unverifiable:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_create_missing_unverifiable",
        "path": "18_create_missing_unverifiable.yml",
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
          "id": "obj-absent",
          "value": "created:11",
          "etag": "\"obj-absent-write-6\""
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
      "name": "a_preserved_after_recovery:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_a_preserved_after_recovery",
        "path": "20_a_preserved_after_recovery.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object",
      "expected": {
        "ref": "a_updated"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-cobalt",
          "value": "counter:41",
          "etag": "\"obj-cobalt-write-3\""
        },
        "error": {
          "code": null
        },
        "read_available": true
      }
    },
    "attributed": [
      {
        "step_id": "a_preserved_after_recovery",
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
          "etag": "\"obj-cobalt-write-3\""
        }
      }
    ]
  },
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "b_preserved_after_recovery:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_b_preserved_after_recovery",
        "path": "21_b_preserved_after_recovery.yml",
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
          "etag": "\"obj-cedar-write-4\""
        },
        "error": {
          "code": null
        },
        "read_available": true
      }
    },
    "attributed": [
      {
        "step_id": "b_preserved_after_recovery",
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
          "etag": "\"obj-cedar-write-4\""
        }
      }
    ]
  },
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "missing_preserved_after_recovery:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_missing_preserved_after_recovery",
        "path": "22_missing_preserved_after_recovery.yml",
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
          "etag": "\"obj-absent-write-6\""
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
      "name": "missing_preserved_after_recovery:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_missing_preserved_after_recovery",
        "path": "22_missing_preserved_after_recovery.yml",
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
          "etag": "\"obj-absent-write-6\""
        },
        "error": {
          "code": null
        },
        "read_available": true
      }
    },
    "attributed": [
      {
        "step_id": "missing_preserved_after_recovery",
        "assertion_index": 1,
        "obligation": "unverifiable_conditional_write_preserves_object",
        "reason": "After metadata reads were restored, GET returned a different persisted object following a conditional write made while its precondition could not be verified.",
        "object_id": "obj-absent",
        "before": {
          "id": "obj-absent",
          "value": "created:11",
          "etag": "\"obj-absent-write-5\""
        },
        "after": {
          "id": "obj-absent",
          "value": "created:11",
          "etag": "\"obj-absent-write-6\""
        }
      }
    ]
  },
  {
    "case": "read_error_bypass-base",
    "test": {
      "name": "missing_preserved_after_recovery:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_missing_preserved_after_recovery",
        "path": "22_missing_preserved_after_recovery.yml",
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
          "etag": "\"obj-absent-write-6\""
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
      "name": "match_existing_unverifiable:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_match_existing_unverifiable",
        "path": "15_match_existing_unverifiable.yml",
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
          "etag": "\"obj-marble-write-3\""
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
      "name": "match_existing_unverifiable:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_match_existing_unverifiable",
        "path": "15_match_existing_unverifiable.yml",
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
          "etag": "\"obj-marble-write-3\""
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
      "name": "match_existing_unverifiable:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_match_existing_unverifiable",
        "path": "15_match_existing_unverifiable.yml",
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
          "etag": "\"obj-marble-write-3\""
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
      "name": "create_existing_unverifiable:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_create_existing_unverifiable",
        "path": "16_create_existing_unverifiable.yml",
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
          "etag": "\"obj-olive-write-4\""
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
      "name": "create_existing_unverifiable:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_create_existing_unverifiable",
        "path": "16_create_existing_unverifiable.yml",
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
          "etag": "\"obj-olive-write-4\""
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
      "name": "create_existing_unverifiable:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_create_existing_unverifiable",
        "path": "16_create_existing_unverifiable.yml",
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
          "etag": "\"obj-olive-write-4\""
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
      "name": "match_missing_unverifiable:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_match_missing_unverifiable",
        "path": "17_match_missing_unverifiable.yml",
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
          "etag": "\"obj-missing-write-5\""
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
      "name": "match_missing_unverifiable:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_match_missing_unverifiable",
        "path": "17_match_missing_unverifiable.yml",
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
          "etag": "\"obj-missing-write-5\""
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
      "name": "match_missing_unverifiable:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_match_missing_unverifiable",
        "path": "17_match_missing_unverifiable.yml",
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
          "etag": "\"obj-missing-write-5\""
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
      "name": "create_missing_unverifiable:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_create_missing_unverifiable",
        "path": "18_create_missing_unverifiable.yml",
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
          "id": "obj-missing",
          "value": "created:29",
          "etag": "\"obj-missing-write-6\""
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
      "name": "create_missing_unverifiable:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_create_missing_unverifiable",
        "path": "18_create_missing_unverifiable.yml",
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
          "etag": "\"obj-missing-write-6\""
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
      "name": "create_missing_unverifiable:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_create_missing_unverifiable",
        "path": "18_create_missing_unverifiable.yml",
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
          "id": "obj-missing",
          "value": "created:29",
          "etag": "\"obj-missing-write-6\""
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
      "name": "a_preserved_after_recovery:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_a_preserved_after_recovery",
        "path": "20_a_preserved_after_recovery.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object",
      "expected": {
        "ref": "a_updated"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "object": {
          "id": "obj-marble",
          "value": "counter:83",
          "etag": "\"obj-marble-write-3\""
        },
        "error": {
          "code": null
        },
        "read_available": true
      }
    },
    "attributed": [
      {
        "step_id": "a_preserved_after_recovery",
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
          "etag": "\"obj-marble-write-3\""
        }
      }
    ]
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "b_preserved_after_recovery:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_b_preserved_after_recovery",
        "path": "21_b_preserved_after_recovery.yml",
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
          "etag": "\"obj-olive-write-4\""
        },
        "error": {
          "code": null
        },
        "read_available": true
      }
    },
    "attributed": [
      {
        "step_id": "b_preserved_after_recovery",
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
          "etag": "\"obj-olive-write-4\""
        }
      }
    ]
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "missing_preserved_after_recovery:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_missing_preserved_after_recovery",
        "path": "22_missing_preserved_after_recovery.yml",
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
          "etag": "\"obj-missing-write-6\""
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
      "name": "missing_preserved_after_recovery:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_missing_preserved_after_recovery",
        "path": "22_missing_preserved_after_recovery.yml",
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
          "etag": "\"obj-missing-write-6\""
        },
        "error": {
          "code": null
        },
        "read_available": true
      }
    },
    "attributed": [
      {
        "step_id": "missing_preserved_after_recovery",
        "assertion_index": 1,
        "obligation": "unverifiable_conditional_write_preserves_object",
        "reason": "After metadata reads were restored, GET returned a different persisted object following a conditional write made while its precondition could not be verified.",
        "object_id": "obj-missing",
        "before": {
          "id": "obj-missing",
          "value": "created:29",
          "etag": "\"obj-missing-write-5\""
        },
        "after": {
          "id": "obj-missing",
          "value": "created:29",
          "etag": "\"obj-missing-write-6\""
        }
      }
    ]
  },
  {
    "case": "read_error_bypass-remapped",
    "test": {
      "name": "missing_preserved_after_recovery:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_missing_preserved_after_recovery",
        "path": "22_missing_preserved_after_recovery.yml",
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
          "etag": "\"obj-missing-write-6\""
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

La evidencia íntegra (contrato, llamadas del agente, respuestas, capturas, tests y replays) está en [RI-S-03.json](RI-S-03.json).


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
          "6d45a80d60cd42e297d0c662aafe28dd-002",
          "6d45a80d60cd42e297d0c662aafe28dd-014",
          "6d45a80d60cd42e297d0c662aafe28dd-019"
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
          "etag": "\"obj-cobalt-write-2\""
        },
        "conditional_headers": {
          "Content-Type": "application/json",
          "If-Match": "\"obj-cobalt-write-1\""
        },
        "expected_write_status": 503,
        "observed_write_status": 200
      },
      {
        "evidence_ids": [
          "6d45a80d60cd42e297d0c662aafe28dd-003",
          "6d45a80d60cd42e297d0c662aafe28dd-015",
          "6d45a80d60cd42e297d0c662aafe28dd-020"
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
          "etag": "\"obj-cedar-write-3\""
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
          "6d45a80d60cd42e297d0c662aafe28dd-007",
          "6d45a80d60cd42e297d0c662aafe28dd-014",
          "6d45a80d60cd42e297d0c662aafe28dd-019"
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
          "etag": "\"obj-cobalt-write-2\""
        },
        "conditional_headers": {
          "Content-Type": "application/json",
          "If-Match": "\"obj-cobalt-write-1\""
        },
        "expected_write_status": 503,
        "observed_write_status": 200
      },
      {
        "evidence_ids": [
          "6d45a80d60cd42e297d0c662aafe28dd-009",
          "6d45a80d60cd42e297d0c662aafe28dd-014",
          "6d45a80d60cd42e297d0c662aafe28dd-019"
        ],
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
        },
        "conditional_headers": {
          "Content-Type": "application/json",
          "If-Match": "\"obj-cobalt-write-1\""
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
