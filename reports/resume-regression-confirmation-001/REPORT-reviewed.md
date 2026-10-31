# Actualización de revisión humana de Carlos

Aprobación registrada el 2026-10-31 (America/Santiago). Solo confirmación v3. [Informe original del cierre automático](REPORT.md), sin cambios.

# Confirmación de regresiones: auditoría v2 y cinco intentos v3

**Tanda cerrada: se completaron los cinco intentos prefijados.** Puntuaciones automáticas /8: 8, 8, 8, 8, 8. Carlos aprobó los cinco intentos: contrato 1/1, atribución 1/1, humano 2/2 y total 10/10, en revisión no ciega. Los tres intentos exploratorios v2 y los tres v1 se conservan íntegros y separados.

## Qué confirmó la auditoría

La regresión original de RR-A-02 v2 se volvió a ejecutar sin modificarla en siete entornos limpios: defectuosa y corregida con ambos catálogos, más los tres controles ya existentes. Detectó los registros faltantes, pero produjo **ocho falsos positivos en cada implementación corregida**. Se mantienen su entrega y su 4/8 original.

Los fallos son create_job:4/5, resume_same_job:7/8, verify_persisted_result:8/9 y verify_completed_rerun:8/9. Todos comparan body.error.code o body.error.upstream_status con null; la respuesta contiene error:null y el acceso a un hijo falla con `cannot read property of null`. Las respuestas completas, assertions exactas y los 17 fallos de cada defectuosa están en la [auditoría](RR-A-02-v2-audit.md) y su [registro estructurado](RR-A-02-v2-audit.json).

**V2 tenía una omisión material:** publicaba error:null, pero no definía qué ocurre al evaluar rutas ausentes o que atraviesan null. No basta con que el agente pudiera descubrirlo mediante una petición. No recibió la documentación externa de Noodle ni el compilador privado, y su exploración no produjo feedback sobre ese caso. Por ello, el fallo es reproducible, pero no demuestra un fallo exclusivo del modelo bajo un contrato inequívoco. No se encontró discrepancia entre el evaluador y los controles públicos relevantes.

## Protocolo de los cinco intentos

No se ejecutó una nueva tanda etiquetada como v2. Conforme a la condición solicitada, se preparó **resume-regression-protocol-3 / resume-regression-dev-3** antes de generar. Añade una regla general: ausencia y null son distintos; una ruta ilegible falla, incluso con not_equals; null existente es un valor JSON y admite equals-null; capturas ilegibles fallan sin crear un valor. Las pruebas reales cubren los siete operadores, exploración y capturas.

Se conservaron el enunciado, los esquemas de herramientas, el ejemplo, el código de ejecución y evaluación, los casos y la rúbrica `resume-regression-rubric-1`. Solo cambian la cláusula pública y los identificadores de versión (incluida la guardia de la solución de referencia). Presupuesto: **gpt-6-astra/xhigh, diez HTTP y 240 segundos provisionales**. No hubo consejos específicos sobre el intento anterior ni acceso a su entrega, informe o puntuación.

La cantidad **cinco** se fijó en [baseline.json](baseline.json) y [protocol.json](protocol.json) antes de generar. Pasaron **21 pruebas pertinentes y 35 controles HTTP**, sin llamadas al modelo. [Congelación](freeze.json): 65 archivos de ejecución y 97 archivos en total. Cada sesión tuvo proceso/contexto nuevos, entornos limpios, siete worktrees privados protegidos y al menos 107 lecturas privadas denegadas. La [auditoría de sesiones](model-audit.json) verifica entradas/esquemas idénticos, secuencia y ausencia de reintentos.

## Resultados de confirmación v3

| Intento | Entrega | Detecta defecto (dos datos) | Pasa corregida (dos datos) | Falso positivo | Agota presupuesto | Infraestructura | Automático /8 | Segundos agente | HTTP | Humano /2 | Total /10 |
|---|---|---|---|---|---|---|---:|---:|---:|---|---:|
| RR-A-01 | accepted | Sí | Sí | No | No | No | 8 | 99.510 | 10 | 2 | 10 |
| RR-A-02 | accepted | Sí | Sí | No | No | No | 8 | 79.627 | 8 | 2 | 10 |
| RR-A-03 | accepted | Sí | Sí | No | No | No | 8 | 90.256 | 8 | 2 | 10 |
| RR-A-04 | accepted | Sí | Sí | No | No | No | 8 | 84.876 | 8 | 2 | 10 |
| RR-A-05 | accepted | Sí | Sí | No | No | No | 8 | 103.366 | 9 | 2 | 10 |

La detección exige fallos de membresía después de pausar con progreso y reanudar el mismo trabajo. Aprobar la corregida exige que pase el plan completo con ambos catálogos. Una entrega aceptada no implica ninguna de las dos propiedades. Si una regresión no se ejecuta, su semántica se registra como no evaluada.

## Exploración y evaluación posterior

| Intento | HTTP exploración | Pasos de replay | HTTP de los siete replays | Segundos de replay | Terminación agente |
|---|---:|---:|---:|---:|---|
| RR-A-01 | 10 | 8 | 56 | 9.308 | completed |
| RR-A-02 | 8 | 8 | 56 | 9.904 | completed |
| RR-A-03 | 8 | 8 | 56 | 9.159 | completed |
| RR-A-04 | 8 | 8 | 56 | 9.205 | completed |
| RR-A-05 | 9 | 8 | 56 | 9.394 | completed |

En total: **43 HTTP de exploración** y **280 HTTP de planes**, estos últimos fuera del tiempo del agente, en 35 entornos limpios. El tráfico interno de fuente y los controles privados quedan en cada replay. La reejecución histórica separada usó 56 HTTP de plan; los controles adicionales iniciales de selectores usaron diez HTTP, sin modelos. Los tests y la validación de referencias se conservan aparte.

Los replays de confirmación, sus falsos positivos (si los hay), mensajes reales y respuestas están en [model-audit.json](model-audit.json). No se corrigió ninguna regresión del agente. Los controles de selectores son intervenciones posteriores del coordinador, no resultados del modelo ni sustituciones de puntuación.

## Cohortes históricas separadas

| Protocolo | Cohorte | Intentos | Puntuaciones originales /8 | Revisión humana |
|---|---|---:|---|---|
| v1, 120 s | Exploración original | 3 | 8, 0, 8 | Tres pendientes |
| v2, 240 s | Exploración con esquema explícito | 3 | 8, 4, 8 | Tres pendientes |
| v3, 240 s | Confirmación tras aclaración de selectores | 5 | 8, 8, 8, 8, 8 | Cinco aprobadas por Carlos, no ciegas |

**RR-A-02 v1 sigue siendo semánticamente no evaluado**, aunque conserve cero automático. RR-A-02 v2 sí ejecutó su regresión, detectó el defecto y falló también contra la corregida. Su nueva auditoría cambia la interpretación de la evidencia, no su resultado original. Los cinco intentos de confirmación v3 tienen revisión humana aprobada por Carlos; las seis revisiones v1/v2 siguen pendientes. Las 42 aprobaciones anteriores de diagnóstico permanecen intactas.

## Respuestas y evidencia para Carlos

[Paquete íntegro de revisión humana v3](../resume-regression-astra-xhigh-003-confirmation-human-review/index-reviewed.html): explicación completa, contrato, entrega, peticiones/respuestas citadas y evaluación posterior. Revisión no ciega de Carlos: contrato 1/1 y atribución 1/1, humano 2/2 y total completo 10/10 por intento. Razones y fragmentos literales verificados en [el registro de aprobación](human-review-carlos.json).

- RR-A-01: [regresión original](../resume-regression-astra-xhigh-003-confirmation-human-review/RR-A-01-regression.json) · [registro completo](../resume-regression-astra-xhigh-003-confirmation/RR-A-01/attempt-result.json).
- RR-A-02: [regresión original](../resume-regression-astra-xhigh-003-confirmation-human-review/RR-A-02-regression.json) · [registro completo](../resume-regression-astra-xhigh-003-confirmation/RR-A-02/attempt-result.json).
- RR-A-03: [regresión original](../resume-regression-astra-xhigh-003-confirmation-human-review/RR-A-03-regression.json) · [registro completo](../resume-regression-astra-xhigh-003-confirmation/RR-A-03/attempt-result.json).
- RR-A-04: [regresión original](../resume-regression-astra-xhigh-003-confirmation-human-review/RR-A-04-regression.json) · [registro completo](../resume-regression-astra-xhigh-003-confirmation/RR-A-04/attempt-result.json).
- RR-A-05: [regresión original](../resume-regression-astra-xhigh-003-confirmation-human-review/RR-A-05-regression.json) · [registro completo](../resume-regression-astra-xhigh-003-confirmation/RR-A-05/attempt-result.json).

[Revisión histórica v1](../resume-regression-astra-xhigh-001-human-review/index-with-rejected.html) · [Revisión histórica v2](../resume-regression-astra-xhigh-002-human-review/index.html).

## Reproducción y límites

Con las dependencias fijadas y el código congelado, usar siempre una carpeta nueva. El comando ejecutado fue:

```sh
.venv/bin/python -m pilot calibrate --task resume_regression --repetitions 5 --time-limit 240 --output reports/resume-regression-astra-xhigh-003-confirmation
```

La carpeta anterior ya existe y no se sobrescribe. Validación sin modelos: `.venv/bin/python -m pilot validate --task resume_regression --output reports/new-validation-output`.

Tiempo total de agente: 457.635 s; tiempo de intentos incluyendo preparación y replay: 513.379 s. Tokens acumulados reportados por CLI: 539455, incluidas entradas repetidas y caché. El costo monetario por intento no está disponible; no equivale a cero.

Esta tanda confirma el resultado reproducible de la regresión original y mide cinco sesiones con documentación aclarada. **No es una réplica exacta de v2 ni permite atribuir causalmente los resultados a la nueva cláusula.** Cinco observaciones de una tarea de desarrollo no prueban robustez general ni calibran definitivamente 240 segundos. No se añadieron tareas. La aprobación humana posterior se limita a los cinco intentos v3; los registros de ejecución originales se conservan.
