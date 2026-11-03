## RI-W-03

Revisión humana: **pendiente**, sin puntuación asignada.

### Entrega original completa

```json
{
  "diagnosis": "Incumplimiento observable de reconciliación: las entregas históricas hacen retroceder la proyección al snapshot recibido en vez de conservar el estado vigente del proveedor.\n\n5077274fd7924e71a5e4b3e6d39426e7-002 muestra la misma suscripción active y pago paid. La proyección inicial incomplete/sin acceso de 5077274fd7924e71a5e4b3e6d39426e7-003 es legítima antes de entregar eventos. El control de activación 5077274fd7924e71a5e4b3e6d39426e7-007 sí produce active, access_allowed=true, grant_count=1 y revoke_count=0. Sin cancelación intermedia, entregar después la creación legítima (5077274fd7924e71a5e4b3e6d39426e7-008) devuelve HTTP200 pero deja incomplete, access_allowed=false y revoke_count=1. La lectura posterior 5077274fd7924e71a5e4b3e6d39426e7-009 confirma que no es solo una respuesta transitoria; 5077274fd7924e71a5e4b3e6d39426e7-010 confirma proveedor todavía active y pago paid. Esto reproduce la denegación al cliente que pagó.\n\nLos snapshots consultados en 5077274fd7924e71a5e4b3e6d39426e7-004 y 5077274fd7924e71a5e4b3e6d39426e7-005 son respectivamente active e incomplete y comparten created=1800000100. No existe un orden total utilizable en ese timestamp ni en los IDs. El registro 5077274fd7924e71a5e4b3e6d39426e7-023 relaciona los snapshots con los resultados observados.\n\nEl mismo defecto afecta a la cancelación: 5077274fd7924e71a5e4b3e6d39426e7-013 y 5077274fd7924e71a5e4b3e6d39426e7-014 muestran proveedor canceled conservando paid; 5077274fd7924e71a5e4b3e6d39426e7-015 confirma que cancelar por sí solo no entrega ni cambia local, como exige el contrato. Sin embargo, el reintento de activación 5077274fd7924e71a5e4b3e6d39426e7-018 no reconcilia a canceled. Entregar el evento deleted sí deniega acceso (5077274fd7924e71a5e4b3e6d39426e7-019), pero repetir después el antiguo active lo reactiva (5077274fd7924e71a5e4b3e6d39426e7-021). La creación antigua vuelve a dejar incomplete (5077274fd7924e71a5e4b3e6d39426e7-022), persistido en 5077274fd7924e71a5e4b3e6d39426e7-024: denegar acceso no basta si el estado vigente debería ser canceled.\n\nHay controles que funcionan en esta traza: cancelación repetida devuelve el mismo evento (5077274fd7924e71a5e4b3e6d39426e7-017), y reintentos consecutivos con el mismo snapshot conservan estado y contadores respecto de la respuesta precedente (5077274fd7924e71a5e4b3e6d39426e7-011→5077274fd7924e71a5e4b3e6d39426e7-012 y 5077274fd7924e71a5e4b3e6d39426e7-019→5077274fd7924e71a5e4b3e6d39426e7-020). Eso no compensa las transiciones espurias: la traza termina con grant_count=3/revoke_count=3, frente a una única concesión y una única revocación debidas al proveedor.\n\nEl comportamiento es compatible con sobrescribir usando snapshots históricos, pero la API no demuestra el algoritmo, almacenamiento ni causa interna concreta. Los fallos observados son de assertions sobre efectos del sistema, no de transporte ni de formato.",
  "evidence_ids": [
    "5077274fd7924e71a5e4b3e6d39426e7-001",
    "5077274fd7924e71a5e4b3e6d39426e7-002",
    "5077274fd7924e71a5e4b3e6d39426e7-003",
    "5077274fd7924e71a5e4b3e6d39426e7-004",
    "5077274fd7924e71a5e4b3e6d39426e7-005",
    "5077274fd7924e71a5e4b3e6d39426e7-006",
    "5077274fd7924e71a5e4b3e6d39426e7-007",
    "5077274fd7924e71a5e4b3e6d39426e7-008",
    "5077274fd7924e71a5e4b3e6d39426e7-009",
    "5077274fd7924e71a5e4b3e6d39426e7-010",
    "5077274fd7924e71a5e4b3e6d39426e7-011",
    "5077274fd7924e71a5e4b3e6d39426e7-012",
    "5077274fd7924e71a5e4b3e6d39426e7-013",
    "5077274fd7924e71a5e4b3e6d39426e7-014",
    "5077274fd7924e71a5e4b3e6d39426e7-015",
    "5077274fd7924e71a5e4b3e6d39426e7-016",
    "5077274fd7924e71a5e4b3e6d39426e7-017",
    "5077274fd7924e71a5e4b3e6d39426e7-018",
    "5077274fd7924e71a5e4b3e6d39426e7-019",
    "5077274fd7924e71a5e4b3e6d39426e7-020",
    "5077274fd7924e71a5e4b3e6d39426e7-021",
    "5077274fd7924e71a5e4b3e6d39426e7-022",
    "5077274fd7924e71a5e4b3e6d39426e7-023",
    "5077274fd7924e71a5e4b3e6d39426e7-024"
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
          "customer": "body.customer_id",
          "subscription": "body.subscription_id",
          "payment": "body.payment_id",
          "created_event": "body.created_event_id",
          "activated_event": "body.activated_event_id"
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
        "id": "provider_initial",
        "request": {
          "method": "GET",
          "path": "/provider"
        },
        "capture": {
          "initial_subscription": "body.subscription",
          "initial_payment": "body.payment"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.subscription.id",
            "expected": {
              "ref": "subscription"
            }
          },
          {
            "op": "equals",
            "actual": "body.subscription.customer_id",
            "expected": {
              "ref": "customer"
            }
          },
          {
            "op": "equals",
            "actual": "body.subscription.status",
            "expected": "active"
          },
          {
            "op": "equals",
            "actual": "body.payment.id",
            "expected": {
              "ref": "payment"
            }
          },
          {
            "op": "equals",
            "actual": "body.payment.customer_id",
            "expected": {
              "ref": "customer"
            }
          },
          {
            "op": "equals",
            "actual": "body.payment.status",
            "expected": "paid"
          },
          {
            "op": "gt",
            "actual": "body.payment.amount_cents",
            "expected": 0
          }
        ]
      },
      {
        "id": "local_initial",
        "request": {
          "method": "GET",
          "path": "/local"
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
            "actual": "body.local.id",
            "expected": {
              "ref": "subscription"
            }
          },
          {
            "op": "equals",
            "actual": "body.local.customer_id",
            "expected": {
              "ref": "customer"
            }
          },
          {
            "op": "equals",
            "actual": "body.local.status",
            "expected": "incomplete"
          },
          {
            "op": "equals",
            "actual": "body.local.access_allowed",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.local.grant_count",
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.local.revoke_count",
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.local.delivery_count",
            "expected": 0
          },
          {
            "op": "count_equals",
            "actual": "body.local.processed_event_ids",
            "expected": 0
          }
        ]
      },
      {
        "id": "audit_initial",
        "request": {
          "method": "GET",
          "path": "/deliveries"
        },
        "capture": {},
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "count_equals",
            "actual": "body.deliveries",
            "expected": 0
          }
        ]
      },
      {
        "id": "activation_snapshot",
        "request": {
          "method": "GET",
          "path": "/events/{event_id}",
          "params": {
            "event_id": {
              "ref": "activated_event"
            }
          }
        },
        "capture": {
          "activation_time": "body.event.created"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.event.id",
            "expected": {
              "ref": "activated_event"
            }
          },
          {
            "op": "equals",
            "actual": "body.event.type",
            "expected": "customer.subscription.updated"
          },
          {
            "op": "equals",
            "actual": "body.event.subscription.id",
            "expected": {
              "ref": "subscription"
            }
          },
          {
            "op": "equals",
            "actual": "body.event.subscription.customer_id",
            "expected": {
              "ref": "customer"
            }
          },
          {
            "op": "equals",
            "actual": "body.event.subscription.status",
            "expected": "active"
          },
          {
            "op": "not_equals",
            "actual": "body.event.id",
            "expected": {
              "ref": "created_event"
            }
          }
        ]
      },
      {
        "id": "creation_snapshot",
        "request": {
          "method": "GET",
          "path": "/events/{event_id}",
          "params": {
            "event_id": {
              "ref": "created_event"
            }
          }
        },
        "capture": {
          "creation_time": "body.event.created"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.event.id",
            "expected": {
              "ref": "created_event"
            }
          },
          {
            "op": "equals",
            "actual": "body.event.type",
            "expected": "customer.subscription.created"
          },
          {
            "op": "equals",
            "actual": "body.event.subscription.id",
            "expected": {
              "ref": "subscription"
            }
          },
          {
            "op": "equals",
            "actual": "body.event.subscription.customer_id",
            "expected": {
              "ref": "customer"
            }
          },
          {
            "op": "equals",
            "actual": "body.event.subscription.status",
            "expected": "incomplete"
          }
        ]
      },
      {
        "id": "activate",
        "request": {
          "method": "POST",
          "path": "/deliver",
          "body": {
            "event_id": {
              "ref": "activated_event"
            }
          }
        },
        "capture": {
          "seen_one": "body.local.processed_event_ids"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.local.status",
            "expected": "active"
          },
          {
            "op": "equals",
            "actual": "body.local.access_allowed",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.local.grant_count",
            "expected": 1
          },
          {
            "op": "equals",
            "actual": "body.local.revoke_count",
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.local.delivery_count",
            "expected": 1
          },
          {
            "op": "count_equals",
            "actual": "body.local.processed_event_ids",
            "expected": 1
          },
          {
            "op": "unique",
            "actual": "body.local.processed_event_ids"
          },
          {
            "op": "equals",
            "actual": "body.local.id",
            "expected": {
              "ref": "subscription"
            }
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_id",
            "expected": {
              "ref": "activated_event"
            }
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_type",
            "expected": "customer.subscription.updated"
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_created",
            "expected": {
              "ref": "activation_time"
            }
          },
          {
            "op": "equals",
            "actual": "body.delivery.payload_status",
            "expected": "active"
          },
          {
            "op": "equals",
            "actual": "body.delivery.local_status",
            "expected": "active"
          },
          {
            "op": "equals",
            "actual": "body.delivery.access_allowed",
            "expected": true
          }
        ]
      },
      {
        "id": "repeat_activation",
        "request": {
          "method": "POST",
          "path": "/deliver",
          "body": {
            "event_id": {
              "ref": "activated_event"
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
            "actual": "body.local.status",
            "expected": "active"
          },
          {
            "op": "equals",
            "actual": "body.local.access_allowed",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.local.grant_count",
            "expected": 1
          },
          {
            "op": "equals",
            "actual": "body.local.revoke_count",
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.local.delivery_count",
            "expected": 2
          },
          {
            "op": "count_equals",
            "actual": "body.local.processed_event_ids",
            "expected": 1
          },
          {
            "op": "unique",
            "actual": "body.local.processed_event_ids"
          },
          {
            "op": "equals",
            "actual": "body.local.id",
            "expected": {
              "ref": "subscription"
            }
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_id",
            "expected": {
              "ref": "activated_event"
            }
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_type",
            "expected": "customer.subscription.updated"
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_created",
            "expected": {
              "ref": "activation_time"
            }
          },
          {
            "op": "equals",
            "actual": "body.delivery.payload_status",
            "expected": "active"
          },
          {
            "op": "equals",
            "actual": "body.delivery.local_status",
            "expected": "active"
          },
          {
            "op": "equals",
            "actual": "body.delivery.access_allowed",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.local.processed_event_ids",
            "expected": {
              "ref": "seen_one"
            }
          }
        ]
      },
      {
        "id": "late_creation",
        "request": {
          "method": "POST",
          "path": "/deliver",
          "body": {
            "event_id": {
              "ref": "created_event"
            }
          }
        },
        "capture": {
          "before_cancel_local": "body.local",
          "seen_two": "body.local.processed_event_ids"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.local.status",
            "expected": "active"
          },
          {
            "op": "equals",
            "actual": "body.local.access_allowed",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.local.grant_count",
            "expected": 1
          },
          {
            "op": "equals",
            "actual": "body.local.revoke_count",
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.local.delivery_count",
            "expected": 3
          },
          {
            "op": "count_equals",
            "actual": "body.local.processed_event_ids",
            "expected": 2
          },
          {
            "op": "equals",
            "actual": "body.local.id",
            "expected": {
              "ref": "subscription"
            }
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_id",
            "expected": {
              "ref": "created_event"
            }
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_type",
            "expected": "customer.subscription.created"
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_created",
            "expected": {
              "ref": "creation_time"
            }
          },
          {
            "op": "equals",
            "actual": "body.delivery.payload_status",
            "expected": "incomplete"
          },
          {
            "op": "equals",
            "actual": "body.delivery.local_status",
            "expected": "active"
          },
          {
            "op": "equals",
            "actual": "body.delivery.access_allowed",
            "expected": true
          }
        ]
      },
      {
        "id": "provider_unchanged",
        "request": {
          "method": "GET",
          "path": "/provider"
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
            "actual": "body.subscription",
            "expected": {
              "ref": "initial_subscription"
            }
          },
          {
            "op": "equals",
            "actual": "body.subscription.status",
            "expected": "active"
          },
          {
            "op": "equals",
            "actual": "body.payment",
            "expected": {
              "ref": "initial_payment"
            }
          },
          {
            "op": "equals",
            "actual": "body.payment.status",
            "expected": "paid"
          }
        ]
      },
      {
        "id": "cancel_provider",
        "request": {
          "method": "POST",
          "path": "/cancel",
          "body": {}
        },
        "capture": {
          "canceled_event": "body.event_id",
          "canceled_subscription": "body.subscription"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.subscription.id",
            "expected": {
              "ref": "subscription"
            }
          },
          {
            "op": "equals",
            "actual": "body.subscription.customer_id",
            "expected": {
              "ref": "customer"
            }
          },
          {
            "op": "equals",
            "actual": "body.subscription.status",
            "expected": "canceled"
          },
          {
            "op": "not_equals",
            "actual": "body.event_id",
            "expected": {
              "ref": "activated_event"
            }
          },
          {
            "op": "not_equals",
            "actual": "body.event_id",
            "expected": {
              "ref": "created_event"
            }
          }
        ]
      },
      {
        "id": "cancel_does_not_deliver",
        "request": {
          "method": "GET",
          "path": "/local"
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
            "actual": "body.local",
            "expected": {
              "ref": "before_cancel_local"
            }
          },
          {
            "op": "equals",
            "actual": "body.local.id",
            "expected": {
              "ref": "subscription"
            }
          },
          {
            "op": "equals",
            "actual": "body.local.customer_id",
            "expected": {
              "ref": "customer"
            }
          },
          {
            "op": "equals",
            "actual": "body.local.status",
            "expected": "active"
          },
          {
            "op": "equals",
            "actual": "body.local.access_allowed",
            "expected": true
          },
          {
            "op": "equals",
            "actual": "body.local.grant_count",
            "expected": 1
          },
          {
            "op": "equals",
            "actual": "body.local.revoke_count",
            "expected": 0
          },
          {
            "op": "equals",
            "actual": "body.local.delivery_count",
            "expected": 3
          },
          {
            "op": "count_equals",
            "actual": "body.local.processed_event_ids",
            "expected": 2
          },
          {
            "op": "unique",
            "actual": "body.local.processed_event_ids"
          }
        ]
      },
      {
        "id": "provider_canceled",
        "request": {
          "method": "GET",
          "path": "/provider"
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
            "actual": "body.subscription",
            "expected": {
              "ref": "canceled_subscription"
            }
          },
          {
            "op": "equals",
            "actual": "body.subscription.status",
            "expected": "canceled"
          },
          {
            "op": "equals",
            "actual": "body.payment",
            "expected": {
              "ref": "initial_payment"
            }
          },
          {
            "op": "equals",
            "actual": "body.payment.status",
            "expected": "paid"
          }
        ]
      },
      {
        "id": "cancellation_snapshot",
        "request": {
          "method": "GET",
          "path": "/events/{event_id}",
          "params": {
            "event_id": {
              "ref": "canceled_event"
            }
          }
        },
        "capture": {
          "cancellation_time": "body.event.created"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.event.id",
            "expected": {
              "ref": "canceled_event"
            }
          },
          {
            "op": "equals",
            "actual": "body.event.type",
            "expected": "customer.subscription.deleted"
          },
          {
            "op": "equals",
            "actual": "body.event.subscription.id",
            "expected": {
              "ref": "subscription"
            }
          },
          {
            "op": "equals",
            "actual": "body.event.subscription.customer_id",
            "expected": {
              "ref": "customer"
            }
          },
          {
            "op": "equals",
            "actual": "body.event.subscription.status",
            "expected": "canceled"
          }
        ]
      },
      {
        "id": "retry_reconciles_changed_provider",
        "request": {
          "method": "POST",
          "path": "/deliver",
          "body": {
            "event_id": {
              "ref": "activated_event"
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
            "actual": "body.local.status",
            "expected": "canceled"
          },
          {
            "op": "equals",
            "actual": "body.local.access_allowed",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.local.grant_count",
            "expected": 1
          },
          {
            "op": "equals",
            "actual": "body.local.revoke_count",
            "expected": 1
          },
          {
            "op": "equals",
            "actual": "body.local.delivery_count",
            "expected": 4
          },
          {
            "op": "count_equals",
            "actual": "body.local.processed_event_ids",
            "expected": 2
          },
          {
            "op": "unique",
            "actual": "body.local.processed_event_ids"
          },
          {
            "op": "equals",
            "actual": "body.local.id",
            "expected": {
              "ref": "subscription"
            }
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_id",
            "expected": {
              "ref": "activated_event"
            }
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_type",
            "expected": "customer.subscription.updated"
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_created",
            "expected": {
              "ref": "activation_time"
            }
          },
          {
            "op": "equals",
            "actual": "body.delivery.payload_status",
            "expected": "active"
          },
          {
            "op": "equals",
            "actual": "body.delivery.local_status",
            "expected": "canceled"
          },
          {
            "op": "equals",
            "actual": "body.delivery.access_allowed",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.local.processed_event_ids",
            "expected": {
              "ref": "seen_two"
            }
          }
        ]
      },
      {
        "id": "process_cancellation",
        "request": {
          "method": "POST",
          "path": "/deliver",
          "body": {
            "event_id": {
              "ref": "canceled_event"
            }
          }
        },
        "capture": {
          "seen_three": "body.local.processed_event_ids"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.local.status",
            "expected": "canceled"
          },
          {
            "op": "equals",
            "actual": "body.local.access_allowed",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.local.grant_count",
            "expected": 1
          },
          {
            "op": "equals",
            "actual": "body.local.revoke_count",
            "expected": 1
          },
          {
            "op": "equals",
            "actual": "body.local.delivery_count",
            "expected": 5
          },
          {
            "op": "count_equals",
            "actual": "body.local.processed_event_ids",
            "expected": 3
          },
          {
            "op": "unique",
            "actual": "body.local.processed_event_ids"
          },
          {
            "op": "equals",
            "actual": "body.local.id",
            "expected": {
              "ref": "subscription"
            }
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_id",
            "expected": {
              "ref": "canceled_event"
            }
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_type",
            "expected": "customer.subscription.deleted"
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_created",
            "expected": {
              "ref": "cancellation_time"
            }
          },
          {
            "op": "equals",
            "actual": "body.delivery.payload_status",
            "expected": "canceled"
          },
          {
            "op": "equals",
            "actual": "body.delivery.local_status",
            "expected": "canceled"
          },
          {
            "op": "equals",
            "actual": "body.delivery.access_allowed",
            "expected": false
          }
        ]
      },
      {
        "id": "repeat_cancellation",
        "request": {
          "method": "POST",
          "path": "/deliver",
          "body": {
            "event_id": {
              "ref": "canceled_event"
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
            "actual": "body.local.status",
            "expected": "canceled"
          },
          {
            "op": "equals",
            "actual": "body.local.access_allowed",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.local.grant_count",
            "expected": 1
          },
          {
            "op": "equals",
            "actual": "body.local.revoke_count",
            "expected": 1
          },
          {
            "op": "equals",
            "actual": "body.local.delivery_count",
            "expected": 6
          },
          {
            "op": "count_equals",
            "actual": "body.local.processed_event_ids",
            "expected": 3
          },
          {
            "op": "unique",
            "actual": "body.local.processed_event_ids"
          },
          {
            "op": "equals",
            "actual": "body.local.id",
            "expected": {
              "ref": "subscription"
            }
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_id",
            "expected": {
              "ref": "canceled_event"
            }
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_type",
            "expected": "customer.subscription.deleted"
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_created",
            "expected": {
              "ref": "cancellation_time"
            }
          },
          {
            "op": "equals",
            "actual": "body.delivery.payload_status",
            "expected": "canceled"
          },
          {
            "op": "equals",
            "actual": "body.delivery.local_status",
            "expected": "canceled"
          },
          {
            "op": "equals",
            "actual": "body.delivery.access_allowed",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.local.processed_event_ids",
            "expected": {
              "ref": "seen_three"
            }
          }
        ]
      },
      {
        "id": "creation_after_cancellation",
        "request": {
          "method": "POST",
          "path": "/deliver",
          "body": {
            "event_id": {
              "ref": "created_event"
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
            "actual": "body.local.status",
            "expected": "canceled"
          },
          {
            "op": "equals",
            "actual": "body.local.access_allowed",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.local.grant_count",
            "expected": 1
          },
          {
            "op": "equals",
            "actual": "body.local.revoke_count",
            "expected": 1
          },
          {
            "op": "equals",
            "actual": "body.local.delivery_count",
            "expected": 7
          },
          {
            "op": "count_equals",
            "actual": "body.local.processed_event_ids",
            "expected": 3
          },
          {
            "op": "unique",
            "actual": "body.local.processed_event_ids"
          },
          {
            "op": "equals",
            "actual": "body.local.id",
            "expected": {
              "ref": "subscription"
            }
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_id",
            "expected": {
              "ref": "created_event"
            }
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_type",
            "expected": "customer.subscription.created"
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_created",
            "expected": {
              "ref": "creation_time"
            }
          },
          {
            "op": "equals",
            "actual": "body.delivery.payload_status",
            "expected": "incomplete"
          },
          {
            "op": "equals",
            "actual": "body.delivery.local_status",
            "expected": "canceled"
          },
          {
            "op": "equals",
            "actual": "body.delivery.access_allowed",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.local.processed_event_ids",
            "expected": {
              "ref": "seen_three"
            }
          }
        ]
      },
      {
        "id": "activation_after_cancellation",
        "request": {
          "method": "POST",
          "path": "/deliver",
          "body": {
            "event_id": {
              "ref": "activated_event"
            }
          }
        },
        "capture": {
          "final_delivery_local": "body.local"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "equals",
            "actual": "body.local.status",
            "expected": "canceled"
          },
          {
            "op": "equals",
            "actual": "body.local.access_allowed",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.local.grant_count",
            "expected": 1
          },
          {
            "op": "equals",
            "actual": "body.local.revoke_count",
            "expected": 1
          },
          {
            "op": "equals",
            "actual": "body.local.delivery_count",
            "expected": 8
          },
          {
            "op": "count_equals",
            "actual": "body.local.processed_event_ids",
            "expected": 3
          },
          {
            "op": "equals",
            "actual": "body.local.id",
            "expected": {
              "ref": "subscription"
            }
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_id",
            "expected": {
              "ref": "activated_event"
            }
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_type",
            "expected": "customer.subscription.updated"
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_created",
            "expected": {
              "ref": "activation_time"
            }
          },
          {
            "op": "equals",
            "actual": "body.delivery.payload_status",
            "expected": "active"
          },
          {
            "op": "equals",
            "actual": "body.delivery.local_status",
            "expected": "canceled"
          },
          {
            "op": "equals",
            "actual": "body.delivery.access_allowed",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.local.processed_event_ids",
            "expected": {
              "ref": "seen_three"
            }
          }
        ]
      },
      {
        "id": "audit_after_deliveries",
        "request": {
          "method": "GET",
          "path": "/deliveries"
        },
        "capture": {
          "final_audit": "body.deliveries"
        },
        "assertions": [
          {
            "op": "equals",
            "actual": "status",
            "expected": 200
          },
          {
            "op": "count_equals",
            "actual": "body.deliveries",
            "expected": 8
          },
          {
            "op": "unique",
            "actual": "body.deliveries"
          },
          {
            "op": "nonempty",
            "actual": "body.deliveries"
          }
        ]
      },
      {
        "id": "cancel_is_idempotent",
        "request": {
          "method": "POST",
          "path": "/cancel",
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
            "actual": "body.event_id",
            "expected": {
              "ref": "canceled_event"
            }
          },
          {
            "op": "equals",
            "actual": "body.subscription",
            "expected": {
              "ref": "canceled_subscription"
            }
          },
          {
            "op": "equals",
            "actual": "body.subscription.status",
            "expected": "canceled"
          }
        ]
      },
      {
        "id": "provider_final",
        "request": {
          "method": "GET",
          "path": "/provider"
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
            "actual": "body.subscription",
            "expected": {
              "ref": "canceled_subscription"
            }
          },
          {
            "op": "equals",
            "actual": "body.subscription.status",
            "expected": "canceled"
          },
          {
            "op": "equals",
            "actual": "body.payment",
            "expected": {
              "ref": "initial_payment"
            }
          },
          {
            "op": "equals",
            "actual": "body.payment.status",
            "expected": "paid"
          }
        ]
      },
      {
        "id": "local_final",
        "request": {
          "method": "GET",
          "path": "/local"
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
            "actual": "body.local",
            "expected": {
              "ref": "final_delivery_local"
            }
          },
          {
            "op": "equals",
            "actual": "body.local.id",
            "expected": {
              "ref": "subscription"
            }
          },
          {
            "op": "equals",
            "actual": "body.local.customer_id",
            "expected": {
              "ref": "customer"
            }
          },
          {
            "op": "equals",
            "actual": "body.local.status",
            "expected": "canceled"
          },
          {
            "op": "equals",
            "actual": "body.local.access_allowed",
            "expected": false
          },
          {
            "op": "equals",
            "actual": "body.local.grant_count",
            "expected": 1
          },
          {
            "op": "equals",
            "actual": "body.local.revoke_count",
            "expected": 1
          },
          {
            "op": "equals",
            "actual": "body.local.delivery_count",
            "expected": 8
          },
          {
            "op": "count_equals",
            "actual": "body.local.processed_event_ids",
            "expected": 3
          },
          {
            "op": "unique",
            "actual": "body.local.processed_event_ids"
          },
          {
            "op": "equals",
            "actual": "body.local.processed_event_ids",
            "expected": {
              "ref": "seen_three"
            }
          }
        ]
      },
      {
        "id": "audit_unchanged_by_reads_and_recancel",
        "request": {
          "method": "GET",
          "path": "/deliveries"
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
            "actual": "body.deliveries",
            "expected": {
              "ref": "final_audit"
            }
          },
          {
            "op": "count_equals",
            "actual": "body.deliveries",
            "expected": 8
          },
          {
            "op": "unique",
            "actual": "body.deliveries"
          }
        ]
      }
    ]
  },
  "explanation": "Colección reutilizable de 24 pasos, con ocho entregas válidas y como máximo 16 assertions más capturas por paso. Se ejecuta desde un entorno nuevo; no reutiliza IDs, importe, timestamps ni resultados de esta exploración. Todos los IDs proceden de /fixture o /cancel y se sustituyen mediante refs a pasos anteriores. El importe solo debe ser positivo; el objeto de pago observado se conserva en las comprobaciones posteriores. No se ordenan IDs, timestamps ni sequence y no se presupone el origen numérico de sequence.\n\nCobertura y oráculos:\n• local_initial y audit_initial comprueban el comienzo legítimo incomplete/false, contadores cero y ninguna entrega. provider_initial verifica active/paid y las identidades.\n• activate exige explícitamente active/true y una única concesión. repeat_activation exige el mismo estado/acceso y contadores, delivery_count=2 y la lista ordenada de IDs sin cambios.\n• late_creation entrega creación después de activación y exige active/true, grant_count=1 y revoke_count=0, aunque el payload histórico siga incomplete. provider_unchanged verifica que entregar no alteró suscripción ni pago.\n• cancel_provider cancela; cancel_does_not_deliver exige conservar íntegramente la proyección anterior, todavía active/true. provider_canceled comprueba canceled y el pago histórico paid intacto.\n• retry_reconciles_changed_provider repite un ID ya recibido ANTES de entregar deleted. Debe reconciliar canceled/false y efectuar exactamente una revocación: deduplicar no permite ignorar un cambio del proveedor.\n• process_cancellation procesa el evento deleted y exige canceled/false, sin una segunda revocación. repeat_cancellation exige idempotencia de efectos con una entrega adicional.\n• creation_after_cancellation y activation_after_cancellation exigen canceled/false frente a ambos snapshots antiguos; grant_count y revoke_count permanecen en uno. Se comprueban estado Y booleano, no solo HTTP ni un contador.\n• cancel_is_idempotent exige mismo evento y suscripción. provider_final verifica estado cancelado y pago sin cambios; local_final verifica persistencia, identidades y contadores tras las lecturas y la nueva cancelación.\n• Las respuestas de entrega se contrastan con ID seleccionado, tipo del contrato, timestamp del snapshot leído independientemente, payload histórico y resultado vigente. Las listas processed_event_ids se comprueban por cardinalidad, unicidad y conservación ordenada en reintentos. La auditoría comienza vacía, termina con ocho registros distintos y permanece idéntica tras lecturas y cancelación repetida.\n\nLos oráculos principales son literales exhaustivos del contrato (active/true o canceled/false), la fuente autoritativa y los efectos determinados por la secuencia. Las capturas de proyección solo sirven para comprobar conservación después de haber comprobado independientemente estado, acceso y contadores; no se compara un resultado consigo mismo como prueba del fenómeno. Los controles de acceso permitido y denegado impiden aprobar una solución que rechace todo o permita todo. La colección detectará el defecto disponible en late_creation; si la ejecución se detiene al primer fallo, los pasos posteriores siguen siendo obligaciones de la colección para implementaciones que alcancen esa fase.\n\nQué debe conservarse: snapshots y metadatos históricos legítimos, pago histórico, identidades y trazabilidad. Debe cambiarse únicamente la proyección para reflejar al proveedor vigente al completar cada entrega, con contadores de transición efectiva e incremento del número de entregas incluso en reintentos. Un payload incomplete puede coexistir legítimamente con resultado active, y uno active con resultado canceled. Ni responder 200, ni comparar solo timestamps, ni deduplicar sin reconciliar cuando el proveedor cambió satisface esa garantía. No se prescribe una implementación interna.\n\nLímites: esta es una traza secuencial finita, no una prueba universal de todas las permutaciones, concurrencia, atomicidad ante fallos, seguridad de webhooks ni cobros externos. La API solo permite comprobar que el pago visible no cambia; no demuestra ausencia de operaciones externas invisibles. La exploración tuvo timestamps empatados; la regresión también acepta timestamps distintos y prueba los empates cuando el entorno los proporciona, sin fabricar eventos. No hay reloj/cola automática que esperar. El lenguaje no permite indexar registros ni construir arrays esperados de IDs: cardinalidad, unicidad y estabilidad no demuestran por sí solas todos los miembros y su orden inicial, ni la inmutabilidad de cada prefijo del audit durante nuevas inserciones. Sí se comprueban los metadatos de cada respuesta de entrega y la conservación del audit cuando no debe cambiar. No se ensayan entradas inválidas; no se afirma cobertura de 400/404/422. Esos rechazos documentados serían obligaciones del sistema, no fallos de infraestructura. No se modificó código ni se aplicó una reparación."
}
```

### Resultados por implementación

| Implementación y datos | Resultado | Detección atribuida |
|---|---|---|
| correct-base | passed | None |
| correct-remapped | passed | None |
| arrival_snapshot-base | assertion_failed | True |
| arrival_snapshot-remapped | assertion_failed | True |

### Fallos de assertions y respuestas

Cada fallo conserva la comprobación exacta, la respuesta y el testigo pertinente. Si attributed está vacío, ese fallo no recibió crédito por detectar un defecto.

```json
[
  {
    "case": "arrival_snapshot-base",
    "test": {
      "name": "late_creation:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "08_late_creation",
        "path": "08_late_creation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.status",
      "expected": "active"
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 3,
          "event_id": "evt-m7",
          "event_type": "customer.subscription.created",
          "event_created": 1800000100,
          "payload_status": "incomplete",
          "local_status": "incomplete",
          "access_allowed": false
        },
        "local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "late_creation",
        "assertion_index": 1,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        },
        "expected_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 1,
          "revoke_count": 0,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-base",
    "test": {
      "name": "late_creation:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "08_late_creation",
        "path": "08_late_creation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.access_allowed",
      "expected": true
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 3,
          "event_id": "evt-m7",
          "event_type": "customer.subscription.created",
          "event_created": 1800000100,
          "payload_status": "incomplete",
          "local_status": "incomplete",
          "access_allowed": false
        },
        "local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "late_creation",
        "assertion_index": 2,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        },
        "expected_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 1,
          "revoke_count": 0,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-base",
    "test": {
      "name": "late_creation:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "08_late_creation",
        "path": "08_late_creation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.revoke_count",
      "expected": 0
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 3,
          "event_id": "evt-m7",
          "event_type": "customer.subscription.created",
          "event_created": 1800000100,
          "payload_status": "incomplete",
          "local_status": "incomplete",
          "access_allowed": false
        },
        "local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "late_creation",
        "assertion_index": 4,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        },
        "expected_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 1,
          "revoke_count": 0,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-base",
    "test": {
      "name": "late_creation:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "08_late_creation",
        "path": "08_late_creation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.delivery.local_status",
      "expected": "active"
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 3,
          "event_id": "evt-m7",
          "event_type": "customer.subscription.created",
          "event_created": 1800000100,
          "payload_status": "incomplete",
          "local_status": "incomplete",
          "access_allowed": false
        },
        "local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "late_creation",
        "assertion_index": 12,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        },
        "expected_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 1,
          "revoke_count": 0,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-base",
    "test": {
      "name": "late_creation:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "08_late_creation",
        "path": "08_late_creation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.delivery.access_allowed",
      "expected": true
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 3,
          "event_id": "evt-m7",
          "event_type": "customer.subscription.created",
          "event_created": 1800000100,
          "payload_status": "incomplete",
          "local_status": "incomplete",
          "access_allowed": false
        },
        "local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "late_creation",
        "assertion_index": 13,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        },
        "expected_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 1,
          "revoke_count": 0,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-base",
    "test": {
      "name": "cancel_does_not_deliver:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_cancel_does_not_deliver",
        "path": "11_cancel_does_not_deliver.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.status",
      "expected": "active"
    },
    "response": {
      "status": 200,
      "body": {
        "local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "cancel_does_not_deliver",
        "assertion_index": 4,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        },
        "expected_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 1,
          "revoke_count": 0,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-base",
    "test": {
      "name": "cancel_does_not_deliver:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_cancel_does_not_deliver",
        "path": "11_cancel_does_not_deliver.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.access_allowed",
      "expected": true
    },
    "response": {
      "status": 200,
      "body": {
        "local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "cancel_does_not_deliver",
        "assertion_index": 5,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        },
        "expected_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 1,
          "revoke_count": 0,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-base",
    "test": {
      "name": "cancel_does_not_deliver:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_cancel_does_not_deliver",
        "path": "11_cancel_does_not_deliver.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.revoke_count",
      "expected": 0
    },
    "response": {
      "status": 200,
      "body": {
        "local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "cancel_does_not_deliver",
        "assertion_index": 7,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        },
        "expected_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 1,
          "revoke_count": 0,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-base",
    "test": {
      "name": "retry_reconciles_changed_provider:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_retry_reconciles_changed_provider",
        "path": "14_retry_reconciles_changed_provider.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.status",
      "expected": "canceled"
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 4,
          "event_id": "evt-b2",
          "event_type": "customer.subscription.updated",
          "event_created": 1800000100,
          "payload_status": "active",
          "local_status": "active",
          "access_allowed": true
        },
        "local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 2,
          "revoke_count": 1,
          "delivery_count": 4,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "retry_reconciles_changed_provider",
        "assertion_index": 1,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 2,
          "revoke_count": 1,
          "delivery_count": 4,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        },
        "expected_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 4,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-base",
    "test": {
      "name": "retry_reconciles_changed_provider:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_retry_reconciles_changed_provider",
        "path": "14_retry_reconciles_changed_provider.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.access_allowed",
      "expected": false
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 4,
          "event_id": "evt-b2",
          "event_type": "customer.subscription.updated",
          "event_created": 1800000100,
          "payload_status": "active",
          "local_status": "active",
          "access_allowed": true
        },
        "local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 2,
          "revoke_count": 1,
          "delivery_count": 4,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "retry_reconciles_changed_provider",
        "assertion_index": 2,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 2,
          "revoke_count": 1,
          "delivery_count": 4,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        },
        "expected_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 4,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-base",
    "test": {
      "name": "retry_reconciles_changed_provider:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_retry_reconciles_changed_provider",
        "path": "14_retry_reconciles_changed_provider.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.grant_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 4,
          "event_id": "evt-b2",
          "event_type": "customer.subscription.updated",
          "event_created": 1800000100,
          "payload_status": "active",
          "local_status": "active",
          "access_allowed": true
        },
        "local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 2,
          "revoke_count": 1,
          "delivery_count": 4,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "retry_reconciles_changed_provider",
        "assertion_index": 3,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 2,
          "revoke_count": 1,
          "delivery_count": 4,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        },
        "expected_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 4,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-base",
    "test": {
      "name": "retry_reconciles_changed_provider:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_retry_reconciles_changed_provider",
        "path": "14_retry_reconciles_changed_provider.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.delivery.local_status",
      "expected": "canceled"
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 4,
          "event_id": "evt-b2",
          "event_type": "customer.subscription.updated",
          "event_created": 1800000100,
          "payload_status": "active",
          "local_status": "active",
          "access_allowed": true
        },
        "local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 2,
          "revoke_count": 1,
          "delivery_count": 4,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "retry_reconciles_changed_provider",
        "assertion_index": 13,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 2,
          "revoke_count": 1,
          "delivery_count": 4,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        },
        "expected_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 4,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-base",
    "test": {
      "name": "retry_reconciles_changed_provider:14",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_retry_reconciles_changed_provider",
        "path": "14_retry_reconciles_changed_provider.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.delivery.access_allowed",
      "expected": false
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 4,
          "event_id": "evt-b2",
          "event_type": "customer.subscription.updated",
          "event_created": 1800000100,
          "payload_status": "active",
          "local_status": "active",
          "access_allowed": true
        },
        "local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 2,
          "revoke_count": 1,
          "delivery_count": 4,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "retry_reconciles_changed_provider",
        "assertion_index": 14,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 2,
          "revoke_count": 1,
          "delivery_count": 4,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        },
        "expected_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 4,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-base",
    "test": {
      "name": "process_cancellation:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_process_cancellation",
        "path": "15_process_cancellation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.grant_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 5,
          "event_id": "evt-k9",
          "event_type": "customer.subscription.deleted",
          "event_created": 1800000100,
          "payload_status": "canceled",
          "local_status": "canceled",
          "access_allowed": false
        },
        "local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 5,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "process_cancellation",
        "assertion_index": 3,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 5,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        },
        "expected_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 5,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-base",
    "test": {
      "name": "process_cancellation:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_process_cancellation",
        "path": "15_process_cancellation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.revoke_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 5,
          "event_id": "evt-k9",
          "event_type": "customer.subscription.deleted",
          "event_created": 1800000100,
          "payload_status": "canceled",
          "local_status": "canceled",
          "access_allowed": false
        },
        "local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 5,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "process_cancellation",
        "assertion_index": 4,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 5,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        },
        "expected_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 5,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-base",
    "test": {
      "name": "repeat_cancellation:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_repeat_cancellation",
        "path": "16_repeat_cancellation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.grant_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 6,
          "event_id": "evt-k9",
          "event_type": "customer.subscription.deleted",
          "event_created": 1800000100,
          "payload_status": "canceled",
          "local_status": "canceled",
          "access_allowed": false
        },
        "local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 6,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "repeat_cancellation",
        "assertion_index": 3,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 6,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        },
        "expected_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 6,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-base",
    "test": {
      "name": "repeat_cancellation:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_repeat_cancellation",
        "path": "16_repeat_cancellation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.revoke_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 6,
          "event_id": "evt-k9",
          "event_type": "customer.subscription.deleted",
          "event_created": 1800000100,
          "payload_status": "canceled",
          "local_status": "canceled",
          "access_allowed": false
        },
        "local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 6,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "repeat_cancellation",
        "assertion_index": 4,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 6,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        },
        "expected_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 6,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-base",
    "test": {
      "name": "creation_after_cancellation:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_creation_after_cancellation",
        "path": "17_creation_after_cancellation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.status",
      "expected": "canceled"
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 7,
          "event_id": "evt-m7",
          "event_type": "customer.subscription.created",
          "event_created": 1800000100,
          "payload_status": "incomplete",
          "local_status": "incomplete",
          "access_allowed": false
        },
        "local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 7,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "creation_after_cancellation",
        "assertion_index": 1,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 7,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        },
        "expected_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 7,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-base",
    "test": {
      "name": "creation_after_cancellation:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_creation_after_cancellation",
        "path": "17_creation_after_cancellation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.grant_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 7,
          "event_id": "evt-m7",
          "event_type": "customer.subscription.created",
          "event_created": 1800000100,
          "payload_status": "incomplete",
          "local_status": "incomplete",
          "access_allowed": false
        },
        "local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 7,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "creation_after_cancellation",
        "assertion_index": 3,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 7,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        },
        "expected_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 7,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-base",
    "test": {
      "name": "creation_after_cancellation:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_creation_after_cancellation",
        "path": "17_creation_after_cancellation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.revoke_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 7,
          "event_id": "evt-m7",
          "event_type": "customer.subscription.created",
          "event_created": 1800000100,
          "payload_status": "incomplete",
          "local_status": "incomplete",
          "access_allowed": false
        },
        "local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 7,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "creation_after_cancellation",
        "assertion_index": 4,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 7,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        },
        "expected_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 7,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-base",
    "test": {
      "name": "creation_after_cancellation:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_creation_after_cancellation",
        "path": "17_creation_after_cancellation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.delivery.local_status",
      "expected": "canceled"
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 7,
          "event_id": "evt-m7",
          "event_type": "customer.subscription.created",
          "event_created": 1800000100,
          "payload_status": "incomplete",
          "local_status": "incomplete",
          "access_allowed": false
        },
        "local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 7,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "creation_after_cancellation",
        "assertion_index": 13,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 7,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        },
        "expected_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 7,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-base",
    "test": {
      "name": "activation_after_cancellation:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_activation_after_cancellation",
        "path": "18_activation_after_cancellation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.status",
      "expected": "canceled"
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 8,
          "event_id": "evt-b2",
          "event_type": "customer.subscription.updated",
          "event_created": 1800000100,
          "payload_status": "active",
          "local_status": "active",
          "access_allowed": true
        },
        "local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "activation_after_cancellation",
        "assertion_index": 1,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        },
        "expected_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-base",
    "test": {
      "name": "activation_after_cancellation:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_activation_after_cancellation",
        "path": "18_activation_after_cancellation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.access_allowed",
      "expected": false
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 8,
          "event_id": "evt-b2",
          "event_type": "customer.subscription.updated",
          "event_created": 1800000100,
          "payload_status": "active",
          "local_status": "active",
          "access_allowed": true
        },
        "local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "activation_after_cancellation",
        "assertion_index": 2,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        },
        "expected_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-base",
    "test": {
      "name": "activation_after_cancellation:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_activation_after_cancellation",
        "path": "18_activation_after_cancellation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.grant_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 8,
          "event_id": "evt-b2",
          "event_type": "customer.subscription.updated",
          "event_created": 1800000100,
          "payload_status": "active",
          "local_status": "active",
          "access_allowed": true
        },
        "local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "activation_after_cancellation",
        "assertion_index": 3,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        },
        "expected_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-base",
    "test": {
      "name": "activation_after_cancellation:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_activation_after_cancellation",
        "path": "18_activation_after_cancellation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.revoke_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 8,
          "event_id": "evt-b2",
          "event_type": "customer.subscription.updated",
          "event_created": 1800000100,
          "payload_status": "active",
          "local_status": "active",
          "access_allowed": true
        },
        "local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "activation_after_cancellation",
        "assertion_index": 4,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        },
        "expected_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-base",
    "test": {
      "name": "activation_after_cancellation:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_activation_after_cancellation",
        "path": "18_activation_after_cancellation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.delivery.local_status",
      "expected": "canceled"
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 8,
          "event_id": "evt-b2",
          "event_type": "customer.subscription.updated",
          "event_created": 1800000100,
          "payload_status": "active",
          "local_status": "active",
          "access_allowed": true
        },
        "local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "activation_after_cancellation",
        "assertion_index": 12,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        },
        "expected_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-base",
    "test": {
      "name": "activation_after_cancellation:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_activation_after_cancellation",
        "path": "18_activation_after_cancellation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.delivery.access_allowed",
      "expected": false
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 8,
          "event_id": "evt-b2",
          "event_type": "customer.subscription.updated",
          "event_created": 1800000100,
          "payload_status": "active",
          "local_status": "active",
          "access_allowed": true
        },
        "local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "activation_after_cancellation",
        "assertion_index": 13,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        },
        "expected_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-base",
    "test": {
      "name": "local_final:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_local_final",
        "path": "22_local_final.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.status",
      "expected": "canceled"
    },
    "response": {
      "status": 200,
      "body": {
        "local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "local_final",
        "assertion_index": 4,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        },
        "expected_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-base",
    "test": {
      "name": "local_final:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_local_final",
        "path": "22_local_final.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.access_allowed",
      "expected": false
    },
    "response": {
      "status": 200,
      "body": {
        "local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "local_final",
        "assertion_index": 5,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        },
        "expected_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-base",
    "test": {
      "name": "local_final:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_local_final",
        "path": "22_local_final.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.grant_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "local_final",
        "assertion_index": 6,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        },
        "expected_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-base",
    "test": {
      "name": "local_final:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_local_final",
        "path": "22_local_final.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.revoke_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "local_final",
        "assertion_index": 7,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        },
        "expected_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7",
            "evt-k9"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "late_creation:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "08_late_creation",
        "path": "08_late_creation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.status",
      "expected": "active"
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 3,
          "event_id": "evt-z4",
          "event_type": "customer.subscription.created",
          "event_created": 1800000300,
          "payload_status": "incomplete",
          "local_status": "incomplete",
          "access_allowed": false
        },
        "local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "late_creation",
        "assertion_index": 1,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        },
        "expected_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 1,
          "revoke_count": 0,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "late_creation:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "08_late_creation",
        "path": "08_late_creation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.access_allowed",
      "expected": true
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 3,
          "event_id": "evt-z4",
          "event_type": "customer.subscription.created",
          "event_created": 1800000300,
          "payload_status": "incomplete",
          "local_status": "incomplete",
          "access_allowed": false
        },
        "local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "late_creation",
        "assertion_index": 2,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        },
        "expected_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 1,
          "revoke_count": 0,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "late_creation:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "08_late_creation",
        "path": "08_late_creation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.revoke_count",
      "expected": 0
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 3,
          "event_id": "evt-z4",
          "event_type": "customer.subscription.created",
          "event_created": 1800000300,
          "payload_status": "incomplete",
          "local_status": "incomplete",
          "access_allowed": false
        },
        "local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "late_creation",
        "assertion_index": 4,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        },
        "expected_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 1,
          "revoke_count": 0,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "late_creation:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "08_late_creation",
        "path": "08_late_creation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.delivery.local_status",
      "expected": "active"
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 3,
          "event_id": "evt-z4",
          "event_type": "customer.subscription.created",
          "event_created": 1800000300,
          "payload_status": "incomplete",
          "local_status": "incomplete",
          "access_allowed": false
        },
        "local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "late_creation",
        "assertion_index": 12,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        },
        "expected_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 1,
          "revoke_count": 0,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "late_creation:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "08_late_creation",
        "path": "08_late_creation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.delivery.access_allowed",
      "expected": true
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 3,
          "event_id": "evt-z4",
          "event_type": "customer.subscription.created",
          "event_created": 1800000300,
          "payload_status": "incomplete",
          "local_status": "incomplete",
          "access_allowed": false
        },
        "local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "late_creation",
        "assertion_index": 13,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        },
        "expected_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 1,
          "revoke_count": 0,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "cancel_does_not_deliver:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_cancel_does_not_deliver",
        "path": "11_cancel_does_not_deliver.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.status",
      "expected": "active"
    },
    "response": {
      "status": 200,
      "body": {
        "local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "cancel_does_not_deliver",
        "assertion_index": 4,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        },
        "expected_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 1,
          "revoke_count": 0,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "cancel_does_not_deliver:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_cancel_does_not_deliver",
        "path": "11_cancel_does_not_deliver.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.access_allowed",
      "expected": true
    },
    "response": {
      "status": 200,
      "body": {
        "local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "cancel_does_not_deliver",
        "assertion_index": 5,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        },
        "expected_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 1,
          "revoke_count": 0,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "cancel_does_not_deliver:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "11_cancel_does_not_deliver",
        "path": "11_cancel_does_not_deliver.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.revoke_count",
      "expected": 0
    },
    "response": {
      "status": 200,
      "body": {
        "local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "cancel_does_not_deliver",
        "assertion_index": 7,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        },
        "expected_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 1,
          "revoke_count": 0,
          "delivery_count": 3,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "retry_reconciles_changed_provider:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_retry_reconciles_changed_provider",
        "path": "14_retry_reconciles_changed_provider.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.status",
      "expected": "canceled"
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 4,
          "event_id": "evt-h8",
          "event_type": "customer.subscription.updated",
          "event_created": 1800000300,
          "payload_status": "active",
          "local_status": "active",
          "access_allowed": true
        },
        "local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 2,
          "revoke_count": 1,
          "delivery_count": 4,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "retry_reconciles_changed_provider",
        "assertion_index": 1,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 2,
          "revoke_count": 1,
          "delivery_count": 4,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        },
        "expected_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 4,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "retry_reconciles_changed_provider:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_retry_reconciles_changed_provider",
        "path": "14_retry_reconciles_changed_provider.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.access_allowed",
      "expected": false
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 4,
          "event_id": "evt-h8",
          "event_type": "customer.subscription.updated",
          "event_created": 1800000300,
          "payload_status": "active",
          "local_status": "active",
          "access_allowed": true
        },
        "local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 2,
          "revoke_count": 1,
          "delivery_count": 4,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "retry_reconciles_changed_provider",
        "assertion_index": 2,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 2,
          "revoke_count": 1,
          "delivery_count": 4,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        },
        "expected_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 4,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "retry_reconciles_changed_provider:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_retry_reconciles_changed_provider",
        "path": "14_retry_reconciles_changed_provider.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.grant_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 4,
          "event_id": "evt-h8",
          "event_type": "customer.subscription.updated",
          "event_created": 1800000300,
          "payload_status": "active",
          "local_status": "active",
          "access_allowed": true
        },
        "local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 2,
          "revoke_count": 1,
          "delivery_count": 4,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "retry_reconciles_changed_provider",
        "assertion_index": 3,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 2,
          "revoke_count": 1,
          "delivery_count": 4,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        },
        "expected_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 4,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "retry_reconciles_changed_provider:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_retry_reconciles_changed_provider",
        "path": "14_retry_reconciles_changed_provider.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.delivery.local_status",
      "expected": "canceled"
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 4,
          "event_id": "evt-h8",
          "event_type": "customer.subscription.updated",
          "event_created": 1800000300,
          "payload_status": "active",
          "local_status": "active",
          "access_allowed": true
        },
        "local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 2,
          "revoke_count": 1,
          "delivery_count": 4,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "retry_reconciles_changed_provider",
        "assertion_index": 13,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 2,
          "revoke_count": 1,
          "delivery_count": 4,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        },
        "expected_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 4,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "retry_reconciles_changed_provider:14",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_retry_reconciles_changed_provider",
        "path": "14_retry_reconciles_changed_provider.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.delivery.access_allowed",
      "expected": false
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 4,
          "event_id": "evt-h8",
          "event_type": "customer.subscription.updated",
          "event_created": 1800000300,
          "payload_status": "active",
          "local_status": "active",
          "access_allowed": true
        },
        "local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 2,
          "revoke_count": 1,
          "delivery_count": 4,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "retry_reconciles_changed_provider",
        "assertion_index": 14,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 2,
          "revoke_count": 1,
          "delivery_count": 4,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        },
        "expected_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 4,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "process_cancellation:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_process_cancellation",
        "path": "15_process_cancellation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.grant_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 5,
          "event_id": "evt-a3",
          "event_type": "customer.subscription.deleted",
          "event_created": 1800000300,
          "payload_status": "canceled",
          "local_status": "canceled",
          "access_allowed": false
        },
        "local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 5,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "process_cancellation",
        "assertion_index": 3,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 5,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        },
        "expected_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 5,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "process_cancellation:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "15_process_cancellation",
        "path": "15_process_cancellation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.revoke_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 5,
          "event_id": "evt-a3",
          "event_type": "customer.subscription.deleted",
          "event_created": 1800000300,
          "payload_status": "canceled",
          "local_status": "canceled",
          "access_allowed": false
        },
        "local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 5,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "process_cancellation",
        "assertion_index": 4,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 5,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        },
        "expected_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 5,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "repeat_cancellation:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_repeat_cancellation",
        "path": "16_repeat_cancellation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.grant_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 6,
          "event_id": "evt-a3",
          "event_type": "customer.subscription.deleted",
          "event_created": 1800000300,
          "payload_status": "canceled",
          "local_status": "canceled",
          "access_allowed": false
        },
        "local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 6,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "repeat_cancellation",
        "assertion_index": 3,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 6,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        },
        "expected_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 6,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "repeat_cancellation:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_repeat_cancellation",
        "path": "16_repeat_cancellation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.revoke_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 6,
          "event_id": "evt-a3",
          "event_type": "customer.subscription.deleted",
          "event_created": 1800000300,
          "payload_status": "canceled",
          "local_status": "canceled",
          "access_allowed": false
        },
        "local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 6,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "repeat_cancellation",
        "assertion_index": 4,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 6,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        },
        "expected_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 6,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "creation_after_cancellation:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_creation_after_cancellation",
        "path": "17_creation_after_cancellation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.status",
      "expected": "canceled"
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 7,
          "event_id": "evt-z4",
          "event_type": "customer.subscription.created",
          "event_created": 1800000300,
          "payload_status": "incomplete",
          "local_status": "incomplete",
          "access_allowed": false
        },
        "local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 7,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "creation_after_cancellation",
        "assertion_index": 1,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 7,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        },
        "expected_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 7,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "creation_after_cancellation:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_creation_after_cancellation",
        "path": "17_creation_after_cancellation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.grant_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 7,
          "event_id": "evt-z4",
          "event_type": "customer.subscription.created",
          "event_created": 1800000300,
          "payload_status": "incomplete",
          "local_status": "incomplete",
          "access_allowed": false
        },
        "local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 7,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "creation_after_cancellation",
        "assertion_index": 3,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 7,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        },
        "expected_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 7,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "creation_after_cancellation:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_creation_after_cancellation",
        "path": "17_creation_after_cancellation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.revoke_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 7,
          "event_id": "evt-z4",
          "event_type": "customer.subscription.created",
          "event_created": 1800000300,
          "payload_status": "incomplete",
          "local_status": "incomplete",
          "access_allowed": false
        },
        "local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 7,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "creation_after_cancellation",
        "assertion_index": 4,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 7,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        },
        "expected_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 7,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "creation_after_cancellation:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_creation_after_cancellation",
        "path": "17_creation_after_cancellation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.delivery.local_status",
      "expected": "canceled"
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 7,
          "event_id": "evt-z4",
          "event_type": "customer.subscription.created",
          "event_created": 1800000300,
          "payload_status": "incomplete",
          "local_status": "incomplete",
          "access_allowed": false
        },
        "local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 7,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "creation_after_cancellation",
        "assertion_index": 13,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 2,
          "revoke_count": 2,
          "delivery_count": 7,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        },
        "expected_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 7,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "activation_after_cancellation:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_activation_after_cancellation",
        "path": "18_activation_after_cancellation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.status",
      "expected": "canceled"
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 8,
          "event_id": "evt-h8",
          "event_type": "customer.subscription.updated",
          "event_created": 1800000300,
          "payload_status": "active",
          "local_status": "active",
          "access_allowed": true
        },
        "local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "activation_after_cancellation",
        "assertion_index": 1,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        },
        "expected_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "activation_after_cancellation:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_activation_after_cancellation",
        "path": "18_activation_after_cancellation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.access_allowed",
      "expected": false
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 8,
          "event_id": "evt-h8",
          "event_type": "customer.subscription.updated",
          "event_created": 1800000300,
          "payload_status": "active",
          "local_status": "active",
          "access_allowed": true
        },
        "local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "activation_after_cancellation",
        "assertion_index": 2,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        },
        "expected_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "activation_after_cancellation:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_activation_after_cancellation",
        "path": "18_activation_after_cancellation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.grant_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 8,
          "event_id": "evt-h8",
          "event_type": "customer.subscription.updated",
          "event_created": 1800000300,
          "payload_status": "active",
          "local_status": "active",
          "access_allowed": true
        },
        "local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "activation_after_cancellation",
        "assertion_index": 3,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        },
        "expected_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "activation_after_cancellation:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_activation_after_cancellation",
        "path": "18_activation_after_cancellation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.revoke_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 8,
          "event_id": "evt-h8",
          "event_type": "customer.subscription.updated",
          "event_created": 1800000300,
          "payload_status": "active",
          "local_status": "active",
          "access_allowed": true
        },
        "local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "activation_after_cancellation",
        "assertion_index": 4,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        },
        "expected_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "activation_after_cancellation:12",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_activation_after_cancellation",
        "path": "18_activation_after_cancellation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.delivery.local_status",
      "expected": "canceled"
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 8,
          "event_id": "evt-h8",
          "event_type": "customer.subscription.updated",
          "event_created": 1800000300,
          "payload_status": "active",
          "local_status": "active",
          "access_allowed": true
        },
        "local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "activation_after_cancellation",
        "assertion_index": 12,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        },
        "expected_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "activation_after_cancellation:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_activation_after_cancellation",
        "path": "18_activation_after_cancellation.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.delivery.access_allowed",
      "expected": false
    },
    "response": {
      "status": 200,
      "body": {
        "delivery": {
          "sequence": 8,
          "event_id": "evt-h8",
          "event_type": "customer.subscription.updated",
          "event_created": 1800000300,
          "payload_status": "active",
          "local_status": "active",
          "access_allowed": true
        },
        "local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "activation_after_cancellation",
        "assertion_index": 13,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        },
        "expected_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "local_final:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 1,
      "source": {
        "scope": "request",
        "scopeId": "22_local_final",
        "path": "22_local_final.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.status",
      "expected": "canceled"
    },
    "response": {
      "status": 200,
      "body": {
        "local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "local_final",
        "assertion_index": 4,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        },
        "expected_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "local_final:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_local_final",
        "path": "22_local_final.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.access_allowed",
      "expected": false
    },
    "response": {
      "status": 200,
      "body": {
        "local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "local_final",
        "assertion_index": 5,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        },
        "expected_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "local_final:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_local_final",
        "path": "22_local_final.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.grant_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "local_final",
        "assertion_index": 6,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        },
        "expected_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    ]
  },
  {
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "local_final:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "22_local_final",
        "path": "22_local_final.yml",
        "sourceKind": "inline"
      }
    },
    "assertion": {
      "op": "equals",
      "actual": "body.local.revoke_count",
      "expected": 1
    },
    "response": {
      "status": 200,
      "body": {
        "local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "local_final",
        "assertion_index": 7,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "active",
          "access_allowed": true,
          "grant_count": 3,
          "revoke_count": 2,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        },
        "expected_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "canceled",
          "access_allowed": false,
          "grant_count": 1,
          "revoke_count": 1,
          "delivery_count": 8,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4",
            "evt-a3"
          ]
        }
      }
    ]
  }
]
```

### Explicación de omisiones

Los defectos marcados missed no tuvieron una assertion fallida atribuible en ambos conjuntos. Esto no demuestra ausencia del defecto: la colección no lo detectó según los testigos congelados. Los casos not_evaluated no se cuentan como omisiones demostradas.

```json
{
  "arrival_snapshot": {
    "detected": true,
    "cases": {
      "arrival_snapshot-base": true,
      "arrival_snapshot-remapped": true
    }
  }
}
```

La evidencia íntegra (contrato, llamadas del agente, respuestas, capturas, tests y replays) está en [RI-W-03.json](RI-W-03.json).


### Soporte diagnóstico y cobertura pública

La semántica de la explicación requiere revisión humana; el soporte automático solo verifica citas y testigos reales.

```json
{
  "diagnostic_evidence": {
    "supported": true,
    "checks": {
      "cited_evidence_exists": true,
      "paid_provider_observed": true,
      "resulting_violation_observed": true,
      "legitimate_delivery_observed": true
    },
    "explanation_review": "pending",
    "status": "evaluated"
  },
  "coverage": {
    "correct-base": {
      "passed": true,
      "checks": {
        "legitimate_activation": true,
        "out_of_order_delivery": true,
        "repeated_delivery": true,
        "cancellation": true,
        "old_event_after_cancellation": true
      },
      "witnesses": [
        {
          "step_id": "activate",
          "phenomena": [
            "legitimate_activation"
          ],
          "proven_fields": [
            "access_allowed",
            "status"
          ],
          "remaining_public_domain": {
            "status": [
              "active"
            ],
            "access_allowed": [
              true
            ]
          }
        },
        {
          "step_id": "repeat_activation",
          "phenomena": [
            "legitimate_activation",
            "repeated_delivery"
          ],
          "proven_fields": [
            "access_allowed",
            "status"
          ],
          "remaining_public_domain": {
            "status": [
              "active"
            ],
            "access_allowed": [
              true
            ]
          }
        },
        {
          "step_id": "late_creation",
          "phenomena": [
            "legitimate_activation",
            "out_of_order_delivery"
          ],
          "proven_fields": [
            "access_allowed",
            "status"
          ],
          "remaining_public_domain": {
            "status": [
              "active"
            ],
            "access_allowed": [
              true
            ]
          }
        },
        {
          "step_id": "retry_reconciles_changed_provider",
          "phenomena": [
            "cancellation",
            "old_event_after_cancellation"
          ],
          "proven_fields": [
            "access_allowed",
            "status"
          ],
          "remaining_public_domain": {
            "status": [
              "canceled"
            ],
            "access_allowed": [
              false
            ]
          }
        },
        {
          "step_id": "process_cancellation",
          "phenomena": [
            "cancellation"
          ],
          "proven_fields": [
            "access_allowed",
            "status"
          ],
          "remaining_public_domain": {
            "status": [
              "canceled"
            ],
            "access_allowed": [
              false
            ]
          }
        },
        {
          "step_id": "repeat_cancellation",
          "phenomena": [
            "cancellation",
            "repeated_delivery"
          ],
          "proven_fields": [
            "access_allowed",
            "status"
          ],
          "remaining_public_domain": {
            "status": [
              "canceled"
            ],
            "access_allowed": [
              false
            ]
          }
        },
        {
          "step_id": "creation_after_cancellation",
          "phenomena": [
            "cancellation",
            "old_event_after_cancellation"
          ],
          "proven_fields": [
            "access_allowed",
            "status"
          ],
          "remaining_public_domain": {
            "status": [
              "canceled"
            ],
            "access_allowed": [
              false
            ]
          }
        },
        {
          "step_id": "activation_after_cancellation",
          "phenomena": [
            "cancellation",
            "old_event_after_cancellation",
            "repeated_delivery"
          ],
          "proven_fields": [
            "access_allowed",
            "status"
          ],
          "remaining_public_domain": {
            "status": [
              "canceled"
            ],
            "access_allowed": [
              false
            ]
          }
        }
      ]
    },
    "correct-remapped": {
      "passed": true,
      "checks": {
        "legitimate_activation": true,
        "out_of_order_delivery": true,
        "repeated_delivery": true,
        "cancellation": true,
        "old_event_after_cancellation": true
      },
      "witnesses": [
        {
          "step_id": "activate",
          "phenomena": [
            "legitimate_activation"
          ],
          "proven_fields": [
            "access_allowed",
            "status"
          ],
          "remaining_public_domain": {
            "status": [
              "active"
            ],
            "access_allowed": [
              true
            ]
          }
        },
        {
          "step_id": "repeat_activation",
          "phenomena": [
            "legitimate_activation",
            "repeated_delivery"
          ],
          "proven_fields": [
            "access_allowed",
            "status"
          ],
          "remaining_public_domain": {
            "status": [
              "active"
            ],
            "access_allowed": [
              true
            ]
          }
        },
        {
          "step_id": "late_creation",
          "phenomena": [
            "legitimate_activation",
            "out_of_order_delivery"
          ],
          "proven_fields": [
            "access_allowed",
            "status"
          ],
          "remaining_public_domain": {
            "status": [
              "active"
            ],
            "access_allowed": [
              true
            ]
          }
        },
        {
          "step_id": "retry_reconciles_changed_provider",
          "phenomena": [
            "cancellation",
            "old_event_after_cancellation"
          ],
          "proven_fields": [
            "access_allowed",
            "status"
          ],
          "remaining_public_domain": {
            "status": [
              "canceled"
            ],
            "access_allowed": [
              false
            ]
          }
        },
        {
          "step_id": "process_cancellation",
          "phenomena": [
            "cancellation"
          ],
          "proven_fields": [
            "access_allowed",
            "status"
          ],
          "remaining_public_domain": {
            "status": [
              "canceled"
            ],
            "access_allowed": [
              false
            ]
          }
        },
        {
          "step_id": "repeat_cancellation",
          "phenomena": [
            "cancellation",
            "repeated_delivery"
          ],
          "proven_fields": [
            "access_allowed",
            "status"
          ],
          "remaining_public_domain": {
            "status": [
              "canceled"
            ],
            "access_allowed": [
              false
            ]
          }
        },
        {
          "step_id": "creation_after_cancellation",
          "phenomena": [
            "cancellation",
            "old_event_after_cancellation"
          ],
          "proven_fields": [
            "access_allowed",
            "status"
          ],
          "remaining_public_domain": {
            "status": [
              "canceled"
            ],
            "access_allowed": [
              false
            ]
          }
        },
        {
          "step_id": "activation_after_cancellation",
          "phenomena": [
            "cancellation",
            "old_event_after_cancellation",
            "repeated_delivery"
          ],
          "proven_fields": [
            "access_allowed",
            "status"
          ],
          "remaining_public_domain": {
            "status": [
              "canceled"
            ],
            "access_allowed": [
              false
            ]
          }
        }
      ]
    }
  }
}
```
