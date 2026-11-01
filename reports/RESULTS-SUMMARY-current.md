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

**Diagnóstico: 42 intentos reales, todos revisados por Carlos; ninguno pendiente dentro de esa capacidad.** Cada intento conserva 8/8 automático + 2/2 humano = 10/10. Los 336 puntos automáticos y 84 puntos humanos suman 420 puntos completos; se mantienen separados los dos tipos de puntuación.

Las [nueve aprobaciones de Carlos](human-review-carlos-9.json) ya estaban registradas: contrato 1/1, atribución 1/1, humano 2/2 y total 10/10. La [verificación actual](compound-development-001/approval-verification.json) comprobó sus 18 fragmentos literales y hashes; no creó decisiones duplicadas ni extendió la aprobación a la nueva tanda.

La [tanda compuesta](compound-development-001/REPORT-reviewed.md) mantiene las seis respuestas, evidencia y puntuaciones originales. [Autorización/caché](auth-cache-astra-xhigh-001-human-review/index-reviewed.html), [idempotencia/asíncronas](idempotent-jobs-astra-xhigh-001-human-review/index-reviewed.html) y [paginación/cambios](live-pagination-astra-xhigh-001-human-review/index-reviewed.html) tienen informes completos de revisión **no ciega, aprobada por Carlos**. El [nuevo registro de seis decisiones](human-review-carlos-6.json) documenta contrato 1/1 y atribución 1/1 por intento, con razones y doce fragmentos literales verificados; los originales se conservan.

La revisión de dificultad ejecutó procedimientos públicos fijos con HTTP real y resolvió 21/21 variantes anteriores con 8/8 automático, usando 1–5 HTTP. Esas validaciones programadas no son intentos de modelos ni aprobaciones humanas. Los seis escenarios compuestos también obtuvieron 8/8 en su única repetición; no se ha demostrado una limitación frontier ni mayor dificultad estadística.

Se preservan las versiones anteriores del resumen y todos los registros históricos. La [auditoría](compound-development-001/model-audit.json) verifica 7737 archivos previos sin cambios, seis sesiones nuevas secuenciales, código congelado, aislamiento y ausencia de reintentos del coordinador. El límite de 120 segundos sigue provisional. La CLI con suscripción no informa costo monetario por ejecución; no se interpreta como costo cero.

La [verificación de esta revisión](human-review-6-verification.json) comprueba fragmentos, evidencia, hashes y sumas sin ejecutar nuevos modelos. La auditoría de generación y sus estados pendientes originales se conservan como registro de aquel momento; las decisiones humanas posteriores se añaden por separado.

## Capacidad separada: diseño de regresiones

Una tarea de desarrollo con **11 intentos**, separados por protocolo: tres v1, tres exploratorios v2 y cinco de confirmación v3. Carlos completó las once revisiones, no ciegas. Se conservan las puntuaciones automáticas originales; no se suman entre versiones ni capacidades.

| Protocolo | Intentos | Automático /8 por intento | Humano /2 por intento | Total /10 por intento | Semántica |
|---|---:|---|---|---|---|
| v1, 120 s | 3 | 8, 0, 8 | 2, 2, 2 | 10, 2, 10 | Pasa; no evaluado; pasa |
| v2, 240 s | 3 | 8, 4, 8 | 2, 2, 2 | 10, 6, 10 | Pasa; falla en corregida; pasa |
| v3, 240 s, confirmación | 5 | 8, 8, 8, 8, 8 | 2, 2, 2, 2, 2 | 10, 10, 10, 10, 10 | Cinco regresiones pasan los controles congelados |

Los seis pendientes históricos de v1/v2 fueron aprobados por Carlos: contrato 1/1 y atribución 1/1, documentados en [seis decisiones y doce fragmentos verificados](resume-regression-v1-v2-human-review-001/human-review-carlos.json). [Informe de aprobación](resume-regression-v1-v2-human-review-001/REPORT.md), [explicaciones y evidencia v1](resume-regression-astra-xhigh-001-human-review/index-reviewed.html) y [v2](resume-regression-astra-xhigh-002-human-review/index-reviewed.html). Las cinco decisiones v3 permanecen sin cambios.

**RR-A-02 v1 conserva 0/8 automático y semántica «no evaluado»**: la propuesta fue rechazada y agotó el presupuesto sin entrega aceptada ni replays. Los 2/2 humanos valoran su explicación y evidencia exploratoria conservadas; no validan ni corrigen el plan rechazado. La [auditoría de formato](resume-regression-protocol-v2-001/RR-A-02-audit.md) documenta el esquema incompleto y unos 8,1–8,3 segundos restantes tras el rechazo.

**RR-A-02 v2 conserva 4/8 y sus falsos positivos en las implementaciones corregidas**; total con revisión humana 6/10. La [auditoría posterior](resume-regression-confirmation-001/RR-A-02-v2-audit.md) confirmó las assertions que leían hijos de error:null y una omisión material de esa regla pública: no se atribuye el resultado exclusivamente al modelo. No se recalifica retrospectivamente.

V3 incorporó la regla general antes de los cinco intentos prefijados; todos obtuvieron 8/8 y después 2/2 humano, sin agotamientos ni incidencias de infraestructura. [Informe y revisión v3 conservados](resume-regression-confirmation-001/REPORT-reviewed.md). V1 tuvo un agotamiento; v2 ninguno. Las diferencias de esquema, documentación y tiempo impiden atribuir causalmente una mejora a un factor aislado. Los tiempos siguen provisionales.

Las respuestas, puntuaciones, paquetes e informes originales quedan intactos, incluidos sus estados pendientes históricos. Esta actualización solo registra las decisiones humanas y deriva los totales; no ejecuta modelos ni regresiones. Los resúmenes anteriores están archivados junto al registro de aprobación.

## Capacidad separada: generación de colecciones

La tanda nueva completó **nueve sesiones, tres por familia**, con gpt-6-astra/xhigh: **9/9 colecciones cumplen los criterios automáticos**, 18 controles correctos aprobados, 54 casos defectuosos detectados y cero falsos positivos, omisiones, agotamientos o incidencias de infraestructura. No usa la escala /8 ni cambia las regresiones v1/v2/v3.

Se conservan seis peticiones exploratorias rechazadas y cuatro propuestas de colección rechazadas por formato que el agente corrigió dentro de sus sesiones; sus resultados semánticos previos eran no evaluados. Cero reintentos del coordinador. Carlos completó las nueve revisiones humanas nuevas, no ciegas y sin puntuaciones numéricas asignadas.

Al cierre de las capacidades anteriores había **62 intentos: 62 revisados y ninguno pendiente en esas cohortes**. No se agregan puntuaciones entre capacidades.

[Informe y límites](suite-generation-development-001/REPORT-reviewed.md) · [Colecciones y evidencia para revisión](suite-generation-astra-xhigh-001-human-review/index-reviewed.html) · [Inventario de entrega](suite-generation-development-001/HACKATHON-INVENTORY-reviewed.md).

La [revisión de Carlos de las nueve colecciones](suite-generation-development-001/human-review-carlos.json) se registra como completada y no ciega a partir de «revisado por mi». Incluye fragmentos y evidencia verificados; no asigna notas numéricas ni modifica las métricas automáticas originales.

## Capacidad separada: regresiones de incidentes reales

La tanda de tres adaptaciones locales completó **9 intentos independientes** de gpt-6-astra/xhigh. 9/9 entregas aceptadas y 9/9 con soporte diagnóstico automático; 7/9 regresiones cumplen todos los controles congelados. 18 controles correctos aprobados, 14 ejecuciones defectuosas con detección acreditada y 0 falsos positivos.

Las **9 revisiones humanas están pendientes**, sin puntuación ni aprobaciones inferidas. Total actual: **71 intentos, 62 revisados y 9 pendientes**. No se mezclan con /8, /2 ni las regresiones v1/v2/v3.

RI-A-02 y RI-A-03 demostraron el incumplimiento antes de fallar capturas posteriores al reutilizar una solicitud ya fusionada. El veto global congelado deja su detección automática no evaluada; no significa ausencia de evidencia. Esta limitación de transparencia se documenta sin recalificación ni conclusión de límite frontier.

[Informe, resultados y límites](real-incidents-development-001/REPORT.md) · [Tabla y paquetes completos](real-incidents-astra-xhigh-001-human-review/INCIDENT-RESULTS.md) · [Revisión humana](real-incidents-astra-xhigh-001-human-review/index.html). Las fuentes son incidentes de Cashier/Stripe, GitLab y MinIO; se ejecutaron adaptaciones controladas, no esos productos. Contratos, datos, defectos y rúbricas se congelaron antes de la primera sesión.
