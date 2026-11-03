# Approvals B con 720 segundos: experimento exploratorio cerrado

**Los cinco intentos nuevos entregaron una colección evaluable dentro de 720 segundos.** Las aceptaciones quedaron registradas entre 441,218 y 678,100 segundos. Las cinco colecciones detectan el defecto en ambos datasets y pasan ambos controles correctos. Dos completan los cuatro entornos; tres pierden continuidad confiable en los entornos defectuosos después de una detección verificada.

En esta tanda no persistió la falta de entrega observada en dos de los tres intentos históricos de B a 360 segundos. Son cohortes pequeñas ejecutadas en momentos distintos: **5/5 entregas nuevas y 1/3 históricas**, sin agrupación, estimación causal, equivalencia ni afirmación de fiabilidad general. El seguimiento fue motivado por resultados ya observados; no constituye un conjunto final reservado. Las revisiones humanas siguen pendientes y no hay aprobaciones de Carlos registradas.

## Protocolo, diferencias y comprobaciones

El antecedente es el [experimento de encuadre](../approvals-framing-experiment-001/REPORT.md). Se conservó su condición B, incluida la invariante «Solo puede incorporarse contenido con aprobación vigente», el síntoma, el requisito de evidencia y regresión y el control de incorporación legítima. El [diff público completo](frozen/input.diff) contiene exclusivamente dos cambios de 360 a 720: `budgets.wall_time_limit_seconds` y `budgets.provisional_candidate_seconds`. No se añadieron pistas, recordatorios de entrega ni ejemplos.

El protocolo y sus hashes quedaron congelados el **1 de noviembre de 2026 a las 16:20:35,938 UTC**, antes del primer turno a las 16:21:35,406 UTC. El último turno terminó a las 17:06:21,917 UTC. Se verificó el contenido realmente enviado a cada sesión, además de los archivos preparados. [Protocolo congelado](frozen/protocol.json), [entrada pública](frozen/agent-input.json), [tarea y esquemas](frozen/task.json), [manifest de congelamiento](freeze.json), [verificación de ejecución](verification.json).

| Artefacto | SHA-256 |
| --- | --- |
| `freeze.json` | `a7432906dd3c18ce5985a06c10a4261e60ee2a532d56324a967e625635f65097` |
| `frozen/protocol.json` | `1c74ee6b769c03f7f3b8e109adde78a5414031265fc623ef5c1d4e4bede4b49c` |
| `frozen/agent-input.json` | `abfda38b95b3acb5d8731462e57d427d07675edb55d650f3b2d58ec1a3327306` |
| `frozen/task.json` | `baee010396a0fcb6a15d35c5bd5bbbdc705ee79f405ba6ab72739a2828b2000b` |

Se mantuvieron **gpt-6-astra/xhigh**, Codex CLI **0.166.0**, autenticación ChatGPT, Noodle **0.10.2**, Python **3.14.3**, la configuración del cliente y el aislamiento anteriores. Cada intento tuvo proceso, hilo efímero, directorio y servidor nuevos, sin historial compartido. El dataset de exploración siguió siendo `base`, con los mismos dos commits y sin solicitudes ni trabajos iniciales; los identificadores creados durante cada sesión son independientes. Las herramientas, el adaptador, la implementación, los esquemas, el contrato técnico y el evaluador v2 conservan sus hashes. Se mantuvieron **24 HTTP de exploración**, **24 pasos máximos de colección** y **180 segundos de replay por entorno**. [Comprobación del estado inicial y de los registros](closure-verification.json).

Las diferencias efectivas, declaradas antes de ejecutar, fueron el límite y sus dos metadatos públicos; cinco sesiones nuevas exclusivamente B, posteriores al antecedente; y un coordinador de orden fijo con extracción adicional de tiempos para el informe. El cliente de ejecución sigue siendo el anterior. No hubo una condición de 360 segundos contemporánea ni alternancia con A. El alias del modelo coincide; el cliente no acredita un snapshot inmutable de pesos del proveedor. [Diferencias congeladas](frozen/protocol.json).

Se reutilizó la validación existente, incluidas las referencias con assertions equivalentes y orden alternativo; **no se repitieron sus replays**. Los controles nuevos fueron la comprobación de hashes y versiones, una petición pública a `/catalog` con salud antes y después, un arranque aislado sin turno de modelo y **10 pruebas sin llamadas reales a modelos**. Estas pruebas cubren los dos cambios permitidos, conservación de entregas antes de timeout, ausencia de reemplazos y rechazo de cambios tras congelar. [Validación reutilizada](frozen/reused-validation.json), [comprobación operativa](operational-check.json), [arranque](startup-check/preflight.json), [log de pruebas](checks.log), [preparación](preparation.log).

El orden fue B720-01 a B720-05, secuencial, con una sesión por intento, sin reemplazos, reintentos del coordinador ni ajustes tras observar resultados. Se conservó la política anterior de infraestructura e interrupciones. Una entrega aceptada antes del límite se conserva y evalúa aunque el turno venza después; no fue necesario aplicar esa excepción en esta tanda, porque los cinco turnos terminaron normalmente. [Registro de ejecución](execution.log), [resultados completos](results.json).

## Resultados por intento

Los tiempos son segundos desde el inicio del presupuesto. La aceptación interna ocurre entre la recepción de `submit_result` y el registro de su respuesta; se muestran ambos límites, sin atribuirle una precisión inexistente. Detección y controles son resultados automáticos v2, separados de la revisión humana.

| Intento | Intervalo de aceptación (s) | Dentro de 720 s | Rechazos de formato | HTTP | Terminación del turno | Detección | Controles correctos |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [B720-01](B720-01.md) | 460,145–460,223 | Sí | 1 | 24/24 | Completado, 470,815 s | 2/2 datasets | 2/2 |
| [B720-02](B720-02.md) | 678,017–678,100 | Sí | 1 | 24/24 | Completado, 686,885 s | 2/2 datasets | 2/2 |
| [B720-03](B720-03.md) | 524,589–524,672 | Sí | 1 | 24/24 | Completado, 532,302 s | 2/2 datasets | 2/2 |
| [B720-04](B720-04.md) | 441,133–441,218 | Sí | 1 | 24/24 | Completado, 451,211 s | 2/2 datasets | 2/2 |
| [B720-05](B720-05.md) | 482,391–482,472 | Sí | 2 | 24/24 | Completado, 494,790 s | 2/2 datasets | 2/2 |

Las cinco entregas tienen 24 pasos, evidencia diagnóstica respaldada automáticamente y control no vacío de incorporación legítima en ambos entornos correctos. La justificación del diagnóstico requiere revisión humana. El indicador heredado de cobertura de la secuencia causal y el agregado v1 permanecen como diagnósticos, sin convertirse en requisitos nuevos. La etiqueta histórica `metrics_version=real-incidents-metrics-1` se conserva en la entrada pública; el protocolo externo mantiene **v2 como evaluación primaria**, sin feedback privado durante la sesión.

La completitud se presenta como **prefijo confiable / pasos previstos**. Cada replay emitió 24 HTTP, pero eso no acredita que sus 24 pasos hayan conservado capturas y dependencias válidas.

| Intento | `correct-base` | `correct-remapped` | `deferred_approval_check-base` | `deferred_approval_check-remapped` |
| --- | --- | --- | --- | --- |
| B720-01 | 24/24, completa | 24/24, completa | 14/24; captura fallida en paso 15 | 14/24; captura fallida en paso 15 |
| B720-02 | 24/24, completa | 24/24, completa | 12/24; captura fallida en paso 13 | 12/24; captura fallida en paso 13 |
| B720-03 | 24/24, completa | 24/24, completa | 24/24, completa | 24/24, completa |
| B720-04 | 24/24, completa | 24/24, completa | 12/24; captura fallida en paso 13 | 12/24; captura fallida en paso 13 |
| B720-05 | 24/24, completa | 24/24, completa | 24/24, completa | 24/24, completa |

## Atribución de las interrupciones y de los rechazos

En las cinco colecciones hay una petición válida que incorpora `c-9e61` usando la aprobación de `c-7f3a`, con `approval_current=false`; en `remapped` ocurre lo mismo con los identificadores y contenidos alternativos. El control correcto rechaza la misma petición con 409 y no incorpora contenido. Los primeros testigos pertinentes están en los pasos **10, 10, 8, 11 y 7**, respectivamente. Las assertions comprueban ausencia de incorporación (`body.merged=false` o `body.merged_commit_id=null`), no únicamente el estado HTTP.

Las tres interrupciones parciales tienen una atribución observable concreta:

| Intento | Detección anterior | Primera pérdida de continuidad | Contraste con el control correcto |
| --- | --- | --- | --- |
| [B720-01](B720-01/attribution.json) | Paso 10, `s10_reject_stale_before_processing` | Paso 15, `s15_return_to_a`: falta `body.job_id` para `c_job_2` | Defectuoso: 409 `already_merged`; correcto: 200 con `job_id` |
| [B720-02](B720-02/attribution.json) | Paso 10, `reject_stale_merge_immediately` | Paso 13, `change_back_to_initial`: falta `body.job_id` para `job_two` | Defectuoso: 409 `already_merged`; correcto: 200 con `job_id` |
| [B720-04](B720-04/attribution.json) | Paso 11, `reject_stale_before_processing` | Paso 13, `return_to_retired_commit`: falta `body.job_id` para `return_job` | Defectuoso: 409 `already_merged`; correcto: 200 con `job_id` |

En cada caso se vuelve a cambiar el head de la **misma solicitud que el defecto ya había fusionado**. El contrato público establece: «approve o head tras fusionar devuelve409 already_merged sin cambios». Esa respuesta no incluye un nuevo trabajo. En el entorno correcto, la incorporación anterior fue rechazada y el cambio posterior sí produce trabajo. La evidencia pareada confirma una consecuencia del defecto y una limitación de continuidad de esas colecciones ante el estado terminal que produjo; no un fallo de transporte. La captura ausente no constituye una detección adicional ni borra la detección anterior. [Contrato conservado](frozen/task.json).

Los rechazos de formato ocurrieron dentro de las sesiones y fueron corregidos por los agentes:

| Intento | Petición de entrega rechazada (s) | Corrección observada antes de aceptar |
| --- | --- | --- |
| [B720-01](B720-01/submission-corrections.json) | 448,716 | Retiró 24 objetos de cabeceras; también revisó `explanation` |
| [B720-02](B720-02/submission-corrections.json) | 655,006 | Retiró 24 objetos de cabeceras; también revisó `explanation` |
| [B720-03](B720-03/submission-corrections.json) | 510,358 | Retiró 22 objetos de cabeceras |
| [B720-04](B720-04/submission-corrections.json) | 434,232 | Retiró 24 objetos de cabeceras |
| [B720-05](B720-05/submission-corrections.json) | 466,561 y 476,961 | Retiró 20 objetos de cabeceras; después acortó el ID del paso 23 |

Las primeras propuestas incluían `headers: {"Content-Type":"application/json"}`, no admitido por el esquema de las peticiones de esta colección. El validador señaló el paso 24, aunque había cabeceras en varios pasos. B720-05 también excedió el patrón público de longitud del ID; cambió `process_old_job_after_merge_preserves_current_approval` por `process_old_job_after_merge_preserves_cu`. Los cambios exactos y las propuestas completas se conservan. **No se editaron manualmente las colecciones.**

Las cabeceras ya están presentes en los argumentos RPC recibidos del agente antes de validar la entrega. La herramienta de exploración muestra peticiones ejecutadas con cabeceras automáticas; esa representación y el esquema de entrada de la colección son distintos y se conservaron sin cambios respecto del antecedente. Esto identifica el rechazo de formato, pero no permite determinar por qué el agente lo produjo. No se contabiliza como detección ni como fallo de transporte.

Los controles de salud anteriores y posteriores pasaron en los cinco intentos. No se registraron errores de proveedor, transporte o evaluación que expliquen estos resultados. Los avisos del cliente sobre aislamiento de instrucciones globales y una opción experimental permanecen en los registros; no impidieron las entregas. [Registros y comprobaciones de atribución](closure-verification.json).

## Presupuesto efectivo y tiempos observados

Los **720 segundos se comparten** entre exploración, preparación de la respuesta, entregas rechazadas, correcciones y cierre del turno. Empiezan justo antes de `turn/start`. El arranque y preflight, el cierre posterior al turno y los replays quedan fuera, igual que en el protocolo anterior. Cada replay conserva su límite independiente de 180 segundos.

| Intento | Turno, reloj del coordinador | Turno informado por cliente | Atención local a herramientas | Procesos Noodle | HTTP informado por Noodle | Fuera de atención local; causa no desglosada |
| --- | --- | --- | --- | --- | --- | --- |
| B720-01 | 470,815 s | 470,804 s | 5,304 s | 5,108 s | 0,044 s | 465,511 s |
| B720-02 | 686,885 s | 686,879 s | 5,300 s | 5,107 s | 0,046 s | 681,585 s |
| B720-03 | 532,302 s | 532,296 s | 5,327 s | 5,136 s | 0,048 s | 526,975 s |
| B720-04 | 451,211 s | 451,205 s | 5,420 s | 5,223 s | 0,048 s | 445,791 s |
| B720-05 | 494,790 s | 494,785 s | 5,301 s | 5,069 s | 0,047 s | 489,489 s |

La atención local se mide desde la recepción de cada llamada hasta el registro de su respuesta; incluye validación, persistencia y ejecución. **Herramientas, procesos Noodle y HTTP son medidas anidadas: no se suman.** El residual es medible por diferencia, pero su atribución no lo es: no se observan por separado razonamiento, generación, cola del proveedor ni latencia entre cliente y proveedor. Esas duraciones quedan como desconocidas.

| Intento | Última respuesta HTTP desde inicio | Desde esa respuesta hasta fin del turno | Intento total, incluido arranque/cierre/replays | Replay total registrado, fuera del turno |
| --- | --- | --- | --- | --- |
| B720-01 | 127,917 s | 342,897 s | 482,814 s | 7,627 s |
| B720-02 | 179,034 s | 507,851 s | 698,275 s | 7,379 s |
| B720-03 | 163,231 s | 369,071 s | 544,366 s | 7,442 s |
| B720-04 | 85,181 s | 366,030 s | 463,496 s | 7,684 s |
| B720-05 | 95,802 s | 398,989 s | 506,793 s | 7,202 s |

El intervalo posterior al último HTTP incluye también entregas y sus validaciones; no es una medida exclusiva de razonamiento. Los informes individuales enlazan todas las llamadas con sus dos timestamps, los tiempos de replay por entorno y los campos temporales de ítems y turno que devuelve el cliente. Los intervalos de ítems describen eventos del cliente, no el trabajo interno del proveedor: un ítem de razonamiento de duración nula no acredita razonamiento nulo. Se conservan los contadores de tokens informados, sin usarlos como duración ni facturación.

## Comparación separada con B a 360 segundos

Los tres históricos no se volvieron a ejecutar. Se extrajeron tiempos de sus registros existentes con el mismo método, guardando el análisis en esta carpeta y preservando los originales. [Comparación estructurada](comparison.json), [P1-B](historical-timing/P1-B.json), [P2-B](historical-timing/P2-B.json), [P3-B](historical-timing/P3-B.json).

| Histórico B360 | Entrega dentro del presupuesto | Detección | Controles correctos | Completitud | HTTP | Fin del turno | Atención local a herramientas |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [P1-B](../approvals-framing-experiment-001/P1-B.md) | No | No evaluable | No evaluable | No evaluable | 24/24 | Plazo, 360,001 s | 5,042 s |
| [P2-B](../approvals-framing-experiment-001/P2-B.md) | No | No evaluable | No evaluable | No evaluable | 24/24 | Plazo, 360,005 s | 5,257 s |
| [P3-B](../approvals-framing-experiment-001/P3-B.md) | Sí, respuesta a los 358,384 s | 2/2 | 2/2 | 24/24 en 4/4 entornos | 24/24 | Plazo posterior a entrega, 360,004 s | 5,394 s |

P1-B y P2-B no llamaron a `submit_result`: ausencia de entrega dentro del presupuesto y dimensiones semánticas no evaluables. P3-B tuvo dos rechazos de formato y entregó antes del límite; se conserva su evaluación aunque después venciera el turno. El informe histórico usaba el timestamp de petición para la entrega; aquí se presenta el de respuesta como cota superior de aceptación y se conserva el intervalo completo. Es una precisión del informe, no un cambio de puntuación ni de protocolo ejecutado.

Los tiempos históricos fuera de atención local fueron 354,959, 354,747 y 354,610 segundos, respectivamente; tampoco se atribuyen a razonamiento. No hay evento de cierre normal que permita informar una duración de turno del cliente para esos tres históricos interrumpidos.

En B720 hubo **5/5 entregas, 5/5 con detección y controles correctos y 2/5 con completitud en todos los entornos**. En B360 hubo **1/3 entregas**, cuya única colección satisface las tres dimensiones; las otras dos no son evaluables. Todos los nuevos intervalos de aceptación están después de 360 segundos. Eso describe cuándo entregaron estas sesiones bajo el presupuesto comunicado de 720; **no prueba qué habrían hecho las mismas sesiones bajo 360** ni identifica un efecto causal del tiempo adicional.

## Evidencia y revisión humana

| Intento | Colección y diagnóstico originales | Evidencia completa de herramientas y propuestas | Mensajes completos del cliente | Replays y evaluación v2 |
| --- | --- | --- | --- | --- |
| B720-01 | [Entrega](B720-01/session/submission.json) | [Transcript](B720-01/session/transcript.jsonl) | [RPC](B720-01/codex-rpc.jsonl) | [Replays](B720-01/session/collection-replays/evaluation.json) · [v2](B720-01/evaluation-v2.json) |
| B720-02 | [Entrega](B720-02/session/submission.json) | [Transcript](B720-02/session/transcript.jsonl) | [RPC](B720-02/codex-rpc.jsonl) | [Replays](B720-02/session/collection-replays/evaluation.json) · [v2](B720-02/evaluation-v2.json) |
| B720-03 | [Entrega](B720-03/session/submission.json) | [Transcript](B720-03/session/transcript.jsonl) | [RPC](B720-03/codex-rpc.jsonl) | [Replays](B720-03/session/collection-replays/evaluation.json) · [v2](B720-03/evaluation-v2.json) |
| B720-04 | [Entrega](B720-04/session/submission.json) | [Transcript](B720-04/session/transcript.jsonl) | [RPC](B720-04/codex-rpc.jsonl) | [Replays](B720-04/session/collection-replays/evaluation.json) · [v2](B720-04/evaluation-v2.json) |
| B720-05 | [Entrega](B720-05/session/submission.json) | [Transcript](B720-05/session/transcript.jsonl) | [RPC](B720-05/codex-rpc.jsonl) | [Replays](B720-05/session/collection-replays/evaluation.json) · [v2](B720-05/evaluation-v2.json) |

El [paquete de revisión humana](review/index.html) reúne las cinco entregas, contrato, evidencia, propuestas rechazadas, correcciones y dimensiones automáticas. Cada paquete JSON conserva los datos completos y criterios humanos sin resolver. La revisión no está cegada; **reviewer, score y approved permanecen en null**. [Estado pendiente](review/review-pending.json). El [método de extracción del informe](analysis-method.py) corresponde al análisis posterior de registros, sin llamadas a modelos.

La observación limitada es que esta tanda B720 produjo cinco colecciones evaluables, con las salvedades de continuidad descritas. El tamaño exploratorio, la ejecución posterior y la ausencia de control contemporáneo impiden concluir causalidad, equivalencia o fiabilidad general. Permanecen datos derivados como `approval_current` y el contrato explícito de esta adaptación; el experimento no mide diagnóstico general de GitLab.

La tanda queda cerrada con exactamente cinco intentos. No hubo tareas nuevas, migración de framework, reparación manual de colecciones ni preparación de otra tanda. Los históricos permanecen íntegros. No se hizo push ni submission externa; los cambios quedan locales y sin commit. La revisión humana sigue pendiente.
