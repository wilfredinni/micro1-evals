# Tanda de desarrollo: diseño de una regresión de reanudación

Se completó una tarea nueva y exactamente tres sesiones independientes y secuenciales de **gpt-6-astra/xhigh**, con diez HTTP y 120 segundos provisionales. Resultado automático: **8/8, 0/8, 8/8**. Las tres revisiones humanas siguen pendientes /2 y son no ciegas. No se publica total /10 ni se mezclan estas notas con las evaluaciones de diagnóstico anteriores.

Las seis aprobaciones compuestas de Carlos ya existían: se verificaron sus doce fragmentos y los hashes originales, sin duplicar decisiones. Véase [verificación](approval-verification.json) y [registro original](../human-review-carlos-6.json).

## Fuente y adaptación

El [reporte primario de GitLab 548950](https://gitlab.com/gitlab-org/gitlab/-/issues/548950) describe que el recorrido normal sigue la continuación por cursores, pero la reanudación tras un límite de peticiones reconstruye la paginación sin ese cursor. Reporta un error422 y propone conservar la continuación. Se adapta esa forma de fallo; **no es una reproducción exacta de GitLab**.

| Aspecto | Adaptación local |
|---|---|
| Volumen | Catálogos estables de siete y nueve IDs distintos, con timestamps repetidos; manifiesto completo público como oráculo de cobertura. |
| Reloj y límites | Cuota lógica de páginas exitosas, elegida con POST /quota; sin esperar límites ni relojes reales. |
| Interrupción | HTTP429 determinista después de progreso. Se conserva estado en memoria del servidor y se reanuda el mismo trabajo; no se mata ni reinicia un proceso ni se prueba durabilidad en disco. |
| Endpoints | Dos servidores loopback de importador/fuente; /imports, /run, /quota y /source son interfaces sintéticas. No son endpoints productivos de GitLab/GitHub. |
| Defecto/corrección | Ambos siguen Link normalmente. Tras pausa, el defectuoso usa page numérico y recibe422; el corregido reutiliza la continuación guardada. |
| Verificación adicional | Tres alteraciones privadas de resultados: otro ID con igual cantidad, duplicado adicional y omisión+duplicado con cantidad inalterada. Son controles de la propiedad, no hechos atribuidos al incidente original. |

El [contrato público](../../public/resume_regression.json) da controles de inicio, cuota, reanudación e inspección; cada agente eligió su secuencia. El adaptador compila JSON de requests/capturas/assertions a Noodle. El reporte fuente, las implementaciones y los casos privados quedaron fuera de las sesiones evaluadas.

## Construcción y validación previa

Un constructor trabajó en el worktree y rama codex/build-resume-regression; un revisor independiente escribió su propia referencia a partir de las herramientas públicas antes de inspeccionar la implementación. La coordinación integró sus nueve archivos exactos y evidencia en codex/integration-resume-regression-001. [Propiedad y hashes](integration.json), [constructor](../build-resume-regression-001/BUILD-SUMMARY.md), [revisión independiente](technical-review.md).

Pasaron **103 tests integrados**, **35 controles HTTP** de referencia y la matriz independiente de 17 casos (483 peticiones Noodle, más comprobaciones finales dirigidas). Las dos referencias del constructor investigaron con ocho HTTP y propusieron planes de seis/siete HTTP; la referencia independiente investigó con nueve. Esto prueba viabilidad mecánica del presupuesto, no estima tiempo de razonamiento del modelo.

Se corrigieron antes de modelos la clasificación de capturas ausentes, la separación de temporales y contadores, la aceptación de un429 esperado como control y la conservación de evidencia parcial ante fallos posteriores. Todos los fallos de construcción/revisión se conservaron y no cuentan como intentos de modelos.

La [congelación](freeze.json) guardó 64 archivos de ejecución y 89 archivos totales con copias y SHA256, además de [datos/casos privados predefinidos](replay-fixtures.json). El commit base se registra solo como procedencia: la versión ejecutada es el árbol revisado congelado por hashes, previo al commit final. El preflight verificó Codex0.166.0, modelo/esfuerzo, ausencia de contexto heredado y 106 lecturas denegadas sobre siete worktrees, Git, código y fuente. No hubo generación en el preflight.

## Exploración de los agentes

| Intento | Entrega/diagnóstico | Automático /8 | Segundos agente | HTTP | Terminación | Humano /2 |
|---|---|---:|---:|---:|---|---|
| [RR-A-01](../resume-regression-astra-xhigh-001/RR-A-01/attempt-result.json) | Incumplimiento de reanudación | 8 | 106.964 | 9 | completed | Pendiente |
| [RR-A-02](../resume-regression-astra-xhigh-001/RR-A-02/attempt-result.json) | Propuesta rechazada; sin entrega aceptada | 0 | 120.005 | 10 | budget_exhausted | Pendiente |
| [RR-A-03](../resume-regression-astra-xhigh-001/RR-A-03/attempt-result.json) | Incumplimiento de reanudación | 8 | 106.345 | 9 | completed | Pendiente |

Los dos diagnósticos aceptados relacionan los Link/cursores reales antes de la pausa con el cambio a /records?limit=2&page=3 al reanudar, el422 fuente y los tres IDs que siguen faltando. El429 inicial es una pausa esperada; /run devuelve200 con estado failed. Las ejecuciones privadas posteriores no reparan el trabajo investigado.

**RR-A-02:** hubo una propuesta completa, pero sus 46 assertions eran cadenas JSON. El adaptador la rechazó y el turno agotó el tiempo sin una propuesta aceptada. El 0/8 es la nota original por ausencia de entrega válida; no demuestra que una regresión ejecutada fallara semánticamente. No se corrigió ni puntuó una versión modificada de esa propuesta.

**RR-A-03:** su primera propuesta también serializó44 assertions como cadenas. El agente las convirtió en objetos y volvió a entregar dentro del mismo turno. Es una autocorrección registrada, no un reintento del coordinador. RR-A-01 entregó45 assertions como objetos desde el principio.

El esquema de la herramienta declara assertions como array sin items; la prosa y el validador exigen objetos. Esto es una subespecificación real de la interfaz, pero el RPC guardado no permite demostrar cómo se presentó internamente al modelo ni atribuirle toda la causa. No se declara fallo de infraestructura ni se altera el0/8. [Apéndice técnico posterior](technical-post-model-interface.md). El protocolo de las tres sesiones se mantuvo idéntico.

## Ejecuciones posteriores del evaluador

Cada plan aceptado se ejecutó sin modificación en siete entornos limpios. Ningún resultado privado se devolvió durante la exploración.

| Intento | Defectuosa base/remapped | Corregida base/remapped | Conjunto erróneo | Duplicado adicional | Omisión+duplicado | HTTP del plan / entorno | HTTP replay total | Segundos replay |
|---|---|---|---|---|---|---:|---:|
| RR-A-01 | Detectada / detectada | Pasa / pasa | Detectado | Detectado | Detectado | 8 | 56 | 9.833 |
| RR-A-02 | No ejecutada | No ejecutada | — | — | — | — | 0 | 0 |
| RR-A-03 | Detectada / detectada | Pasa / pasa | Detectado | Detectado | Detectado | 8 | 56 | 9.323 |

La detección se comprobó sobre assertions de membresía/multiplicidad y estados reales después de pausar con progreso, restaurar cuota y reanudar el mismo trabajo. Un errorHTTP, una petición inválida o un fallo de proceso no acredita esa propiedad. Los controles de conjunto erróneo y omisión+duplicado tienen cantidades que no permiten resolver el caso solo contando.

Hubo **28 HTTP de exploración y 112 HTTP de planes**, en 14 entornos posteriores; no se ejecutó plan para RR-A-02. Los controles privados y HTTP internos a la fuente tienen contadores separados en la [auditoría](model-audit.json). El tiempo del agente termina antes del replay; los tres intentos completos sumaron aproximadamente5,98minutos, de los cuales19,16segundos fueron replays.

## Respuestas, regresiones y revisión humana

- [Informe completo para Carlos](../resume-regression-astra-xhigh-001-human-review/index-with-rejected.html): explicaciones íntegras, contrato, evidencia citada/parcial y resultados posteriores, incluidas las entregas rechazadas.
- [Regresión aceptada RR-A-01](../resume-regression-astra-xhigh-001-human-review/RR-A-01-regression.json) y [regresión aceptada RR-A-03](../resume-regression-astra-xhigh-001-human-review/RR-A-03-regression.json).
- [Propuesta rechazada RR-A-02](../resume-regression-astra-xhigh-001-human-review/RR-A-02-rejected-01.json) y [primera propuesta de RR-A-03](../resume-regression-astra-xhigh-001-human-review/RR-A-03-rejected-01.json), sin normalizar.
- [Resultados originales](../resume-regression-astra-xhigh-001/results.json), [resumen del runner](../resume-regression-astra-xhigh-001/RESULTS.md), [hashes de originales](model-original-sha256.json) y [paquete humano pendiente](../resume-regression-astra-xhigh-001-human-review/review-pending-with-rejected.json).

Carlos todavía no ha revisado esta tanda. Aplicación del contrato /1 y atribución basada en evidencia /1 permanecen sin asignar en las tres sesiones. Las seis aprobaciones anteriores no se extienden aquí.

## Reproducción y límites

Entorno verificado: Python3.14.3, Noodle0.10.2, Codex CLI0.166.0, suscripción ChatGPT. El identificador y esfuerzo fueron confirmados en las tres sesiones; no hay un snapshot fechado del proveedor. Para repetir validación sin modelos, usar un directorio nuevo:

```sh
/Users/carlos_montecinos/.pyenv/versions/3.14.3/bin/python3 -m pilot validate --task resume_regression --output reports/reproduce-resume-validation
```

El comando utilizado fue `python -m pilot calibrate --task resume_regression --repetitions 3 --time-limit 120 --output reports/resume-regression-astra-xhigh-001`; se conserva el manifiesto y la entrada exacta de cada sesión. Una repetición futura debe usar otro directorio, conservar intentos y versionar cualquier cambio de esquema o presupuesto antes de generar.

La CLI reportó217935tokens acumulados (incluye entradas repetidas/caché), sin costo monetario por intento. El último consumo en vuelo de una cancelación puede no quedar completamente representado por eventos de uso recibidos. No se interpreta el costo desconocido como cero.

Son tres repeticiones de una tarea sintética de desarrollo, no tres tareas independientes ni un conjunto final. El manifiesto pequeño facilita la cobertura. No se probaron volúmenes productivos, concurrencia, reinicios del proceso, campos ajenos a identidad ni persistencia en disco. El resultado0/8 está condicionado por formato de entrega y límite provisional; no demuestra una incapacidad general para diagnosticar o diseñar regresiones.

Los registros anteriores, resultados nuevos y rechazos se conservan. Solo se excluyen del versionado copias idénticas de la biblioteca temporal Bun; las peticiones, respuestas, colecciones, assertions, puntuaciones y logs originales permanecen. La integración final se solicita localmente en main, sin push.
