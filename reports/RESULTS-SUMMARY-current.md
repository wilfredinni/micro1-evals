# Resumen actual de resultados — 31 de octubre de 2026

Modelo ejecutado: `gpt-6-astra/xhigh`. Cuatro tareas de desarrollo; las variantes
A/B/C de cada una no se cuentan como tareas independientes. Opus no se ha ejecutado.

| Cohorte separada | Intentos | Automática por intento | Humana por intento | Total por intento |
|---|---:|---:|---:|---:|
| Originales de descuentos | 3 | 8/8 | 2/2 | 10/10 |
| Calibración de descuentos | 15 | 8/8 | 2/2 | 10/10 |
| Desarrollo de idempotencia | 3 | 8/8 | 2/2 | 10/10 |
| Desarrollo de concurrencia | 3 | 8/8 | 2/2 | 10/10 |
| Desarrollo de paginación | 3 | 8/8 | Pendiente /2 | Pendiente |

Los 24 intentos anteriores cuentan con revisión no ciega de Carlos. La [revisión nueva de concurrencia](concurrency-astra-xhigh-001/RESULTS-reviewed.md) registra razones y fragmentos verificados por criterio. Se conservan respuestas, notas automáticas y paquetes pendientes originales; las decisiones se añaden en archivos separados.

Los tres intentos nuevos de paginación tienen revisión humana pendiente, también
no ciega. No heredan aprobaciones previas. Son 27 intentos de modelos conservados
en cinco cohortes, correspondientes a cuatro tareas; no 27 tareas distintas.
La [versión anterior del resumen](RESULTS-SUMMARY-before-pagination.md) queda archivada.

- [Originales de descuentos](originals-human-review-carlos.json).
- [Calibración de descuentos](calibration-astra-xhigh-001/RESULTS.md).
- [Idempotencia](idempotency-astra-xhigh-001/RESULTS.md).
- [Concurrencia: resultados revisados](concurrency-astra-xhigh-001/RESULTS-reviewed.md).
- [Concurrencia: revisión humana completada](concurrency-astra-xhigh-001-human-review/index-reviewed.html).
- [Concurrencia: validación y congelación previa](concurrency-validation-001/freeze.json).
- [Paginación: resultados y evidencia](pagination-astra-xhigh-001/RESULTS.md).
- [Paginación: revisión humana pendiente](pagination-astra-xhigh-001-human-review/index.html).
- [Paginación: validación y congelación previa](pagination-validation-001/freeze.json).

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
