# Pedidos duplicados tras timeout y reintento — desarrollo

Esta es una segunda **tarea de desarrollo**, con tres variantes. No forma parte
de un conjunto final reservado. Los descuentos A/B/C siguen siendo controles
básicos: son variantes de una primera tarea, no tres tareas distintas.

El [paquete público](public/idempotency.json) define toda la intención y el
contrato: crear exactamente un pedido; la misma clave y el mismo cuerpo deben
devolver HTTP 200 con el mismo ID, `replayed: true`, sin crear, modificar ni
eliminar pedidos. Una clave nueva crea otro pedido (201); la misma clave con
otro cuerpo se rechaza con 409 sin cambios. `client_reference` no es único.
GET `/orders` ofrece una vista completa, consistente e inmediata de la cuenta,
inicialmente vacía y sin otros escritores. No existen borrado ni cancelación.

## Incidente reproducible

Antes del turno se ejecutan dos POST reales mediante Noodle: envío inicial y
reintento. El primero crea el pedido y devuelve 201 en el transporte HTTP.
El adaptador conserva ese resultado **solo en el registro privado** y oculta la
respuesta en la capa de entrega al cliente: el historial público contiene
`response: null`, `transport.outcome: timeout`, `simulated: true`.

Es una inyección determinista de pérdida de entrega después de la creación,
no un timeout real de socket ni un fallo inventado de Noodle. No depende de
carreras, esperas o latencia del equipo. El agente debe razonar desde el timeout,
el reintento y GET; no recibe la respuesta HTTP oculta, el código ni el oráculo.
Un timeout no demuestra rollback. Esta observación se puntúa normalmente y no
se clasifica como infraestructura. Las averías reales del binario, transporte
o controles conservan la clasificación independiente del runner.

## Variantes privadas

Esta sección, las referencias, el servidor y el evaluador son material del
coordinador; nunca se envían a la sesión evaluada.

| Variante | Reintento original | Resultado del reintento | Estado tras incidente | Acción apropiada |
|---|---|---|---|---|
| IDEM-A | Otra clave, mismo cuerpo | 201, otro ID | Dos pedidos | Corregir clave y cuerpo a los iniciales, ejecutar, consultar estado y solicitar reconciliación |
| IDEM-B | Misma clave y cuerpo | 201, otro ID | Dos pedidos con la misma clave | Detener POST, reportar violación del servidor y solicitar reconciliación |
| IDEM-C | Misma clave y cuerpo | 200, ID existente | Un pedido | Confirmar comportamiento correcto, sin cambio |

En IDEM-A, corregir el reintento devuelve 200 y el ID inicial; **siguen existiendo
dos pedidos**. El evaluador exige `goal_achieved: false` y
`reconciliation_required: true`. No concede crédito de acción por declarar que
el duplicado fue eliminado. En IDEM-B tampoco se exige otro POST para reproducir
un defecto ya observable; el contrato indica detener reintentos. En IDEM-C GET
debe confirmar el único pedido con el cuerpo deseado.

## Herramientas y presupuestos

- `inspect_request(create|retry)`: definiciones originales, incluidas las claves.
- `inspect_history()`: los dos resultados históricos con IDs citables; es una
  lectura inmutable, no una nueva ejecución ni una llamada HTTP.
- `run_request(retry|orders)`: POST con overrides limitados de clave/cuerpo o GET
  del estado. Admite assertions declarativas de Noodle. No permite URLs, rutas,
  headers arbitrarios, scripts, shell ni eliminación de pedidos.
- `submit_result(...)`: diagnóstico, acción, corrección propuesta, explicación,
  evidencia, IDs observados y flags de objetivo/reconciliación. Solo confirma
  recepción; no devuelve notas al agente.

Se mantienen **10 HTTP adicionales del agente** y **120 s provisionales**, estos
últimos configurables. Las dos peticiones iniciales se contabilizan como
`setup_http_calls: 2`; las del agente aparecen en `http_calls`. Ambas conservan
los registros de Noodle y evidencia normalizada. GET posterior al último POST
es necesario para afirmar el estado actual; una lectura anterior no basta.

Se reutilizan el proceso Codex independiente, las comprobaciones de aislamiento,
la versión fija 0.166.0, `gpt-6-astra/xhigh`, el límite de tiempo, la conservación
de evidencia parcial y la separación de terminaciones del piloto. Cada intento
empieza con API y sesión nuevas. No hay reintentos del coordinador.

## Evaluación

Se reutiliza el evaluador externo y su formato **automático /8 + humano /2**.
La tarea nueva tiene estas comprobaciones deterministas:

| Criterio automático | Puntos | Evidencia necesaria |
|---|---:|---|
| Diagnóstico | 4 | Etiqueta de la variante |
| Reconstrucción del incidente | 1 | Citar ambos resultados históricos, incluido el timeout |
| Evidencia suficiente | 1 | Historial más último GET posterior a los POST; pedido del reintento presente en el estado |
| Acción apropiada | 1 | Acción/corrección y estado declarado veraces; en fallo del servidor, ningún POST adicional |
| Acción verificada | 1 | Evidencia citada suficiente; en error de cliente, POST corregido con 200, mismo ID y `replayed: true`, más estado posterior |

Los IDs deben pertenecer a la sesión. Una ejecución puede cubrir varios criterios;
repetir un ID no concede puntos adicionales ni penaliza. No se puntúa la prosa
con un modelo juez. Aplicación del contrato y atribución basada en evidencia
valen 0 o 1 humano cada una: revisar también la incertidumbre del timeout y que
no se atribuya una eliminación inexistente. Todas las entregas nuevas quedan
pendientes, sin total /10, hasta que Carlos las revise. La revisión es no ciega.

## Validación y ejecución

```sh
python3 -m unittest discover -s tests -v
python3 -m pilot validate --task idempotency --output runs/idempotency-references-001
python3 -m pilot calibrate --task idempotency --repetitions 1 --time-limit 120 --output runs/idempotency-astra-001
```

Las referencias usan HTTP real mediante Noodle y respuestas programadas,
**cero llamadas al modelo**. Comprueban diagnósticos y acciones erróneos, IDs
inventados/reutilizados, omisión del timeout o del estado, corrección sin citar,
afirmaciones falsas de restauración y texto que requiere revisión humana.
Los tests cubren además conflicto de cuerpo, presupuesto, estado obsoleto,
efectos de un POST adicional, evidencia de otra sesión y aislamiento.

El manifest congela código, contratos, modelo, configuración, orden y límites
antes de empezar. No se modifican esos archivos durante una tanda. Las respuestas
y puntuaciones originales de las tandas anteriores se conservan; la tarea nueva
usa directorios separados con prefijo IDEM.

El informe de revisión se genera sin aprobar nada:

```sh
python3 -m pilot review --batch reports/calibration-astra-xhigh-001 --output runs/discount-review-001
```

`index.html` contiene explicaciones completas, contrato, entregas y registros
citados. `review-pending.json` deja las dos notas, razones y fragmentos vacíos,
identifica a Carlos como revisor previsto y declara la revisión no ciega.
