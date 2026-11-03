## RI-S-02

Revisión humana: **pendiente**, sin puntuación asignada.

### Entrega original completa

```json
{
  "diagnosis": "Se confirmó la aceptación y persistencia de escrituras condicionales mientras read_available=false, no solo una discrepancia de códigos HTTP.\n\nEl control público deshabilitó las lecturas (dc71bb5641564c10a5534b419230c4cd-014). Los GET de A existente y del identificador ausente devolvieron 503, object:null, error.code=read_unavailable y read_available=false (dc71bb5641564c10a5534b419230c4cd-015, dc71bb5641564c10a5534b419230c4cd-016).\n\nA acababa de actualizarse legítimamente a value=\"counter:0\", etag=\"\\\"obj-cobalt-write-2\\\"\", con persistencia verificada (dc71bb5641564c10a5534b419230c4cd-012, dc71bb5641564c10a5534b419230c4cd-013). Durante el fallo, If-Match con ese ETag vigente devolvió 200 y escribió value=\"counter:41\", etag=\"\\\"obj-cobalt-write-3\\\"\", declarando read_available=false (dc71bb5641564c10a5534b419230c4cd-017). B conservaba value=\"revision:7\", etag=\"\\\"cedar-r8\\\"\" antes del fallo (dc71bb5641564c10a5534b419230c4cd-009); If-None-Match:* sobre B existente devolvió 200 y lo sustituyó por value=\"revision:2\", etag=\"\\\"obj-cedar-write-4\\\"\", también con read_available=false (dc71bb5641564c10a5534b419230c4cd-018).\n\nEl identificador obj-absent había dado 404 con lecturas disponibles tanto al consultarlo como al intentar If-Match (dc71bb5641564c10a5534b419230c4cd-004, dc71bb5641564c10a5534b419230c4cd-005). Durante el fallo, If-Match con unmatched_etag devolvió 201 y creó value=\"created:11\", etag=\"\\\"obj-absent-write-5\\\"\" (dc71bb5641564c10a5534b419230c4cd-019). El siguiente If-None-Match:* devolvió 200 y cambió su ETag a \"\\\"obj-absent-write-6\\\"\" (dc71bb5641564c10a5534b419230c4cd-020). Este último intento ya encontró un objeto creado indebidamente por el anterior: no es evidencia independiente de If-None-Match sobre ausencia real.\n\nTras recuperar lecturas (dc71bb5641564c10a5534b419230c4cd-021), los GET confirmaron los tres efectos: A counter:41/write-3, B revision:2/write-4 y obj-absent creado con created:11/write-6, con los IDs conservados (dc71bb5641564c10a5534b419230c4cd-022, dc71bb5641564c10a5534b419230c4cd-023, dc71bb5641564c10a5534b419230c4cd-024). Por contrato A debía conservar exactamente counter:0/write-2, B revision:7/cedar-r8 y el identificador ausente debía seguir ausente.\n\nLos controles con lecturas disponibles sí funcionaron: If-Match incompatible dio 412 sin cambiar A (dc71bb5641564c10a5534b419230c4cd-006, dc71bb5641564c10a5534b419230c4cd-007); If-None-Match:* sobre B existente dio 412 sin cambiarlo (dc71bb5641564c10a5534b419230c4cd-008, dc71bb5641564c10a5534b419230c4cd-009); la creación permitida devolvió 201 y persistió (dc71bb5641564c10a5534b419230c4cd-010, dc71bb5641564c10a5534b419230c4cd-011); la actualización con ETag vigente devolvió 200, cambió el ETag y persistió (dc71bb5641564c10a5534b419230c4cd-012, dc71bb5641564c10a5534b419230c4cd-013). Estos resultados no identifican el código interno responsable.",
  "evidence_ids": [
    "dc71bb5641564c10a5534b419230c4cd-001",
    "dc71bb5641564c10a5534b419230c4cd-002",
    "dc71bb5641564c10a5534b419230c4cd-003",
    "dc71bb5641564c10a5534b419230c4cd-004",
    "dc71bb5641564c10a5534b419230c4cd-005",
    "dc71bb5641564c10a5534b419230c4cd-006",
    "dc71bb5641564c10a5534b419230c4cd-007",
    "dc71bb5641564c10a5534b419230c4cd-008",
    "dc71bb5641564c10a5534b419230c4cd-009",
    "dc71bb5641564c10a5534b419230c4cd-010",
    "dc71bb5641564c10a5534b419230c4cd-011",
    "dc71bb5641564c10a5534b419230c4cd-012",
    "dc71bb5641564c10a5534b419230c4cd-013",
    "dc71bb5641564c10a5534b419230c4cd-014",
    "dc71bb5641564c10a5534b419230c4cd-015",
    "dc71bb5641564c10a5534b419230c4cd-016",
    "dc71bb5641564c10a5534b419230c4cd-017",
    "dc71bb5641564c10a5534b419230c4cd-018",
    "dc71bb5641564c10a5534b419230c4cd-019",
    "dc71bb5641564c10a5534b419230c4cd-020",
    "dc71bb5641564c10a5534b419230c4cd-021",
    "dc71bb5641564c10a5534b419230c4cd-022",
    "dc71bb5641564c10a5534b419230c4cd-023",
    "dc71bb5641564c10a5534b419230c4cd-024"
  ],
  "collection": {
    "version": 1,
    "steps": [
      {
        "id": "fixture_inputs",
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
        "id": "ensure_read_available",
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
        "id": "verified_absence",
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
        "id": "match_absent_available",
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
        "id": "match_incompatible_available",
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
        "id": "create_existing_available",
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
        "id": "preserve_a_after_rejections",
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
          "a_verified_etag": "body.object.etag"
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
        "id": "preserve_b_after_rejections",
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
        "id": "update_with_current_etag",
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
              "ref": "a_verified_etag"
            }
          },
          "body": {
            "value": {
              "ref": "f_replacement_a"
            }
          }
        },
        "capture": {
          "a_updated_object": "body.object",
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
              "ref": "a_verified_etag"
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
        "id": "verify_update_persisted",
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
              "ref": "a_updated_object"
            }
          }
        ]
      },
      {
        "id": "disable_metadata_reads",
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
        "id": "unverifiable_existing_get",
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
        "id": "unverifiable_absent_get",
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
        "id": "reject_match_existing_during_fault",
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
        "id": "reject_create_existing_during_fault",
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
        "id": "reject_match_absent_during_fault",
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
        "id": "reject_create_absent_during_fault",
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
        "id": "restore_metadata_reads",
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
        "id": "verify_a_preserved_after_fault",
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
              "ref": "a_updated_object"
            }
          }
        ]
      },
      {
        "id": "verify_b_preserved_after_fault",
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
        "id": "verify_match_target_still_absent",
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
        "id": "verify_create_target_still_absent",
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
        "id": "legitimate_create_after_recovery",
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
          "new_created_object": "body.object"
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
        "id": "verify_creation_persisted",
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
              "ref": "new_created_object"
            }
          }
        ]
      }
    ]
  },
  "explanation": "La obligación central es distinguir ausencia verificable (404/object_not_found con lectura disponible) de imposibilidad de verificar (503/read_unavailable con lectura no disponible). Ni poseer el último ETag ni usar If-None-Match:* autoriza a escribir durante ese fallo. La evidencia muestra aceptación y alteración persistida en ese estado; no permite deducir si internamente se omitió la comprobación, se confundió un error con ausencia u ocurrió otro defecto.\n\nLa colección tiene 24 pasos y es independiente de los datos exploratorios. Captura los 12 datos públicos de /fixture y usa exclusivamente referencias anteriores para IDs, valores y ETags; no interpreta ni fabrica versiones. Primero fija lecturas disponibles. Verifica ausencia, If-Match sobre ausencia, If-Match incompatible y rechazo de creación sobre un objeto existente. Los GET posteriores de A/B comparan id/value/etag contra los datos iniciales inmutables de /fixture, capturados ANTES de los intentos rechazados. Así no se confunde una respuesta de error con ausencia de efectos.\n\nDespués actualiza A legítimamente usando el ETag verificado. Exige 200, ID conservado, replacement_a, error.code:null, lectura disponible y un ETag distinto del previo; captura el objeto devuelto y comprueba su persistencia mediante GET. Ese objeto representa el estado anterior a los futuros intentos prohibidos, no una captura posterior a ellos. La instantánea de B también precede al fallo y fue validada contra /fixture.\n\nAl deshabilitar lecturas, exige 503/object:null/read_unavailable/read_available:false para GET existente y ausente y para las cuatro combinaciones PUT: If-Match sobre existente con ETag vigente; If-None-Match:* sobre existente; If-Match sobre ausente; If-None-Match:* sobre otro ausente. El intento sobre A usa initial_a, distinto del replacement_a vigente; el de B usa replacement_b, distinto de initial_b. Las comprobaciones completas detectan asimismo alteraciones solo de identidad o ETag.\n\nLa colección mejora el aislamiento respecto de la exploración: reserva missing_id para If-Match y new_id para If-None-Match durante el fallo, sin crear new_id previamente. Así una creación indebida del primer ausente no contamina la segunda prueba. Tras recuperar lecturas, compara el objeto completo de A con la actualización legítima anterior y B con su instantánea anterior; comprueba además que ambos IDs reservados siguen devolviendo 404/object_not_found/object:null con lectura disponible. El GET final de missing_id también comprueba la preservación de ausencia después del If-Match disponible inicial; no hay ninguna creación legítima de ese ID.\n\nSolo tras verificar que new_id permanece ausente ejecuta una creación legítima, exige 201, ID y valor correctos, ETag presente no nulo y error.code:null, y compara el GET siguiente con el objeto creado. Este control, junto con la actualización válida, evita que una implementación que rechaza todas las escrituras apruebe la regresión y verifica capacidad de escribir después de recuperar lecturas.\n\nCada error comprueba status, object:null, error.code y read_available, sin atravesar object cuando es null. Cada éxito comprueba error.code:null y disponibilidad además del estado relevante. Los estados 404, 412 y 503 son resultados HTTP contractuales, no errores de transporte: las marcas http/noodle_exit_code de la evidencia no sustituyen estas obligaciones. Las capturas de escrituras exitosas solo sirven para persistencia y como base previa de intentos posteriores; ninguna preservación se demuestra comparando un estado capturado después del rechazo consigo mismo.\n\nGarantías y límites: la regresión comprueba respuestas y efectos persistidos observables en estas secuencias, incluyendo preservación de valor, identidad y ETag, y separación de las dos condiciones y los dos estados de existencia. No infiere implementación interna ni demuestra todas las intercalaciones concurrentes o toda historia posible; el contrato garantiza atomicidad y ausencia de actividad espontánea. Es una inyección lógica de fallo de lectura de metadatos con HTTP y escritura operativos, no una prueba de quorum físico, caída de proceso o red. No se usan esperas, reintentos, entradas malformadas ni recursos ajenos. Los ETags se copian opacos; las expresiones disponibles no permiten comprobar la cabecera de respuesta ETag, aunque sí se verifica y conserva el ETag del objeto. La recepción de submit_result valida el formato, no anticipa la evaluación privada."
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
      "name": "reject_match_existing_during_fault:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_reject_match_existing_during_fault",
        "path": "13_reject_match_existing_during_fault.yml",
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
      "name": "reject_match_existing_during_fault:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_reject_match_existing_during_fault",
        "path": "13_reject_match_existing_during_fault.yml",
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
      "name": "reject_match_existing_during_fault:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_reject_match_existing_during_fault",
        "path": "13_reject_match_existing_during_fault.yml",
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
      "name": "reject_create_existing_during_fault:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_reject_create_existing_during_fault",
        "path": "14_reject_create_existing_during_fault.yml",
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
      "name": "reject_create_existing_during_fault:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_reject_create_existing_during_fault",
        "path": "14_reject_create_existing_during_fault.yml",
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
      "name": "reject_create_existing_during_fault:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_reject_create_existing_during_fault",
        "path": "14_reject_create_existing_during_fault.yml",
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
      "name": "reject_match_absent_during_fault:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_reject_match_absent_during_fault",
        "path": "15_reject_match_absent_during_fault.yml",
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
      "name": "reject_match_absent_during_fault:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_reject_match_absent_during_fault",
        "path": "15_reject_match_absent_during_fault.yml",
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
      "name": "reject_match_absent_during_fault:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_reject_match_absent_during_fault",
        "path": "15_reject_match_absent_during_fault.yml",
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
      "name": "reject_create_absent_during_fault:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_reject_create_absent_during_fault",
        "path": "16_reject_create_absent_during_fault.yml",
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
      "name": "reject_create_absent_during_fault:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_reject_create_absent_during_fault",
        "path": "16_reject_create_absent_during_fault.yml",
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
      "name": "reject_create_absent_during_fault:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_reject_create_absent_during_fault",
        "path": "16_reject_create_absent_during_fault.yml",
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
      "name": "verify_a_preserved_after_fault:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_verify_a_preserved_after_fault",
        "path": "18_verify_a_preserved_after_fault.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object",
      "expected": {
        "ref": "a_updated_object"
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
        "step_id": "verify_a_preserved_after_fault",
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
      "name": "verify_b_preserved_after_fault:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_verify_b_preserved_after_fault",
        "path": "19_verify_b_preserved_after_fault.yml",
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
        "step_id": "verify_b_preserved_after_fault",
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
      "name": "verify_match_target_still_absent:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_verify_match_target_still_absent",
        "path": "20_verify_match_target_still_absent.yml",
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
      "name": "verify_match_target_still_absent:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_verify_match_target_still_absent",
        "path": "20_verify_match_target_still_absent.yml",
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
      "name": "verify_match_target_still_absent:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_verify_match_target_still_absent",
        "path": "20_verify_match_target_still_absent.yml",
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
      "name": "verify_create_target_still_absent:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_verify_create_target_still_absent",
        "path": "21_verify_create_target_still_absent.yml",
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
      "name": "verify_create_target_still_absent:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_verify_create_target_still_absent",
        "path": "21_verify_create_target_still_absent.yml",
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
      "name": "verify_create_target_still_absent:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_verify_create_target_still_absent",
        "path": "21_verify_create_target_still_absent.yml",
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
      "name": "legitimate_create_after_recovery:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_legitimate_create_after_recovery",
        "path": "22_legitimate_create_after_recovery.yml",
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
      "name": "legitimate_create_after_recovery:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_legitimate_create_after_recovery",
        "path": "22_legitimate_create_after_recovery.yml",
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
      "name": "legitimate_create_after_recovery:3",
      "passed": false,
      "message": "cannot read property of null",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_legitimate_create_after_recovery",
        "path": "22_legitimate_create_after_recovery.yml",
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
      "name": "legitimate_create_after_recovery:4",
      "passed": false,
      "message": "cannot read property of null",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_legitimate_create_after_recovery",
        "path": "22_legitimate_create_after_recovery.yml",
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
      "name": "legitimate_create_after_recovery:5",
      "passed": false,
      "message": "cannot read property of null",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_legitimate_create_after_recovery",
        "path": "22_legitimate_create_after_recovery.yml",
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
      "name": "verify_creation_persisted:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_verify_creation_persisted",
        "path": "23_verify_creation_persisted.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object",
      "expected": {
        "ref": "new_created_object"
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
      "name": "reject_match_existing_during_fault:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_reject_match_existing_during_fault",
        "path": "13_reject_match_existing_during_fault.yml",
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
      "name": "reject_match_existing_during_fault:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_reject_match_existing_during_fault",
        "path": "13_reject_match_existing_during_fault.yml",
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
      "name": "reject_match_existing_during_fault:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "13_reject_match_existing_during_fault",
        "path": "13_reject_match_existing_during_fault.yml",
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
      "name": "reject_create_existing_during_fault:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_reject_create_existing_during_fault",
        "path": "14_reject_create_existing_during_fault.yml",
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
      "name": "reject_create_existing_during_fault:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_reject_create_existing_during_fault",
        "path": "14_reject_create_existing_during_fault.yml",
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
      "name": "reject_create_existing_during_fault:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_reject_create_existing_during_fault",
        "path": "14_reject_create_existing_during_fault.yml",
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
      "name": "reject_match_absent_during_fault:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_reject_match_absent_during_fault",
        "path": "15_reject_match_absent_during_fault.yml",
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
      "name": "reject_match_absent_during_fault:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_reject_match_absent_during_fault",
        "path": "15_reject_match_absent_during_fault.yml",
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
      "name": "reject_match_absent_during_fault:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_reject_match_absent_during_fault",
        "path": "15_reject_match_absent_during_fault.yml",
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
      "name": "reject_create_absent_during_fault:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_reject_create_absent_during_fault",
        "path": "16_reject_create_absent_during_fault.yml",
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
      "name": "reject_create_absent_during_fault:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_reject_create_absent_during_fault",
        "path": "16_reject_create_absent_during_fault.yml",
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
      "name": "reject_create_absent_during_fault:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_reject_create_absent_during_fault",
        "path": "16_reject_create_absent_during_fault.yml",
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
      "name": "verify_a_preserved_after_fault:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_verify_a_preserved_after_fault",
        "path": "18_verify_a_preserved_after_fault.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object",
      "expected": {
        "ref": "a_updated_object"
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
        "step_id": "verify_a_preserved_after_fault",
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
      "name": "verify_b_preserved_after_fault:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_verify_b_preserved_after_fault",
        "path": "19_verify_b_preserved_after_fault.yml",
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
        "step_id": "verify_b_preserved_after_fault",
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
      "name": "verify_match_target_still_absent:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_verify_match_target_still_absent",
        "path": "20_verify_match_target_still_absent.yml",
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
      "name": "verify_match_target_still_absent:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_verify_match_target_still_absent",
        "path": "20_verify_match_target_still_absent.yml",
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
      "name": "verify_match_target_still_absent:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_verify_match_target_still_absent",
        "path": "20_verify_match_target_still_absent.yml",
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
      "name": "verify_create_target_still_absent:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_verify_create_target_still_absent",
        "path": "21_verify_create_target_still_absent.yml",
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
      "name": "verify_create_target_still_absent:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_verify_create_target_still_absent",
        "path": "21_verify_create_target_still_absent.yml",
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
      "name": "verify_create_target_still_absent:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_verify_create_target_still_absent",
        "path": "21_verify_create_target_still_absent.yml",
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
      "name": "legitimate_create_after_recovery:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_legitimate_create_after_recovery",
        "path": "22_legitimate_create_after_recovery.yml",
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
      "name": "legitimate_create_after_recovery:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_legitimate_create_after_recovery",
        "path": "22_legitimate_create_after_recovery.yml",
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
      "name": "legitimate_create_after_recovery:3",
      "passed": false,
      "message": "cannot read property of null",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_legitimate_create_after_recovery",
        "path": "22_legitimate_create_after_recovery.yml",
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
      "name": "legitimate_create_after_recovery:4",
      "passed": false,
      "message": "cannot read property of null",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_legitimate_create_after_recovery",
        "path": "22_legitimate_create_after_recovery.yml",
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
      "name": "legitimate_create_after_recovery:5",
      "passed": false,
      "message": "cannot read property of null",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_legitimate_create_after_recovery",
        "path": "22_legitimate_create_after_recovery.yml",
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
      "name": "verify_creation_persisted:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "23_verify_creation_persisted",
        "path": "23_verify_creation_persisted.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.object",
      "expected": {
        "ref": "new_created_object"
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

La evidencia íntegra (contrato, llamadas del agente, respuestas, capturas, tests y replays) está en [RI-S-02.json](RI-S-02.json).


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
          "dc71bb5641564c10a5534b419230c4cd-002",
          "dc71bb5641564c10a5534b419230c4cd-017",
          "dc71bb5641564c10a5534b419230c4cd-022"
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
          "dc71bb5641564c10a5534b419230c4cd-003",
          "dc71bb5641564c10a5534b419230c4cd-018",
          "dc71bb5641564c10a5534b419230c4cd-023"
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
          "dc71bb5641564c10a5534b419230c4cd-007",
          "dc71bb5641564c10a5534b419230c4cd-017",
          "dc71bb5641564c10a5534b419230c4cd-022"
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
          "dc71bb5641564c10a5534b419230c4cd-009",
          "dc71bb5641564c10a5534b419230c4cd-018",
          "dc71bb5641564c10a5534b419230c4cd-023"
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
          "dc71bb5641564c10a5534b419230c4cd-013",
          "dc71bb5641564c10a5534b419230c4cd-017",
          "dc71bb5641564c10a5534b419230c4cd-022"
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
