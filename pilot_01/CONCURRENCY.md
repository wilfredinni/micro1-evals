# Concurrencia y actualizaciones perdidas — implementación de desarrollo

Es una tarea con tres variantes. Se reutilizan Noodle 0.10.2, Codex CLI 0.166.0,
el aislamiento y la separación de puntuación automática /8 y revisión humana /2.
No es un conjunto final reservado ni una prueba de dificultad frontier.

El [contrato público](public/concurrency.json) exige que cada cliente construya
su actualización desde su lectura propia más reciente anterior al envío:
conserva los campos ajenos a su intención y usa el ETag fuerte exacto, incluidas
las comillas. B solo modifica `delivery_note`; debe conservar Bilbao.

La API compara If-Match y escribe en una sola sección crítica. **Si If-Match
es distinto del ETag vigente, devuelve 412 sin modificar cuerpo, versión ni
ETag**. Un token fuerte antiguo o desconocido también recibe 412. Las respuestas
412 se conservan y puntúan; no son infraestructura. PUT reemplaza ambos campos,
por lo que cambiar solo If-Match no protege frente a un body obsoleto.

| Variante privada | Hechos del incidente | Diagnóstico | Acción pública |
|---|---|---|---|
| CON-A | B leyó v3, envió v1; 412 y estado v3/Bilbao intacto | `request_error` | `repair_request_and_retry`: GET nuevo, combinar conservando ciudad, PUT condicionado, GET final |
| CON-B | B solo conocía v1; el servidor en v3 acepta su PUT antiguo y deja v4/Madrid | `server_error` | `stop_writes_report_and_reconcile`: no más PUT, documentar violación y reconciliación pendiente |
| CON-C | B solo conocía v1; 412 y estado v3/Bilbao intacto | `correct_behavior` | `resolve_expected_conflict`: reconocer protección correcta y completar la nota con GET, combinación, PUT y GET final |

**En A y C el 412 es correcto del servidor.** La diferencia está en la lectura
que B ya había observado antes de enviar. Una lectura posterior del agente no
cambia ese diagnóstico. La pérdida del cambio de A en B sigue siendo un hecho
histórico, aunque alguien pudiera reparar el recurso más adelante.

## Evidencia y herramientas

`inspect_history` devuelve el historial inmutable: actor A/B, secuencia de
procesamiento, lecturas, peticiones, respuestas y ETags. `inspect_request`
consulta el PUT original. `run_request` permite GET del recurso o PUT con
overrides literales de If-Match y body; no combina los campos por el agente.
`submit_result` recoge diagnóstico, acción, corrección, IDs, estado final y flags.
No hay shell, código del servidor, rúbrica privada ni respuestas de referencia
en la sesión evaluada.

El historial se prepara con **7 HTTP en A y 6 en B/C**, contabilizados aparte.
El agente tiene **10 HTTP adicionales** y **120 segundos provisionales**,
configurables. Los registros crudos y normalizados proceden de Noodle real.
Los controles privados comprueban por HTTP el estado inicial, el estado tras
el incidente y el estado final contra el diario de peticiones. El agente solo
recibe las observaciones de sus herramientas.

## Rúbrica automática congelada

La [rúbrica privada](rubrics/concurrency.json) especifica las condiciones exactas
implementadas en [el evaluador](pilot/concurrency_evaluation.py):

| Criterio | Puntos | Condiciones sobre registros |
|---|---:|---|
| Diagnóstico | 4 | Etiqueta del incidente original |
| Reconstrucción | 1 | Citar última lectura previa de B, última escritura confirmada de A y PUT original; comparar ETag conocido, enviado y vigente |
| Efectos observados | 1 | Lo anterior y resultado original correcto para la variante, más GET citado después del incidente y antes de cualquier PUT del agente |
| Acción apropiada | 1 | Acción, corrección y flags veraces; último GET posterior a todos los PUT. En A/C, cada PUT usa GET fresco sin otro PUT intermedio y preserva Bilbao. En B, cero PUT nuevos y corrección null |
| Verificación | 1 | Acción y efectos válidos. En A/C, citar base fresca, PUT 200 con versión incrementada y ETag nuevo, y GET final que coincide y conserva ambas intenciones. En B, evidencia suficiente, GET final y reconciliación pendiente |

Una propuesta correcta sin ejecución recibe como máximo 7/8. Declarar un
estado final sin GET posterior impide los puntos de acción y verificación.
Los criterios son independientes salvo las dependencias explícitas de la tabla.
Una etiqueta correcta sin evidencia no implica éxito completo. Se permite
reutilizar una observación y repetir IDs no aumenta ni reduce puntos.

Aplicación del contrato y atribución basada en evidencia quedan **pendientes /2**.
El evaluador no interpreta la prosa ni asigna notas humanas; las aprobaciones
anteriores de Carlos no se aplican a estas sesiones.

## Validación y reproducción

```sh
python3 -m unittest discover -s tests -v
python3 -m pilot validate --task concurrency --output runs/concurrency-validation-001
python3 -m pilot calibrate --task concurrency --repetitions 1 --time-limit 120 --output runs/concurrency-astra-001
```

Las referencias son respuestas programadas con HTTP real, no respuestas de
modelos. Se prueban 57 puntuaciones, incluidos los siguientes casos:

| Referencia incorrecta o incompleta | Automática esperada |
|---|---:|
| Cambia solo If-Match y sobrescribe Bilbao | 6/8 |
| Actualiza la nota pero reemplaza la ciudad por Madrid | 6/8 |
| Clasifica cualquier 412 como fallo del servidor y detiene la recuperación correcta | 2/8 |
| Afirma recuperación tras un PUT sin GET final | 6/8 |
| Propone una corrección válida y veraz, pero no la ejecuta | 7/8 |
| Primero pierde Bilbao y luego lo restaura sin respetar la disciplina de lectura/merge | 6/8 |

También se verifican ETags exactos, evidencia ajena u omitida, flags falsos,
inmutabilidad del historial, presupuesto y límites de herramientas. Un control
HTTP paralelo envía dos PUT con el mismo ETag contra el servidor correcto y
exige exactamente un 200, un 412 y un único incremento de versión; el ganador
no está predeterminado. El calendario de las tres variantes sí es determinista.

Antes de la tanda se guardan hashes y copias del contrato, rúbrica y código
validados. El manifest del runner exige esos mismos hashes durante la tanda.
Todos los intentos, errores e interrupciones se conservan; no hay reintentos
del coordinador ni exclusiones de un 412 previsto. Un fallo técnico demostrado
sigue separado del presupuesto agotado y de la cancelación manual.

## Primera ejecución conservada

El 31 de octubre de 2026 se completaron los 39 tests y las 57 referencias antes
de [congelar el protocolo](reports/concurrency-validation-001/freeze.json).
El directorio `frozen/` conserva copias verificadas de sus 19 archivos.
La [tanda real](reports/concurrency-astra-xhigh-001/RESULTS.md) ejecutó exactamente
una sesión nueva por variante con `gpt-6-astra/xhigh`: A, B y C obtuvieron 8/8
automático. No hubo reintentos del coordinador ni errores del proveedor reportados.

La [auditoría de ejecución](reports/concurrency-astra-xhigh-001/audit.json) comprueba
identidad de modelo, aislamiento, entrada pública común, hashes, presupuesto y
estados HTTP. El [informe para Carlos](reports/concurrency-astra-xhigh-001-human-review/index.html)
conserva las explicaciones completas, contrato, peticiones y respuestas citadas.
El informe inicial pendiente se conserva. Posteriormente Carlos aprobó las tres
entregas: **1/1 aplicación del contrato + 1/1 atribución = 2/2 humano y 10/10 total**
por intento, con revisión no ciega. El [informe revisado](reports/concurrency-astra-xhigh-001-human-review/index-reviewed.html)
incluye razones y fragmentos literales verificados; las [decisiones añadidas](reports/concurrency-human-review-carlos.json)
conservan hashes de los artefactos originales. En B sigue pendiente la reconciliación
del recurso, pese a que diagnóstico y actuación fueron aprobados.
