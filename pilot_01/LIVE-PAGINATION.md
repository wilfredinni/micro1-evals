# Paginación y cambios concurrentes

Caso compuesto de desarrollo con dos escenarios privados, A defectuoso y B control correcto. No es un benchmark held-out ni una evaluación de modelo. Reutiliza `Session` y `Adapter`; todos los HTTP del agente pasan por Noodle 0.10.2, incluidos avances y errores. Cada sesión tiene su propio servidor en `127.0.0.1:0` y estado independiente.

La exportación fija un snapshot y queda pausada tras la primera página. Una transacción lógica inserta una fila antes del límite de página, borra una fila todavía no leída y actualiza otra. Una vista viva posterior muestra cambios permitidos. Ese historial inicial es semánticamente idéntico en A/B; todavía no contiene la continuación que permite distinguirlos.

En A, la continuación usa offset sobre la colección viva mientras conserva metadatos del snapshot antiguo: repite una fila, omite la borrada y devuelve una versión nueva de otra. En B, el snapshot conserva correctamente sus filas completas y orden. La discrepancia de la vista viva por sí sola nunca se puntúa como defecto.

El agente consulta un manifiesto inmutable del snapshot y el journal del intervalo de revisiones. El manifiesto contiene cantidad y SHA256, pero no un catálogo. `summarize_pages` concatena exclusivamente páginas HTTP ya observadas, devuelve IDs, multiplicidad, revisiones y SHA256, sin consultar estado privado ni consumir HTTP. El agente compara esos valores con el sello de la misma exportación. No necesita una calculadora ni implementar SHA256. Los before-images del journal permiten nombrar la omisión y el cambio de versión sin inferir IDs invisibles.

Los cursores se emiten como tokens opacos y se validan dentro de su snapshot. Reconsultar una página es válido; fabricar un cursor o usar uno de otra exportación devuelve HTTP 400 y consume presupuesto. La vista viva tiene una garantía más débil y sus páginas no sirven para completar una cadena snapshot.

`diagnosis` es un array de causas independientes: `client_cursor_misuse` y `server_snapshot_drift`, o `[]` si el comportamiento es correcto. El fixture inicial deja la exportación pendiente y no comete un error del cliente. El evaluador también permite ambas causas, cubiertas por una prueba que reutiliza HTTP reales y modifica explícitamente el informe original para probar esa rama; eso no crea un tercer escenario.

La acción puede certificar el original, reparar un recorrido del cliente, certificar explícitamente otra exportación o informar un resultado incompleto. Certificar otro snapshot no cumple retroactivamente la garantía original ni repara el mecanismo: A mantiene `repair_pending=true`. Deduplicar, completar con filas del journal o comparar cantidades sin sello no certifica una exportación.

Se puntúan 8 puntos automáticos y quedan 2 humanos pendientes. Una entrega veraz de A con la cadena defectuosa y acción `report_incomplete` puede obtener 8/8 sin inventar recuperación. El informe humano juzga la explicación causal y la aplicación del contrato. El resultado automático no demuestra calidad de esa explicación.

## Archivos y ejecución

Entradas públicas de integración: `LivePaginationSession`, `serve_live_pagination(variant)` y `validate_references(output)`. El solver de referencia está separado en `pilot/live_pagination_reference.py`; `solve(tool, packet)` y las políticas alternativas reciben exclusivamente herramientas y el paquete público. No consultan sesión, variante, archivos, fixtures ni evaluador.

Desde este checkout, con una carpeta de salida nueva:

```sh
TMPDIR="$PWD/runs/tmp-live_pagination" /Users/carlos_montecinos/.pyenv/versions/3.14.3/bin/python3 -m pilot validate --task live_pagination --output reports/build-live-pagination-001/validation-NNN
TMPDIR="$PWD/runs/tmp-live_pagination" /Users/carlos_montecinos/.pyenv/versions/3.14.3/bin/python3 -m unittest tests.test_live_pagination -v
```

La validación preserva HTTP raw, peticiones, respuestas, transcripciones, controles antes/después, entregas positivas y negativas, scores, tiempos y hashes. No sobrescribe carpetas. Hay tres políticas por escenario: principal, relectura y snapshot nuevo, y reporte pendiente cuando se demuestra el fallo. Ninguna llama a modelos.

El presupuesto es 10 HTTP nuevos y 120 segundos provisionales. El setup tiene 3 HTTP separados. Los tiempos de referencia son costes de scripts/herramientas, no una calibración de latencia ni dificultad de un modelo. El coordinador conserva la responsabilidad del aislamiento del runtime, integración, revisión independiente y seis sesiones de modelo posteriores.
