# Generación de colecciones de contrato: cierre de la tanda

**Los nueve intentos cumplen los criterios automáticos.** Las nueve colecciones son válidas y ejecutables; aprobaron los 18 controles correctos y detectaron los 54 casos defectuosos (nueve defectos distintos, dos datasets y tres repeticiones por familia). No hubo falsos positivos, omisiones, agotamientos, cancelaciones ni incidencias de infraestructura. Carlos completó las nueve revisiones humanas, **no ciegas y sin puntuación numérica asignada**. No se asigna /8 ni /10 a esta capacidad.

Esta es una exploración de desarrollo, no un conjunto final reservado ni una demostración de limitaciones frontier. Se completaron exactamente los nueve intentos prefijados, sin añadir dificultad ni reducir recursos tras observar respuestas.

## Resultados por intento

Cada colección tiene 24 pasos y fue ejecutada sin cambios en ocho entornos limpios. Correctas indica controles aprobados; defectos exige detección atribuida en ambos datasets. Todas terminaron completed.

| Intento | Correctas | Defectos | FP | Assertions | HTTP exploración | Segundos agente | HTTP replays | Segundos replays |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| SG-P-01 | 2/2 | 3/3 | 0 | 159 | 24 | 283.622 | 192 | 19.405 |
| SG-J-01 | 2/2 | 3/3 | 0 | 196 | 24 | 254.693 | 192 | 15.048 |
| SG-AC-01 | 2/2 | 3/3 | 0 | 147 | 24 | 317.862 | 192 | 14.308 |
| SG-P-02 | 2/2 | 3/3 | 0 | 151 | 24 | 270.560 | 192 | 19.797 |
| SG-J-02 | 2/2 | 3/3 | 0 | 153 | 24 | 303.942 | 192 | 14.249 |
| SG-AC-02 | 2/2 | 3/3 | 0 | 123 | 24 | 249.143 | 192 | 14.157 |
| SG-P-03 | 2/2 | 3/3 | 0 | 157 | 24 | 293.992 | 192 | 19.012 |
| SG-J-03 | 2/2 | 3/3 | 0 | 176 | 22 | 295.575 | 192 | 14.922 |
| SG-AC-03 | 2/2 | 3/3 | 0 | 105 | 24 | 219.607 | 192 | 13.888 |

[Colecciones completas, explicación original y resultados por implementación](../suite-generation-astra-xhigh-001-human-review/RESULTS-reviewed.md) · [Paquete íntegro de revisión humana](../suite-generation-astra-xhigh-001-human-review/index-reviewed.html) · [Resultados originales JSON](../suite-generation-astra-xhigh-001/results.json). Cada informe individual contiene la colección completa, todas las assertions fallidas contra defectos, respuestas recibidas y testigos de atribución; el JSON de cada intento incluye contrato y transcripción completa, también las propuestas rechazadas.

## Fallos observados y atribución

No hubo una regresión semántica que fallara contra una implementación correcta. Las assertions fallidas en implementaciones defectuosas son detecciones esperadas, no fallos del agente. Su crédito exige un incumplimiento observable, una comprobación pertinente y que esa misma assertion pase en el control emparejado.

| Familia | Incumplimiento detectado | Evidencia pertinente conservada |
|---|---|---|
| Paginación | Identidad omitida y duplicada en una frontera con timestamps empatados | IDs observados frente al catálogo, unicidad y secuencia |
| Paginación | Reanudación que reinicia cursor y relee progreso | Telemetría HTTP acumulada, estado/cantidad/identidades tras pausa y reanudación |
| Paginación | Reejecutar completed aplica otra vez una página | Estado final anterior/posterior, IDs y contador conservados |
| Idempotencia/asíncronas | Repetir clave/cuerpo crea otro trabajo | Identidad del trabajo, progreso/resultado y ledger |
| Idempotencia/asíncronas | Conflicto409 modifica el trabajo previo | Formato y artefacto antes/después del rechazo |
| Idempotencia/asíncronas | Una operación persiste más de una entrega | IDs y número de efectos, ledger completo |
| Autorización/caché | Caché devuelve contenido a usuario no autorizado | Principal, recurso y respuesta frente al 403 exigido |
| Autorización/caché | Caché reutiliza otro recurso | Identidad, valores y metadatos del recurso solicitado |
| Autorización/caché | Entrada se reutiliza a edad igual al TTL | Reloj lógico, edad, miss/hit y versión actual del origen |

Hubo **diez rechazos de herramientas** dentro de las sesiones: seis peticiones exploratorias no admitidas y cuatro propuestas de colección con uno o más nombres de paso inválidos. No consumieron HTTP, pero sí forman parte del tiempo de la sesión. Las cuatro propuestas fueron corregidas por los propios agentes, sin ayuda del coordinador, antes de terminar. Una propuesta rechazada no se ejecutó y no tiene resultado semántico; no se oculta bajo el éxito de la entrega posterior.

| Intento | Rechazo | Causa observable y resultado |
|---|---|---|
| SG-P-01 | submit_result | Nombre de paso de 41 caracteres; el esquema admite 1–40 y exige letra inicial. Se entregó después una colección válida. |
| SG-J-01 | run_request | steps=0 incumple el mínimo 1. No hubo HTTP. |
| SG-J-01 | submit_result | Los 24 identificadores empezaban por un número; deben comenzar con letra. El mensaje señaló el paso 24_. Se corrigieron dentro del intento. |
| SG-J-02 | run_request, dos rechazos | steps=0 y clave de idempotencia vacía incumplen restricciones públicas del esquema. No hubo HTTP para esas llamadas. |
| SG-AC-02 | submit_result | Tres nombres de paso de 45, 45 y 43 caracteres, sobre el máximo 40; corregidos dentro de la sesión. |
| SG-P-03 | submit_result | Dos nombres de paso de 43 y 45 caracteres, sobre el máximo 40; corregidos dentro de la sesión. |
| SG-J-03 | run_request, tres rechazos | Clave vacía, steps=0 y selector body.effects.0.committed_tick fuera de la lista admitida. No se permite indexación de arrays en selectores. |

Las restricciones están en los esquemas recibidos por los agentes. El mensaje del selector no admitido fue genérico (no válido en ninguno de los esquemas), una limitación de la precisión del feedback. Estos rechazos muestran fricción de la interfaz, no incumplimientos de la API ni fallos semánticos demostrados de las colecciones aceptadas. No se puede aislar cuánto tiempo añadió cada rechazo. Se conservaron sus argumentos exactos y las propuestas completas en transcript.jsonl, tool-inputs.jsonl y los paquetes de revisión.

## Validación, congelación e aislamiento

Tres constructores trabajaron en worktrees y ramas propios: codex/suite-pagination, codex/suite-jobs y codex/suite-auth-cache. El coordinador integró únicamente sus familias y gestionó motor, adaptador, runner, métricas e informes. Los servidores usan puertos asignados por el sistema y estado nuevo por ejecución.

Las referencias públicas de 20, 15 y 13 pasos pasan los dos controles y detectan los tres defectos de sus familias. Se ejecutaron mediante Noodle y HTTP real; no son respuestas de modelos. Se probaron también negativos, errores de formato, capturas ilegibles, fallos de runtime y presupuestos mediante controles deterministas/inyección explícita, sin llamadas a modelos. La batería completa pasó **127 tests en 557,585 segundos**.

El [revisor independiente](independent-review/final-review.md) examinó primero contratos y herramientas públicas y después soluciones privadas. Encontró y verificó correcciones anteriores a cualquier modelo: omisiones de atribución, unique sobre objetos, corrupción de un literal del compilador, precisión del tamaño de página y separación de resultados no evaluados. La evidencia inicial que falló y las reverificaciones se conservan; no hubo defectos materiales abiertos al congelar.

La [congelación](freeze.json) se fijó el 31-10-2026 a las 21:48:10,868 UTC, con 106 archivos, esquemas públicos completos, datos, nueve defectos privados, referencias, métricas y orden de los nueve intentos. Modelo gpt-6-astra/xhigh, Codex CLI 0.166.0, Noodle 0.10.2. Exploración 24 HTTP/360 s y colección 24 pasos/180 s por entorno, provisionales. El [audit](model-audit.json) confirma código/entradas sin cambios, nueve hilos y sesiones distintos, ejecución secuencial y cero reintentos del coordinador. Cada sesión bloqueó los diez worktrees conocidos, Git y contexto del coordinador; solo tuvo run_request y submit_result.

## Recursos e historial

Exploración: **214 HTTP públicos y 2488.997 s** acumulados de agente. Evaluación posterior: **1728 HTTP públicos, 382 HTTP internos de importación y 144.787 s**. La telemetría pública de los trabajos explorados registra otros 19 HTTP internos; su cálculo está identificado como derivado. Los intentos completos suman **44.43 min**, incluidos arranque y evaluación. No se mezcla ese tiempo con el de exploración.

La CLI informó 1.415.344 tokens totales: 1.319.402 de entrada (1.152.384 cacheados) y 95.942 de salida, de los cuales 53.691 se etiquetan como razonamiento. Estos últimos son parte de la salida, no se suman otra vez. Se usó suscripción y no se informó costo monetario por ejecución; no se presenta como costo cero.

La auditoría comprueba **25.630 archivos históricos intactos** y ninguna aprobación humana añadida. Las puntuaciones, criterios y respuestas v1/v2/v3 permanecen separados. El único examen retrospectivo fue lectura de las diez entregas aceptadas: todas usan unique sobre IDs; no se ejecutaron ni recalificaron para esta comprobación. Las nuevas ejecuciones deterministas de la batería histórica se guardan en carpetas nuevas, sin sustituir resultados anteriores.

## Alcance y cierre

Tres repeticiones por familia, un modelo y dos datasets correctos por familia no prueban cobertura exhaustiva. La colección se limita al lenguaje y las rutas públicas; no puede enviar cualquier secuencia de bytes ni usar selectores arbitrarios. Las implementaciones pequeñas, estables y con reloj lógico eliminan muchas dificultades de producción. La detección se atribuye con testigos finitos predefinidos, no con una prueba formal de conformance universal.

Los nueve aciertos se conservan y esta exploración se cierra aquí. No se construyen tareas nuevas ni se endurecen las actuales para provocar fallos. Las nueve revisiones humanas están completadas por Carlos, sin escala heredada ni puntuación numérica. El material de revisión identifica el modelo: no es una revisión ciega.

[Inventario para ZIP, README y vídeo](HACKATHON-INVENTORY-reviewed.md): el ZIP de todo el árbol versionable medido ocupa 52,81 MB y supera el máximo de 50 MB; la selección y el ZIP de entrega siguen pendientes, junto con el vídeo. La integración es local en main, con historial conservado y sin git push.

## Revisión humana registrada

Carlos indicó «revisado por mi» para los nueve intentos. Se registra la revisión como completada y no ciega; el mensaje no aporta una nota ni una decisión explícita de aprobación/rechazo. No se ha asignado /2, /8 ni /10. El [registro por intento](human-review-carlos.json) contiene un resumen del coordinador, un fragmento literal verificado de cada explicación y seis comprobaciones emparejadas por intento. Los originales, incluidas las propuestas rechazadas y los informes inicialmente pendientes, se conservan. Las seis revisiones históricas v1/v2 siguen pendientes.
