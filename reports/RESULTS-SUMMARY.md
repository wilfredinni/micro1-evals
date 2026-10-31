# Resumen de resultados revisados

Modelo: gpt-6-astra/xhigh. Revisor: Carlos; revisión no ciega.

| Cohorte separada | Intentos | Automática por intento | Humana por intento | Total por intento |
|---|---:|---:|---:|---:|
| Originales de descuentos | 3 | 8/8 | 2/2 | 10/10 |
| Calibración de descuentos | 15 | 8/8 | 2/2 | 10/10 |
| Desarrollo de idempotencia | 3 | 8/8 | 2/2 | 10/10 |

21 intentos revisados de dos tareas de desarrollo. No quedan revisiones humanas pendientes de estos intentos de modelos. Las respuestas programadas de validación no se cuentan como intentos de modelos.

[Registro de la revisión de los 18 intentos](human-review-carlos-18.json).
[Descuentos](calibration-astra-xhigh-001/RESULTS.md) · [Idempotencia](idempotency-astra-xhigh-001/RESULTS.md) · [Originales separados](originals-human-review-carlos.json).

Los 10/10 de idempotencia no significan que se borraran los duplicados: en A y B permanecen pendientes de reconciliación.
La próxima tarea de concurrencia está únicamente especificada, sin implementar ni ejecutar modelos.
No se ha validado la dificultad de un conjunto final ni demostrado una limitación de modelos frontier.
