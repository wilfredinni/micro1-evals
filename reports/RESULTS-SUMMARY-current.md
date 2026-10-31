# Resumen actual de resultados de desarrollo

Hay **siete familias existentes y tres casos compuestos dentro de ellas**. Las variantes no se cuentan como tareas independientes. No es un conjunto final reservado.

| Cohorte | Intentos reales | Automático | Humano | Total completo |
|---|---:|---|---|---|
| Descuentos originales | 3 | 8/8 cada uno | Carlos, no ciega: 2/2 | 10/10 cada uno |
| Calibración de descuentos | 15 | 8/8 cada uno | Carlos, no ciega: 2/2 | 10/10 cada uno |
| Idempotencia | 3 | 8/8 cada uno | Carlos, no ciega: 2/2 | 10/10 cada uno |
| Concurrencia | 3 | 8/8 cada uno | Carlos, no ciega: 2/2 | 10/10 cada uno |
| Paginación | 3 | 8/8 cada uno | Carlos, no ciega: 2/2 | 10/10 cada uno |
| Autorización, operaciones asíncronas y caché | 9 | 8/8 cada uno | Carlos, no ciega: 2/2 | 10/10 cada uno |
| Tres casos compuestos, defectuoso y control | 6 | 8/8 cada uno | Pendiente /2 | Pendiente /10 |

**42 intentos reales: 36 revisados y seis pendientes.** Los 336 puntos automáticos se mantienen separados de los 72 puntos humanos aprobados. No se publica total completo para los 42 mientras falte revisión.

Las [nueve aprobaciones de Carlos](human-review-carlos-9.json) ya estaban registradas: contrato 1/1, atribución 1/1, humano 2/2 y total 10/10. La [verificación actual](compound-development-001/approval-verification.json) comprobó sus 18 fragmentos literales y hashes; no creó decisiones duplicadas ni extendió la aprobación a la nueva tanda.

La [tanda compuesta](compound-development-001/REPORT.md) mantiene las seis respuestas, evidencia y puntuaciones originales. [Autorización/caché](auth-cache-astra-xhigh-001-human-review/index.html), [idempotencia/asíncronas](idempotent-jobs-astra-xhigh-001-human-review/index.html) y [paginación/cambios](live-pagination-astra-xhigh-001-human-review/index.html) tienen informes completos para revisión **no ciega, todavía pendiente**.

La revisión de dificultad ejecutó procedimientos públicos fijos con HTTP real y resolvió 21/21 variantes anteriores con 8/8 automático, usando 1–5 HTTP. Esas validaciones programadas no son intentos de modelos ni aprobaciones humanas. Los seis escenarios compuestos también obtuvieron 8/8 en su única repetición; no se ha demostrado una limitación frontier ni mayor dificultad estadística.

Se preservan las versiones anteriores del resumen y todos los registros históricos. La [auditoría](compound-development-001/model-audit.json) verifica 7737 archivos previos sin cambios, seis sesiones nuevas secuenciales, código congelado, aislamiento y ausencia de reintentos del coordinador. El límite de 120 segundos sigue provisional. La CLI con suscripción no informa costo monetario por ejecución; no se interpreta como costo cero.
