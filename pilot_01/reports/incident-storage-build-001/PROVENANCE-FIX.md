# Corrección precongelación: procedencia de la base de comparación

La revisión independiente encontró un falso positivo de cobertura: una variante de referencia mantenía la detección del objeto A, pero para B sólo capturaba el objeto después de recuperar la lectura y lo comparaba consigo mismo en otro GET. El evaluador anterior conservaba el valor esperado y perdía su procedencia temporal. En los controles correctos el valor coincidía con el objeto anterior al rechazo, por lo que concedía indebidamente cobertura a las condiciones If-Match aunque esa comparación también pasaba con B ya corrompido.

La [evidencia original del revisor](../real-incidents-development-001/independent-review/storage-controls-summary.json), la validación inicial y sus registros HTTP se conservan. No había intentos de modelo ni congelación de esta tarea al corregirlo.

## Cambio

Cada valor capturado conserva ahora el índice de la observación HTTP de la que procede. Para acreditar preservación, la comparación posterior debe utilizar una base anterior al PUT que debía rechazarse. Una captura mutable posterior no basta aunque coincida en el control correcto. Se aceptan tanto igualdad del objeto completo como igualdad de sus campos id/value/etag, sin depender de nombres de pasos, capturas o un orden total prefijado.

Los datos de `/fixture` son entradas iniciales públicas inmutables: se permite volver a leerlos después del intento si sus valores corresponden al objeto anterior. Para persistencia de una escritura legítima se permite capturar el objeto en la respuesta de esa misma escritura; esa comprobación tiene una obligación diferente de preservar el estado anterior a un rechazo.

El contrato público explicita esa diferencia antes de congelarse. No se cambian datos, implementación defectuosa, controles correctos, límites ni referencia original. Se incorpora el negativo `late_capture_cannot_prove_preservation` y el positivo equivalente por campos. Otro positivo comprueba que releer el fixture inmutable después del intento es válido.

## Validación nueva

Los tres controles adicionales se ejecutan mediante Noodle y HTTP real en las dos implementaciones y ambos conjuntos de datos: doce replays. El negativo tardío debe conservar la detección de A, pero perder cobertura de preservación If-Match en ambos controles correctos y, por tanto, éxito completo. Las dos formas equivalentes deben aprobar los correctos y detectar los defectuosos. Las seis pruebas de la familia incluyen además la referencia original y los negativos previos.

El worktree base todavía usa el motor común previo a las tareas de incidentes. Su prueba del evaluador compone la cobertura de la familia sobre los registros HTTP reales guardados, de la misma forma que lo hará el coordinador al integrar. Se conservan tanto el resultado base como el resultado con cobertura en archivos distintos; no se sobrescriben replays. El cierre integrado debe volver a comprobarse con el motor compartido del coordinador.

No se ejecutaron modelos ni se registraron decisiones humanas. El alcance sigue siendo una adaptación lógica, no MinIO ni quorums físicos.

Resultado: **6 tests pasaron en82,059segundos**. El negativo tardío perdió cobertura If-Match en ambos controles correctos y quedó sin éxito completo, aunque conservó la detección debida a A. Las alternativas por campos y por fixture inmutable aprobaron los correctos y detectaron ambos defectuosos. Véase [resumen y hashes](provenance-fix-summary.json); cero llamadas al modelo y cero incidencias de infraestructura.
