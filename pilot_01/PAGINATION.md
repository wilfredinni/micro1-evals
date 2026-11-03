# Paginación y completitud — cuarta tarea de desarrollo

Una tarea con tres variantes, con Noodle 0.10.2 y el mismo coordinador, aislamiento,
presupuesto de diez HTTP y límite provisional de 120 segundos. No es un conjunto
final reservado ni demuestra por sí sola dificultad para modelos frontier.

El [enunciado y contrato público](public/pagination.json) describen una exportación
marcada como completa y la incidencia sobre posibles omisiones o duplicados.
El agente elige sus comprobaciones; no recibe una receta de llamadas ni los casos
privados. Tiene `inspect_history`, `inspect_request`, `run_request` y `submit_result`.

## Contrato y conjunto estable

`GET /events?limit=3` empieza sin cursor. Cada siguiente GET copia exactamente el
`next_cursor` recibido; solo `null` termina el recorrido. Los tokens son opacos,
reutilizables en el snapshot y no se interpretan ni construyen a partir de fechas.
El adaptador codifica el valor como parámetro URL, conservando incluso `+`, `/`,
`=`, `%` y `:`. Un cursor desconocido o consulta inválida produce 400 puntuable.

El snapshot es inmutable: ocho eventos con IDs únicos no consecutivos, ordenados
por `(created_at, id)`. Tres eventos comparten un timestamp y otros dos comparten
otro: ambas agrupaciones cruzan límites entre páginas. Distintos IDs con la misma fecha se conservan.
No hay permisos diferentes, filtros, cachés ni escrituras que confundan las causas.

`GET /events/catalog` devuelve el índice completo de IDs y timestamps del mismo
snapshot, con su total. Es una fuente de pertenencia garantizada en este ejercicio;
no contiene `kind` ni sustituye las páginas que respaldan una exportación completa.
Los datos exactos y el servidor están en el host privado. El agente puede conocer
los datos mediante esos endpoints, nunca mediante el código ni el evaluador.

## Variantes privadas

| Variante | Recorrido original real | Efecto | Diagnóstico y acción |
|---|---|---|---|
| A | Inicio, inicio otra vez, cursor de segunda página; se detiene antes de null | Repite tres IDs y omite los dos últimos | `request_error` / `repair_export`: reconstruir una cadena completa; puede reutilizar páginas observadas |
| B | Sigue los dos cursores exactos hasta null | El servidor sustituye el primer elemento de página 2 por el último de página 1: ocho filas, siete IDs únicos; falta un evento con timestamp igual | `server_error` / `report_server_defect`: documentar, identificar omisión/duplicado y dejar reparación pendiente |
| C | Sigue los cursores exactos hasta null | Ocho eventos únicos completos y ordenados, incluidas fechas repetidas | `correct_behavior` / `accept_export`: confirmar sin cambios innecesarios |

Cada incidente se genera mediante **tres HTTP reales de Noodle**, fuera de los
diez adicionales del agente. El historial contiene todos los requests/responses,
su orden y sus IDs. La exportación original es la concatenación literal de las
respuestas. Los controles privados comprueban catálogo y las tres páginas antes
y después por HTTP con un cliente independiente; la anomalía B es la esperada
del ejercicio, no un fallo de infraestructura.

El estado completo es observable: solicitudes y continuidad de cursores distinguen
el fallo del cliente; catálogo y páginas muestran la anomalía del servidor; el
recorrido correcto incluye cada ID exactamente una vez. Las firmas observables
de A/B/C se verifican distintas en las referencias.

## Evaluación congelable

La [rúbrica privada](rubrics/pagination.json) se implementa en
[pagination_evaluation.py](pilot/pagination_evaluation.py), solo en el host:

| Criterio automático | Puntos | Condición verificable |
|---|---:|---|
| Diagnóstico | 4 | Etiqueta correcta del incidente original |
| Reconstrucción | 1 | Catálogo y todo el historial citados; omisiones, duplicados y validez de la cadena original coinciden con registros reales |
| Evidencia de paginación | 1 | Páginas citadas forman una cadena desde inicio hasta null, con cursores exactos, snapshot/total coherentes y límite de tres |
| Acción | 1 | Acción correspondiente y resultado declarado fiel a las páginas seleccionadas, conservando orden y multiplicidad; flags veraces |
| Resultado verificado | 1 | Los tres criterios anteriores pasan; A/C exportación realmente completa, B defecto demostrado con reparación pendiente |

Las listas de IDs afectados admiten cualquier orden, cada ID una vez. `result.ids`
es la concatenación literal; no se pueden rellenar ausentes desde el catálogo ni
ocultar duplicados. `page_evidence_ids` ordena un recorrido elegido por el agente;
puede usar evidencia histórica, nueva o ambas. Se permite reutilizar una ejecución
para varios criterios. Un diagnóstico correcto sin evidencia solo obtiene 4/8.

Aplicación del contrato y atribución basada en evidencia valen un punto humano
cada una, siempre pendientes hasta revisión explícita. El código no juzga prosa.
Una explicación absurda con campos verificables correctos puede obtener 8/8
automático: la validación conserva esa referencia para mostrar este límite.

## Validación antes de modelos

La referencia recibe únicamente una función para llamar herramientas públicas:
no recibe variante, sesión, memoria del servidor, datos privados ni claves de cursores.
Se prueba con dos estrategias: recorrido nuevo (cuatro HTTP) y reutilización de
historial (dos HTTP en A, uno en B/C). Todas caben en diez HTTP sin ayuda externa.

Las referencias negativas incluyen: cursor/recorrido incorrecto, parada temprana,
repetición de página ejecutada realmente, interpretar una fecha como cursor (400),
contar ocho filas como prueba de completitud, deduplicar sin recuperar el ausente,
eliminar IDs distintos con igual timestamp, atribución equivocada, evidencia
inventada/ajena/no citada y afirmar completitud sin páginas suficientes. También
se prueban la inmutabilidad, caracteres de cursor, presupuestos, límites del
adaptador y conservación de evidencia ante cancelación manual.

```sh
python3 -m unittest discover -s tests -v
python3 -m pilot validate --task pagination --output runs/pagination-validation-001
python3 -m pilot calibrate --task pagination --repetitions 1 --time-limit 120 --output runs/pagination-astra-001
```

Antes de ejecutar modelos se conservan hashes y copias de contrato, rúbrica y
código validados. El runner comprueba esos hashes durante toda la tanda. Cada
intento usa una sesión independiente de `gpt-6-astra/xhigh`, sin repositorio,
soluciones, instrucciones heredadas ni MCP activos. No hay reintentos silenciosos;
fallos, cancelaciones y evidencia parcial se conservan con sus estados separados.

La identidad del modelo, configuración, fechas, herramientas, tiempos, HTTP y
tokens reportados quedan en los artefactos. El costo monetario de la suscripción
y las llamadas internas del proveedor no se infieren: permanecen desconocidos.

## Validación conservada y congelación

La [validación real](reports/pagination-validation-001/validation.json) pasó las
61 referencias, con seis soluciones completas mediante la interfaz pública y
estados HTTP estables antes/después. La suite completa pasó 45 tests, incluidas
las otras tres tareas, en 114,174 segundos; su [salida original](reports/pagination-validation-001/unit-tests.log)
queda conservada. Estas pruebas no consumieron llamadas a modelos.

El [registro de congelación](reports/pagination-validation-001/freeze.json) fija
las versiones y los hashes de 24 archivos antes de empezar la tanda. `frozen/`
contiene sus copias verificadas. La validación de referencias duró 18,366 segundos;
las soluciones de referencia consumieron 4 HTTP con recorrido nuevo y 2/1/1
HTTP al reutilizar el historial de A/B/C, respectivamente.

## Primera tanda de modelos

El 31 de octubre de 2026 se ejecutó exactamente un intento por variante con
`gpt-6-astra/xhigh`. Los tres obtuvieron 8/8 automático en 23,443 / 24,822 / 22,370
segundos y usaron 2/1/1 HTTP. A reutilizó dos páginas del historial y obtuvo la
terminal; B y C reutilizaron las tres páginas originales y consultaron el catálogo.
No hubo reintentos del coordinador ni errores del proveedor reportados.

Los [resultados y entregas](reports/pagination-astra-xhigh-001/RESULTS.md),
la [auditoría de aislamiento y conservación](reports/pagination-astra-xhigh-001/audit.json)
y el [informe de revisión humana](reports/pagination-astra-xhigh-001-human-review/index.html)
están disponibles. El paquete inicial pendiente se conserva. Carlos aprobó después los tres intentos,
con revisión no ciega: **1/1 contrato + 1/1 atribución = 2/2 humano y 10/10 total**
por intento. Las [decisiones registradas](reports/pagination-human-review-carlos.json)
y el [informe revisado](reports/pagination-astra-xhigh-001-human-review/index-reviewed.html)
contienen razones y fragmentos literales verificados. Las próximas ejecuciones
empiezan pendientes y no heredan esta aprobación.
