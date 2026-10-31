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

Se añadieron **tres intentos de una única tarea de desarrollo**, inspirada en un incidente de reanudación de importaciones. Al cierre de v1 había **45 intentos: 42 aprobados de diagnóstico y 3 con revisión humana pendiente**. Las puntuaciones de ambas capacidades no se suman.

| Intento | Automático /8 | HTTP exploración | Segundos agente | Terminación | Humano /2 |
|---|---:|---:|---:|---|---|
| RR-A-01 | 8 | 9 | 106.964 | completed | Pendiente |
| RR-A-02 | 0 | 10 | 120.005 | budget_exhausted | Pendiente |
| RR-A-03 | 8 | 9 | 106.345 | completed | Pendiente |

RR-A-01 y RR-A-03 entregaron regresiones aceptadas que detectaron la implementación defectuosa y pasaron la corregida con ambos juegos de datos. Detectaron también los tres controles de cobertura/duplicación. RR-A-02 presentó assertions como cadenas JSON, recibió un rechazo y agotó el tiempo sin entrega aceptada: su 0/8 original se conserva; no es un fallo semántico demostrado ni se excluye como infraestructura. RR-A-03 corrigió ese mismo formato durante su propio turno.

El esquema de herramienta no declara el tipo de cada elemento de assertions; contrato y validador sí exigen objetos. La contribución de esa imprecisión al error no está demostrada. Los límites siguen provisionales. [Informe y límites](resume-regression-development-001/REPORT.md), [auditoría](resume-regression-development-001/model-audit.json) y [revisión humana completa, incluidas propuestas rechazadas](resume-regression-astra-xhigh-001-human-review/index-with-rejected.html).

Las seis aprobaciones compuestas ya estaban registradas; se verificaron sus doce fragmentos y no se crearon decisiones duplicadas. La nueva revisión no ciega sigue pendiente, con contrato /1 y atribución /1 sin asignar.

## Protocolo v2 de la misma tarea de regresiones

**48 intentos en total: 42 de diagnóstico aprobados y 6 de regresiones pendientes de revisión humana.** La tanda v1 conserva 8/0/8; su segundo plan no fue ejecutado: resultado semántico **no evaluado**.

| Protocolo | Entregas aceptadas | Resultado semántico por repetición | Agotamientos | Automático /8 | Humano |
|---|---:|---|---:|---|---|
| v1, 120 s |2/3|Pasa; no evaluado; pasa|1|8,0,8|Tres pendientes /2|
| v2, 240 s |3/3|Pasa; falla en corregida; pasa|0|8,4,8|Tres pendientes /2|

La [auditoría original](resume-regression-protocol-v2-001/RR-A-02-audit.md) identifica un esquema incompleto y unos 8,1–8,3 s disponibles tras el rechazo. El formato se corrigió y se validó antes de congelar v2. El segundo plan de v2 sí se ejecutó, pero sus assertions leían hijos de error cuando error era null; también falló en ambas implementaciones corregidas. Ese comportamiento se confirmó con la herramienta pública, sin modelos.

[Informe v2 y comparación](resume-regression-protocol-v2-001/REPORT.md) · [Revisión humana v2 pendiente](resume-regression-astra-xhigh-002-human-review/index.html). La nueva versión cambió esquema/ejemplo/feedback y tiempo a la vez: **no permite atribuir una mejora causal a cada factor por separado**. Las tres sesiones terminaron antes de 120 s, pero esa observación tampoco aísla el efecto del presupuesto declarado. No se combinan puntuaciones entre capacidades o versiones del protocolo.

## Confirmación de la tarea de regresiones: protocolo v3

**53 intentos totales: 47 revisados (42 de diagnóstico y cinco de confirmación v3) y seis revisiones históricas de regresiones pendientes.** V1 conserva 8/0/8 y v2 conserva 8/4/8. El segundo intento v1 sigue semánticamente no evaluado.

La auditoría reprodujo los ocho falsos positivos de RR-A-02 v2 en cada corregida, pero identificó una **omisión material de la regla pública de rutas ausentes/null**. El comportamiento era observable, pero no estaba definido inequívocamente. Se conserva el resultado histórico y se limita su interpretación; no se atribuye exclusivamente al modelo.

Se preparó y congeló v3 con esa regla general, sin cambiar esquema, enunciado, ejecución ni rúbrica. Los cinco intentos fijados previamente completaron la tanda: **8, 8, 8, 8, 8 /8**, con 0 agotamientos y 0 incidencias de infraestructura. Se mantienen separados de los tres exploratorios v2.

[Informe de cierre](resume-regression-confirmation-001/REPORT-reviewed.md) · [Auditoría exacta de RR-A-02 v2](resume-regression-confirmation-001/RR-A-02-v2-audit.md) · [Cinco revisiones humanas aprobadas por Carlos](resume-regression-astra-xhigh-003-confirmation-human-review/index-reviewed.html). La comparación no es una réplica exacta ni una estimación causal del efecto de la aclaración.

## Aprobación humana de la confirmación v3

Carlos aprobó los cinco intentos RR-A-01 a RR-A-05 en revisión **no ciega**: contrato 1/1, atribución 1/1, humano 2/2, automático original 8/8 y total 10/10 por intento. El [registro](resume-regression-confirmation-001/human-review-carlos.json) contiene razones y diez fragmentos literales verificados. Las seis revisiones v1/v2 siguen pendientes y sus puntuaciones originales se conservan. No se ejecutaron modelos ni se recalcularon puntuaciones automáticas.

## Capacidad separada: generación de colecciones

La tanda nueva completó **nueve sesiones, tres por familia**, con gpt-6-astra/xhigh: **9/9 colecciones cumplen los criterios automáticos**, 18 controles correctos aprobados, 54 casos defectuosos detectados y cero falsos positivos, omisiones, agotamientos o incidencias de infraestructura. No usa la escala /8 ni cambia las regresiones v1/v2/v3.

Se conservan seis peticiones exploratorias rechazadas y cuatro propuestas de colección rechazadas por formato que el agente corrigió dentro de sus sesiones; sus resultados semánticos previos eran no evaluados. Cero reintentos del coordinador. Carlos completó las nueve revisiones humanas nuevas, no ciegas y sin puntuaciones numéricas asignadas.

El total actual es **62 intentos: 56 revisados y seis pendientes** (los seis históricos de regresiones v1/v2). No se agregan puntuaciones entre capacidades.

[Informe y límites](suite-generation-development-001/REPORT-reviewed.md) · [Colecciones y evidencia para revisión](suite-generation-astra-xhigh-001-human-review/index-reviewed.html) · [Inventario de entrega](suite-generation-development-001/HACKATHON-INVENTORY-reviewed.md).

La [revisión de Carlos de las nueve colecciones](suite-generation-development-001/human-review-carlos.json) se registra como completada y no ciega a partir de «revisado por mi». Incluye fragmentos y evidencia verificados; no asigna notas numéricas ni modifica las métricas automáticas originales.
