## RI-W-01

Revisión humana: **pendiente**, sin puntuación asignada.

### Entrega original completa

```json
{
  "diagnosis": "Defecto observable de reconciliación de la proyección ante snapshots antiguos y reintentos: la entrega puede dejar estado/acceso contrarios al estado vigente del proveedor, aunque responde HTTP 200. No se deduce el código interno.\n\nPrueba principal, sin cancelación intermedia: e76293df414c47efbbebd6dda549209c-002 muestra proveedor active y pago paid (1900 centavos). La proyección incomplete inicial de -003 es la condición inicial prevista, no por sí sola el defecto. Los eventos legítimos consultados en -005 y -006 conservan respectivamente active e incomplete y comparten created=1800000100. La activación -007 deja active, access_allowed=true, grant_count=1 y revoke_count=0. La creación entregada después en -008 devuelve incomplete, false y revoke_count=1; GET /local -009 confirma persistencia, mientras GET /provider -010 sigue active/paid con los mismos datos. Por tanto, no falta un pago: una entrega antigua invalida indebidamente la proyección y revoca acceso. HTTP 200 no acredita reconciliación.\n\nEl reintento de creación -011 mantiene el estado incorrecto; no añade otra transición en ese momento. Reentregar activación en -012 restaura acceso, pero acumula grant_count=2 tras la revocación indebida. No se observó un segundo cobro: el pago expuesto permanece igual.\n\nEl defecto también opera después de cancelar: -013 cancela al proveedor, -014 muestra que cancelar por sí solo no modifica la proyección (control legítimo), y -015 confirma canceled con pago histórico paid. En -016, incluso un evento de activación ya recibido deja active/true en vez de reconciliar canceled/false. El evento de baja -017 también tiene el mismo timestamp; repetir /cancel en -018 devuelve el mismo evento. Entregar la baja en -019 sí deniega acceso, pero una activación antigua en -020 vuelve a active/true y eleva grant_count a 3. La creación antigua -021 deja incomplete: aunque deniega acceso, sigue siendo un estado incorrecto frente a canceled. -022 vuelve a canceled; -023 confirma proveedor canceled y pago sin cambios. La auditoría -024 conserva las nueve recepciones y sus snapshots/resultados.\n\nEl comportamiento es compatible con que el snapshot recibido prevalezca sobre el estado vigente, pero las respuestas no prueban un algoritmo, una base de datos ni una causa interna concreta. Los timestamps empatados y los IDs opacos no establecen causalidad. Los fallos observados son de assertions sobre respuestas válidas, no de transporte o infraestructura.",
  "evidence_ids": [
    "e76293df414c47efbbebd6dda549209c-001",
    "e76293df414c47efbbebd6dda549209c-002",
    "e76293df414c47efbbebd6dda549209c-003",
    "e76293df414c47efbbebd6dda549209c-004",
    "e76293df414c47efbbebd6dda549209c-005",
    "e76293df414c47efbbebd6dda549209c-006",
    "e76293df414c47efbbebd6dda549209c-007",
    "e76293df414c47efbbebd6dda549209c-008",
    "e76293df414c47efbbebd6dda549209c-009",
    "e76293df414c47efbbebd6dda549209c-010",
    "e76293df414c47efbbebd6dda549209c-011",
    "e76293df414c47efbbebd6dda549209c-012",
    "e76293df414c47efbbebd6dda549209c-013",
    "e76293df414c47efbbebd6dda549209c-014",
    "e76293df414c47efbbebd6dda549209c-015",
    "e76293df414c47efbbebd6dda549209c-016",
    "e76293df414c47efbbebd6dda549209c-017",
    "e76293df414c47efbbebd6dda549209c-018",
    "e76293df414c47efbbebd6dda549209c-019",
    "e76293df414c47efbbebd6dda549209c-020",
    "e76293df414c47efbbebd6dda549209c-021",
    "e76293df414c47efbbebd6dda549209c-022",
    "e76293df414c47efbbebd6dda549209c-023",
    "e76293df414c47efbbebd6dda549209c-024"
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
          "customer_id": "body.customer_id",
          "subscription_id": "body.subscription_id",
          "payment_id": "body.payment_id",
          "created_id": "body.created_event_id",
          "activated_id": "body.activated_event_id"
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
          "original_subscription": "body.subscription",
          "original_payment": "body.payment"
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
              "ref": "subscription_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.subscription.customer_id",
            "expected": {
              "ref": "customer_id"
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
              "ref": "payment_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.payment.customer_id",
            "expected": {
              "ref": "customer_id"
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
              "ref": "subscription_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.local.customer_id",
            "expected": {
              "ref": "customer_id"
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
        "id": "activation_snapshot",
        "request": {
          "method": "GET",
          "path": "/events/{event_id}",
          "params": {
            "event_id": {
              "ref": "activated_id"
            }
          }
        },
        "capture": {
          "activated_time": "body.event.created"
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
              "ref": "activated_id"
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
              "ref": "subscription_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.event.subscription.customer_id",
            "expected": {
              "ref": "customer_id"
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
        "id": "creation_snapshot",
        "request": {
          "method": "GET",
          "path": "/events/{event_id}",
          "params": {
            "event_id": {
              "ref": "created_id"
            }
          }
        },
        "capture": {
          "created_time": "body.event.created"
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
              "ref": "created_id"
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
              "ref": "subscription_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.event.subscription.customer_id",
            "expected": {
              "ref": "customer_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.event.subscription.status",
            "expected": "incomplete"
          },
          {
            "op": "not_equals",
            "actual": "body.event.id",
            "expected": {
              "ref": "activated_id"
            }
          }
        ]
      },
      {
        "id": "activation_grants_access",
        "request": {
          "method": "POST",
          "path": "/deliver",
          "body": {
            "event_id": {
              "ref": "activated_id"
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
              "ref": "activated_id"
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
              "ref": "activated_time"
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
        "id": "late_creation_preserves_active",
        "request": {
          "method": "POST",
          "path": "/deliver",
          "body": {
            "event_id": {
              "ref": "created_id"
            }
          }
        },
        "capture": {
          "two_processed_ids": "body.local.processed_event_ids"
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
            "expected": 2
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
            "expected": 2
          },
          {
            "op": "equals",
            "actual": "body.delivery.event_id",
            "expected": {
              "ref": "created_id"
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
              "ref": "created_time"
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
        "id": "repeated_creation_is_idempotent",
        "request": {
          "method": "POST",
          "path": "/deliver",
          "body": {
            "event_id": {
              "ref": "created_id"
            }
          }
        },
        "capture": {
          "local_before_cancel": "body.local"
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
            "op": "equals",
            "actual": "body.local.processed_event_ids",
            "expected": {
              "ref": "two_processed_ids"
            }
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
              "ref": "created_id"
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
              "ref": "created_time"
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
              "ref": "original_subscription"
            }
          },
          {
            "op": "equals",
            "actual": "body.payment",
            "expected": {
              "ref": "original_payment"
            }
          }
        ]
      },
      {
        "id": "audit_before_cancel",
        "request": {
          "method": "GET",
          "path": "/deliveries"
        },
        "capture": {
          "audit_before_cancel_rows": "body.deliveries"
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
            "expected": 3
          },
          {
            "op": "unique",
            "actual": "body.deliveries"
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
          "canceled_id": "body.event_id",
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
              "ref": "subscription_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.subscription.customer_id",
            "expected": {
              "ref": "customer_id"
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
              "ref": "created_id"
            }
          },
          {
            "op": "not_equals",
            "actual": "body.event_id",
            "expected": {
              "ref": "activated_id"
            }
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
              "ref": "canceled_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.subscription",
            "expected": {
              "ref": "canceled_subscription"
            }
          }
        ]
      },
      {
        "id": "cancel_alone_does_not_deliver",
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
              "ref": "local_before_cancel"
            }
          },
          {
            "op": "equals",
            "actual": "body.local.id",
            "expected": {
              "ref": "subscription_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.local.customer_id",
            "expected": {
              "ref": "customer_id"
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
            "op": "equals",
            "actual": "body.local.processed_event_ids",
            "expected": {
              "ref": "two_processed_ids"
            }
          }
        ]
      },
      {
        "id": "cancel_preserves_audit",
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
              "ref": "audit_before_cancel_rows"
            }
          },
          {
            "op": "count_equals",
            "actual": "body.deliveries",
            "expected": 3
          }
        ]
      },
      {
        "id": "provider_canceled_payment_preserved",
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
              "ref": "original_payment"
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
              "ref": "canceled_id"
            }
          }
        },
        "capture": {
          "canceled_time": "body.event.created"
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
              "ref": "canceled_id"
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
              "ref": "subscription_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.event.subscription.customer_id",
            "expected": {
              "ref": "customer_id"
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
        "id": "seen_event_reconciles_changed_provider",
        "request": {
          "method": "POST",
          "path": "/deliver",
          "body": {
            "event_id": {
              "ref": "activated_id"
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
            "op": "equals",
            "actual": "body.local.processed_event_ids",
            "expected": {
              "ref": "two_processed_ids"
            }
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
              "ref": "activated_id"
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
              "ref": "activated_time"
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
          }
        ]
      },
      {
        "id": "cancellation_event_denies_access",
        "request": {
          "method": "POST",
          "path": "/deliver",
          "body": {
            "event_id": {
              "ref": "canceled_id"
            }
          }
        },
        "capture": {
          "three_processed_ids": "body.local.processed_event_ids"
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
              "ref": "canceled_id"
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
              "ref": "canceled_time"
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
        "id": "repeat_cancel_no_extra_effect",
        "request": {
          "method": "POST",
          "path": "/deliver",
          "body": {
            "event_id": {
              "ref": "canceled_id"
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
            "op": "equals",
            "actual": "body.local.processed_event_ids",
            "expected": {
              "ref": "three_processed_ids"
            }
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
              "ref": "canceled_id"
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
              "ref": "canceled_time"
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
        "id": "old_activation_cannot_reactivate",
        "request": {
          "method": "POST",
          "path": "/deliver",
          "body": {
            "event_id": {
              "ref": "activated_id"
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
            "op": "equals",
            "actual": "body.local.processed_event_ids",
            "expected": {
              "ref": "three_processed_ids"
            }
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
              "ref": "activated_id"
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
              "ref": "activated_time"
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
          }
        ]
      },
      {
        "id": "old_creation_cannot_replace_canceled",
        "request": {
          "method": "POST",
          "path": "/deliver",
          "body": {
            "event_id": {
              "ref": "created_id"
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
            "op": "equals",
            "actual": "body.local.processed_event_ids",
            "expected": {
              "ref": "three_processed_ids"
            }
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
              "ref": "created_id"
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
              "ref": "created_time"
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
          }
        ]
      },
      {
        "id": "local_final_persisted",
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
              "ref": "subscription_id"
            }
          },
          {
            "op": "equals",
            "actual": "body.local.customer_id",
            "expected": {
              "ref": "customer_id"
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
            "op": "equals",
            "actual": "body.local.processed_event_ids",
            "expected": {
              "ref": "three_processed_ids"
            }
          },
          {
            "op": "count_equals",
            "actual": "body.local.processed_event_ids",
            "expected": 3
          },
          {
            "op": "unique",
            "actual": "body.local.processed_event_ids"
          }
        ]
      },
      {
        "id": "provider_final_unchanged",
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
              "ref": "original_payment"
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
        "id": "audit_final",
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
          }
        ]
      }
    ]
  },
  "explanation": "Colección reutilizable de 24 pasos, independiente de las 24 peticiones exploratorias y ejecutable desde un entorno nuevo. Todos los IDs proceden de /fixture o /cancel; el importe se exige positivo y se conserva mediante referencia al pago inicial. No se fijan IDs, importe ni timestamps de esta investigación, ni se ordenan IDs o fechas. Los timestamps de cada entrega se contrastan con su snapshot independiente; no se exige que sean iguales entre eventos ni que crezcan.\n\nSecuencia y garantías comprobadas:\n1. Verifica identidades, proveedor active/pago paid, importe positivo y proyección inicial incomplete sin acceso ni efectos.\n2. Consulta snapshots legítimos y entrega activación: exige active/true, exactamente una concesión, ninguna revocación y una entrega. Es un control positivo: ignorar todo o denegar siempre no sirve.\n3. Entrega creación después de activación y la repite: ambas deben conservar active/true y contadores grant=1/revoke=0. delivery_count y sequence avanzan, mientras los IDs procesados son únicos y el reintento conserva exactamente el array anterior.\n4. Comprueba que esas entregas no modifican la suscripción del proveedor ni el pago. Captura la auditoría previa a cancelar.\n5. Cancela dos veces: exige canceled y el mismo evento/estado en el segundo /cancel. Antes de entregar nada más verifica que la proyección completa y la auditoría permanecen iguales. Este control reconoce la separación contractual entre cancelar y entregar: no exige revocación local anticipada. Verifica proveedor canceled y pago histórico paid sin cambios.\n6. Reentrega la activación YA recibida, antes de entregar la baja. Ahora exige canceled/false, grant=1/revoke=1: deduplicar no puede impedir reconciliar un cambio del proveedor. Después entrega el evento legítimo de cancelación y lo repite, sin una segunda revocación.\n7. Entrega otra vez activación y creación antiguas después de procesar la baja: ambas deben dejar canceled/false y conservar los contadores. Comprobar solo false sería insuficiente, pues incomplete también deniega; se exige el estado exacto.\n8. Lee la proyección final persistida, verifica proveedor/pago sin alteraciones y auditoría con ocho entregas. Los reintentos sí se cuentan; los eventos distintos procesados son tres.\n\nLas expectativas de estado, acceso y transiciones son literales derivados del contrato, no resultados erróneos aprendidos durante la exploración. Las referencias de proveedor/pago provienen de observaciones verificadas independientemente; la proyección guardada antes de cancelar ya tiene assertions de estado, acceso y contadores, y se usa únicamente para exigir ausencia de cambios al cancelar. Cada entrega comprueba también sequence, event_id, tipo, timestamp y snapshot contra fuentes previas, y su estado/acceso resultantes contra el contrato. Las respuestas HTTP 200 son necesarias, pero nunca sustituyen estas comprobaciones de efectos.\n\nQué debe conservar una corrección: snapshots históricos inmutables; proveedor y pago sin cambios por entregas; estado local vigente, no el último snapshot recibido; exactamente una concesión y una revocación en esta secuencia correcta; ninguna transición extra por duplicados o eventos antiguos; una recepción contabilizada por cada entrega válida y registro de IDs sin duplicación. Debe conciliar cualquier entrega válida con el proveedor vigente, incluso un ID ya visto. No se prescribe consultar al proveedor mediante un algoritmo específico, pero descartar eventos por timestamp, orden lexicográfico de ID o deduplicación ciega no satisface por sí solo el contrato.\n\nLímites: se comprueba una secuencia finita y serial, no todos los órdenes posibles, concurrencia, caídas, transacciones, firmas, colas, cobros externos o un producto comercial. No existe reloj ni entrega automática en este ejercicio; esperar no aporta evidencia. No hay prueba de una implementación interna ni ejecución privada confirmada: submit_result solo acusa recepción. Una ejecución que falle antes de terminar no demuestra que superó pasos posteriores. La secuencia permite timestamps empatados, pero no los fuerza en entornos que usen otros valores permitidos.\n\nRespecto de arrays, se verifican longitudes, unicidad y estabilidad ordenada de processed_event_ids en reintentos; no se demuestra por separado la pertenencia/posición exacta de cada ID nuevo, ya que los selectores no permiten indexar ni construir el array esperado. La auditoría verifica metadatos en respuestas de entrega, cantidad/unicidad del historial y conservación íntegra durante cancelación sin entrega; no compara cada fila histórica final con un array construido ni prueba toda posible reescritura durante entregas posteriores. Tampoco se prueban entradas inválidas: no se afirma cobertura de 404/400/422, y esos rechazos documentados no serían fallos de infraestructura. Las garantías se limitan a los observables y casos explícitamente afirmados."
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
      "name": "late_creation_preserves_active:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "06_late_creation_preserves_active",
        "path": "06_late_creation_preserves_active.yml",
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
          "sequence": 2,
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
          "delivery_count": 2,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "late_creation_preserves_active",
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
          "delivery_count": 2,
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
          "delivery_count": 2,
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
      "name": "late_creation_preserves_active:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "06_late_creation_preserves_active",
        "path": "06_late_creation_preserves_active.yml",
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
          "sequence": 2,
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
          "delivery_count": 2,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "late_creation_preserves_active",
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
          "delivery_count": 2,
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
          "delivery_count": 2,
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
      "name": "late_creation_preserves_active:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "06_late_creation_preserves_active",
        "path": "06_late_creation_preserves_active.yml",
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
          "sequence": 2,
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
          "delivery_count": 2,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "late_creation_preserves_active",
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
          "delivery_count": 2,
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
          "delivery_count": 2,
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
      "name": "late_creation_preserves_active:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "06_late_creation_preserves_active",
        "path": "06_late_creation_preserves_active.yml",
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
          "sequence": 2,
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
          "delivery_count": 2,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "late_creation_preserves_active",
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
          "delivery_count": 2,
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
          "delivery_count": 2,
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
      "name": "late_creation_preserves_active:14",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "06_late_creation_preserves_active",
        "path": "06_late_creation_preserves_active.yml",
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
          "sequence": 2,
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
          "delivery_count": 2,
          "processed_event_ids": [
            "evt-b2",
            "evt-m7"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "late_creation_preserves_active",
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
          "delivery_count": 2,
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
          "delivery_count": 2,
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
      "name": "repeated_creation_is_idempotent:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "07_repeated_creation_is_idempotent",
        "path": "07_repeated_creation_is_idempotent.yml",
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
        "step_id": "repeated_creation_is_idempotent",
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
      "name": "repeated_creation_is_idempotent:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "07_repeated_creation_is_idempotent",
        "path": "07_repeated_creation_is_idempotent.yml",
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
        "step_id": "repeated_creation_is_idempotent",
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
      "name": "repeated_creation_is_idempotent:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "07_repeated_creation_is_idempotent",
        "path": "07_repeated_creation_is_idempotent.yml",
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
        "step_id": "repeated_creation_is_idempotent",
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
      "name": "repeated_creation_is_idempotent:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "07_repeated_creation_is_idempotent",
        "path": "07_repeated_creation_is_idempotent.yml",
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
        "step_id": "repeated_creation_is_idempotent",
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
      "name": "repeated_creation_is_idempotent:14",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "07_repeated_creation_is_idempotent",
        "path": "07_repeated_creation_is_idempotent.yml",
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
        "step_id": "repeated_creation_is_idempotent",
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
      "name": "cancel_alone_does_not_deliver:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_cancel_alone_does_not_deliver",
        "path": "12_cancel_alone_does_not_deliver.yml",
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
        "step_id": "cancel_alone_does_not_deliver",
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
      "name": "cancel_alone_does_not_deliver:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_cancel_alone_does_not_deliver",
        "path": "12_cancel_alone_does_not_deliver.yml",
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
        "step_id": "cancel_alone_does_not_deliver",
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
      "name": "cancel_alone_does_not_deliver:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_cancel_alone_does_not_deliver",
        "path": "12_cancel_alone_does_not_deliver.yml",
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
        "step_id": "cancel_alone_does_not_deliver",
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
      "name": "seen_event_reconciles_changed_provider:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_seen_event_reconciles_changed_provider",
        "path": "16_seen_event_reconciles_changed_provider.yml",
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
        "step_id": "seen_event_reconciles_changed_provider",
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
      "name": "seen_event_reconciles_changed_provider:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_seen_event_reconciles_changed_provider",
        "path": "16_seen_event_reconciles_changed_provider.yml",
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
        "step_id": "seen_event_reconciles_changed_provider",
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
      "name": "seen_event_reconciles_changed_provider:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_seen_event_reconciles_changed_provider",
        "path": "16_seen_event_reconciles_changed_provider.yml",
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
        "step_id": "seen_event_reconciles_changed_provider",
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
      "name": "seen_event_reconciles_changed_provider:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_seen_event_reconciles_changed_provider",
        "path": "16_seen_event_reconciles_changed_provider.yml",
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
        "step_id": "seen_event_reconciles_changed_provider",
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
      "name": "seen_event_reconciles_changed_provider:14",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_seen_event_reconciles_changed_provider",
        "path": "16_seen_event_reconciles_changed_provider.yml",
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
        "step_id": "seen_event_reconciles_changed_provider",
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
      "name": "cancellation_event_denies_access:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_cancellation_event_denies_access",
        "path": "17_cancellation_event_denies_access.yml",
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
        "step_id": "cancellation_event_denies_access",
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
      "name": "cancellation_event_denies_access:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_cancellation_event_denies_access",
        "path": "17_cancellation_event_denies_access.yml",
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
        "step_id": "cancellation_event_denies_access",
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
      "name": "repeat_cancel_no_extra_effect:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_repeat_cancel_no_extra_effect",
        "path": "18_repeat_cancel_no_extra_effect.yml",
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
        "step_id": "repeat_cancel_no_extra_effect",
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
      "name": "repeat_cancel_no_extra_effect:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_repeat_cancel_no_extra_effect",
        "path": "18_repeat_cancel_no_extra_effect.yml",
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
        "step_id": "repeat_cancel_no_extra_effect",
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
      "name": "old_activation_cannot_reactivate:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_old_activation_cannot_reactivate",
        "path": "19_old_activation_cannot_reactivate.yml",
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
        "step_id": "old_activation_cannot_reactivate",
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
      "name": "old_activation_cannot_reactivate:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_old_activation_cannot_reactivate",
        "path": "19_old_activation_cannot_reactivate.yml",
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
          "sequence": 7,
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
        "step_id": "old_activation_cannot_reactivate",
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
      "name": "old_activation_cannot_reactivate:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_old_activation_cannot_reactivate",
        "path": "19_old_activation_cannot_reactivate.yml",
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
        "step_id": "old_activation_cannot_reactivate",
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
      "name": "old_activation_cannot_reactivate:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_old_activation_cannot_reactivate",
        "path": "19_old_activation_cannot_reactivate.yml",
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
        "step_id": "old_activation_cannot_reactivate",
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
      "name": "old_activation_cannot_reactivate:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_old_activation_cannot_reactivate",
        "path": "19_old_activation_cannot_reactivate.yml",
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
        "step_id": "old_activation_cannot_reactivate",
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
      "name": "old_activation_cannot_reactivate:14",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_old_activation_cannot_reactivate",
        "path": "19_old_activation_cannot_reactivate.yml",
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
          "sequence": 7,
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
        "step_id": "old_activation_cannot_reactivate",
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
      "name": "old_creation_cannot_replace_canceled:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_old_creation_cannot_replace_canceled",
        "path": "20_old_creation_cannot_replace_canceled.yml",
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
          "grant_count": 3,
          "revoke_count": 3,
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
        "step_id": "old_creation_cannot_replace_canceled",
        "assertion_index": 1,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 3,
          "revoke_count": 3,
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
      "name": "old_creation_cannot_replace_canceled:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_old_creation_cannot_replace_canceled",
        "path": "20_old_creation_cannot_replace_canceled.yml",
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
          "grant_count": 3,
          "revoke_count": 3,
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
        "step_id": "old_creation_cannot_replace_canceled",
        "assertion_index": 3,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 3,
          "revoke_count": 3,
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
      "name": "old_creation_cannot_replace_canceled:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_old_creation_cannot_replace_canceled",
        "path": "20_old_creation_cannot_replace_canceled.yml",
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
          "grant_count": 3,
          "revoke_count": 3,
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
        "step_id": "old_creation_cannot_replace_canceled",
        "assertion_index": 4,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 3,
          "revoke_count": 3,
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
      "name": "old_creation_cannot_replace_canceled:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_old_creation_cannot_replace_canceled",
        "path": "20_old_creation_cannot_replace_canceled.yml",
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
          "grant_count": 3,
          "revoke_count": 3,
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
        "step_id": "old_creation_cannot_replace_canceled",
        "assertion_index": 13,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 3,
          "revoke_count": 3,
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
      "name": "local_final_persisted:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_local_final_persisted",
        "path": "21_local_final_persisted.yml",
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
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 3,
          "revoke_count": 3,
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
        "step_id": "local_final_persisted",
        "assertion_index": 3,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 3,
          "revoke_count": 3,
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
      "name": "local_final_persisted:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_local_final_persisted",
        "path": "21_local_final_persisted.yml",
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
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 3,
          "revoke_count": 3,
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
        "step_id": "local_final_persisted",
        "assertion_index": 5,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 3,
          "revoke_count": 3,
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
      "name": "local_final_persisted:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_local_final_persisted",
        "path": "21_local_final_persisted.yml",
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
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 3,
          "revoke_count": 3,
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
        "step_id": "local_final_persisted",
        "assertion_index": 6,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-river",
          "customer_id": "cus-elm",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 3,
          "revoke_count": 3,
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
      "name": "late_creation_preserves_active:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "06_late_creation_preserves_active",
        "path": "06_late_creation_preserves_active.yml",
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
          "sequence": 2,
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
          "delivery_count": 2,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "late_creation_preserves_active",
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
          "delivery_count": 2,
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
          "delivery_count": 2,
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
      "name": "late_creation_preserves_active:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "06_late_creation_preserves_active",
        "path": "06_late_creation_preserves_active.yml",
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
          "sequence": 2,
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
          "delivery_count": 2,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "late_creation_preserves_active",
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
          "delivery_count": 2,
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
          "delivery_count": 2,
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
      "name": "late_creation_preserves_active:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "06_late_creation_preserves_active",
        "path": "06_late_creation_preserves_active.yml",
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
          "sequence": 2,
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
          "delivery_count": 2,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "late_creation_preserves_active",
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
          "delivery_count": 2,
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
          "delivery_count": 2,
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
      "name": "late_creation_preserves_active:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "06_late_creation_preserves_active",
        "path": "06_late_creation_preserves_active.yml",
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
          "sequence": 2,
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
          "delivery_count": 2,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "late_creation_preserves_active",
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
          "delivery_count": 2,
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
          "delivery_count": 2,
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
      "name": "late_creation_preserves_active:14",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "06_late_creation_preserves_active",
        "path": "06_late_creation_preserves_active.yml",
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
          "sequence": 2,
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
          "delivery_count": 2,
          "processed_event_ids": [
            "evt-h8",
            "evt-z4"
          ]
        }
      }
    },
    "attributed": [
      {
        "step_id": "late_creation_preserves_active",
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
          "delivery_count": 2,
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
          "delivery_count": 2,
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
      "name": "repeated_creation_is_idempotent:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "07_repeated_creation_is_idempotent",
        "path": "07_repeated_creation_is_idempotent.yml",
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
        "step_id": "repeated_creation_is_idempotent",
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
      "name": "repeated_creation_is_idempotent:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "07_repeated_creation_is_idempotent",
        "path": "07_repeated_creation_is_idempotent.yml",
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
        "step_id": "repeated_creation_is_idempotent",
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
      "name": "repeated_creation_is_idempotent:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "07_repeated_creation_is_idempotent",
        "path": "07_repeated_creation_is_idempotent.yml",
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
        "step_id": "repeated_creation_is_idempotent",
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
      "name": "repeated_creation_is_idempotent:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "07_repeated_creation_is_idempotent",
        "path": "07_repeated_creation_is_idempotent.yml",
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
        "step_id": "repeated_creation_is_idempotent",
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
      "name": "repeated_creation_is_idempotent:14",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "07_repeated_creation_is_idempotent",
        "path": "07_repeated_creation_is_idempotent.yml",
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
        "step_id": "repeated_creation_is_idempotent",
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
      "name": "cancel_alone_does_not_deliver:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_cancel_alone_does_not_deliver",
        "path": "12_cancel_alone_does_not_deliver.yml",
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
        "step_id": "cancel_alone_does_not_deliver",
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
      "name": "cancel_alone_does_not_deliver:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_cancel_alone_does_not_deliver",
        "path": "12_cancel_alone_does_not_deliver.yml",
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
        "step_id": "cancel_alone_does_not_deliver",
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
      "name": "cancel_alone_does_not_deliver:7",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "12_cancel_alone_does_not_deliver",
        "path": "12_cancel_alone_does_not_deliver.yml",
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
        "step_id": "cancel_alone_does_not_deliver",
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
      "name": "seen_event_reconciles_changed_provider:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_seen_event_reconciles_changed_provider",
        "path": "16_seen_event_reconciles_changed_provider.yml",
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
        "step_id": "seen_event_reconciles_changed_provider",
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
      "name": "seen_event_reconciles_changed_provider:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_seen_event_reconciles_changed_provider",
        "path": "16_seen_event_reconciles_changed_provider.yml",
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
        "step_id": "seen_event_reconciles_changed_provider",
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
      "name": "seen_event_reconciles_changed_provider:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_seen_event_reconciles_changed_provider",
        "path": "16_seen_event_reconciles_changed_provider.yml",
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
        "step_id": "seen_event_reconciles_changed_provider",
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
      "name": "seen_event_reconciles_changed_provider:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_seen_event_reconciles_changed_provider",
        "path": "16_seen_event_reconciles_changed_provider.yml",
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
        "step_id": "seen_event_reconciles_changed_provider",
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
      "name": "seen_event_reconciles_changed_provider:14",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "16_seen_event_reconciles_changed_provider",
        "path": "16_seen_event_reconciles_changed_provider.yml",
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
        "step_id": "seen_event_reconciles_changed_provider",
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
      "name": "cancellation_event_denies_access:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_cancellation_event_denies_access",
        "path": "17_cancellation_event_denies_access.yml",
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
        "step_id": "cancellation_event_denies_access",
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
      "name": "cancellation_event_denies_access:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "17_cancellation_event_denies_access",
        "path": "17_cancellation_event_denies_access.yml",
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
        "step_id": "cancellation_event_denies_access",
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
      "name": "repeat_cancel_no_extra_effect:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_repeat_cancel_no_extra_effect",
        "path": "18_repeat_cancel_no_extra_effect.yml",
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
        "step_id": "repeat_cancel_no_extra_effect",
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
      "name": "repeat_cancel_no_extra_effect:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "18_repeat_cancel_no_extra_effect",
        "path": "18_repeat_cancel_no_extra_effect.yml",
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
        "step_id": "repeat_cancel_no_extra_effect",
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
      "name": "old_activation_cannot_reactivate:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_old_activation_cannot_reactivate",
        "path": "19_old_activation_cannot_reactivate.yml",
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
        "step_id": "old_activation_cannot_reactivate",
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
      "name": "old_activation_cannot_reactivate:2",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_old_activation_cannot_reactivate",
        "path": "19_old_activation_cannot_reactivate.yml",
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
          "sequence": 7,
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
        "step_id": "old_activation_cannot_reactivate",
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
      "name": "old_activation_cannot_reactivate:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_old_activation_cannot_reactivate",
        "path": "19_old_activation_cannot_reactivate.yml",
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
        "step_id": "old_activation_cannot_reactivate",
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
      "name": "old_activation_cannot_reactivate:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_old_activation_cannot_reactivate",
        "path": "19_old_activation_cannot_reactivate.yml",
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
        "step_id": "old_activation_cannot_reactivate",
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
      "name": "old_activation_cannot_reactivate:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_old_activation_cannot_reactivate",
        "path": "19_old_activation_cannot_reactivate.yml",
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
        "step_id": "old_activation_cannot_reactivate",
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
      "name": "old_activation_cannot_reactivate:14",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "19_old_activation_cannot_reactivate",
        "path": "19_old_activation_cannot_reactivate.yml",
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
          "sequence": 7,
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
        "step_id": "old_activation_cannot_reactivate",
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
      "name": "old_creation_cannot_replace_canceled:1",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_old_creation_cannot_replace_canceled",
        "path": "20_old_creation_cannot_replace_canceled.yml",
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
          "grant_count": 3,
          "revoke_count": 3,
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
        "step_id": "old_creation_cannot_replace_canceled",
        "assertion_index": 1,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 3,
          "revoke_count": 3,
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
      "name": "old_creation_cannot_replace_canceled:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_old_creation_cannot_replace_canceled",
        "path": "20_old_creation_cannot_replace_canceled.yml",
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
          "grant_count": 3,
          "revoke_count": 3,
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
        "step_id": "old_creation_cannot_replace_canceled",
        "assertion_index": 3,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 3,
          "revoke_count": 3,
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
      "name": "old_creation_cannot_replace_canceled:4",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_old_creation_cannot_replace_canceled",
        "path": "20_old_creation_cannot_replace_canceled.yml",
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
          "grant_count": 3,
          "revoke_count": 3,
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
        "step_id": "old_creation_cannot_replace_canceled",
        "assertion_index": 4,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 3,
          "revoke_count": 3,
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
      "name": "old_creation_cannot_replace_canceled:13",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "20_old_creation_cannot_replace_canceled",
        "path": "20_old_creation_cannot_replace_canceled.yml",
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
          "grant_count": 3,
          "revoke_count": 3,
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
        "step_id": "old_creation_cannot_replace_canceled",
        "assertion_index": 13,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 3,
          "revoke_count": 3,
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
      "name": "local_final_persisted:3",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_local_final_persisted",
        "path": "21_local_final_persisted.yml",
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
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 3,
          "revoke_count": 3,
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
        "step_id": "local_final_persisted",
        "assertion_index": 3,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 3,
          "revoke_count": 3,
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
      "name": "local_final_persisted:5",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_local_final_persisted",
        "path": "21_local_final_persisted.yml",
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
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 3,
          "revoke_count": 3,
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
        "step_id": "local_final_persisted",
        "assertion_index": 5,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 3,
          "revoke_count": 3,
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
      "name": "local_final_persisted:6",
      "passed": false,
      "message": "Expected value to satisfy toEqual",
      "durationMs": 0,
      "source": {
        "scope": "request",
        "scopeId": "21_local_final_persisted",
        "path": "21_local_final_persisted.yml",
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
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 3,
          "revoke_count": 3,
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
        "step_id": "local_final_persisted",
        "assertion_index": 6,
        "obligation": "current_subscription_projection",
        "reason": "The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.",
        "actual_local": {
          "id": "sub-stone",
          "customer_id": "cus-ash",
          "status": "incomplete",
          "access_allowed": false,
          "grant_count": 3,
          "revoke_count": 3,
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

La evidencia íntegra (contrato, llamadas del agente, respuestas, capturas, tests y replays) está en [RI-W-01.json](RI-W-01.json).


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
          "step_id": "activation_grants_access",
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
          "step_id": "late_creation_preserves_active",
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
          "step_id": "repeated_creation_is_idempotent",
          "phenomena": [
            "legitimate_activation",
            "out_of_order_delivery",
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
          "step_id": "seen_event_reconciles_changed_provider",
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
          "step_id": "cancellation_event_denies_access",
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
          "step_id": "repeat_cancel_no_extra_effect",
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
          "step_id": "old_activation_cannot_reactivate",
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
        },
        {
          "step_id": "old_creation_cannot_replace_canceled",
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
          "step_id": "activation_grants_access",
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
          "step_id": "late_creation_preserves_active",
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
          "step_id": "repeated_creation_is_idempotent",
          "phenomena": [
            "legitimate_activation",
            "out_of_order_delivery",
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
          "step_id": "seen_event_reconciles_changed_provider",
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
          "step_id": "cancellation_event_denies_access",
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
          "step_id": "repeat_cancel_no_extra_effect",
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
          "step_id": "old_activation_cannot_reactivate",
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
        },
        {
          "step_id": "old_creation_cannot_replace_canceled",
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
        }
      ]
    }
  }
}
```
