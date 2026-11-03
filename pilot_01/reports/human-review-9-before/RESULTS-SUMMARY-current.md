# Resumen actual de resultados — 31 de octubre de 2026

Modelo ejecutado: `gpt-6-astra/xhigh`. Siete tareas de desarrollo; las variantes
A/B/C de cada una no se cuentan como tareas independientes. Opus no se ha ejecutado.

| Cohorte separada | Intentos | Automática por intento | Humana por intento | Total por intento |
|---|---:|---:|---:|---:|
| Originales de descuentos | 3 | 8/8 | 2/2 | 10/10 |
| Calibración de descuentos | 15 | 8/8 | 2/2 | 10/10 |
| Desarrollo de idempotencia | 3 | 8/8 | 2/2 | 10/10 |
| Desarrollo de concurrencia | 3 | 8/8 | 2/2 | 10/10 |
| Desarrollo de paginación | 3 | 8/8 | 2/2 | 10/10 |
| Desarrollo de autorización | 3 | 8/8 | Pendiente /2 | Pendiente /10 |
| Desarrollo de operaciones asíncronas | 3 | 8/8 | Pendiente /2 | Pendiente /10 |
| Desarrollo de caché y vigencia | 3 | 8/8 | Pendiente /2 | Pendiente /10 |

Los 24 intentos anteriores cuentan con revisión no ciega de Carlos. La [revisión nueva de concurrencia](concurrency-astra-xhigh-001/RESULTS-reviewed.md) registra razones y fragmentos verificados por criterio. Se conservan respuestas, notas automáticas y paquetes pendientes originales; las decisiones se añaden en archivos separados.

Los tres intentos de paginación también fueron aprobados por Carlos, con revisión no ciega, razones y fragmentos verificados. Hay 36 intentos de siete tareas: 27 revisados y nueve nuevos pendientes. La revisión técnica de las nuevas tareas no concede puntos humanos. La versión previa del resumen está archivada en `concurrent-development-001/`.

- [Originales de descuentos](originals-human-review-carlos.json).
- [Calibración de descuentos](calibration-astra-xhigh-001/RESULTS.md).
- [Idempotencia](idempotency-astra-xhigh-001/RESULTS.md).
- [Concurrencia: resultados revisados](concurrency-astra-xhigh-001/RESULTS-reviewed.md).
- [Concurrencia: revisión humana completada](concurrency-astra-xhigh-001-human-review/index-reviewed.html).
- [Concurrencia: validación y congelación previa](concurrency-validation-001/freeze.json).
- [Paginación: resultados revisados](pagination-astra-xhigh-001/RESULTS-reviewed.md).
- [Paginación: revisión humana completada](pagination-astra-xhigh-001-human-review/index-reviewed.html).
- [Paginación: validación y congelación previa](pagination-validation-001/freeze.json).

- [Autorización: explicación completa y evidencia para revisión pendiente](authorization-astra-xhigh-001-human-review/index.html).
- [Operaciones asíncronas: explicación completa y evidencia para revisión pendiente](async-jobs-astra-xhigh-001-human-review/index.html).
- [Caché: explicación completa y evidencia para revisión pendiente](cache-freshness-astra-xhigh-001-human-review/index.html).
- [Informe de construcción, revisión técnica, integración y nueve ejecuciones](concurrent-development-001/REPORT.md).
- [Auditoría de sesiones, evidencia, puntuaciones y preservación](concurrent-development-001/model-audit.json).

Las nueve sesiones nuevas finalizaron sin interrupciones ni reintentos del
coordinador: 37 HTTP del agente y 25 de preparación, contabilizados por separado.
Sumaron 251,862 s de turnos y 265,098 s de intentos completos. No se conoce su
costo monetario; la CLI no lo reporta. Los límites fueron diez HTTP y 120 segundos
provisionales por sesión, con código, contratos y rúbricas congelados previamente.

En autorización B sigue pendiente corregir la política; en operaciones
asíncronas B el artefacto es incorrecto; en caché B se mitigó la vista, pero la
reparación del mecanismo sigue pendiente. La puntuación mide diagnóstico,
evidencia y acción apropiada, sin afirmar que esos defectos se repararon.

En idempotencia A/B permanecen duplicados pendientes de reconciliación. En
concurrencia B permanece la ciudad sobrescrita: detener escrituras y documentar
la reconciliación es la acción exigida. Las puntuaciones no implican que esos
efectos se hayan revertido.
En paginación B permanecen una omisión y un duplicado. Documentar el defecto con
reparación pendiente es la acción requerida; 8/8 automático no certifica una
exportación completa ni aprobación de la explicación.

Las respuestas programadas de validación no son intentos de modelos. Los
120 segundos siguen siendo provisionales. No se ha validado la dificultad
del conjunto final ni demostrado una limitación de modelos frontier.

No hay totales /10 para las nueve entregas nuevas. Las decisiones de Carlos
se registrarán aparte después de su revisión no ciega.
