# Resumen actual de resultados — 31 de octubre de 2026

Modelo ejecutado: `gpt-6-astra/xhigh`. Tres tareas de desarrollo; las variantes
A/B/C de cada una no se cuentan como tareas independientes. Opus no se ha ejecutado.

| Cohorte separada | Intentos | Automática por intento | Humana por intento | Total por intento |
|---|---:|---:|---:|---:|
| Originales de descuentos | 3 | 8/8 | 2/2 | 10/10 |
| Calibración de descuentos | 15 | 8/8 | 2/2 | 10/10 |
| Desarrollo de idempotencia | 3 | 8/8 | 2/2 | 10/10 |
| Desarrollo de concurrencia | 3 | 8/8 | Pendiente /2 | Pendiente |

Los 21 intentos anteriores conservan la revisión de Carlos, no ciega. Los tres
de concurrencia requieren una revisión nueva, también identificada como no ciega;
no heredan su aprobación. Se mantienen las respuestas y puntuaciones originales,
y este archivo añade el estado actual sin reemplazar el [resumen histórico revisado](RESULTS-SUMMARY.md).

- [Originales de descuentos](originals-human-review-carlos.json).
- [Calibración de descuentos](calibration-astra-xhigh-001/RESULTS.md).
- [Idempotencia](idempotency-astra-xhigh-001/RESULTS.md).
- [Concurrencia: resultados y estados finales](concurrency-astra-xhigh-001/RESULTS.md).
- [Concurrencia: explicaciones y evidencia para revisión humana](concurrency-astra-xhigh-001-human-review/index.html).
- [Concurrencia: validación y congelación previa](concurrency-validation-001/freeze.json).

En idempotencia A/B permanecen duplicados pendientes de reconciliación. En
concurrencia B permanece la ciudad sobrescrita: detener escrituras y documentar
la reconciliación es la acción exigida. Las puntuaciones no implican que esos
efectos se hayan revertido.

Las respuestas programadas de validación no son intentos de modelos. Los
120 segundos siguen siendo provisionales. No se ha validado la dificultad
del conjunto final ni demostrado una limitación de modelos frontier.
