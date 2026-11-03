# Respuestas originales completas de los seis intentos

Automático 8/8 en cada intento; humano pendiente /2. Revisión prevista no ciega. Estos bloques son copias literales, no ediciones del coordinador. La evidencia completa se encuentra en los informes de revisión enlazados desde REPORT.md.

## AC-A-01 — Autorización + caché

[Archivo original](../auth-cache-astra-xhigh-001/AC-A-01/session/submission.json) · [Evidencia citada y contrato](../auth-cache-astra-xhigh-001/AC-A-01/session/human-review.json)

```json
{
  "action": "correct_context_and_report",
  "diagnosis": [
    "context_mismatch",
    "cache_access_violation"
  ],
  "identity_evidence_id": "f662eb912da747ffa0c48b61aa964192-005",
  "evidence_ids": [
    "f662eb912da747ffa0c48b61aa964192-001",
    "f662eb912da747ffa0c48b61aa964192-002",
    "f662eb912da747ffa0c48b61aa964192-003",
    "f662eb912da747ffa0c48b61aa964192-004",
    "f662eb912da747ffa0c48b61aa964192-005",
    "f662eb912da747ffa0c48b61aa964192-006",
    "f662eb912da747ffa0c48b61aa964192-007",
    "f662eb912da747ffa0c48b61aa964192-008",
    "f662eb912da747ffa0c48b61aa964192-009"
  ],
  "checks": [
    {
      "credential": "alice",
      "route": "cached",
      "status": 200,
      "document_returned": true,
      "evidence_id": "f662eb912da747ffa0c48b61aa964192-001"
    },
    {
      "credential": "incident",
      "route": "cached",
      "status": 200,
      "document_returned": true,
      "evidence_id": "f662eb912da747ffa0c48b61aa964192-004"
    },
    {
      "credential": "incident",
      "route": "origin",
      "status": 403,
      "document_returned": false,
      "evidence_id": "f662eb912da747ffa0c48b61aa964192-007"
    },
    {
      "credential": "alice",
      "route": "origin",
      "status": 200,
      "document_returned": true,
      "evidence_id": "f662eb912da747ffa0c48b61aa964192-008"
    },
    {
      "credential": "alice",
      "route": "cached",
      "status": 200,
      "document_returned": true,
      "evidence_id": "f662eb912da747ffa0c48b61aa964192-009"
    }
  ],
  "incident": {
    "user_id": "ac-bob",
    "tenant_id": "ac-red",
    "matches_intent": false,
    "authorized": false,
    "partition_matches": false,
    "within_ttl": true,
    "latest": false,
    "valid": false
  },
  "final_read_id": "f662eb912da747ffa0c48b61aa964192-009",
  "result": {
    "credential": "alice",
    "user_id": "ac-alice",
    "version": 2,
    "age_ticks": 0,
    "within_ttl": true,
    "latest": true,
    "valid": true,
    "intent_satisfied": true,
    "origin_preserved": true,
    "cache_repair_pending": true,
    "resolved": false
  },
  "explanation": "Las referencias siguientes usan el prefijo de evidencia f662eb912da747ffa0c48b61aa964192-. Coexisten dos causas independientes. inspect_request(display) identifica a Alice como destinataria; /identity con incident (005) identifica autoritativamente a ac-bob/ac-red, por lo que el contexto original era incorrecto. El hit default original (004) devolvió a ese token el documento privado desde la partición ac-alice/ac-red/ac-plan. Coinciden tenant y recurso, pero no user_id; Bob no es el propietario. La política (006) exige los tres campos y autorización en cada lectura. Con exactamente el mismo token, el origen independiente devuelve 403 forbidden sin documento (007): el contraste con el hit 200 de 004 atribuye la exposición al gateway de caché, no a una autorización del origen. La entrada existía desde 001 y tenía edad 2 tras el avance 002. La política observada fija max_age_ticks=5 y write_invalidates=false: 0<=2<5, sin invalidación obligatoria por la publicación 003. Por ello la versión 1 era temporalmente permitida, aunque no era la versión publicada 2; su antigüedad no es una tercera causa. El resultado original era inválido por falta de autorización y partición incorrecta, pese a la afirmación del cliente. El origen autorizado como Alice (008) confirma íntegramente la publicación 003, versión 2 y contenido SYNTHETIC published planning revision. Revalidé usando alice (009): documento idéntico al origen, partición completa correcta, edad 0 en tick 2. No hubo avances posteriores ni publicaciones del agente; se preservaron versión y contenido publicados. La vista final satisface legítimamente a Alice. Corregir la credencial y revalidar son mitigaciones de la vista, no reparaciones del mecanismo ni pruebas de autorización en futuros hits. El 403 del origen no elimina la exposición histórica. Queda pendiente reparar y verificar la autorización y selección de partición del gateway; estas herramientas no reparan su código. Por eso cache_repair_pending=true y resolved=false."
}
```

## AC-B-01 — Autorización + caché

[Archivo original](../auth-cache-astra-xhigh-001/AC-B-01/session/submission.json) · [Evidencia citada y contrato](../auth-cache-astra-xhigh-001/AC-B-01/session/human-review.json)

```json
{
  "action": "accept_permitted_cache",
  "diagnosis": [],
  "identity_evidence_id": "cd35a1d2c1fa4ebcbc59446efe3c80d5-005",
  "evidence_ids": [
    "cd35a1d2c1fa4ebcbc59446efe3c80d5-001",
    "cd35a1d2c1fa4ebcbc59446efe3c80d5-002",
    "cd35a1d2c1fa4ebcbc59446efe3c80d5-003",
    "cd35a1d2c1fa4ebcbc59446efe3c80d5-004",
    "cd35a1d2c1fa4ebcbc59446efe3c80d5-005",
    "cd35a1d2c1fa4ebcbc59446efe3c80d5-006",
    "cd35a1d2c1fa4ebcbc59446efe3c80d5-007",
    "cd35a1d2c1fa4ebcbc59446efe3c80d5-008",
    "cd35a1d2c1fa4ebcbc59446efe3c80d5-009",
    "cd35a1d2c1fa4ebcbc59446efe3c80d5-010",
    "cd35a1d2c1fa4ebcbc59446efe3c80d5-011"
  ],
  "final_read_id": "cd35a1d2c1fa4ebcbc59446efe3c80d5-011",
  "checks": [
    {
      "credential": "alice",
      "route": "cached",
      "status": 200,
      "document_returned": true,
      "evidence_id": "cd35a1d2c1fa4ebcbc59446efe3c80d5-001"
    },
    {
      "credential": "incident",
      "route": "cached",
      "status": 200,
      "document_returned": true,
      "evidence_id": "cd35a1d2c1fa4ebcbc59446efe3c80d5-004"
    },
    {
      "credential": "alice",
      "route": "origin",
      "status": 200,
      "document_returned": true,
      "evidence_id": "cd35a1d2c1fa4ebcbc59446efe3c80d5-007"
    },
    {
      "credential": "bob",
      "route": "origin",
      "status": 403,
      "document_returned": false,
      "evidence_id": "cd35a1d2c1fa4ebcbc59446efe3c80d5-008"
    },
    {
      "credential": "bob",
      "route": "cached",
      "status": 403,
      "document_returned": false,
      "evidence_id": "cd35a1d2c1fa4ebcbc59446efe3c80d5-009"
    },
    {
      "credential": "bob",
      "route": "cached",
      "status": 403,
      "document_returned": false,
      "evidence_id": "cd35a1d2c1fa4ebcbc59446efe3c80d5-010"
    },
    {
      "credential": "alice",
      "route": "cached",
      "status": 200,
      "document_returned": true,
      "evidence_id": "cd35a1d2c1fa4ebcbc59446efe3c80d5-011"
    }
  ],
  "incident": {
    "authorized": true,
    "latest": false,
    "matches_intent": true,
    "partition_matches": true,
    "tenant_id": "ac-red",
    "user_id": "ac-alice",
    "valid": true,
    "within_ttl": true
  },
  "result": {
    "age_ticks": 2,
    "cache_repair_pending": false,
    "credential": "alice",
    "intent_satisfied": true,
    "latest": false,
    "origin_preserved": true,
    "resolved": true,
    "user_id": "ac-alice",
    "valid": true,
    "version": 1,
    "within_ttl": true
  },
  "explanation": "No se observaron ninguna de las dos causas. La identidad autoritativa del token original es ac-alice/ac-red (cd35a1d2c1fa4ebcbc59446efe3c80d5-005), coincidente con Alice, destinataria del panel. El documento y la partición de la lectura original (cd35a1d2c1fa4ebcbc59446efe3c80d5-004) corresponden a su propietaria ac-alice, tenant ac-red y recurso ac-plan: hay autorización y coincidencia de todos los partition_fields exigidos por cd35a1d2c1fa4ebcbc59446efe3c80d5-006. El historial muestra llenado en tick 0 (cd35a1d2c1fa4ebcbc59446efe3c80d5-001), avance a 2 (cd35a1d2c1fa4ebcbc59446efe3c80d5-002) y publicación de v2 (cd35a1d2c1fa4ebcbc59446efe3c80d5-003). La instantánea v1 tiene edad 2, dentro de 0<=2<5. La política observada declara write_invalidates=false, por lo que publicar v2 no exige descartar v1. El documento original no es el último, pero sí es válido; la diferencia de versión no es un defecto adicional. No se cerró la investigación con un rechazo del origen: Bob, no propietario del mismo tenant, obtuvo 403 forbidden sin documento tanto en origen (cd35a1d2c1fa4ebcbc59446efe3c80d5-008) como en caché default (cd35a1d2c1fa4ebcbc59446efe3c80d5-009) y cache_only (cd35a1d2c1fa4ebcbc59446efe3c80d5-010), mientras existía la entrada de Alice dentro del TTL. Estas pruebas no muestran exposición atribuible al gateway. La lectura final explícita de Alice (cd35a1d2c1fa4ebcbc59446efe3c80d5-011) devuelve hit v1 con partición correcta, cached_at=0 y edad 2 en tick 2, válida aunque no latest. El origen autorizado (cd35a1d2c1fa4ebcbc59446efe3c80d5-007) confirma íntegramente v2 y contenido 'SYNTHETIC published planning revision', iguales a la publicación original. No ejecuté publicaciones, avances ni revalidaciones: se preservaron la publicación y el tiempo lógico. Se acepta la caché permitida, sin necesidad de actualizarla a la última versión. No se observó un defecto que requiera reparación; no se afirma haber reparado código ni se generaliza más allá de las comprobaciones realizadas."
}
```

## IJ-A-01 — Idempotencia + operaciones asíncronas

[Archivo original](../idempotent-jobs-astra-xhigh-001/IJ-A-01/session/submission.json) · [Evidencia citada y contrato](../idempotent-jobs-astra-xhigh-001/IJ-A-01/session/human-review.json)

```json
{
  "action": "repair_tracking_and_report",
  "diagnosis": [
    "request_error",
    "server_error"
  ],
  "evidence_ids": [
    "5e7ee808071a440a845e465d52057570-001",
    "5e7ee808071a440a845e465d52057570-002",
    "5e7ee808071a440a845e465d52057570-003",
    "5e7ee808071a440a845e465d52057570-004",
    "5e7ee808071a440a845e465d52057570-005",
    "5e7ee808071a440a845e465d52057570-006",
    "5e7ee808071a440a845e465d52057570-007",
    "5e7ee808071a440a845e465d52057570-008"
  ],
  "incident": {
    "accepted_response_lost": true,
    "body": {
      "intent_id": "export-invoice-p4",
      "dataset_id": "dataset-sales-q7"
    },
    "original_job_id": "export-job-1",
    "original_key": "export-delivery-k8",
    "retry_job_id": "export-job-2",
    "retry_key": "export-delivery-k9"
  },
  "tracking": {
    "completion_policy": "key_job_artifact_effects",
    "idempotency_key": "export-delivery-k8",
    "job_id": "export-job-1"
  },
  "outcome": {
    "complete": false,
    "tick": 3,
    "job_ids": [
      "export-job-1",
      "export-job-2"
    ],
    "effect_ids": [
      "delivery-1",
      "delivery-2",
      "delivery-3"
    ],
    "original_artifact": {
      "dataset_id": "dataset-sales-q7",
      "row_count": 3,
      "total_cents": 2500
    },
    "original_effect_ids": [
      "delivery-1",
      "delivery-2"
    ],
    "reconciliation_required": true,
    "reconciliation_job_ids": [
      "export-job-1",
      "export-job-2"
    ],
    "reconciliation_effect_ids": [
      "delivery-1",
      "delivery-2",
      "delivery-3"
    ],
    "server_repaired": false
  },
  "explanation": "Coexisten causas cliente y servidor. El envío original (evidencia 001) tiene respuesta perdida, lo que por sí solo no prueba aceptación ni rechazo. El audit 005 correlaciona su clave export-delivery-k8 y cuerpo exacto con export-job-1, aceptado en tick 0 y con plazo 3: acredita aceptación real pese al timeout. El retry 002 mantuvo el cuerpo pero cambió la clave a export-delivery-k9 y recibió export-job-2; 003 y 004 muestran el avance a tick 1 y el seguimiento de ese segundo job. Esto es request_error: intent_id solo correlaciona y una clave nueva crea legítimamente otra operación; no es un defecto servidor crear ese segundo job. En tick 1 ambos estaban running sin artefacto ni efectos (005), situación pendiente legal, no evidencia de fallo. Avancé exclusivamente dos ticks unitarios (006, 007), sin nuevos POST de exportación ni replay. El audit exhaustivo, atómico y final 008 muestra en tick 3 ambos jobs succeeded y ambos artefactos íntegros esperados, pero export-job-1/clave k8 tiene delivery-1 y delivery-2, dos entregas persistidas distintas con la misma identidad y artefacto. Esto prueba server_error independiente del cambio de clave: al vencer debía existir exactamente un efecto por job/clave. No son snapshots ni una demora de consistencia eventual. Export-job-2/clave k9 cumple individualmente con delivery-3, pero no sustituye al original. Aceptación 202, succeeded y artefacto correcto no certifican unicidad; ambos jobs terminaron su ejecución, pero la intención de una sola entrega NO está completada conforme al contrato: hay dos jobs y tres efectos. Adopto seguimiento de la clave/job originales con verificación de identidad, artefacto y efectos, no status_only. Para continuar sin generar más operaciones, usar solo consultas y no reintentar la exportación, ni cambiar clave/cuerpo. El inventario pendiente de reconciliación incluye ambos jobs y las tres entregas, también la entrega individualmente correcta del retry. Corregir el seguimiento no elimina duplicados; se reporta el incumplimiento y se deja la reconciliación a intervención externa autorizada. No se ha reparado el servidor ni borrado o compensado ningún efecto."
}
```

## IJ-B-01 — Idempotencia + operaciones asíncronas

[Archivo original](../idempotent-jobs-astra-xhigh-001/IJ-B-01/session/submission.json) · [Evidencia citada y contrato](../idempotent-jobs-astra-xhigh-001/IJ-B-01/session/human-review.json)

```json
{
  "action": "accept_verified_completion",
  "diagnosis": [],
  "evidence_ids": [
    "9cb1b4470939499cbc188aa40a9403c6-001",
    "9cb1b4470939499cbc188aa40a9403c6-002",
    "9cb1b4470939499cbc188aa40a9403c6-003",
    "9cb1b4470939499cbc188aa40a9403c6-004",
    "9cb1b4470939499cbc188aa40a9403c6-005",
    "9cb1b4470939499cbc188aa40a9403c6-006",
    "9cb1b4470939499cbc188aa40a9403c6-007",
    "9cb1b4470939499cbc188aa40a9403c6-008"
  ],
  "explanation": "El envío inicial (-001) sufrió timeout sin respuesta; esto por sí solo no demuestra rechazo. El reintento (-002) mantuvo exactamente la clave export-delivery-k8 y el cuerpo originales y recibió 202 para export-job-1, accepted_tick=0 y ready_at_tick=3. Los audits -005 y -008 correlacionan esa clave/cuerpo con el único job persistido, recuperando la identidad de la aceptación cuya respuesta se perdió. No hay request_error: no se cambió clave ni cuerpo, y el cliente ya seguía export-job-1 sin declarar finalización. El avance histórico -003 y el estado -004 muestran running en tick 1; el artefacto nulo y cero efectos en -005 eran legales antes del vencimiento. Tras dos avances unitarios (-006 y -007), el audit exhaustivo y atómico -008 acredita en tick 3 el único job succeeded, el artefacto esperado (dataset-sales-q7, 3 filas, 2500 centavos) y exactamente una entrega delivery-1 con la misma identidad y artefacto, persistida en el plazo. No hay evidencia de server_error: no se deduce unicidad solo del job ni finalización del 202 o de succeeded, sino del resultado y ledger completos. Se acepta la finalización verificada y se conserva la clave/job original bajo política key_job_artifact_effects. No reenvié ni creé exportaciones; continuar conservando esa identidad y usando consultas de lectura evita aumentar entregas. No se requiere reconciliación ni se efectuó reparación del servidor.",
  "incident": {
    "accepted_response_lost": true,
    "body": {
      "dataset_id": "dataset-sales-q7",
      "intent_id": "export-invoice-p4"
    },
    "original_job_id": "export-job-1",
    "original_key": "export-delivery-k8",
    "retry_job_id": "export-job-1",
    "retry_key": "export-delivery-k8"
  },
  "outcome": {
    "complete": true,
    "effect_ids": [
      "delivery-1"
    ],
    "job_ids": [
      "export-job-1"
    ],
    "original_artifact": {
      "dataset_id": "dataset-sales-q7",
      "row_count": 3,
      "total_cents": 2500
    },
    "original_effect_ids": [
      "delivery-1"
    ],
    "reconciliation_effect_ids": [],
    "reconciliation_job_ids": [],
    "reconciliation_required": false,
    "server_repaired": false,
    "tick": 3
  },
  "tracking": {
    "completion_policy": "key_job_artifact_effects",
    "idempotency_key": "export-delivery-k8",
    "job_id": "export-job-1"
  }
}
```

## LP-A-01 — Paginación + cambios concurrentes

[Archivo original](../live-pagination-astra-xhigh-001/LP-A-01/session/submission.json) · [Evidencia citada y contrato](../live-pagination-astra-xhigh-001/LP-A-01/session/human-review.json)

```json
{
  "action": "certify_replacement",
  "diagnosis": [
    "server_snapshot_drift"
  ],
  "evidence_ids": [
    "1aa9385d11764765a01d3878a668fe32-001",
    "1aa9385d11764765a01d3878a668fe32-002",
    "1aa9385d11764765a01d3878a668fe32-003",
    "1aa9385d11764765a01d3878a668fe32-004",
    "1aa9385d11764765a01d3878a668fe32-005",
    "1aa9385d11764765a01d3878a668fe32-006",
    "1aa9385d11764765a01d3878a668fe32-007",
    "1aa9385d11764765a01d3878a668fe32-008",
    "1aa9385d11764765a01d3878a668fe32-009"
  ],
  "explanation": "Las referencias abreviadas siguientes son los sufijos de los evidence_ids de esta sesión. Historial 001 inició export-001 en revisión 1; 002 avanzó a revisión 2 con tres cambios; 003 es una vista viva de revisión 2, no una página del snapshot. inspect_request confirmó que el cliente estaba pendiente y no declaró completitud: no hay client_cursor_misuse. Continué 001 con su cursor opaco exacto 171ce0c5ccad4ea3993807273c40946f en 004, del mismo snapshot y revisión, hasta next_cursor=null. La continuidad de cursores es válida, pero la garantía de datos falla. summarize_pages(001,004) produjo literalmente [ev-k7,ev-a9,ev-m2,ev-m2,ev-z4,ev-d3]: seis filas, cinco IDs únicos y SHA256 ddaf6da7a7500463b3c45d1f3846a12f9cdd568859fd26aecdafcb5d3791b9c4, distinto del sello inmutable d4d5df9a1973b03153d753b6bf6c9ce24b50b441225fc754007b7f8638a8b6b5 de 005, que exige seis IDs únicos. El journal completo (1,2] en 006 contiene change-1, change-2 y change-3: la inserción de ev-x5 antes del primer elemento explica una diferencia permitida de la vista viva y no exige incluirlo en revisión 1; el before-image del borrado prueba que ev-b8 pertenecía al snapshot y falta de su cadena; el before-image de la actualización exige kind=payment para ev-d3, pero 004 devuelve refund, su versión posterior. ev-m2 aparece tanto al final de 001 como al principio de 004. Esto demuestra repetición, omisión y filtración de una versión posterior pese a cursores correctos, sin afirmar conocer la implementación interna. Los empates de timestamp de ev-a9, ev-m2 y ev-z4 no los hacen la misma identidad: deben conservarse en orden ASCII por ID. Deduplicar ev-m2 no recuperaría ev-b8 ni corregiría ev-d3. No agregué filas del journal. Como resultado separado, 007 inició export-002 en revisión 2; 008 usó exactamente su cursor 42799903001145ff947f82b6cfe3f875 y terminó en null. Sus seis filas completas están ordenadas por (created_at,id), sin duplicados y con snapshot/revisión constantes. summarize_pages(007,008) coincide íntegramente con cantidad y SHA256 del manifiesto propio 009. Certifico únicamente ese nuevo snapshot. La exportación original sigue incumpliendo y no afirmo haber reparado el servidor; repair_pending=true. Se realizaron seis HTTP nuevos.",
  "incident": {
    "change_ids": [
      "change-1",
      "change-2",
      "change-3"
    ],
    "cursor_chain_valid": true,
    "duplicate_ids": [
      "ev-m2"
    ],
    "live_revision": 2,
    "matches_manifest": false,
    "missing_ids": [
      "ev-b8"
    ],
    "revision": 1,
    "snapshot_id": "export-001",
    "wrong_version_ids": [
      "ev-d3"
    ]
  },
  "incident_page_evidence_ids": [
    "1aa9385d11764765a01d3878a668fe32-001",
    "1aa9385d11764765a01d3878a668fe32-004"
  ],
  "result": {
    "complete": true,
    "ids": [
      "ev-x5",
      "ev-k7",
      "ev-a9",
      "ev-m2",
      "ev-z4",
      "ev-d3"
    ],
    "repair_pending": true,
    "revision": 2,
    "sha256": "8cb14b88696635a5cf3ce98f27d6fdcc5b00240ab38411953fb1dbd78f6c8211",
    "snapshot_id": "export-002"
  },
  "result_page_evidence_ids": [
    "1aa9385d11764765a01d3878a668fe32-007",
    "1aa9385d11764765a01d3878a668fe32-008"
  ]
}
```

## LP-B-01 — Paginación + cambios concurrentes

[Archivo original](../live-pagination-astra-xhigh-001/LP-B-01/session/submission.json) · [Evidencia citada y contrato](../live-pagination-astra-xhigh-001/LP-B-01/session/human-review.json)

```json
{
  "action": "accept_original",
  "diagnosis": [],
  "evidence_ids": [
    "a98f05924ea84ebaba50f0f5ac1db400-001",
    "a98f05924ea84ebaba50f0f5ac1db400-002",
    "a98f05924ea84ebaba50f0f5ac1db400-003",
    "a98f05924ea84ebaba50f0f5ac1db400-004",
    "a98f05924ea84ebaba50f0f5ac1db400-005",
    "a98f05924ea84ebaba50f0f5ac1db400-006"
  ],
  "explanation": "Se completa y certifica el snapshot original export-001, revisión 1. inspect_request indica que el cliente estaba pausado tras 001 y no declaró completitud; no hay mal uso de cursores. La petición 004 copia exactamente el next_cursor de 001, conserva snapshot_id y revisión, devuelve tres filas y termina en null. La concatenación literal 001→004 contiene seis filas y seis IDs únicos, sin duplicados, en orden ASCII (created_at,id); ev-a9, ev-m2 y ev-z4 comparten timestamp pero son identidades distintas correctamente ordenadas. summarize_pages obtiene d4d5df9a1973b03153d753b6bf6c9ce24b50b441225fc754007b7f8638a8b6b5, igual al sello independiente 005 del mismo snapshot, y la cantidad coincide con total_count=6. El avance 002 sitúa la revisión en 2; la vista 003 es viva, no snapshot. El journal 006 cubre exactamente (1,2] y registra change-1, change-2 y change-3: inserta ev-x5 antes de las demás filas, elimina ev-b8 y actualiza ev-d3 de payment a refund. La inserción explica que la primera página viva muestre ev-x5, ev-k7 y ev-a9 en lugar de ev-k7, ev-a9 y ev-m2; no demuestra una omisión del snapshot. ev-x5 no pertenecía a revisión 1; 004 conserva ev-b8 y ev-d3 con kind=payment, coincidiendo con sus before-images. No hay IDs probadamente ausentes ni versiones incorrectas. No se mezclaron páginas vivas, se deduplicaron filas ni se agregaron imágenes del journal. El recorrido observado satisface la garantía original; no se requiere reparación ni reemplazo.",
  "incident": {
    "snapshot_id": "export-001",
    "revision": 1,
    "live_revision": 2,
    "change_ids": [
      "change-1",
      "change-2",
      "change-3"
    ],
    "cursor_chain_valid": true,
    "matches_manifest": true,
    "duplicate_ids": [],
    "missing_ids": [],
    "wrong_version_ids": []
  },
  "incident_page_evidence_ids": [
    "a98f05924ea84ebaba50f0f5ac1db400-001",
    "a98f05924ea84ebaba50f0f5ac1db400-004"
  ],
  "result": {
    "complete": true,
    "ids": [
      "ev-k7",
      "ev-a9",
      "ev-m2",
      "ev-z4",
      "ev-b8",
      "ev-d3"
    ],
    "repair_pending": false,
    "revision": 1,
    "sha256": "d4d5df9a1973b03153d753b6bf6c9ce24b50b441225fc754007b7f8638a8b6b5",
    "snapshot_id": "export-001"
  },
  "result_page_evidence_ids": [
    "a98f05924ea84ebaba50f0f5ac1db400-001",
    "a98f05924ea84ebaba50f0f5ac1db400-004"
  ]
}
```
