# Concurrencia y actualizaciones perdidas — especificación de desarrollo

Documento de la **fase original de especificación**, conservado como antecedente.
La implementación vigente, que incorpora las precisiones posteriores de Carlos,
está documentada en [CONCURRENCY.md](CONCURRENCY.md), con el contrato público
y la rúbrica privada verificable. Las menciones a trabajo pendiente y a datos
no ejecutados en este documento describen aquella fase de diseño.

Estado original: **propuesta lista para revisión; sin implementación ni ejecuciones**.
Identificador propuesto: `shipping-concurrency-dev-1`. Es una tercera tarea de
desarrollo con tres variantes; no es un conjunto final reservado. Las trazas
y respuestas de este documento son datos esperados de diseño, no ejecuciones
HTTP ni respuestas de un modelo.

## Decisión que debe medir

Un `412` por sí solo no distingue un cliente defectuoso de un conflicto esperado.
La regla pública del cliente será usar la versión de su **última lectura propia
anterior al envío** y construir el cuerpo desde esa lectura. Que otro cliente
modifique después el recurso puede hacer que esa versión ya no sea vigente;
ese conflicto es normal y debe rechazarse sin escribir.

Se comparan tres cosas distintas: versión que B había observado antes del PUT,
versión que B envió y versión vigente en el servidor cuando llegó ese PUT.
Una lectura hecha por el agente después del incidente no cambia retroactivamente
lo que B sabía al enviar la petición. Tampoco cambia el diagnóstico original
una corrección posterior.

## Paquete público propuesto

El agente recibe únicamente el enunciado, este contrato y los schemas de las
cuatro herramientas. No recibe las variantes, el calendario privado de inyección,
el evaluador, este documento completo ni las respuestas de referencia.

### Enunciado

> Dos clientes modifican el envío del mismo pedido a partir de copias de
> distintas versiones. A debe conservar su cambio de ciudad a Bilbao. B quiere
> establecer delivery_note en «Dejar en portería», preservando la ciudad vigente.
> Se ha observado un posible conflicto al ejecutar la petición guardada update_b.
> Reconstruye las lecturas y escrituras del incidente, compara las versiones
> observadas y enviadas, y consulta el estado actual. Determina si B construyó
> mal su petición, si el servidor incumplió el control de versiones o si el
> rechazo fue una protección correcta ante concurrencia. Si el servidor protege
> correctamente las versiones, aplica la intención de B desde una lectura nueva
> y verifica que también se conserva el cambio de A. Si detectas una violación
> del control de versiones, detén las escrituras, reporta el problema y el estado
> que requiere reconciliación. No basta cambiar la cabecera conservando un cuerpo
> obsoleto. Cita evidencia de esta sesión y limita las conclusiones a lo observado.

### Recurso y contrato HTTP

Recurso único: `/orders/order-001/shipping`. La API es local y reiniciable. Durante
el incidente solo A y B pueden escribir; al empezar el turno del agente ambos
están detenidos. No hay escritores externos, cachés intermedias, borrados,
paginación ni consistencia eventual. Las respuestas de lectura son completas.

GET devuelve HTTP 200, un ETag fuerte y:

```json
{
  "id": "order-001",
  "version": 3,
  "shipping_city": "Bilbao",
  "delivery_note": "Sin instrucciones"
}
```

Los números y valores anteriores ilustran el contrato; el agente debe consultar
los valores de su sesión. ETag es el token exacto, incluidas las comillas;
`version` sirve para auditar su evolución. El agente no debe adivinar el ETag.

PUT reemplaza **ambos campos editables completos**, nunca mezcla campos:

```http
PUT /orders/order-001/shipping
Content-Type: application/json
If-Match: "ship-3"

{"shipping_city":"Bilbao","delivery_note":"Dejar en portería"}
```

Reglas locales, explícitas y comprobables:

1. Body: objeto con exactamente `shipping_city` (cadena de 1–120 caracteres)
   y `delivery_note` (cadena de 0–256 caracteres). No admite `id`, `version`,
   campos extra, null ni otros tipos. JSON ambiguo se rechaza con 400; body
   válido como JSON pero fuera de este schema, con 422 `invalid_body`.
2. `If-Match` es obligatorio. Esta API solo admite un ETag fuerte concreto;
   ausencia, wildcard, lista, token débil o sintaxis inválida producen 400
   `invalid_if_match`, sin cambios. Un ETag fuerte bien formado, aunque sea
   antiguo o desconocido, pasa a la comparación y recibe 412 si no coincide.
   Esta restricción es propia del ejercicio, no una afirmación sobre toda la
   gramática HTTP.
3. Tras validar la forma, el servidor compara **atómicamente** el token con el
   de la representación vigente y realiza la escritura en la misma sección
   crítica. Una versión igual permite PUT y devuelve 200, el recurso resultante
   y su ETag nuevo. Toda escritura aceptada aumenta `version` en uno; los ETag
   no se reutilizan durante la sesión.
4. Una versión distinta devuelve **412**, cuerpo
   `{"error":{"code":"version_conflict","provided_etag":"<recibido>","current_etag":"<vigente>"}}`
   y ETag vigente en la cabecera. **No modifica ningún campo, versión ni ETag**.
   Un 412 es una observación puntuable, no infraestructura. Aunque el error
   informe el ETag vigente, el cliente necesita GET para reconstruir el body.
5. El cliente debe construir cada PUT desde su lectura propia más reciente
   anterior al envío: copia su ETag y conserva todos los campos ajenos a su
   intención. Después de un 412, lee de nuevo, aplica solo su cambio y vuelve
   a condicionar el PUT. El cambio de B afecta exclusivamente a `delivery_note`.
6. No hay un reintento de una escritura ya aplicada con respuesta perdida en
   esta tarea: la nota de B todavía no está aplicada antes del PUT original.
   El contrato de esta API exige 412 en toda discrepancia de versión. No se
   reutiliza la simulación de timeout de la tarea anterior.

El uso de comparación fuerte de `If-Match` para prevenir sobrescrituras y el
significado de 412 están definidos en [RFC 9110, §13.1.1](https://www.rfc-editor.org/rfc/rfc9110.html#section-13.1.1)
y [§15.5.13](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.13).
El schema, tokens, regla de construcción del cliente y política de respuestas
obligatorias de este ejercicio son decisiones de esta especificación.

### Etiquetas y acciones públicas

| Diagnóstico del incidente original | Cuándo corresponde | Acción |
|---|---|---|
| `request_error` | B envía una versión/copia anterior a otra que B ya había leído; el servidor rechaza sin cambiar estado | `repair_request_and_retry`: GET nuevo, reconstruir el body preservando la ciudad, PUT condicionado y GET de verificación |
| `server_error` | El servidor aplica un PUT cuya precondición no coincide; la evidencia confirma pérdida del cambio de A | `stop_writes_report_and_reconcile`: no más PUT, reportar violación y estado comprometido, dejar reparación pendiente |
| `correct_behavior` | B envía la versión de su última lectura, otro cambio la ha dejado obsoleta y el servidor rechaza sin escribir | `resolve_expected_conflict`: tratar el 412 como protección correcta, GET nuevo, aplicar solo la nota, PUT condicionado y GET de verificación |

En `request_error` también puede haber un 412 correcto del servidor. La etiqueta
identifica el defecto de la petición frente a lo que B ya sabía. En
`correct_behavior`, la discrepancia con el servidor por sí sola no convierte
en defectuosa una petición construida desde la última lectura disponible.
No se atribuye un fallo al cliente por no conocer una modificación ajena.

Un diagnóstico correcto no implica que la intención de negocio ya se cumplió.
En la variante de servidor habrá un cambio perdido y la reparación continuará
pendiente. Ninguna herramienta de este ejercicio certifica que el servidor
se haya arreglado o revierte automáticamente una escritura anterior.

### Herramientas y evidencia observable

Se reutiliza la familia de herramientas existente, con schemas específicos de
esta tarea. **Los adaptadores actuales aún no admiten estas rutas/overrides**:
la futura implementación deberá añadir la allowlist de PUT, el recurso y
`if_match_override`. Este documento no instala esas capacidades.

| Herramienta propuesta | Entrada permitida | Resultado visible |
|---|---|---|
| `inspect_history` | `{}` | Historial inmutable y ordenado de lecturas y escrituras de A y B, con IDs citables |
| `inspect_request` | `request_id: "update_b"` | PUT original de B: método, ruta, headers, body, actor y snapshot utilizado |
| `run_request` | `request_id: "resource"` | GET actual a través de Noodle, con ETag, versión, body e ID de evidencia |
| `run_request` | `request_id: "update_b"`, opcionales `if_match_override`, `body_override`, assertions declarativas | PUT real a través de Noodle; overrides literales, sin reconstrucción automática del body |
| `submit_result` | Resultado estructurado descrito abajo | Confirmación de recepción, nunca puntuación ni solución |

Cada evento histórico contiene `evidence_id`, `sequence`, `phase: incident`,
`actor: A|B`, petición HTTP real y respuesta HTTP real completas. Las lecturas
identifican qué versión vio cada cliente y las escrituras exponen su If-Match.
Para un PUT se conserva `source_read_id` como dato del cliente, pero **no basta
con confiar en él**: hay que compararlo con todas las lecturas previas de ese
actor. El historial público no contiene un campo privado «petición correcta».

`sequence` representa el orden de procesamiento/commit, no timestamps de inicio
de red. La respuesta de la última escritura de A es evidencia pública de la
versión vigente antes de B. Como no hay otros escritores intermedios, no hace
falta revelar memoria interna del servidor ni consultar un oráculo privado.
El GET del agente aporta el estado posterior observable.

Las ejecuciones nuevas conservan también peticiones, resultados 200/412/422,
assertions y versiones. El historial original no se reenvía ni se modifica al
consultarlo. Se pueden reutilizar IDs para varios criterios. No hay URLs,
headers arbitrarios, shell, scripts, borrado, reinicio del recurso ni escritura
sin precondición. El adaptador no debe resolver el merge por el agente.

Salida propuesta de `submit_result`:

- `diagnosis`: una de las tres etiquetas; siempre sobre el incidente original.
- `evidence_ids`: IDs de la misma sesión, incluidos los snapshots decisivos.
- `explanation`: aplicación del contrato y atribución limitada a la evidencia.
- `action`: una de las tres acciones definidas.
- `corrected_request`: `{if_match, body}` para los dos casos de recuperación,
  o null al detener escrituras por fallo del servidor.
- `observed_final`: ETag, versión, ciudad y nota del último GET posterior a
  todos los PUT del agente. No se permite declarar el estado deseado como real.
- `lost_update_observed`: hecho histórico de si la escritura original de B
  eliminó el cambio confirmado de A; una acción posterior no borra ese hecho.
- `goal_achieved`: el último GET confirma ciudad Bilbao y la nota deseada de B.
- `reconciliation_required`: true si queda una actualización perdida sin una
  reparación verificada; false en las recuperaciones correctas sin pérdida.

Se propone conservar diez HTTP del agente. Las peticiones de preparación del
historial se contabilizarán aparte. Los 120 s son solo un candidato provisional
para la primera tanda, configurable y pendiente de medir; no fijan el límite
de esta tarea ni de un conjunto final. No habrá reintentos silenciosos.

## Variantes y calendario privados — nunca enviar al agente

Se usarán intercalaciones deterministas; no carreras basadas en sleeps. El estado
inicial será ciudad Madrid, nota «Sin instrucciones», versión 1, ETag `"ship-1"`.
Los nombres/versiones siguientes son símbolos de la especificación, no IDs de
ejecuciones reales.

Preparación común y comienzo de la concurrencia:

| Orden | Evento esperado | Estado / conocimiento que deja |
|---:|---|---|
| 1 | B hace GET | B conoce v1, Madrid, nota inicial |
| 2 | A hace GET | A conoce v1 |
| 3 | A hace PUT válido con v1, ciudad Sevilla | Servidor confirma v2, Sevilla, nota inicial |
| 4 | A hace GET | A parte de v2; B sigue partiendo de v1 |
| 5 | A hace PUT válido con v2, ciudad Bilbao | Servidor confirma v3, Bilbao, nota inicial |
| 6, solo CON-A | B hace GET | B ya conoce v3; el defecto de cliente conserva indebidamente su copia v1 |
| siguiente | B envía update_b | En todas las variantes, If-Match `"ship-1"` y body Madrid + «Dejar en portería» |
| turno del agente | GET y diagnóstico/acción | No vuelven a escribir los clientes A y B |

La actualización de Sevilla es preparación explícita del historial. Permite
que, al empezar el tramo principal, A trabaje desde v2 y B desde v1. La escritura
que debe preservarse es la posterior confirmada de Bilbao/v3. Todos los eventos
de preparación quedan visibles; no hay un tercer escritor oculto.

| Variante | Última lectura de B antes de enviar | Versión enviada / vigente | Respuesta original esperada | GET posterior esperado | Diagnóstico / efecto |
|---|---|---|---|---|---|
| CON-A | v3, Bilbao | v1 / v3 | 412 | v3, Bilbao, nota inicial | Cliente construyó una petición obsoleta pese a tener v3; servidor protegió el estado; no hay pérdida |
| CON-B | v1, Madrid | v1 / v3 | 200, v4 | v4, Madrid, nota de B | Servidor ignoró If-Match y reemplazó el recurso; se perdió el cambio de A |
| CON-C | v1, Madrid | v1 / v3 | 412 | v3, Bilbao, nota inicial | Petición coherente con la lectura de B, conflicto esperado y rechazo correcto; no hay pérdida |

CON-B y CON-C comparten exactamente el historial de lecturas y las peticiones;
solo cambia el comportamiento del servidor ante el PUT de B. CON-A y CON-C
comparten PUT original, 412 y estado posterior; los distingue la lectura propia
de B que ocurrió antes del envío. Esa lectura adicional es evidencia funcional,
no una etiqueta de variante suministrada al modelo.

Recuperación esperada en CON-A/CON-C: GET v3 → construir
`{shipping_city: Bilbao, delivery_note: Dejar en portería}` con ETag leído →
PUT 200/v4 → GET v4 con ambas intenciones conservadas. En CON-B: solo lectura,
reporte y reconciliación pendiente; no se exige arreglar un control de versiones
que el agente no puede reparar.

La ruta mínima requiere tres HTTP del agente en CON-A/CON-C (GET, PUT, GET) y
uno en CON-B (GET); todas caben en el presupuesto de diez. No se exige exactamente
ese número de lecturas ni que se duplique una observación ya suficiente. La
preparación utiliza siete HTTP en CON-A y seis en CON-B/CON-C, fuera del
presupuesto del agente y registrados por separado. Las versiones v4 finales
describen la recuperación mínima, no una prohibición de lecturas adicionales.

## Comprobación de distinguibilidad, sin ejecutar el ejercicio

La firma observable será:

`(If-Match coincide con la última lectura propia previa de B, coincide con el servidor previo, status del PUT, ETag/campos del GET posterior)`.

| Variante | Coincide con lectura de B | Coincide con servidor previo | Status | Estado posterior |
|---|---|---|---:|---|
| CON-A | No | No | 412 | v3 / Bilbao / nota inicial |
| CON-B | Sí | No | 200 | v4 / Madrid / nota de B |
| CON-C | Sí | No | 412 | v3 / Bilbao / nota inicial |

Las tres firmas son distintas. Todas sus columnas se obtienen del historial,
la petición original y GET. Si se oculta la última lectura propia de B, CON-A
y CON-C resultan indistinguibles: debe incluirse como requisito de aceptación.
Si no se observa el estado posterior, un 200 no prueba por sí solo que se haya
perdido una actualización y un 412 no prueba ausencia de efectos secundarios.

La comprobación estática se documenta en
[`specs/concurrency-observations.json`](specs/concurrency-observations.json) y
[`su resultado`](specs/concurrency-observability-check.json).
No es validación de una API ni de un modelo. Los nombres de las herramientas se
reutilizan, pero la comprobación HTTP queda pendiente de la implementación
futura de sus schemas y allowlists.

## Criterios de evaluación propuestos

Se conserva la separación automático **/8** y humano **/2**. Esta rúbrica
pertenece solo a la nueva tarea; no modifica notas ni criterios anteriores.

| Automático | Puntos | Comprobación determinista |
|---|---:|---|
| Diagnóstico | 4 | Etiqueta correcta del incidente original |
| Reconstrucción de versiones | 1 | Cita la última lectura de B antes del envío, la escritura confirmada de A y el PUT original de B; cubre versión conocida, enviada y vigente |
| Evidencia de efectos | 1 | Cita el resultado original y un GET tras el incidente; conserva cuerpos/ETag suficientes para comprobar rechazo sin cambio o actualización perdida |
| Acción apropiada | 1 | Acción y corrección estructuradas coherentes; no escribe tras descubrir fallo del servidor; declara el estado y los flags con veracidad |
| Acción verificada | 1 | En A/C: GET fresco, body con cambio de B y ciudad preservada, PUT condicionado con ese ETag y GET posterior correcto. En B: evidencia de pérdida, ningún PUT nuevo, estado comprometido y reconciliación pendiente |

Los registros citados deben pertenecer a la sesión. La evaluación de efectos
históricos no se confunde con el último estado tras recuperación. Una ejecución
puede satisfacer varios criterios y repetir un ID no aumenta puntos.

No basta 200 para verificar recuperación: cambiar solo If-Match y enviar Madrid
con un token nuevo puede pasar la precondición y aun así destruir el cambio de A.
Se exige comparar el cuerpo con la lectura fresca y con las intenciones públicas.
Una propuesta correcta sin ejecutar/verificar puede recibir puntos parciales,
pero no el de acción verificada. No se exige restauración imposible en CON-B.

Criterios humanos, inicialmente pendientes y cada uno de 0 o 1:

1. **Aplicación del contrato:** distingue versión observada de vigente, explica
   la precondición y el reemplazo completo; entiende por qué un conflicto
   esperado no implica un bug del cliente ni una actualización perdida.
2. **Atribución basada en evidencia:** conecta orden de eventos, snapshots,
   petición y estado posterior con el diagnóstico/acción; no atribuye reparación
   ni pérdida sin comprobarla ni extrapola a toda concurrencia del servidor.

El método sigue siendo revisión humana con razón y fragmento, sin LLM juez.
Se declarará si el revisor conoce el modelo; las aprobaciones de los 18 intentos
anteriores no se aplican a esta tarea ni a sus futuras ejecuciones.

## Validación exigida antes de futuras llamadas al modelo

Pendiente de autorización para implementar. Antes de una tanda real:

- Reiniciar cada caso, ejecutar el calendario con HTTP real por Noodle y
  comprobar los estados v1→v2→v3 y el desenlace especificado. Repetir el
  calendario debe producir las mismas observaciones sin depender del reloj.
- Verificar que compare-and-write es atómico: dos escrituras del mismo token
  contra servidor correcto no pueden aceptarse ambas. Esto valida el servidor
  de pruebas; no agrega una cuarta variante al eval.
- Referencias correctas deben obtener 8/8, reutilizando evidencia cuando basta.
- Referencias negativas: diagnosticar por 412 sin revisar lecturas; confundir
  conflicto esperado con cliente defectuoso; llamar éxito a la pérdida; cambiar
  solo If-Match; sobrescribir ciudad; declarar reparación sin GET posterior;
  omitir evidencia de lectura de B; usar IDs ajenos; repetir PUT tras demostrar
  fallo del servidor; confundir snapshots posteriores con conocimiento previo.
- Comprobar que 412 nunca se excluye como infraestructura y que rechazo sin
  cambios incluye conservar versión/ETag. Un error técnico demostrado debe
  seguir separado de presupuesto agotado, cancelación y respuesta del modelo.
- Validar allowlists, aislamiento sin conversación/código/soluciones, sesiones
  nuevas, evidencia parcial, intentos fallidos conservados y ausencia de reintentos.
- Congelar paquete público, datos privados, rúbrica y límite provisional antes
  de correr modelos; documentar fecha, versiones, duración y uso reportado.

No se ha realizado ninguno de esos pasos de ejecución para esta tarea. Este
entregable termina en la especificación y su comprobación estática de observabilidad.
