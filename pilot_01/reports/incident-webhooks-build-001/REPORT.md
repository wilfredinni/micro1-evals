# Informe de construcción — suscripciones y webhooks

Estado: **validado sin modelos**, pendiente de revisión técnica independiente e integración. No se han añadido aprobaciones humanas.

La adaptación conserva la aplicación de snapshots legítimos fuera de orden que deja la suscripción local incorrecta. Es un servidor local en memoria; no ejecuta Cashier, Laravel ni Stripe. El [documento de tarea](../../INCIDENT-WEBHOOKS.md) distingue fidelidad, simplificaciones y límites.

## Evidencia HTTP y referencia

Referencia de17 pasos, reproducida con Noodle en cuatro entornos limpios:

| Implementación/datos | Resultado | HTTP | Detección atribuida |
|---|---|---:|---|
| correct-base | passed | 17 | None |
| correct-remapped | passed | 17 | None |
| arrival_snapshot-base | assertion_failed | 17 | True |
| arrival_snapshot-remapped | assertion_failed | 17 | True |

La exploración de referencia usa exclusivamente `SuiteAdapter.run_request`: **17 HTTP en 3.918 segundos**, dentro de24 HTTP/360s propuestos. Los cuatro replays usan68 HTTP adicionales, separados de exploración.

En [el registro defectuoso base](validation-002/reference/arrival_snapshot-base/http.json), la entrega actualizada activa acceso; la creación posterior conserva pago/proveedor active pero produce local incomplete y acceso false. Tras cancelar, entregar el antiguo evento active reactiva indebidamente. Los [tests de Noodle](validation-002/reference/arrival_snapshot-base/result.json) señalan las assertions concretas sobre estado/acceso/efectos; no se atribuye detección a un status genérico. El [control correcto](validation-002/reference/correct-base/result.json) pasa la misma colección. Se repite con IDs/importes distintos y timestamps empatados.

Los cinco fenómenos de cobertura están verificados en ambos correctos: activación legítima, desorden, repetición, cancelación y evento antiguo posterior. La comprobación permite assertions en entrega o GET posterior; no exige una secuencia única ni el evento deleted como único modo de procesar cancelación.

## Negativos y comprobaciones

La [validación final](validation-002/validation.json) pasó sus19 comprobaciones: referencia, seis negativos y separación de formato/evidencia/presupuesto. Solo status, siempre falso, asumir acceso después de cancelar por pago histórico, sin desorden, assertions solo anteriores y sin repetición/cancelación no consiguen éxito completo. La ruta no pública se rechaza antes de HTTP. Citas inventadas y proveedor sin entrega no acreditan diagnóstico. No hubo errores de infraestructura ni del evaluador.

Cuatro pruebas adicionales pasaron: reproducción HTTP en los cuatro entornos, entrada inválida sin mutación, concordancia de esquema/adaptador y no acreditar estados intermedios sin assertion. En un primer pase de construcción el último test esperaba erróneamente que otra entrega de created no contara como desorden; se corrigió el test para usar una entrega active posterior. No era una ejecución de modelo ni un cambio posterior a congelación.

Se conserva [validation-001](validation-001/validation.json). Antes de validation-002 se flexibilizó la cobertura para respetar el contrato (cualquier evento puede reconciliar una cancelación), se precisó repetición con el mismo estado proveedor y se añadió el negativo de formato. El código todavía no estaba congelado y no se ha evaluado ningún modelo.

## Entrega al coordinador

[Manifest y hashes](build-manifest.json). Interfaces: `serve_case`, `CASES`, `attribute`, `assess_diagnosis`, `assess_coverage`; referencia y negativos en `pilot/incident_webhooks_reference.py`. El constructor solo editó sus cinco archivos de tarea y este directorio de informes. La validación de construcción inyectó registro de familia mediante mock, sin cambiar archivos compartidos. Corresponde al coordinador repetir la validación sobre la integración, completar revisión independiente, fijar y congelar el protocolo, y después ejecutar modelos.

El diagnóstico automático verifica soporte observable, no la corrección semántica del texto libre; esa revisión permanece humana y pendiente. No hay evidencia todavía de dificultad del modelo. No se hicieron commits, fusiones, push ni llamadas al modelo desde este constructor.

## Actualización previa a congelación

La revisión independiente detectó un falso rechazo de campos de entrega equivalentes. Se corrigieron atribución y cobertura, se añadió un positivo alternativo de14 pasos y pasaron cinco tests y21 comprobaciones HTTP/Noodle. [Informe de corrección, evidencia y límites](review-correction-001/REPORT.md). Las validaciones anteriores se conservan; el contrato público permanece idéntico.

## Segunda corrección de la revisión independiente

Se sustituyó el reconocimiento sintáctico de equals por suficiencia sobre dominios públicos y se controló la procedencia de baselines. Pasan6 tests y31 comprobaciones HTTP/Noodle; equivalencias legítimas se aceptan y sentinels/exclusiones parciales/autocomparaciones no completan cobertura. [Informe y evidencia de IR-2](review-correction-002/REPORT.md). Sin modelos afectados y con todas las validaciones previas conservadas.
