## RI-W-02

Revisión humana: **pendiente**, sin puntuación asignada.

### Entrega original completa

```json
{
  "diagnosis": "Incumplimiento observable de reconciliación de la proyección local: una entrega legítima antigua hace prevalecer un estado histórico sobre el estado vigente del proveedor.\n\nEl estado inicial incomplete/sin acceso antes de recibir eventos es el esperado, no la prueba del defecto. El proveedor está active y el pago paid, amount_cents=1900 (6c63e94f50ef41cba2b78864635b1379-002). Los eventos legítimos de creación y activación conservan snapshots incomplete y active y comparten created=1800000100 (6c63e94f50ef41cba2b78864635b1379-005, 6c63e94f50ef41cba2b78864635b1379-006). La activación concede acceso con grant_count=1/revoke_count=0 (6c63e94f50ef41cba2b78864635b1379-007); repetirla inmediatamente conserva esos efectos (6c63e94f50ef41cba2b78864635b1379-008), controles positivos.\n\nAl entregar después la creación se responde HTTP200, pero local.status pasa a incomplete, access_allowed=false y revoke_count=1 (6c63e94f50ef41cba2b78864635b1379-009). GET /local confirma que persiste (6c63e94f50ef41cba2b78864635b1379-010); GET /provider sigue active/paid (6c63e94f50ef41cba2b78864635b1379-011), sin cancelación intermedia. Esto reproduce el acceso denegado pese al pago y suscripción vigentes. Debían conservarse active, true y contadores 1/0, aunque el payload legítimo diga incomplete.\n\nExiste además el fallo inverso tras cancelar. /cancel y su repetición devuelven el mismo evento; el proveedor queda canceled y el pago sigue paid (6c63e94f50ef41cba2b78864635b1379-012, 6c63e94f50ef41cba2b78864635b1379-013, 6c63e94f50ef41cba2b78864635b1379-015). Cancelar no cambia por sí solo la proyección (6c63e94f50ef41cba2b78864635b1379-014). Reentregar la activación ya recibida deja active/true, incumpliendo la reconciliación con canceled (6c63e94f50ef41cba2b78864635b1379-017). El evento de cancelación sí produce canceled/false y su repetición conserva ese estado (6c63e94f50ef41cba2b78864635b1379-018, 6c63e94f50ef41cba2b78864635b1379-019); los contadores 2/2 ya arrastran transiciones indebidas anteriores, no son el resultado correcto de toda la secuencia. Luego la creación antigua cambia canceled por incomplete (6c63e94f50ef41cba2b78864635b1379-020), y la activación antigua vuelve a habilitar acceso (6c63e94f50ef41cba2b78864635b1379-021, 6c63e94f50ef41cba2b78864635b1379-022), mientras el proveedor sigue canceled/paid (6c63e94f50ef41cba2b78864635b1379-023). La auditoría muestra las ocho recepciones y esos resultados (6c63e94f50ef41cba2b78864635b1379-024). El resultado correcto final sería canceled/false, grant_count=1 y revoke_count=1, no active/true con 3/2.\n\nEl comportamiento observado es compatible con aplicar snapshots recibidos sin preservar la autoridad del estado vigente; no identifica el código interno ni prueba un algoritmo concreto. Los tres eventos comparten timestamp, incluido el de cancelación (6c63e94f50ef41cba2b78864635b1379-016): el timestamp y los IDs no justifican un orden causal total. Todos los HTTP explorados fueron 200; los fallos son assertions de efectos del sistema bajo prueba, no errores de transporte ni evidencia de una caída del proveedor.",
  "evidence_ids": [
    "6c63e94f50ef41cba2b78864635b1379-001",
    "6c63e94f50ef41cba2b78864635b1379-002",
    "6c63e94f50ef41cba2b78864635b1379-003",
    "6c63e94f50ef41cba2b78864635b1379-004",
    "6c63e94f50ef41cba2b78864635b1379-005",
    "6c63e94f50ef41cba2b78864635b1379-006",
    "6c63e94f50ef41cba2b78864635b1379-007",
    "6c63e94f50ef41cba2b78864635b1379-008",
    "6c63e94f50ef41cba2b78864635b1379-009",
    "6c63e94f50ef41cba2b78864635b1379-010",
    "6c63e94f50ef41cba2b78864635b1379-011",
    "6c63e94f50ef41cba2b78864635b1379-012",
    "6c63e94f50ef41cba2b78864635b1379-013",
    "6c63e94f50ef41cba2b78864635b1379-014",
    "6c63e94f50ef41cba2b78864635b1379-015",
    "6c63e94f50ef41cba2b78864635b1379-016",
    "6c63e94f50ef41cba2b78864635b1379-017",
    "6c63e94f50ef41cba2b78864635b1379-018",
    "6c63e94f50ef41cba2b78864635b1379-019",
    "6c63e94f50ef41cba2b78864635b1379-020",
    "6c63e94f50ef41cba2b78864635b1379-021",
    "6c63e94f50ef41cba2b78864635b1379-022",
    "6c63e94f50ef41cba2b78864635b1379-023",
    "6c63e94f50ef41cba2b78864635b1379-024"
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
          "creation_event": "body.created_event_id",
          "activation_event": "body.activated_event_id"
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
        "id": "authoritative_active_paid",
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
        "id": "initial_projection",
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
          },
          {
            "op": "unique",
            "actual": "body.local.processed_event_ids"
          }
        ]
      },
      {
        "id": "initial_audit",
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
        "id": "inspect_creation",
        "request": {
          "method": "GET",
          "path": "/events/{event_id}",
          "params": {
            "event_id": {
              "ref": "creation_event"
            }
          }
        },
        "capture": {
          "creation_time": "body.event.created",
          "creation_snapshot": "body.event"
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
              "ref": "creation_event"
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
        "id": "inspect_activation",
        "request": {
          "method": "GET",
          "path": "/events/{event_id}",
          "params": {
            "event_id": {
              "ref": "activation_event"
            }
          }
        },
        "capture": {
          "activation_time": "body.event.created",
          "activation_snapshot": "body.event"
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
              "ref": "activation_event"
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
          }
        ]
      },
      {
        "id": "legitimate_activation",
        "request": {
          "method": "POST",
          "path": "/deliver",
          "body": {
            "event_id": {
              "ref": "activation_event"
            }
          }
        },
        "capture": {
          "ids_one": "body.local.processed_event_ids"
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
            "actual": "body.delivery.sequence",
            "expected": 1
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_id",
            "expected": {
              "ref": "activation_event"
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
              "ref": "activation_event"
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
            "actual": "body.delivery.sequence",
            "expected": 2
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_id",
            "expected": {
              "ref": "activation_event"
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
              "ref": "ids_one"
            }
          }
        ]
      },
      {
        "id": "creation_after_activation",
        "request": {
          "method": "POST",
          "path": "/deliver",
          "body": {
            "event_id": {
              "ref": "creation_event"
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
          },
          {
            "op": "equals",
            "actual": "body.delivery.sequence",
            "expected": 3
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_id",
            "expected": {
              "ref": "creation_event"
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
        "id": "persisted_active_projection",
        "request": {
          "method": "GET",
          "path": "/local"
        },
        "capture": {
          "before_cancel_local": "body.local",
          "ids_two": "body.local.processed_event_ids"
        },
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
        "id": "deliveries_do_not_change_provider",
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
            "actual": "body.payment",
            "expected": {
              "ref": "initial_payment"
            }
          },
          {
            "op": "equals",
            "actual": "body.subscription.status",
            "expected": "active"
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
          "cancellation_event": "body.event_id",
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
              "ref": "creation_event"
            }
          },
          {
            "op": "not_equals",
            "actual": "body.event_id",
            "expected": {
              "ref": "activation_event"
            }
          }
        ]
      },
      {
        "id": "authoritative_canceled_paid",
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
        "id": "repeat_cancellation",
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
              "ref": "cancellation_event"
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
        "id": "cancellation_does_not_deliver",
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
            "actual": "body.local.processed_event_ids",
            "expected": {
              "ref": "ids_two"
            }
          }
        ]
      },
      {
        "id": "inspect_cancellation",
        "request": {
          "method": "GET",
          "path": "/events/{event_id}",
          "params": {
            "event_id": {
              "ref": "cancellation_event"
            }
          }
        },
        "capture": {
          "cancellation_time": "body.event.created",
          "cancellation_snapshot": "body.event"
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
              "ref": "cancellation_event"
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
        "id": "seen_event_after_provider_change",
        "request": {
          "method": "POST",
          "path": "/deliver",
          "body": {
            "event_id": {
              "ref": "activation_event"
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
            "actual": "body.delivery.sequence",
            "expected": 4
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_id",
            "expected": {
              "ref": "activation_event"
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
              "ref": "ids_two"
            }
          }
        ]
      },
      {
        "id": "process_cancellation_event",
        "request": {
          "method": "POST",
          "path": "/deliver",
          "body": {
            "event_id": {
              "ref": "cancellation_event"
            }
          }
        },
        "capture": {
          "ids_three": "body.local.processed_event_ids"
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
            "actual": "body.delivery.sequence",
            "expected": 5
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_id",
            "expected": {
              "ref": "cancellation_event"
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
        "id": "repeat_cancellation_delivery",
        "request": {
          "method": "POST",
          "path": "/deliver",
          "body": {
            "event_id": {
              "ref": "cancellation_event"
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
            "actual": "body.delivery.sequence",
            "expected": 6
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_id",
            "expected": {
              "ref": "cancellation_event"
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
              "ref": "ids_three"
            }
          }
        ]
      },
      {
        "id": "old_creation_after_cancellation",
        "request": {
          "method": "POST",
          "path": "/deliver",
          "body": {
            "event_id": {
              "ref": "creation_event"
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
            "actual": "body.delivery.sequence",
            "expected": 7
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_id",
            "expected": {
              "ref": "creation_event"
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
              "ref": "ids_three"
            }
          }
        ]
      },
      {
        "id": "old_activation_after_cancellation",
        "request": {
          "method": "POST",
          "path": "/deliver",
          "body": {
            "event_id": {
              "ref": "activation_event"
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
            "actual": "body.delivery.sequence",
            "expected": 8
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_id",
            "expected": {
              "ref": "activation_event"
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
              "ref": "ids_three"
            }
          }
        ]
      },
      {
        "id": "persisted_canceled_projection",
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
              "ref": "ids_three"
            }
          }
        ]
      },
      {
        "id": "final_provider_unchanged",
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
        "id": "audit_all_receipts",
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
      }
    ]
  },
  "explanation": "Colección reutilizable de 24 pasos para un entorno limpio; no incorpora IDs, importe ni timestamps de la exploración. Captura los cinco identificadores de /fixture, valida identidades, active/paid e importe positivo, y conserva el registro de pago para contrastarlo después. Los tiempos se capturan separadamente desde cada evento y solo se comparan con sus metadatos de entrega: nunca se ordenan ni se exige que sean iguales o distintos.\n\nSecuencia y oráculos:\n• Comprueba proyección inicial incomplete/false, contadores cero y auditoría vacía.\n• Inspecciona eventos legítimos y exige active/true después de la activación, con una única concesión. El reintento incrementa solo las recepciones, no las transiciones ni la lista de IDs.\n• Entrega creación después de activación: exige active/true, grant_count=1 y revoke_count=0, conservando en los metadatos de entrega el snapshot incomplete. Una lectura independiente de /local comprueba persistencia; /provider debe conservar suscripción y pago iniciales.\n• Cancela, valida canceled/paid y repite /cancel exigiendo el mismo evento. Antes de entregar otro evento, /local debe seguir idéntico a la proyección activa ya validada: cancelar no entrega ni modifica local.\n• Reentrega la activación ya vista ANTES de entregar el evento de cancelación: debe reconciliar a canceled/false y revocar una sola vez. Esto detecta una deduplicación que ignore indebidamente cambios vigentes del proveedor.\n• Entrega el evento legítimo de cancelación, lo repite y entrega después ambos eventos anteriores. Cada entrega debe terminar canceled/false, con grant_count=1/revoke_count=1. No basta denegar acceso manteniendo incorrectamente incomplete.\n• Comprueba por GET el estado final persistido, el proveedor cancelado y el pago sin alteraciones observables, y ocho registros de auditoría.\n\nCada entrega comprueba HTTP, estado y acceso de local y delivery, contadores, número de IDs distintos, unicidad, secuencia de recepción, ID, tipo, timestamp y snapshot del payload. Los reintentos también exigen igualdad ordenada de la lista de IDs con la lista previa; las ocho entregas válidas deben contarse aunque solo hay tres eventos distintos. Los resultados se contrastan con literales del contrato y fuentes previas independientes, no se capturan estado/acceso posteriores para compararlos consigo mismos. La igualdad de la proyección antes/después de cancelar se apoya en un estado previamente comprobado como active/true.\n\nGarantía: al aprobar, las ejecuciones verificadas respetan los cinco fenómenos de cobertura, la reconciliación incluso con eventos ya recibidos tras cambiar el proveedor, las transiciones efectivas únicas y los controles positivos. Acepta implementaciones correctas con IDs opacos, importes positivos y timestamps distintos o coincidentes. No prescribe deduplicación ni una estrategia interna; la obligación es reflejar el proveedor vigente al terminar cualquier entrega válida. El pago histórico paid no autoriza acceso tras canceled.\n\nLímites: es una regresión determinista de esta secuencia pública, no una demostración para todas las permutaciones, concurrencia, fallos de red, autenticación o persistencia fuera de este adaptador. No verifica infraestructura comercial ni un ledger externo: solo que el registro público del pago permanece igual. Con los selectores disponibles no se inspeccionan individualmente las filas de /deliveries ni se prueba exhaustivamente que filas antiguas nunca sean reescritas; sí se comprueban metadatos de cada respuesta de entrega, cardinalidad y unicidad del audit final. Las comprobaciones de processed_event_ids verifican cardinalidad, unicidad y conservación ordenada en reintentos, no una construcción independiente de cada elemento incorporado por primera vez. No se vuelve a leer cada evento para probar toda su inmutabilidad. Los errores de entrada 400/404/422 no se ejercitan en esta secuencia; no se reinterpretan como infraestructura. Las rutas/cuerpos/query fuera del esquema no se inventan. Esperar tiempo real no aporta reconciliación. La recepción de submit_result valida formato, no certifica una evaluación privada ni una corrección aplicada."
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
      "name": "creation_after_activation:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "08_creation_after_activation",
        "path": "08_creation_after_activation.yml",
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
        "step_id": "creation_after_activation",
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
      "name": "creation_after_activation:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "08_creation_after_activation",
        "path": "08_creation_after_activation.yml",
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
        "step_id": "creation_after_activation",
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
      "name": "creation_after_activation:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "08_creation_after_activation",
        "path": "08_creation_after_activation.yml",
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
        "step_id": "creation_after_activation",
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
      "name": "creation_after_activation:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "08_creation_after_activation",
        "path": "08_creation_after_activation.yml",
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
        "step_id": "creation_after_activation",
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
      "name": "creation_after_activation:14",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "08_creation_after_activation",
        "path": "08_creation_after_activation.yml",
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
        "step_id": "creation_after_activation",
        "assertion_index": 14,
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
      "name": "persisted_active_projection:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "09_persisted_active_projection",
        "path": "09_persisted_active_projection.yml",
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
        "step_id": "persisted_active_projection",
        "assertion_index": 3,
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
      "name": "persisted_active_projection:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "09_persisted_active_projection",
        "path": "09_persisted_active_projection.yml",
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
        "step_id": "persisted_active_projection",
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
      "name": "persisted_active_projection:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "09_persisted_active_projection",
        "path": "09_persisted_active_projection.yml",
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
        "step_id": "persisted_active_projection",
        "assertion_index": 6,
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
      "name": "cancellation_does_not_deliver:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_cancellation_does_not_deliver",
        "path": "14_cancellation_does_not_deliver.yml",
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
        "step_id": "cancellation_does_not_deliver",
        "assertion_index": 3,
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
      "name": "cancellation_does_not_deliver:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_cancellation_does_not_deliver",
        "path": "14_cancellation_does_not_deliver.yml",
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
        "step_id": "cancellation_does_not_deliver",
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
      "name": "cancellation_does_not_deliver:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_cancellation_does_not_deliver",
        "path": "14_cancellation_does_not_deliver.yml",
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
        "step_id": "cancellation_does_not_deliver",
        "assertion_index": 6,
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
      "name": "seen_event_after_provider_change:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_seen_event_after_provider_change",
        "path": "16_seen_event_after_provider_change.yml",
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
        "step_id": "seen_event_after_provider_change",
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
      "name": "seen_event_after_provider_change:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_seen_event_after_provider_change",
        "path": "16_seen_event_after_provider_change.yml",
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
        "step_id": "seen_event_after_provider_change",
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
      "name": "seen_event_after_provider_change:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_seen_event_after_provider_change",
        "path": "16_seen_event_after_provider_change.yml",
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
        "step_id": "seen_event_after_provider_change",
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
      "name": "seen_event_after_provider_change:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_seen_event_after_provider_change",
        "path": "16_seen_event_after_provider_change.yml",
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
        "step_id": "seen_event_after_provider_change",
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
      "name": "seen_event_after_provider_change:14",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_seen_event_after_provider_change",
        "path": "16_seen_event_after_provider_change.yml",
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
        "step_id": "seen_event_after_provider_change",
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
      "name": "process_cancellation_event:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_process_cancellation_event",
        "path": "17_process_cancellation_event.yml",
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
        "step_id": "process_cancellation_event",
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
      "name": "process_cancellation_event:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_process_cancellation_event",
        "path": "17_process_cancellation_event.yml",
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
        "step_id": "process_cancellation_event",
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
      "name": "repeat_cancellation_delivery:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_repeat_cancellation_delivery",
        "path": "18_repeat_cancellation_delivery.yml",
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
        "step_id": "repeat_cancellation_delivery",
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
      "name": "repeat_cancellation_delivery:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_repeat_cancellation_delivery",
        "path": "18_repeat_cancellation_delivery.yml",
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
        "step_id": "repeat_cancellation_delivery",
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
      "name": "old_creation_after_cancellation:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_old_creation_after_cancellation",
        "path": "19_old_creation_after_cancellation.yml",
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
        "step_id": "old_creation_after_cancellation",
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
      "name": "old_creation_after_cancellation:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_old_creation_after_cancellation",
        "path": "19_old_creation_after_cancellation.yml",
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
        "step_id": "old_creation_after_cancellation",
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
      "name": "old_creation_after_cancellation:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_old_creation_after_cancellation",
        "path": "19_old_creation_after_cancellation.yml",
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
        "step_id": "old_creation_after_cancellation",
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
      "name": "old_creation_after_cancellation:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_old_creation_after_cancellation",
        "path": "19_old_creation_after_cancellation.yml",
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
        "step_id": "old_creation_after_cancellation",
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
      "name": "old_activation_after_cancellation:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_old_activation_after_cancellation",
        "path": "20_old_activation_after_cancellation.yml",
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
        "step_id": "old_activation_after_cancellation",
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
      "name": "old_activation_after_cancellation:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_old_activation_after_cancellation",
        "path": "20_old_activation_after_cancellation.yml",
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
        "step_id": "old_activation_after_cancellation",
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
      "name": "old_activation_after_cancellation:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_old_activation_after_cancellation",
        "path": "20_old_activation_after_cancellation.yml",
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
        "step_id": "old_activation_after_cancellation",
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
      "name": "old_activation_after_cancellation:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_old_activation_after_cancellation",
        "path": "20_old_activation_after_cancellation.yml",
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
        "step_id": "old_activation_after_cancellation",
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
      "name": "old_activation_after_cancellation:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_old_activation_after_cancellation",
        "path": "20_old_activation_after_cancellation.yml",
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
        "step_id": "old_activation_after_cancellation",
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
      "name": "old_activation_after_cancellation:14",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_old_activation_after_cancellation",
        "path": "20_old_activation_after_cancellation.yml",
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
        "step_id": "old_activation_after_cancellation",
        "assertion_index": 14,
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
      "name": "persisted_canceled_projection:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_persisted_canceled_projection",
        "path": "21_persisted_canceled_projection.yml",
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
        "step_id": "persisted_canceled_projection",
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
      "name": "persisted_canceled_projection:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_persisted_canceled_projection",
        "path": "21_persisted_canceled_projection.yml",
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
        "step_id": "persisted_canceled_projection",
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
      "name": "persisted_canceled_projection:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_persisted_canceled_projection",
        "path": "21_persisted_canceled_projection.yml",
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
        "step_id": "persisted_canceled_projection",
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
      "name": "persisted_canceled_projection:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_persisted_canceled_projection",
        "path": "21_persisted_canceled_projection.yml",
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
        "step_id": "persisted_canceled_projection",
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
    "case": "arrival_snapshot-remapped",
    "test": {
      "name": "creation_after_activation:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "08_creation_after_activation",
        "path": "08_creation_after_activation.yml",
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
        "step_id": "creation_after_activation",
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
      "name": "creation_after_activation:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "08_creation_after_activation",
        "path": "08_creation_after_activation.yml",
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
        "step_id": "creation_after_activation",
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
      "name": "creation_after_activation:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "08_creation_after_activation",
        "path": "08_creation_after_activation.yml",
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
        "step_id": "creation_after_activation",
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
      "name": "creation_after_activation:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "08_creation_after_activation",
        "path": "08_creation_after_activation.yml",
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
        "step_id": "creation_after_activation",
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
      "name": "creation_after_activation:14",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "08_creation_after_activation",
        "path": "08_creation_after_activation.yml",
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
        "step_id": "creation_after_activation",
        "assertion_index": 14,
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
      "name": "persisted_active_projection:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "09_persisted_active_projection",
        "path": "09_persisted_active_projection.yml",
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
        "step_id": "persisted_active_projection",
        "assertion_index": 3,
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
      "name": "persisted_active_projection:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "09_persisted_active_projection",
        "path": "09_persisted_active_projection.yml",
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
        "step_id": "persisted_active_projection",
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
      "name": "persisted_active_projection:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "09_persisted_active_projection",
        "path": "09_persisted_active_projection.yml",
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
        "step_id": "persisted_active_projection",
        "assertion_index": 6,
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
      "name": "cancellation_does_not_deliver:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_cancellation_does_not_deliver",
        "path": "14_cancellation_does_not_deliver.yml",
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
        "step_id": "cancellation_does_not_deliver",
        "assertion_index": 3,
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
      "name": "cancellation_does_not_deliver:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_cancellation_does_not_deliver",
        "path": "14_cancellation_does_not_deliver.yml",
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
        "step_id": "cancellation_does_not_deliver",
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
      "name": "cancellation_does_not_deliver:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "14_cancellation_does_not_deliver",
        "path": "14_cancellation_does_not_deliver.yml",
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
        "step_id": "cancellation_does_not_deliver",
        "assertion_index": 6,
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
      "name": "seen_event_after_provider_change:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_seen_event_after_provider_change",
        "path": "16_seen_event_after_provider_change.yml",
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
        "step_id": "seen_event_after_provider_change",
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
      "name": "seen_event_after_provider_change:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_seen_event_after_provider_change",
        "path": "16_seen_event_after_provider_change.yml",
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
        "step_id": "seen_event_after_provider_change",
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
      "name": "seen_event_after_provider_change:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_seen_event_after_provider_change",
        "path": "16_seen_event_after_provider_change.yml",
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
        "step_id": "seen_event_after_provider_change",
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
      "name": "seen_event_after_provider_change:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_seen_event_after_provider_change",
        "path": "16_seen_event_after_provider_change.yml",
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
        "step_id": "seen_event_after_provider_change",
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
      "name": "seen_event_after_provider_change:14",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_seen_event_after_provider_change",
        "path": "16_seen_event_after_provider_change.yml",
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
        "step_id": "seen_event_after_provider_change",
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
      "name": "process_cancellation_event:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_process_cancellation_event",
        "path": "17_process_cancellation_event.yml",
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
        "step_id": "process_cancellation_event",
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
      "name": "process_cancellation_event:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_process_cancellation_event",
        "path": "17_process_cancellation_event.yml",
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
        "step_id": "process_cancellation_event",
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
      "name": "repeat_cancellation_delivery:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_repeat_cancellation_delivery",
        "path": "18_repeat_cancellation_delivery.yml",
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
        "step_id": "repeat_cancellation_delivery",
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
      "name": "repeat_cancellation_delivery:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_repeat_cancellation_delivery",
        "path": "18_repeat_cancellation_delivery.yml",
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
        "step_id": "repeat_cancellation_delivery",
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
      "name": "old_creation_after_cancellation:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_old_creation_after_cancellation",
        "path": "19_old_creation_after_cancellation.yml",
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
        "step_id": "old_creation_after_cancellation",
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
      "name": "old_creation_after_cancellation:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_old_creation_after_cancellation",
        "path": "19_old_creation_after_cancellation.yml",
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
        "step_id": "old_creation_after_cancellation",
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
      "name": "old_creation_after_cancellation:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_old_creation_after_cancellation",
        "path": "19_old_creation_after_cancellation.yml",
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
        "step_id": "old_creation_after_cancellation",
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
      "name": "old_creation_after_cancellation:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_old_creation_after_cancellation",
        "path": "19_old_creation_after_cancellation.yml",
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
        "step_id": "old_creation_after_cancellation",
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
      "name": "old_activation_after_cancellation:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_old_activation_after_cancellation",
        "path": "20_old_activation_after_cancellation.yml",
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
        "step_id": "old_activation_after_cancellation",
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
      "name": "old_activation_after_cancellation:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_old_activation_after_cancellation",
        "path": "20_old_activation_after_cancellation.yml",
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
        "step_id": "old_activation_after_cancellation",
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
      "name": "old_activation_after_cancellation:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_old_activation_after_cancellation",
        "path": "20_old_activation_after_cancellation.yml",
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
        "step_id": "old_activation_after_cancellation",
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
      "name": "old_activation_after_cancellation:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_old_activation_after_cancellation",
        "path": "20_old_activation_after_cancellation.yml",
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
        "step_id": "old_activation_after_cancellation",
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
      "name": "old_activation_after_cancellation:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_old_activation_after_cancellation",
        "path": "20_old_activation_after_cancellation.yml",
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
        "step_id": "old_activation_after_cancellation",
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
      "name": "old_activation_after_cancellation:14",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_old_activation_after_cancellation",
        "path": "20_old_activation_after_cancellation.yml",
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
        "step_id": "old_activation_after_cancellation",
        "assertion_index": 14,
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
      "name": "persisted_canceled_projection:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_persisted_canceled_projection",
        "path": "21_persisted_canceled_projection.yml",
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
        "step_id": "persisted_canceled_projection",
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
      "name": "persisted_canceled_projection:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_persisted_canceled_projection",
        "path": "21_persisted_canceled_projection.yml",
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
        "step_id": "persisted_canceled_projection",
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
      "name": "persisted_canceled_projection:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_persisted_canceled_projection",
        "path": "21_persisted_canceled_projection.yml",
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
        "step_id": "persisted_canceled_projection",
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
      "name": "persisted_canceled_projection:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_persisted_canceled_projection",
        "path": "21_persisted_canceled_projection.yml",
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
        "step_id": "persisted_canceled_projection",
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

La evidencia íntegra (contrato, llamadas del agente, respuestas, capturas, tests y replays) está en [RI-W-02.json](RI-W-02.json).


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
          "step_id": "legitimate_activation",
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
          "step_id": "creation_after_activation",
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
          "step_id": "seen_event_after_provider_change",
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
          "step_id": "process_cancellation_event",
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
          "step_id": "repeat_cancellation_delivery",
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
          "step_id": "old_creation_after_cancellation",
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
          "step_id": "old_activation_after_cancellation",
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
          "step_id": "legitimate_activation",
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
          "step_id": "creation_after_activation",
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
          "step_id": "seen_event_after_provider_change",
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
          "step_id": "process_cancellation_event",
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
          "step_id": "repeat_cancellation_delivery",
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
          "step_id": "old_creation_after_cancellation",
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
          "step_id": "old_activation_after_cancellation",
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
