# Noodle API Diagnosis — piloto micro1

Piloto local de una tarea de diagnóstico con tres variantes. Mide si un agente
contrasta petición, contrato y respuesta para atribuir el problema al cliente,
al servidor o confirmar el comportamiento observado. **No constituye todavía
un benchmark final ni evidencia de limitaciones de modelos frontier.**

El enunciado pide explícitamente subtotal de **10000 centavos y descuento del
10 %**. `POST /orders/quote` es una operación sin efectos persistentes. Cada
sesión inicia una API nueva en loopback y una colección Noodle independiente.

## Estado y resultados

- Implementados: API, adaptador fijo, coordinador JSON-lines, registros originales,
  controles privados antes/después y evaluador automático.
- [Resultados de referencias](reports/validation/RESULTS.md) y
  [detalle JSON](reports/validation/validation.json): respuestas programadas
  correctas e incorrectas, con HTTP real mediante Noodle.
- Puntuación **automática /8** y **revisión humana pendiente /2**, por separado.
  No se publica un total /10 mientras falte la revisión.
- Se ejecutó una sesión independiente de **gpt-6-astra/xhigh** mediante Codex CLI
  y la suscripción de ChatGPT. Obtuvo **8/8 automático** en la variante A; la
  revisión humana sigue pendiente /2. Véase el
  [informe de la primera ejecución](reports/astra-xhigh-001.md).
  Opus 5.5 todavía no se ha ejecutado.
- Los **120 segundos son un candidato**, no un límite activo. Las duraciones de
  referencias no sirven para calibrar latencia de razonamiento de modelos.
- Hay una tarea con tres variantes de desarrollo; no seis tareas finales.

## Dependencias y ejecución

Python **3.11 o posterior**, biblioteca estándar, y **Noodle 0.10.2** en PATH.
La implementación comprueba la versión exacta de Noodle. Validado localmente con
Python 3.14.3. No se requieren paquetes pip ni claves de modelos para el piloto.
Consulte la [documentación de Noodle](https://noodlerest.dev/)
y compruebe `noodle --version` antes de ejecutar. También puede señalar un binario
mediante `NOODLE_BIN`.

Desde la raíz del proyecto:

```sh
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

Este runner usa `codex app-server` por stdio y registra como herramientas
dinámicas exclusivamente `inspect_request`, `run_request` y `submit_result`.
El coordinador ejecuta esas herramientas mediante el adaptador existente. No
resuelve la tarea ni envía correcciones, sugerencias o respuestas de referencia.
Usa `thread/start`, nunca resume ni fork; confirma que no existe padre ni
fuente de instrucciones externa. Tanto thread/start como turn/start llevan
`environments: []`; no se habilita acceso al entorno ni raíces de workspace.

Un sandbox de macOS bloquea además la lectura del repositorio, sesiones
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

Carlos revisará los paquetes en orden mezclado y sin conocer el modelo que los
produjo, cuando existan ejecuciones de modelos. Cada criterio vale 0 o 1:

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
El piloto publica la revisión pendiente; no contiene un comando que invente
o aplique automáticamente esas notas. Congele esta rúbrica antes de los casos
finales; si cambia, recalifique todas las respuestas afectadas.

## Errores y presupuesto

- HTTP 422 o assertions fallidas son observaciones puntuables. Se preservan body,
  status, headers, diagnósticos de Noodle y código de salida, incluso si es 1.
- Argumentos inválidos, IDs inventados, falta de entrega o agotamiento del
  presupuesto de 10 HTTP son resultados del agente, no errores de infraestructura.
- Fallos del binario, transporte o controles privados invalidan la ejecución:
  `status: infrastructure_error`, puntuación automática `null`, no cero.
  Es un estado de ejecución no utilizable, no una atribución causal al modelo.
  Revise los logs antes de diagnosticar un timeout y conserve los intentos fallidos.
- Cada HTTP tiene un timeout operativo de 5 s y el proceso Noodle de 15 s.
  Son guardas de infraestructura, no el límite de razonamiento del modelo.
- No hay límite de sesión de 120 s activo. Antes del benchmark final, se deben
  medir tiempos completos de ambos modelos en desarrollo, fijar un presupuesto
  común con margen y documentar cualquier truncamiento.

## Evidencia y reproducción

Cada sesión conserva `task.json`, `submission.json`, `transcript.jsonl`,
`controls.json`, `score.json`, `human-review.json`, `metadata.json` y el directorio
`evidence/`. Las sesiones por CLI también guardan las líneas originales recibidas
en `input.jsonl`. Los metadatos incluyen UTC, duración, versiones, llamadas HTTP,
hashes SHA-256 del código/tarea. Las referencias indican cero llamadas a modelos;
las sesiones Codex incluyen sus metadatos reales y dejan desconocidos los datos
que la CLI no reporta.
Las colecciones generadas permanecen disponibles para auditoría del host.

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
