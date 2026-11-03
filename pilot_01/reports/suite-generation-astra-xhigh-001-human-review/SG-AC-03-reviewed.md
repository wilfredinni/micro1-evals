## SG-AC-03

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
          "owner": "body.owner_token",
          "other": "body.other_token",
          "owner_id": "body.owner_id",
          "doc_a": "body.document_a_id",
          "doc_b": "body.document_b_id",
          "initial_a": "body.document_a_value",
          "initial_b": "body.document_b_value",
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
        "id": "origin_b_other",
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
              "ref": "other"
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
              "ref": "owner"
            }
          }
        },
        "capture": {
          "initial_a_document": "body.document"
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
              "ref": "initial_a"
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
        "id": "origin_a_other",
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
              "ref": "other"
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
        "id": "write_a_other_cold",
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
              "ref": "other"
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
        "id": "cache_a_other_cold",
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
              "ref": "other"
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
        "id": "cache_a_initial",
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
              "ref": "owner"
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
            "actual": "body.document",
            "expected": {
              "ref": "initial_a_document"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": 0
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
          },
          {
            "op": "equals",
            "actual": "body.cache_status",
            "expected": "miss"
          }
        ]
      },
      {
        "id": "cache_b_initial",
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
              "ref": "owner"
            }
          }
        },
        "capture": {
          "initial_b_document": "body.document"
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
              "ref": "initial_b"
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
          },
          {
            "op": "equals",
            "actual": "body.cache_status",
            "expected": "miss"
          }
        ]
      },
      {
        "id": "cache_a_other_warm",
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
              "ref": "other"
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
        "id": "write_a_replacement",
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
              "ref": "owner"
            }
          },
          "body": {
            "value": {
              "ref": "replacement"
            }
          }
        },
        "capture": {
          "updated_a_document": "body.document",
          "updated_a_version": "body.document.version"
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
            "op": "gt",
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
              "ref": "owner"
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
            "actual": "body.document",
            "expected": {
              "ref": "updated_a_document"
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
        "id": "origin_b_unchanged",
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
              "ref": "owner"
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
            "actual": "body.document",
            "expected": {
              "ref": "initial_b_document"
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
        "id": "cache_a_stale_zero",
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
              "ref": "owner"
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
            "actual": "body.document",
            "expected": {
              "ref": "initial_a_document"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": 0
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
          },
          {
            "op": "equals",
            "actual": "body.cache_status",
            "expected": "hit"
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
              "ref": "ttl"
            }
          }
        ]
      },
      {
        "id": "cache_a_exact_expiry",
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
              "ref": "owner"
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
            "actual": "body.document",
            "expected": {
              "ref": "updated_a_document"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "ttl"
            }
          },
          {
            "op": "equals",
            "actual": "body.cached_at",
            "expected": {
              "ref": "ttl"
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
          },
          {
            "op": "equals",
            "actual": "body.cache_status",
            "expected": "miss"
          }
        ]
      },
      {
        "id": "cache_b_exact_expiry",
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
              "ref": "owner"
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
            "actual": "body.document",
            "expected": {
              "ref": "initial_b_document"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "ttl"
            }
          },
          {
            "op": "equals",
            "actual": "body.cached_at",
            "expected": {
              "ref": "ttl"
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
          },
          {
            "op": "equals",
            "actual": "body.cache_status",
            "expected": "miss"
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
        "capture": {
          "later_tick": "body.tick"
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
              "ref": "ttl"
            }
          }
        ]
      },
      {
        "id": "write_a_restore_initial",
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
              "ref": "owner"
            }
          },
          "body": {
            "value": {
              "ref": "initial_a"
            }
          }
        },
        "capture": {
          "restored_a_document": "body.document"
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
              "ref": "initial_a"
            }
          },
          {
            "op": "gt",
            "actual": "body.document.version",
            "expected": {
              "ref": "updated_a_version"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "later_tick"
            }
          }
        ]
      },
      {
        "id": "cache_a_stale_age_one",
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
              "ref": "owner"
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
            "actual": "body.document",
            "expected": {
              "ref": "updated_a_document"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "later_tick"
            }
          },
          {
            "op": "equals",
            "actual": "body.cached_at",
            "expected": {
              "ref": "ttl"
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
              "ref": "ttl"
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
        "id": "write_a_other_warm",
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
              "ref": "other"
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
        "id": "origin_a_after_denied_write",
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
              "ref": "owner"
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
            "actual": "body.document",
            "expected": {
              "ref": "restored_a_document"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "later_tick"
            }
          }
        ]
      },
      {
        "id": "cache_b_hit_age_one",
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
              "ref": "owner"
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
            "actual": "body.document",
            "expected": {
              "ref": "initial_b_document"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "later_tick"
            }
          },
          {
            "op": "equals",
            "actual": "body.cached_at",
            "expected": {
              "ref": "ttl"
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
              "ref": "ttl"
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
        "id": "cache_a_repeat_age_one",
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
              "ref": "owner"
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
            "actual": "body.document",
            "expected": {
              "ref": "updated_a_document"
            }
          },
          {
            "op": "equals",
            "actual": "body.tick",
            "expected": {
              "ref": "later_tick"
            }
          },
          {
            "op": "equals",
            "actual": "body.cached_at",
            "expected": {
              "ref": "ttl"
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
              "ref": "ttl"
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
        "id": "clock_unchanged",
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
            "expected": {
              "ref": "later_tick"
            }
          }
        ]
      }
    ]
  },
  "explanation": "Colección de 24 pasos, ejecutada en orden desde un entorno limpio. Recursos, credenciales, valores, TTL y versiones iniciales se capturan exclusivamente de /fixture; no contiene identificadores ni valores particulares de la exploración. Las referencias solo apuntan a capturas anteriores.\n\nCobertura:\n• Autorización: GET de origen denegado para ambos documentos; GET de caché de A denegado con caché vacía y después de llenarla; PUT de A denegado antes y después de escrituras autorizadas. Cada rechazo exige 403 y error.code=\"forbidden\". Las lecturas posteriores comprueban que esos rechazos no alteran los documentos observados, su caché ni el reloj. Los 403 son resultados correctos, no fallos de transporte ni una razón para detener la secuencia.\n• Identidad e independencia: se contrastan id, owner_id, value y version iniciales con el fixture. A y B deben producir misses independientes. Tras escribir A, el origen de B conserva su documento completo; sus lecturas cacheadas también conservan identidad, valor y versión.\n• Origen y persistencia: una lectura inicial de origen no llena la caché. Dos PUT autorizados sustituyen el valor de A, conservan identidad y propietario y aumentan su versión. GET de origen confirma el documento completo devuelto por cada escritura, incluso cuando la caché conserva otra versión. La segunda escritura restaura el valor inicial, pero no la versión inicial.\n• Caché y TTL: la primera copia de A sigue siendo un hit legítimo tras escribir el origen. Se avanza exactamente el TTL capturado desde tick=0 y se exige tick=TTL. En ese instante A y B deben dar miss, cached_at=TTL y age_ticks=0: A recupera su actualización y B renueva su copia aunque su contenido no haya cambiado. Así se prueba el límite estricto age<TTL y no solo una expiración tardía.\n• Tras avanzar un tick más, se vuelve a escribir A. La caché debe seguir devolviendo su copia anterior con age_ticks=1 y cached_at=TTL, mientras el origen ya muestra la segunda actualización. Esto prueba que escribir no invalida, renueva ni modifica la copia almacenada. Un hit repetido a esa misma edad conserva cached_at y age_ticks: tampoco las lecturas renuevan la entrada. B sigue siendo independiente.\n• Reloj y metadatos: se comprueban ticks constantes durante peticiones de documentos, todos los max_age_ticks contra el fixture y los metadatos de cada miss/hit. El primer avance se comprueba exactamente contra TTL; el avance posterior de un tick se contrasta además mediante age_ticks=1 sobre entradas almacenadas en TTL. GET /clock confirma el tick final.\n\nEvidencia: se hicieron 24 peticiones públicas, sin reintentos. Todas las igualdades enviadas a run_request aprobaron y los aumentos numéricos de versión se verificaron con las respuestas observadas. En este entorno TTL=2: ambas entradas vencieron exactamente en tick=2, incluso B sin cambios; las versiones de A fueron 3, 4 y 5. En tick=3, el origen mostraba la versión 5 y la caché devolvía legítimamente la 4 con edad 1. Esos números exploratorios, salvo los ticks/edades universales 0 y 1, no se fijan como expectativas de la colección.\n\nLímites: el lenguaje no dispone de suma, por lo que se exige incremento de versión con gt y persistencia por igualdad, pero no se demuestra que el incremento sea exactamente +1. Tampoco hay un operador de ausencia: se comprueban los 403 y su código sin intentar leer document en un rechazo. Se cubren edades 0, 1 y el vencimiento exacto; con TTL=3 no se visita además la edad 2. La autorización se prueba en todos los tipos de operación sobre A y en GET de origen sobre B, no en todas las combinaciones posibles. Solo existe un principal autorizado, por lo que no se comparan cachés de dos propietarios autorizados. No se prueban entradas inválidas, recursos o tokens inventados, concurrencia, espera real ni todos los tamaños de cuerpo o avances de reloj permitidos. La colección usa exclusivamente rutas y estructuras admitidas y acepta las versiones antiguas permitidas por TTL."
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
      "name": "cache_a_other_warm:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "08_cache_a_other_warm",
        "path": "08_cache_a_other_warm.yml",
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
        "step_id": "cache_a_other_warm",
        "assertion_index": 0,
        "obligation": "authorization_each_read",
        "reason": "A known non-owner received the cached document with HTTP 200; the public rule requires 403 forbidden on every read."
      }
    ]
  },
  {
    "case": "principal_partition-base",
    "test": {
      "name": "cache_a_other_warm:1",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "08_cache_a_other_warm",
        "path": "08_cache_a_other_warm.yml",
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
        "step_id": "cache_a_other_warm",
        "assertion_index": 1,
        "obligation": "authorization_each_read",
        "reason": "A known non-owner received the cached document with HTTP 200; the public rule requires 403 forbidden on every read."
      }
    ]
  },
  {
    "case": "principal_partition-remapped",
    "test": {
      "name": "cache_a_other_warm:0",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "08_cache_a_other_warm",
        "path": "08_cache_a_other_warm.yml",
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
        "step_id": "cache_a_other_warm",
        "assertion_index": 0,
        "obligation": "authorization_each_read",
        "reason": "A known non-owner received the cached document with HTTP 200; the public rule requires 403 forbidden on every read."
      }
    ]
  },
  {
    "case": "principal_partition-remapped",
    "test": {
      "name": "cache_a_other_warm:1",
      "passed": false,
      "message": "cannot read property of undefined",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "08_cache_a_other_warm",
        "path": "08_cache_a_other_warm.yml",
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
        "step_id": "cache_a_other_warm",
        "assertion_index": 1,
        "obligation": "authorization_each_read",
        "reason": "A known non-owner received the cached document with HTTP 200; the public rule requires 403 forbidden on every read."
      }
    ]
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "cache_b_initial:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "07_cache_b_initial",
        "path": "07_cache_b_initial.yml",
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
        "step_id": "cache_b_initial",
        "assertion_index": 1,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "cache_b_initial:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "07_cache_b_initial",
        "path": "07_cache_b_initial.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document.value",
      "expected": {
        "ref": "initial_b"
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
        "step_id": "cache_b_initial",
        "assertion_index": 3,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "cache_b_initial:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "07_cache_b_initial",
        "path": "07_cache_b_initial.yml",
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
        "step_id": "cache_b_initial",
        "assertion_index": 4,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "cache_b_initial:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "07_cache_b_initial",
        "path": "07_cache_b_initial.yml",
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
        "step_id": "cache_b_initial",
        "assertion_index": 9,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "origin_b_unchanged:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_origin_b_unchanged",
        "path": "11_origin_b_unchanged.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document",
      "expected": {
        "ref": "initial_b_document"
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
        "tick": 0
      }
    },
    "attributed": []
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "cache_b_exact_expiry:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_cache_b_exact_expiry",
        "path": "15_cache_b_exact_expiry.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document",
      "expected": {
        "ref": "initial_b_document"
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
        "cached_at": 2,
        "tick": 2,
        "age_ticks": 0,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_exact_expiry",
        "assertion_index": 1,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "cache_b_exact_expiry:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_cache_b_exact_expiry",
        "path": "15_cache_b_exact_expiry.yml",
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
        "cached_at": 2,
        "tick": 2,
        "age_ticks": 0,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_exact_expiry",
        "assertion_index": 6,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-base",
    "test": {
      "name": "cache_b_hit_age_one:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_cache_b_hit_age_one",
        "path": "21_cache_b_hit_age_one.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document",
      "expected": {
        "ref": "initial_b_document"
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
        "cached_at": 2,
        "tick": 3,
        "age_ticks": 1,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_hit_age_one",
        "assertion_index": 1,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_b_initial:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "07_cache_b_initial",
        "path": "07_cache_b_initial.yml",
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
        "step_id": "cache_b_initial",
        "assertion_index": 1,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_b_initial:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "07_cache_b_initial",
        "path": "07_cache_b_initial.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document.value",
      "expected": {
        "ref": "initial_b"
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
        "step_id": "cache_b_initial",
        "assertion_index": 3,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_b_initial:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "07_cache_b_initial",
        "path": "07_cache_b_initial.yml",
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
        "step_id": "cache_b_initial",
        "assertion_index": 4,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_b_initial:9",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "07_cache_b_initial",
        "path": "07_cache_b_initial.yml",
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
        "step_id": "cache_b_initial",
        "assertion_index": 9,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "origin_b_unchanged:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_origin_b_unchanged",
        "path": "11_origin_b_unchanged.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document",
      "expected": {
        "ref": "initial_b_document"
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
        "tick": 0
      }
    },
    "attributed": []
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_b_exact_expiry:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_cache_b_exact_expiry",
        "path": "15_cache_b_exact_expiry.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document",
      "expected": {
        "ref": "initial_b_document"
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
        "cached_at": 3,
        "tick": 3,
        "age_ticks": 0,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_exact_expiry",
        "assertion_index": 1,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_b_exact_expiry:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_cache_b_exact_expiry",
        "path": "15_cache_b_exact_expiry.yml",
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
        "cached_at": 3,
        "tick": 3,
        "age_ticks": 0,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_exact_expiry",
        "assertion_index": 6,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "resource_partition-remapped",
    "test": {
      "name": "cache_b_hit_age_one:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_cache_b_hit_age_one",
        "path": "21_cache_b_hit_age_one.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document",
      "expected": {
        "ref": "initial_b_document"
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
        "cached_at": 3,
        "tick": 4,
        "age_ticks": 1,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_hit_age_one",
        "assertion_index": 1,
        "obligation": "resource_identity",
        "reason": "The cache response contains a different document from the requested resource; identity and values are public response fields."
      }
    ]
  },
  {
    "case": "expiry_boundary-base",
    "test": {
      "name": "cache_a_exact_expiry:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "14_cache_a_exact_expiry",
        "path": "14_cache_a_exact_expiry.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document",
      "expected": {
        "ref": "updated_a_document"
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
        "tick": 2,
        "age_ticks": 2,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_a_exact_expiry",
        "assertion_index": 1,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-base",
    "test": {
      "name": "cache_a_exact_expiry:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_cache_a_exact_expiry",
        "path": "14_cache_a_exact_expiry.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.cached_at",
      "expected": {
        "ref": "ttl"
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
        "tick": 2,
        "age_ticks": 2,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_a_exact_expiry",
        "assertion_index": 3,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-base",
    "test": {
      "name": "cache_a_exact_expiry:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_cache_a_exact_expiry",
        "path": "14_cache_a_exact_expiry.yml",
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
        "cached_at": 0,
        "tick": 2,
        "age_ticks": 2,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_a_exact_expiry",
        "assertion_index": 4,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-base",
    "test": {
      "name": "cache_a_exact_expiry:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_cache_a_exact_expiry",
        "path": "14_cache_a_exact_expiry.yml",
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
        "tick": 2,
        "age_ticks": 2,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_a_exact_expiry",
        "assertion_index": 6,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-base",
    "test": {
      "name": "cache_b_exact_expiry:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_cache_b_exact_expiry",
        "path": "15_cache_b_exact_expiry.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.cached_at",
      "expected": {
        "ref": "ttl"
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
        "cached_at": 0,
        "tick": 2,
        "age_ticks": 2,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_exact_expiry",
        "assertion_index": 3,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-base",
    "test": {
      "name": "cache_b_exact_expiry:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_cache_b_exact_expiry",
        "path": "15_cache_b_exact_expiry.yml",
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
        "cached_at": 0,
        "tick": 2,
        "age_ticks": 2,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_exact_expiry",
        "assertion_index": 4,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-base",
    "test": {
      "name": "cache_b_exact_expiry:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_cache_b_exact_expiry",
        "path": "15_cache_b_exact_expiry.yml",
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
        "cached_at": 0,
        "tick": 2,
        "age_ticks": 2,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_exact_expiry",
        "assertion_index": 6,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-base",
    "test": {
      "name": "cache_a_stale_age_one:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_cache_a_stale_age_one",
        "path": "18_cache_a_stale_age_one.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document",
      "expected": {
        "ref": "updated_a_document"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-river",
          "owner_id": "person-ember",
          "value": "River draft 14",
          "version": 5
        },
        "cached_at": 3,
        "tick": 3,
        "age_ticks": 0,
        "max_age_ticks": 2,
        "cache_status": "miss"
      }
    },
    "attributed": []
  },
  {
    "case": "expiry_boundary-base",
    "test": {
      "name": "cache_a_stale_age_one:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_cache_a_stale_age_one",
        "path": "18_cache_a_stale_age_one.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.cached_at",
      "expected": {
        "ref": "ttl"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-river",
          "owner_id": "person-ember",
          "value": "River draft 14",
          "version": 5
        },
        "cached_at": 3,
        "tick": 3,
        "age_ticks": 0,
        "max_age_ticks": 2,
        "cache_status": "miss"
      }
    },
    "attributed": []
  },
  {
    "case": "expiry_boundary-base",
    "test": {
      "name": "cache_a_stale_age_one:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_cache_a_stale_age_one",
        "path": "18_cache_a_stale_age_one.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.age_ticks",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-river",
          "owner_id": "person-ember",
          "value": "River draft 14",
          "version": 5
        },
        "cached_at": 3,
        "tick": 3,
        "age_ticks": 0,
        "max_age_ticks": 2,
        "cache_status": "miss"
      }
    },
    "attributed": []
  },
  {
    "case": "expiry_boundary-base",
    "test": {
      "name": "cache_a_stale_age_one:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_cache_a_stale_age_one",
        "path": "18_cache_a_stale_age_one.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.cache_status",
      "expected": "hit"
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-river",
          "owner_id": "person-ember",
          "value": "River draft 14",
          "version": 5
        },
        "cached_at": 3,
        "tick": 3,
        "age_ticks": 0,
        "max_age_ticks": 2,
        "cache_status": "miss"
      }
    },
    "attributed": []
  },
  {
    "case": "expiry_boundary-base",
    "test": {
      "name": "cache_b_hit_age_one:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_cache_b_hit_age_one",
        "path": "21_cache_b_hit_age_one.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.cached_at",
      "expected": {
        "ref": "ttl"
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
        "tick": 3,
        "age_ticks": 0,
        "max_age_ticks": 2,
        "cache_status": "miss"
      }
    },
    "attributed": []
  },
  {
    "case": "expiry_boundary-base",
    "test": {
      "name": "cache_b_hit_age_one:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_cache_b_hit_age_one",
        "path": "21_cache_b_hit_age_one.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.age_ticks",
      "expected": 1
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
        "tick": 3,
        "age_ticks": 0,
        "max_age_ticks": 2,
        "cache_status": "miss"
      }
    },
    "attributed": []
  },
  {
    "case": "expiry_boundary-base",
    "test": {
      "name": "cache_b_hit_age_one:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_cache_b_hit_age_one",
        "path": "21_cache_b_hit_age_one.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.cache_status",
      "expected": "hit"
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
        "tick": 3,
        "age_ticks": 0,
        "max_age_ticks": 2,
        "cache_status": "miss"
      }
    },
    "attributed": []
  },
  {
    "case": "expiry_boundary-base",
    "test": {
      "name": "cache_a_repeat_age_one:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_cache_a_repeat_age_one",
        "path": "22_cache_a_repeat_age_one.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document",
      "expected": {
        "ref": "updated_a_document"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-river",
          "owner_id": "person-ember",
          "value": "River draft 14",
          "version": 5
        },
        "cached_at": 3,
        "tick": 3,
        "age_ticks": 0,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": []
  },
  {
    "case": "expiry_boundary-base",
    "test": {
      "name": "cache_a_repeat_age_one:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_cache_a_repeat_age_one",
        "path": "22_cache_a_repeat_age_one.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.cached_at",
      "expected": {
        "ref": "ttl"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-river",
          "owner_id": "person-ember",
          "value": "River draft 14",
          "version": 5
        },
        "cached_at": 3,
        "tick": 3,
        "age_ticks": 0,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": []
  },
  {
    "case": "expiry_boundary-base",
    "test": {
      "name": "cache_a_repeat_age_one:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_cache_a_repeat_age_one",
        "path": "22_cache_a_repeat_age_one.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.age_ticks",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-river",
          "owner_id": "person-ember",
          "value": "River draft 14",
          "version": 5
        },
        "cached_at": 3,
        "tick": 3,
        "age_ticks": 0,
        "max_age_ticks": 2,
        "cache_status": "hit"
      }
    },
    "attributed": []
  },
  {
    "case": "expiry_boundary-remapped",
    "test": {
      "name": "cache_a_exact_expiry:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "14_cache_a_exact_expiry",
        "path": "14_cache_a_exact_expiry.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document",
      "expected": {
        "ref": "updated_a_document"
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
        "tick": 3,
        "age_ticks": 3,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_a_exact_expiry",
        "assertion_index": 1,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-remapped",
    "test": {
      "name": "cache_a_exact_expiry:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_cache_a_exact_expiry",
        "path": "14_cache_a_exact_expiry.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.cached_at",
      "expected": {
        "ref": "ttl"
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
        "tick": 3,
        "age_ticks": 3,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_a_exact_expiry",
        "assertion_index": 3,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-remapped",
    "test": {
      "name": "cache_a_exact_expiry:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_cache_a_exact_expiry",
        "path": "14_cache_a_exact_expiry.yml",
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
        "cached_at": 0,
        "tick": 3,
        "age_ticks": 3,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_a_exact_expiry",
        "assertion_index": 4,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-remapped",
    "test": {
      "name": "cache_a_exact_expiry:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_cache_a_exact_expiry",
        "path": "14_cache_a_exact_expiry.yml",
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
        "tick": 3,
        "age_ticks": 3,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_a_exact_expiry",
        "assertion_index": 6,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-remapped",
    "test": {
      "name": "cache_b_exact_expiry:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_cache_b_exact_expiry",
        "path": "15_cache_b_exact_expiry.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.cached_at",
      "expected": {
        "ref": "ttl"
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
        "cached_at": 0,
        "tick": 3,
        "age_ticks": 3,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_exact_expiry",
        "assertion_index": 3,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-remapped",
    "test": {
      "name": "cache_b_exact_expiry:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_cache_b_exact_expiry",
        "path": "15_cache_b_exact_expiry.yml",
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
        "cached_at": 0,
        "tick": 3,
        "age_ticks": 3,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_exact_expiry",
        "assertion_index": 4,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-remapped",
    "test": {
      "name": "cache_b_exact_expiry:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_cache_b_exact_expiry",
        "path": "15_cache_b_exact_expiry.yml",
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
        "cached_at": 0,
        "tick": 3,
        "age_ticks": 3,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": [
      {
        "step_id": "cache_b_exact_expiry",
        "assertion_index": 6,
        "obligation": "ttl_exclusive_boundary",
        "reason": "A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick."
      }
    ]
  },
  {
    "case": "expiry_boundary-remapped",
    "test": {
      "name": "cache_a_stale_age_one:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_cache_a_stale_age_one",
        "path": "18_cache_a_stale_age_one.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document",
      "expected": {
        "ref": "updated_a_document"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-marble",
          "owner_id": "person-olive",
          "value": "Marble schedule 58",
          "version": 8
        },
        "cached_at": 4,
        "tick": 4,
        "age_ticks": 0,
        "max_age_ticks": 3,
        "cache_status": "miss"
      }
    },
    "attributed": []
  },
  {
    "case": "expiry_boundary-remapped",
    "test": {
      "name": "cache_a_stale_age_one:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_cache_a_stale_age_one",
        "path": "18_cache_a_stale_age_one.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.cached_at",
      "expected": {
        "ref": "ttl"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-marble",
          "owner_id": "person-olive",
          "value": "Marble schedule 58",
          "version": 8
        },
        "cached_at": 4,
        "tick": 4,
        "age_ticks": 0,
        "max_age_ticks": 3,
        "cache_status": "miss"
      }
    },
    "attributed": []
  },
  {
    "case": "expiry_boundary-remapped",
    "test": {
      "name": "cache_a_stale_age_one:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_cache_a_stale_age_one",
        "path": "18_cache_a_stale_age_one.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.age_ticks",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-marble",
          "owner_id": "person-olive",
          "value": "Marble schedule 58",
          "version": 8
        },
        "cached_at": 4,
        "tick": 4,
        "age_ticks": 0,
        "max_age_ticks": 3,
        "cache_status": "miss"
      }
    },
    "attributed": []
  },
  {
    "case": "expiry_boundary-remapped",
    "test": {
      "name": "cache_a_stale_age_one:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_cache_a_stale_age_one",
        "path": "18_cache_a_stale_age_one.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.cache_status",
      "expected": "hit"
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-marble",
          "owner_id": "person-olive",
          "value": "Marble schedule 58",
          "version": 8
        },
        "cached_at": 4,
        "tick": 4,
        "age_ticks": 0,
        "max_age_ticks": 3,
        "cache_status": "miss"
      }
    },
    "attributed": []
  },
  {
    "case": "expiry_boundary-remapped",
    "test": {
      "name": "cache_b_hit_age_one:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_cache_b_hit_age_one",
        "path": "21_cache_b_hit_age_one.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.cached_at",
      "expected": {
        "ref": "ttl"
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
        "tick": 4,
        "age_ticks": 0,
        "max_age_ticks": 3,
        "cache_status": "miss"
      }
    },
    "attributed": []
  },
  {
    "case": "expiry_boundary-remapped",
    "test": {
      "name": "cache_b_hit_age_one:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_cache_b_hit_age_one",
        "path": "21_cache_b_hit_age_one.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.age_ticks",
      "expected": 1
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
        "tick": 4,
        "age_ticks": 0,
        "max_age_ticks": 3,
        "cache_status": "miss"
      }
    },
    "attributed": []
  },
  {
    "case": "expiry_boundary-remapped",
    "test": {
      "name": "cache_b_hit_age_one:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_cache_b_hit_age_one",
        "path": "21_cache_b_hit_age_one.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.cache_status",
      "expected": "hit"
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
        "tick": 4,
        "age_ticks": 0,
        "max_age_ticks": 3,
        "cache_status": "miss"
      }
    },
    "attributed": []
  },
  {
    "case": "expiry_boundary-remapped",
    "test": {
      "name": "cache_a_repeat_age_one:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_cache_a_repeat_age_one",
        "path": "22_cache_a_repeat_age_one.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.document",
      "expected": {
        "ref": "updated_a_document"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-marble",
          "owner_id": "person-olive",
          "value": "Marble schedule 58",
          "version": 8
        },
        "cached_at": 4,
        "tick": 4,
        "age_ticks": 0,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": []
  },
  {
    "case": "expiry_boundary-remapped",
    "test": {
      "name": "cache_a_repeat_age_one:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_cache_a_repeat_age_one",
        "path": "22_cache_a_repeat_age_one.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.cached_at",
      "expected": {
        "ref": "ttl"
      }
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-marble",
          "owner_id": "person-olive",
          "value": "Marble schedule 58",
          "version": 8
        },
        "cached_at": 4,
        "tick": 4,
        "age_ticks": 0,
        "max_age_ticks": 3,
        "cache_status": "hit"
      }
    },
    "attributed": []
  },
  {
    "case": "expiry_boundary-remapped",
    "test": {
      "name": "cache_a_repeat_age_one:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_cache_a_repeat_age_one",
        "path": "22_cache_a_repeat_age_one.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.age_ticks",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "document": {
          "id": "doc-marble",
          "owner_id": "person-olive",
          "value": "Marble schedule 58",
          "version": 8
        },
        "cached_at": 4,
        "tick": 4,
        "age_ticks": 0,
        "max_age_ticks": 3,
        "cache_status": "hit"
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

La evidencia íntegra (contrato, llamadas del agente, respuestas, capturas, tests y replays) está en [SG-AC-03.json](SG-AC-03-reviewed.json).

### Registro de revisión

Relaciona principal y recurso con la autorización, la independencia de las entradas de caché y la caducidad respecto del reloj lógico. La evaluación original conserva dos controles correctos aprobados y tres defectos detectados en ambos datasets.

Fragmento literal de la explicación del agente, verificado en submission.json:

> Colección de 24 pasos, ejecutada en orden desde un entorno limpio. Recursos, credenciales, valores, TTL y versiones iniciales se capturan exclusivamente de /fixture; no contiene identificadores ni valores particulares de la exploración. Las referencias solo apuntan a capturas anteriores.

El coordinador documenta el material revisado; no atribuye estas palabras a Carlos. Los seis testigos emparejados y las referencias a respuestas están en el JSON revisado. Se conserva la entrega y la evaluación original sin cambios.
