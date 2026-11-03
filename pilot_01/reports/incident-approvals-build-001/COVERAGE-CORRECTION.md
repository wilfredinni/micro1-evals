# Corrección de cobertura antes de congelar

El revisor independiente encontró un P1: una assertion `body.merged_content not_equals '__unrelated_sentinel__'` podía recibir cobertura del control legítimo aunque también pasara si no se hubiera incorporado contenido. El criterio inicial solo comprobaba el campo al que se dirigía una assertion que pasó. Esto debilitaba el éxito completo. Ningún modelo había ejecutado esta tarea.

Se conserva íntegra la validación inicial y la evidencia del revisor en el informe consolidado. No se recalifica ni sustituye ningún intento histórico.

## Cambio

`assess_coverage` ahora comprueba sensibilidad semántica sobre las respuestas correctas reales guardadas. Para el rechazo, las assertions deben detectar la incorporación indebida. Para el control legítimo deben distinguir tanto ausencia de incorporación como incorporación del otro commit y contenido del catálogo público.

Las capturas se recalculan en esos controles sobre registros para impedir que una comparación entre un resultado y una copia capturada de ese mismo resultado acredite la obligación. Solo se consideran assertions que pasaron realmente en Noodle, sobre el estado incorporado. El resultado identifica las assertions que rechazan cada contrafactual. Este análisis no cuenta como HTTP adicional, reproducción del defecto ni resultado de un modelo.

El contrato público declara las obligaciones semánticas: comprobar incorporación, correspondencia con lo aprobado y rechazo de incorporación indebida. No exige una secuencia u operador concretos. La referencia alternativa con dos desigualdades —no nulo y distinto del otro contenido del catálogo de dos commits— también pasa; las comparaciones vacías o triviales no.

## Validación nueva mediante HTTP real

La comprobación final pasó en **34,434 s**. Ejecutó **22 colecciones, 374 HTTP**: referencia y alternativa equivalente, siete negativos de cobertura sobre ambos datasets y los cuatro replays correcto/defectuoso de la alternativa. Ambas referencias conservan cobertura completa; los siete negativos carecen de al menos una obligación pertinente. La alternativa pasa los controles correctos y detecta el defecto con ambos datasets.

| Control de cobertura | Base | Remapped |
|---|---|---|
| Referencia original | Pasa | Pasa |
| Desigualdades equivalentes | Pasa | Pasa |
| Sin assertions del caso legítimo | Rechazado | Rechazado |
| `not_equals` a sentinel ajeno | Rechazado | Rechazado |
| Solo contenido no nulo | Rechazado | Rechazado |
| Solo distinto del otro contenido, permite null | Rechazado | Rechazado |
| Autocomparación con contenido capturado de la fusión | Rechazado | Rechazado |
| Rechazo sin assertions | Rechazado | Rechazado |
| Rechazo con desigualdad trivial | Rechazado | Rechazado |

- [Resultados y testigos de cobertura](coverage-correction-smylc3s9/coverage-correction.json).
- [Replays de la alternativa equivalente](coverage-correction-smylc3s9/equivalent-replays/evaluation.json).
- [Hashes actuales y resumen verificable](coverage-correction-validation.json).
- [Validación inicial preservada](REPORT.md).

La validación utiliza el motor común disponible en la rama del constructor más el control familiar directo. El coordinador debe volver a verificar el resultado integrado de `full_success`, que también exige esta cobertura, antes de congelar. No se modificaron componentes compartidos. Cero modelos y cero aprobaciones humanas nuevas. Pendiente la comprobación independiente final.
