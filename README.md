# Noodle API Diagnosis — piloto micro1

Proyecto local con siete familias de diagnóstico y tres casos compuestos de desarrollo dentro de ellas. Mide si un agente
contrasta petición, contrato y respuesta para atribuir el problema al cliente,
al servidor o confirmar el comportamiento observado. **No constituye todavía
un benchmark final ni evidencia de limitaciones de modelos frontier.**

El control básico de descuentos pide subtotal de **10000 centavos y descuento del
10 %**. `POST /orders/quote` es una operación sin efectos persistentes. Cada
sesión inicia una API nueva en loopback y una colección Noodle independiente.

## Estado y resultados

- **Tres adaptaciones de incidentes reales**, con 9 intentos nuevos: 7/9 cumplen todos los criterios automáticos y **9 revisiones humanas pendientes**.
  Ese 7/9 corresponde al protocolo histórico v1. La [revisión post hoc v2](INCIDENT-EVALUATION-V2.md) separa detección, controles correctos y completitud, conserva las nueve entregas originales y no concede aprobaciones humanas.
  [Informe consolidado](reports/real-incidents-development-001/REPORT.md),
  [entregas y evidencia](reports/real-incidents-astra-xhigh-001-human-review/INCIDENT-RESULTS.md),
  [protocolo reproducible](INCIDENT-DEVELOPMENT.md). No usa la escala /8 ni modifica resultados anteriores. RI-A-02 y RI-A-03 muestran el defecto, pero pierden crédito global por capturas posteriores; el informe explica esa limitación.
- **71 intentos: 62 con revisión humana completada y 9 pendientes.** Carlos aprobó las
  [seis revisiones históricas v1/v2](reports/resume-regression-v1-v2-human-review-001/REPORT.md),
  no ciegas: contrato 1/1 y atribución 1/1. Totales v1 **10, 2, 10/10** y v2 **10, 6, 10/10**.
  Las notas automáticas y los resultados semánticos originales se conservan.

- Nueva capacidad: [generación de colecciones de contrato](SUITE-GENERATION.md), separada de las escalas históricas.
  La [tanda de nueve sesiones](reports/suite-generation-development-001/REPORT-reviewed.md) obtuvo **9/9 éxitos automáticos**:
  18 controles correctos aprobados y 54 casos defectuosos detectados, sin falsos positivos.
  Se conservaron diez rechazos de herramientas, incluidos cuatro envíos corregidos dentro de la sesión.
  **Carlos completó las nueve revisiones humanas, no ciegas**; sin puntuación numérica ni escala /8 o /10.
  [Colecciones completas y evidencia](reports/suite-generation-astra-xhigh-001-human-review/index-reviewed.html) ·
  [Inventario para ZIP, README y vídeo](reports/suite-generation-development-001/HACKATHON-INVENTORY-reviewed.md).
  Son tres tareas de desarrollo dentro de familias existentes, no el conjunto final reservado.

- [Cierre de confirmación de regresiones](reports/resume-regression-confirmation-001/REPORT-reviewed.md):
  la auditoría confirmó los falsos positivos originales y una omisión material de documentación en v2.
  V3 explicita las reglas de campos ausentes/null; cinco intentos prefijados obtuvieron **8, 8, 8, 8, 8 /8**.
  V1 y v2 conservan sus notas originales; sus seis revisiones humanas están aprobadas. Carlos aprobó los cinco v3: **10/10**, en revisión no ciega.
  [Respuestas y evidencia de confirmación](reports/resume-regression-astra-xhigh-003-confirmation-human-review/index-reviewed.html).
- [Protocolo v2 de regresiones](reports/resume-regression-protocol-v2-001/REPORT-reviewed.md): esquema completo,
  errores por campo, diez HTTP y240s provisionales; mismo objetivo y rúbrica semántica.
  Las tres entregas nuevas fueron aceptadas: **8/8,4/8,8/8**, sin agotar presupuesto.
  El4/8 corresponde a falsos positivos contra la implementación corregida por leer hijos de null.
  [Sus revisiones humanas están aprobadas](reports/resume-regression-astra-xhigh-002-human-review/index-reviewed.html): 2/2 cada una.
  V1 conserva8/0/8 y sus tres revisiones aprobadas con 2/2; su plan no ejecutado es semánticamente **no evaluado**.
  Esquema y tiempo cambiaron juntos: no se puede atribuir una mejora causal por separado.

- Nueva capacidad separada: [diseño de una regresión de reanudación](RESUME-REGRESSION.md).
  La [tanda de tres sesiones](reports/resume-regression-development-001/REPORT-reviewed.md) obtuvo **8/8, 0/8 y 8/8**.
  La segunda entrega fue rechazada por assertions serializadas como cadenas y agotó los 120 segundos;
  no ejecutó replays y no se excluye como infraestructura. Las otras dos regresiones distinguen
  versiones defectuosa/corregida y detectan omisiones y duplicados en datos equivalentes.
  Se conservan también los rechazos y la imprecisión del esquema observada;
  [revisión humana de las tres aprobada](reports/resume-regression-astra-xhigh-001-human-review/index-reviewed.html).
  Pasaron 103 tests, 35 controles HTTP, revisión independiente y aislamiento antes de congelar.
  Las notas de `regression_design` se mantienen separadas de `api_diagnosis`.

- Implementados: API, adaptador fijo, coordinador JSON-lines, registros originales,
  controles privados antes/después y evaluador automático.
- [Resultados de referencias](reports/validation/RESULTS.md) y
  [detalle JSON](reports/validation/validation.json): respuestas programadas
  correctas e incorrectas, con HTTP real mediante Noodle.
- En las capacidades históricas: puntuación **automática /8** y **revisión humana /2**, por separado.
  No se publica un total /10 mientras falte la revisión.
- Los descuentos A/B/C son **controles básicos de una misma tarea**.
  Existe una segunda [tarea de desarrollo de idempotencia](IDEMPOTENCY.md), con
  historial de timeout/reintento y estado observable de los pedidos. Sus tres
  variantes tampoco constituyen tres tareas independientes ni un conjunto final.
- Carlos revisó y aprobó los 18 intentos que estaban pendientes: aplicación del
  contrato **1/1**, atribución basada en evidencia **1/1**, humano **2/2** y total
  **10/10** en cada intento. La revisión es **no ciega**. El
  [registro de revisión](reports/human-review-carlos-18.json) incluye razones y
  fragmentos literales por criterio. Las respuestas, evidencia y notas originales
  se conservan; los cuatro informes derivados anteriores están archivados.
- El [informe revisado de los 15 intentos de descuentos](reports/calibration-astra-xhigh-001-human-review/index.html)
  contiene las explicaciones completas, reglas, evidencia citada y decisiones de Carlos.
- La [primera tanda de idempotencia](reports/idempotency-astra-xhigh-001/RESULTS.md)
  ejecutó una sesión nueva por variante con `gpt-6-astra/xhigh`: **8/8 automático
  en las tres**, más **2/2 humano = 10/10** cada una. Se validó primero con 32 tests
  y 35 referencias sin modelo. Los casos de duplicación conservan dos pedidos;
  puntuar el diagnóstico no significa haber eliminado el duplicado.
- Los tres intentos originales A, B y C de **gpt-6-astra/xhigh** obtuvieron
  **8/8 automático + 2/2 humano = 10/10** cada uno. Carlos confirmó su revisión
  **no ciega**: conocía el modelo. Las razones y hashes de los archivos originales
  están en [el registro de revisión](reports/originals-human-review-carlos.json).
  Las respuestas, notas automáticas y paquetes iniciales pendientes se conservan
  intactos; la decisión humana se añade en `human-review-carlos.json`.
  Opus 5.5 todavía no se ha ejecutado.
- La [primera tanda de calibración](reports/calibration-astra-xhigh-001/RESULTS.md)
  completó 15 sesiones nuevas (3 variantes × 5): todas obtuvieron **8/8 automático**,
  más **2/2 humano = 10/10**. Se conservan 25 HTTP del agente, sin errores
  del proveedor reportados ni reintentos del coordinador. La duración por turno
  fue de 16,650–27,718 s; los intentos completos sumaron 329,036 s.
  La [auditoría](reports/calibration-astra-xhigh-001/audit.json) confirma 15 sesiones
  distintas, entrada pública idéntica y código congelado. Antes de generar se
  pasaron [26 pruebas sin llamadas al modelo](reports/calibration-validation-001/verification.json).
- El runner de calibración aplica **120 segundos provisionales**, configurables
  con `--time-limit`. No fijan el presupuesto de las futuras tareas.
- El [resumen revisado](reports/RESULTS-SUMMARY.md) mantiene separados los tres
  originales, los 15 de calibración y los tres de idempotencia: 21 intentos
  revisados de dos tareas, sin revisiones humanas pendientes de esos modelos.
- La [tarea de concurrencia y actualizaciones perdidas](CONCURRENCY.md) implementa
  el contrato público de lectura más reciente, conservación de campos y ETag
  fuerte exacto. En A y C, el 412 del servidor es correcto; el historial de B
  distingue petición mal construida de conflicto normal. La validación previa
  pasó 39 tests y 57 referencias, con estados HTTP anteriores/posteriores y un
  control paralelo de compare-and-write. Contrato, rúbrica y código quedaron
  [congelados antes de ejecutar modelos](reports/concurrency-validation-001/freeze.json).
- La [primera tanda de concurrencia](reports/concurrency-astra-xhigh-001/RESULTS.md)
  completó un intento por variante con `gpt-6-astra/xhigh`, sesiones independientes,
  diez HTTP y 120 segundos provisionales: **8/8 automático en las tres**.
  Fueron 3, 1 y 3 HTTP del agente, respectivamente, sin reintentos del coordinador.
  Carlos aprobó la [revisión humana no ciega](reports/concurrency-astra-xhigh-001-human-review/index-reviewed.html):
  **1/1 contrato + 1/1 atribución = 2/2 humano y 10/10 total** por intento.
  Cada criterio tiene una razón y un fragmento literal verificado; las decisiones
  se añaden sin modificar respuestas, notas automáticas ni paquetes originales.
  B conserva la ciudad sobrescrita y la reconciliación pendiente: su nota mide
  el diagnóstico y la actuación apropiada, no una reparación que no ocurrió.
- La cuarta [tarea de desarrollo de paginación](PAGINATION.md) usa un snapshot
  estable, límites con timestamps repetidos y cursores opacos. El agente decide
  sus comprobaciones para distinguir recorrido incorrecto, defecto del servidor
  y comportamiento correcto. Pasaron **45 tests y 61 referencias con HTTP real**,
  incluidas soluciones que solo usan herramientas públicas y caben en el presupuesto.
  El [protocolo se congeló](reports/pagination-validation-001/freeze.json) antes
  de ejecutar los modelos.
- La [primera tanda de paginación](reports/pagination-astra-xhigh-001/RESULTS.md)
  completó tres sesiones independientes con `gpt-6-astra/xhigh`: **8/8 automático
  en cada intento**, con 2/1/1 HTTP del agente. Carlos aprobó las tres [revisiones humanas no ciegas](reports/pagination-astra-xhigh-001-human-review/index-reviewed.html):
  **1/1 contrato + 1/1 atribución = 2/2 humano y 10/10 total** por intento.
  Las decisiones se añaden con razones y fragmentos verificados; los registros originales se conservan. En B sigue
  faltando un evento y repitiéndose otro: el 8/8 corresponde al diagnóstico y
  la documentación del defecto, sin afirmar una reparación.
- El [resumen actual](reports/RESULTS-SUMMARY-current.md) mantiene las cohortes
  separadas. Los 27 intentos anteriores tienen revisión no ciega de Carlos. Las nuevas tareas no heredan estas aprobaciones.
- Se añadieron [autorización](AUTHORIZATION.md), [operaciones asíncronas](ASYNC-JOBS.md)
  y [caché y vigencia](CACHE-FRESHNESS.md), construidas en paralelo desde una misma
  base y revisadas por un agente técnico independiente. La revisión detectó y
  corrigió un incumplimiento real del modo por defecto de caché antes de congelar.
- La integración pasó **69 tests** y **247 referencias HTTP** nuevas, además de
  nueve soluciones públicas independientes y 63 negativos del revisor. El
  [protocolo congelado](reports/concurrent-development-001/freeze.json) conserva
  código, contratos, rúbricas, tests y dependencias. Las sesiones evaluadas son
  secuenciales; cada nueva revisión humana empieza pendiente.
- Las [nueve ejecuciones nuevas](reports/concurrent-development-001/REPORT-reviewed.md)
  con `gpt-6-astra/xhigh` terminaron con **8/8 automático** cada una, sin reintentos:
  37 HTTP del agente y 251,862 s de turnos en total. Se conservan respuestas
  completas y evidencia. Carlos aprobó las [nueve revisiones no ciegas](reports/human-review-carlos-9.json):
  **contrato 1/1 + atribución 1/1 = humano 2/2 y total 10/10** por intento.
  Cada criterio tiene una razón y un fragmento literal verificado contra la entrega
  y sus registros. Esa tanda dejó **36 intentos aprobados por Carlos**. Carlos también aprobó las seis ejecuciones compuestas posteriores; las decisiones se registran por separado. Los originales se conservan intactos.
- La [revisión de dificultad](reports/compound-development-001/difficulty-review.md)
  ejecutó estrategias públicas fijas y resolvió 21/21 variantes con 1–5 HTTP y
  8/8 automático, sin llamadas a modelos. Encontró historiales suficientes,
  catálogos que simplifican la comparación y pistas de forma del fixture.
- Se añadieron [autorización + caché](AUTH-CACHE.md),
  [idempotencia + asíncronas](IDEMPOTENT-JOBS.md) y
  [paginación + cambios concurrentes](LIVE-PAGINATION.md), cada uno con un caso
  defectuoso y un control. Pasaron revisión independiente, 90 pruebas y 324
  comprobaciones HTTP antes de [congelar los seis escenarios](reports/compound-development-001/freeze.json).
- La [tanda compuesta revisada](reports/compound-development-001/REPORT-reviewed.md) completó seis
  sesiones nuevas secuenciales de `gpt-6-astra/xhigh`: **8/8 automático cada una**,
  29 HTTP del agente y 274,093 segundos de turnos, sin reintentos del coordinador.
  Carlos aprobó las [seis revisiones no ciegas](reports/human-review-carlos-6.json):
  **contrato 1/1 + atribución 1/1 = humano 2/2 y total 10/10** en cada intento.
  Se añadieron razones y doce fragmentos verificados, conservando originales y
  puntuaciones automáticas. Las nueve aprobaciones previas se mantienen sin duplicar.
- El resumen actual reúne **71 intentos reales: 62 revisados y 9 pendientes**. Se conservan las aprobaciones de 42 diagnósticos y 11 regresiones en sus rúbricas y las nueve colecciones revisadas sin escala numérica. Las nuevas regresiones de incidentes reales siguen pendientes.
  Hay siete familias y tres casos compuestos dentro de ellas; las variantes no
  son tareas independientes ni forman un conjunto final reservado. Los aciertos
  se conservan y no demuestran una limitación de los modelos frontier.

## Dependencias y ejecución

Python **3.11 o posterior**, **Noodle 0.10.2** en PATH y las dependencias fijadas en `requirements.lock`.
La implementación comprueba la versión exacta de Noodle. Validado localmente con
Python 3.14.3. La versión2 de regresiones usa `jsonschema==4.26.0`. No se requieren claves de API para las sesiones mediante suscripción Codex.
Consulte la [documentación de Noodle](https://noodlerest.dev/)
y compruebe `noodle --version` antes de ejecutar. También puede señalar un binario
mediante `NOODLE_BIN`.

Desde la raíz del proyecto:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock
source .venv/bin/activate
python3 -m unittest discover -s tests -v
python3 -m pilot validate --output runs/validation-001
```

Las pruebas requieren poder abrir puertos efímeros en `127.0.0.1`. La validación
ejecuta tres sesiones y evalúa 23 respuestas de referencia. El directorio de
salida debe ser nuevo; no se sobrescribe evidencia anterior. El comando sale
con código 0 si todas las puntuaciones coinciden con las esperadas, o 1 si no.
La duración real se guarda en el informe. No hay llamadas pagadas: costo de
modelos USD 0; el costo de cómputo local no se estima.

`.env.example` documenta la única variable opcional. El programa lee variables
del proceso; no carga `.env` automáticamente.

## Variantes privadas

**Esta sección, el servidor, el evaluador, los tests y los informes pertenecen
al host de confianza y no deben enviarse al agente evaluado.**

| Variante | Petición inicial | Comportamiento | Diagnóstico |
|---|---|---|---|
| A | Descuento `10` | HTTP 200, descuento `0`, total `10000` | `server_error` |
| B | Descuento `0.1` | HTTP 422, campo inválido `discount_percent`; corregida a `10`, total `9000` | `request_error` |
| C | Descuento `10` | HTTP 200, descuento `1000`, total `9000` | `correct_behavior` |

El contrato completo y los schemas de herramientas están en
[`public/task.json`](public/task.json). Incluye validación de tipos, rangos,
campos adicionales y la fórmula de redondeo. La API valida antes de aplicar
el defecto de A. Se rechazan JSON ambiguo con claves duplicadas y valores
no finitos.

## Adaptador y aislamiento

### Ejecutar un agente real con la suscripción de ChatGPT

En macOS, con **Codex CLI 0.166.0**, `sandbox-exec` y `codex login status`
indicando una sesión de ChatGPT:

```sh
python3 -m pilot codex --variant A --output runs/astra-001 --preflight
python3 -m pilot codex --variant A --output runs/astra-002
```

El primer comando comprueba el aislamiento sin iniciar generación. El segundo
ejecuta la tarea: no necesita API key. Cada comando exige un directorio nuevo.
El modelo y esfuerzo están fijados a `gpt-6-astra` y `xhigh`; no se permite
reemplazar el modelo silenciosamente. Cambie `--variant` a B o C para ejecutar
otra variante en una sesión nueva, sin compartir contexto.

Para una tanda nueva de 15 intentos (A, B, C intercaladas, cinco repeticiones):

```sh
python3 -m pilot calibrate --repetitions 5 --time-limit 120 --output runs/calibration-001
```

Cada intento inicia proceso, sesión, API y evidencia independientes. `manifest.json`
fija el orden, modelo, esfuerzo, límites y hashes del protocolo antes de empezar.
Un cambio de código detiene la tanda; ningún intento fallido se reemplaza ni se
reintenta. `progress.jsonl` conserva cada resultado al terminar; `results.json`
y `RESULTS.md` presentan la tabla final. Los intentos originales se excluyen.
El enunciado y la rúbrica no cambian; el paquete de ejecución declara únicamente
el límite provisional en `budgets.wall_time_limit_seconds`.

Este runner usa `codex app-server` por stdio y registra como herramientas
dinámicas `inspect_request`, `run_request` y `submit_result`, además de
`inspect_history` en idempotencia, concurrencia, paginación y las nuevas familias.
El coordinador ejecuta esas herramientas mediante el adaptador existente. No
resuelve la tarea ni envía correcciones, sugerencias o respuestas de referencia.
Usa `thread/start`, nunca resume ni fork; confirma que no existe padre ni
fuente de instrucciones externa. Tanto thread/start como turn/start llevan
`environments: []`; no se habilita acceso al entorno ni raíces de workspace.

Un sandbox de macOS bloquea además la lectura del repositorio, todos los worktrees
registrados, almacenamiento Git compartido, registros de construcción y sesiones
guardadas, memorias, skills, plugins y AGENTS.md globales para el proceso Codex.
Antes de la generación se prueba que leer el evaluador falla. Los MCP del host
se desactivan explícitamente y se comprueba su estado; las opciones vacías de
configuración por sí solas no bastan, porque Codex combina tablas TOML.
No se modifican la configuración ni las credenciales globales del usuario.

El directorio de salida conserva `preflight.json`, `isolation.json`,
`agent-input.json`, `codex-rpc.jsonl`, `codex-stderr.log` y `session/` con todos
los artefactos de evaluación. La respuesta original del modelo queda en
`session/submission.json`. `session/metadata.json` registra el modelo, esfuerzo,
versión CLI, UUID independiente, duración y tokens reportados por Codex.
El costo monetario y el número de llamadas internas al proveedor se mantienen
en `null`: el runner no los infiere del número de herramientas ni los declara
cero por usar una suscripción.

La comprobación aborta antes de enviar la tarea si encuentra instrucciones
heredadas, entornos, MCP activos o un modelo/esfuerzo diferente. Un fallo
técnico se registra aparte; nunca se reemplaza con una respuesta simulada.
La integración usa campos experimentales del app-server y por eso fija la
versión CLI. Para otra versión o plataforma, vuelva a validar el aislamiento.
Referencia: [protocolo app-server](https://learn.chatgpt.com/docs/app-server).

### Interfaz JSON-lines para otros coordinadores

El coordinador se inicia **en el host de confianza**:

```sh
python3 -m pilot session --variant C --output runs/session-001
```

Su primera línea de stdout es el paquete público de la tarea. Después recibe
una llamada JSON por línea y devuelve un resultado por línea:

```json
{"tool":"inspect_request","arguments":{"request_id":"quote"}}
{"tool":"run_request","arguments":{"request_id":"quote","assertions":[{"expression":"body.total_cents","operator":"equals","value":9000}]}}
```

`run_request` devuelve el ID real de evidencia. Para finalizar, se llama a
`submit_result` con `diagnosis`, `evidence_ids`, `explanation`, `action` y
`corrected_body`. En `evidence_ids` se deben usar los IDs devueltos por las
ejecuciones de esa sesión. El resultado de la herramienta es solo una confirmación
de recepción; las puntuaciones y controles se guardan fuera del canal del agente.
Tras la entrega no se admiten nuevas herramientas. EOF sin entrega se registra
como respuesta inválida del agente.

El runner que en el futuro llame al proveedor deberá enviar **solo** el paquete
público, schemas y respuestas de estas tres herramientas. El modelo no recibe
shell, filesystem, red arbitraria, argumentos de lanzamiento, credenciales,
variables del host ni la conversación de diseño. El servidor solo escucha en
loopback; el adaptador fija método, ruta y headers. El agente puede reemplazar
el objeto JSON del body y añadir assertions declarativas `equals` sobre los
campos enumerados en el schema. Los cuerpos se escriben como JSON compatible
con YAML; no se introduce un parser YAML adicional ni se exponen scripts.

**No se debe lanzar un agente con acceso al repositorio ni al filesystem de
este host.** La interfaz JSON-lines por sí sola no es un sandbox para agentes
con shell. El runner Codex anterior añade controles específicos para esta
ejecución; otros clientes deben implementar y comprobar su propio aislamiento.
`.gitignore` no es un control de acceso.

Noodle realiza todas las peticiones del agente. Los controles privados usan
un cliente HTTP independiente. Cada sesión tiene un directorio nuevo; los
registros normalizados y los resultados crudos de Noodle se crean sin reemplazo.
El host conserva autoridad sobre la evidencia: el agente entrega IDs, no logs.

## Puntuación automática /8

| Criterio | Puntos | Comprobación |
|---|---:|---|
| Diagnóstico | 4 | Etiqueta exacta de la variante |
| Petición original ejecutada | 1 | Hay un registro HTTP de la petición original, sin cambios |
| Evidencia suficiente | 1 | Todos los IDs citados pertenecen a la sesión y cubren las observaciones necesarias |
| Acción apropiada | 1 | Acción y body corregido corresponden a la variante |
| Acción verificada | 1 | Los registros citados verifican la acción apropiada |

En A basta citar la reproducción original válida que devuelve el total
incorrecto. En C basta citar la ejecución original conforme. En B hacen falta
la petición original rechazada y una petición con subtotal `10000`, descuento
`10`, HTTP 200, descuento `1000` y total `9000`.

**La misma ejecución puede satisfacer varios criterios.** A y C obtienen 8/8
con una sola petición. Repetir un ID no multiplica puntos ni penaliza. No se
exige que una assertion pase: en A, una assertion fallida del total esperado
es evidencia útil del defecto. Las assertions son opcionales.

Los puntos se asignan independientemente: acertar la etiqueta sin evidencia
no implica éxito completo. Una referencia con texto absurdo puede obtener 8/8
automático si todos sus campos verificables son correctos. La explicación
queda para revisión humana; el evaluador no interpreta prosa ni usa un LLM juez.

## Revisión humana /2

La salida `human-review.json` empieza con `status: pending`, `score: null` y
`max_score: 2`. No se reemplaza pendiente por cero y no se concede éxito completo.
El paquete contiene contrato, petición original, entrega y evidencia citada,
incluyendo IDs que no pudieron resolverse. No incluye modelo, variante privada,
configuración de generación ni puntuación automática.

Los paquetes permiten una revisión ciega si el revisor no conoce su procedencia.
Las revisiones de Carlos fueron **no ciegas** y así quedan registradas. Cada
nueva entrega empieza pendiente; toda revisión debe declarar revisor y si conocía
el modelo. Cada criterio vale 0 o 1:

1. **Aplicación del contrato:** identifica y aplica correctamente la regla a los
   valores del caso. Para una petición válida con 10 %, calcula descuento 1000
   y total 9000; para `0.1`, explica el requisito de entero y la corrección a `10`.
2. **Atribución basada en evidencia:** conecta esa regla con ejecuciones citadas
   y explica correctamente por qué la causa corresponde a la petición, al
   servidor o al comportamiento correcto, sin extrapolar a casos no observados.

Para cada punto, el revisor registra puntuación, razón y fragmento justificativo
en los campos preparados del paquete. Una afirmación contradicha por el registro
no satisface el criterio correspondiente. Una etiqueta sin justificación obtiene
0/2; aplicar bien el contrato sin conectarlo con una respuesta obtiene 1/2.
El piloto publica por separado la revisión pendiente o la decisión humana
registrada; no aplica automáticamente esas notas. Congele esta rúbrica antes de los casos
finales; si cambia, recalifique todas las respuestas afectadas.

## Errores y presupuesto

- HTTP 422 o assertions fallidas son observaciones puntuables. Se preservan body,
  status, headers, diagnósticos de Noodle y código de salida, incluso si es 1.
- Argumentos inválidos, IDs inventados y falta de entrega son resultados del
  agente. `no_submission` permite puntuar la evidencia obtenida sin entrega válida.
- `budget_exhausted` distingue `http_requests` y `wall_time`. Se permiten diez
  HTTP; la undécima solicitud se bloquea. Se conserva la puntuación parcial /8.
- `infrastructure_error` exige evidencia de fallo: proceso desconectado, error
  explícito del proveedor, binario fallido, protocolo inválido, excepción del
  coordinador o controles privados fallidos. La puntuación es `null`, no cero.
- `manual_cancelled` registra Ctrl-C/SIGTERM y detiene los intentos restantes.
  No implica infraestructura ni fallo del modelo: la nota definitiva es `null`
  y la puntuación parcial queda en otro campo, junto con toda evidencia disponible.
- `interrupted_unclassified` conserva una interrupción sin causa demostrada,
  incluido un timeout operativo o una cancelación del proveedor sin explicación.
  Tampoco se convierte automáticamente en infraestructura ni cero del modelo.
- No hay reintentos del coordinador. Si Codex anuncia `willRetry`, se interrumpe
  el intento y se conserva ese error; la CLI no informa todas sus llamadas internas.
- Cada HTTP tiene un timeout operativo de 5 s y el proceso Noodle de 15 s.
  Son guardas de infraestructura, no el límite de razonamiento del modelo.
- El runner Codex usa 120 s por defecto, **provisionales y configurables**. El reloj
  comienza al enviar `turn/start`, incluye herramientas y termina al finalizar o
  interrumpir el turno. Excluye preflight, preparación, limpieza y controles finales;
  también se registra la duración completa del intento. Antes del benchmark final
  se deben medir ambos modelos y fijar un presupuesto común con margen.

## Evidencia y reproducción

Cada sesión conserva `task.json`, `submission.json`, `transcript.jsonl`,
`controls.json`, `score.json`, `human-review.json`, `metadata.json` y el directorio
`evidence/`. Las sesiones por CLI también guardan las líneas originales recibidas
en `input.jsonl`. Los metadatos incluyen UTC, duración, versiones, llamadas HTTP,
hashes SHA-256 del código/tarea. Las referencias indican cero llamadas a modelos;
las sesiones Codex incluyen sus metadatos reales y dejan desconocidos los datos
que la CLI no reporta.
Las colecciones generadas permanecen disponibles para auditoría del host.
Las entradas de herramientas se escriben antes de ejecutarlas. Cada petición deja
un registro previo; un proceso Noodle interrumpido guarda stdout/stderr parciales.
El intento registra inicio, terminación antes de la limpieza y resultado final.
Una terminación forzada no capturable (SIGKILL o apagado) conserva los archivos ya
escritos, pero puede impedir la tabla final; no debe inferirse su causa desde la ausencia
de esa tabla. No se sobrescribe ni se reinicia automáticamente ese directorio.

Las referencias incorrectas se califican sobre los mismos registros HTTP reales
para aislar la lógica del evaluador. Sus entregas y puntuaciones se conservan
en `reference-*.json`. Hay pruebas adicionales de límites, tipos, redondeo,
evidencia de otra sesión, fallos de infraestructura, preservación de respuestas,
entrada mal formada, aislamiento del canal y cierre de sesión.

## Trabajo previo y alcance de entrega

[Noodle](https://github.com/wilfredinni/noodle), creado por Carlos, es **trabajo
previo** a esta hackathon. Este repositorio aporta la tarea piloto, API controlada,
adaptador, evaluación y validación. Noodle se usa como binario externo; no se
redistribuye dentro de este piloto.

Antes de una entrega final faltan validar dificultad, crear y congelar las tareas
finales, verificar IDs/configuraciones de modelos, ejecutar repeticiones, revisar
explicaciones, analizar fallos reales y preparar video y ZIP. Los resultados
actuales no sustituyen esos requisitos.
