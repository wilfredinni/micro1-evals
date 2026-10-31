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
| Tres casos compuestos, defectuoso y control | 6 | 8/8 cada uno | Carlos, no ciega: 2/2 | 10/10 cada uno |

**42 intentos reales, todos revisados por Carlos; ninguno pendiente.** Cada intento conserva 8/8 automático + 2/2 humano = 10/10. Los 336 puntos automáticos y 84 puntos humanos suman 420 puntos completos; se mantienen separados los dos tipos de puntuación.

Las [nueve aprobaciones de Carlos](human-review-carlos-9.json) ya estaban registradas: contrato 1/1, atribución 1/1, humano 2/2 y total 10/10. La [verificación actual](compound-development-001/approval-verification.json) comprobó sus 18 fragmentos literales y hashes; no creó decisiones duplicadas ni extendió la aprobación a la nueva tanda.

La [tanda compuesta](compound-development-001/REPORT-reviewed.md) mantiene las seis respuestas, evidencia y puntuaciones originales. [Autorización/caché](auth-cache-astra-xhigh-001-human-review/index-reviewed.html), [idempotencia/asíncronas](idempotent-jobs-astra-xhigh-001-human-review/index-reviewed.html) y [paginación/cambios](live-pagination-astra-xhigh-001-human-review/index-reviewed.html) tienen informes completos de revisión **no ciega, aprobada por Carlos**. El [nuevo registro de seis decisiones](human-review-carlos-6.json) documenta contrato 1/1 y atribución 1/1 por intento, con razones y doce fragmentos literales verificados; los originales se conservan.

La revisión de dificultad ejecutó procedimientos públicos fijos con HTTP real y resolvió 21/21 variantes anteriores con 8/8 automático, usando 1–5 HTTP. Esas validaciones programadas no son intentos de modelos ni aprobaciones humanas. Los seis escenarios compuestos también obtuvieron 8/8 en su única repetición; no se ha demostrado una limitación frontier ni mayor dificultad estadística.

Se preservan las versiones anteriores del resumen y todos los registros históricos. La [auditoría](compound-development-001/model-audit.json) verifica 7737 archivos previos sin cambios, seis sesiones nuevas secuenciales, código congelado, aislamiento y ausencia de reintentos del coordinador. El límite de 120 segundos sigue provisional. La CLI con suscripción no informa costo monetario por ejecución; no se interpreta como costo cero.

La [verificación de esta revisión](human-review-6-verification.json) comprueba fragmentos, evidencia, hashes y sumas sin ejecutar nuevos modelos. La auditoría de generación y sus estados pendientes originales se conservan como registro de aquel momento; las decisiones humanas posteriores se añaden por separado.
