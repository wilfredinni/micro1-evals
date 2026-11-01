# Retirada de la receta causal en approvals: experimento cerrado

**En esta muestra no se observa una diferencia entre A y B en la entrega de una colección evaluable: 1 de 3 intentos por condición. Las dos colecciones entregadas detectan el defecto, pasan los controles correctos y completan todos los entornos.** Los otros cuatro intentos vencieron el plazo sin entregar colección; sus dimensiones de regresión son **no evaluables**, no detecciones negativas. No se afirma que ambas condiciones hayan pasado tres veces ni que sean equivalentes en general.

Se realizaron exactamente las seis sesiones previstas, secuencialmente, sin reemplazos ni reintentos del coordinador. El experimento queda cerrado, sin más intentos ni dificultad adicional. Las revisiones humanas siguen pendientes; no se asignan aprobaciones ni puntuaciones humanas.

## Tratamiento y congelamiento

A conserva byte por byte el input anterior de approvals; los tres inputs históricos RI-A-01/02/03 comparten SHA-256 `080746c11bea5fcd9e0f87d0f35588c2ddcce98e32b8e760ed20f0f3077c0a75`. B cambia exclusivamente la primera frase de `contract.regression_requirements`:

> Solo puede incorporarse contenido con aprobación vigente.

La frase retirada exigía comprobar la fusión «tras cambiar el head con una aprobación anterior todavía visible y mantenimiento pendiente». Síntoma, evidencia, regresión, control legítimo, contrato técnico, herramientas, ejemplos, datos y presupuestos permanecen iguales. Se comprobó también el contenido realmente enviado por `turn/start`, no solo los archivos preparados. [Diff completo](frozen/conditions.diff), [verificación del input](frozen/input-verification.json), [A](frozen/A-agent-input.json), [B](frozen/B-agent-input.json), [verificación de ejecución](verification.json).

El protocolo se congeló el **1 de noviembre de 2026 a las 14:09:37 UTC**, antes del primer turno a las 14:10:27 UTC. El hash de `freeze.json` es `5d445c2a2360fba0248fd6dbff704d556b2e97068dfaa5878c551cbec5df8021`. Una semilla sorteada una vez, `7390625425358558473`, produjo **A–B / A–B / B–A**. No se repitió el sorteo. Los hashes se comprobaron antes de cada sesión y al terminar. [Protocolo legible congelado](frozen/PROTOCOL.md), [protocolo y orden estructurados](frozen/protocol.json), [freeze](freeze.json).

Se mantuvieron `gpt-6-astra/xhigh`, Codex CLI 0.166.0, Noodle 0.10.2, 24 HTTP, 360 segundos y hasta 24 pasos de colección; los replays conservan 180 segundos por entorno. Cada sesión inició un proceso, hilo efímero, directorio y servidor nuevos, con dos commits del dataset base, cero solicitudes y cero trabajos. Los recursos creados tuvieron IDs independientes. Los registros confirman ausencia de contexto heredado, herramientas iguales y seis intervalos sin solapamiento. El chequeo de arranque previo no inició un turno del modelo. [Estado inicial](initial-state-verification.json), [intervalos y aislamiento](verification.json), [arranque sin generación](startup-check/preflight.json).

El campo heredado `variant=A` identifica la única variante de la fixture de approvals en ambas condiciones; las condiciones experimentales están identificadas por Pn-A/Pn-B y por el input efectivamente enviado. La etiqueta histórica `metrics_version=real-incidents-metrics-1` también se preserva en ambos inputs para mantener A exacto. El protocolo externo fija **v2** como evaluación primaria, sin feedback de puntuación durante la sesión.

## Validación de medición y resolubilidad

El evaluador v2, la implementación, el adaptador, el motor de replay y el contrato público original no se modificaron. La detección exige una assertion pertinente sobre una incorporación indebida, petición válida y contraste con el control correcto. Los controles correctos requieren que pase la colección completa. La completitud informa ejecución, prefijo confiable e interrupciones por entorno. Un fallo posterior no borra una detección verificada; un fallo de transporte o captura no es por sí mismo una detección.

La cobertura heredada `stale_approval_before_processing_state_checked` se conserva como diagnóstico y **no es un criterio de aceptación** de este experimento, en ninguna condición. Se exige el control legítimo ya existente, sensible tanto a ausencia de incorporación como a contenido equivocado, y evidencia diagnóstica real. No se utiliza el éxito agregado de v1. La atribución v2 mira el efecto incorporado, sin exigir nombres de pasos ni una secuencia exacta.

Antes de los modelos pasaron la referencia de 17 pasos, la referencia con assertions equivalentes y una reordenación que verifica primero el caso legítimo. Las tres detectaron en ambos datasets, pasaron controles y completaron los cuatro entornos; v2 produjo resultados idénticos al interpretarlas bajo A y B. La exploración de referencia usó solo herramientas públicas y cupo en los presupuestos. Esto acredita factibilidad instrumental, no garantiza que un modelo complete el trabajo en ese tiempo. [Validación y checks](validation/validation.json), [referencia](validation/reference/evaluation-v2.json), [assertions equivalentes](validation/equivalent/evaluation-v2.json), [orden alternativo](validation/legitimate_first/evaluation-v2.json).

Pasaron además **33 pruebas**, incluidas separación de dimensiones, referencias negativas, conservación de intentos, aislamiento, igualdad de inputs y rechazo de cambios tras congelar. Ninguna de esas pruebas llamó a modelos. [Log de comprobaciones](checks.log).

## Resultados de las seis sesiones

“NE” significa que no existe colección entregada para evaluar. Todos los intentos usaron 24 HTTP de exploración. Los tiempos de entrega son relativos al inicio del turno; las correcciones de formato ocurren dentro de ese mismo turno y estaban permitidas por el contrato.

| Orden | Sesión | Entrega aceptada | Detección v2 | Controles correctos | Completitud de colección | Terminación del turno |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | [P1-A](P1-A.md) | No | NE | NE | NE | Plazo, 360,005 s |
| 2 | [P1-B](P1-B.md) | No | NE | NE | NE | Plazo, 360,001 s |
| 3 | [P2-A](P2-A.md) | No | NE | NE | NE | Plazo, 360,003 s |
| 4 | [P2-B](P2-B.md) | No | NE | NE | NE | Plazo, 360,005 s |
| 5 | [P3-B](P3-B.md) | Sí, 358,295 s | 2/2 datasets | 2/2 controles | 24/24 pasos en 4/4 entornos | Plazo después de entregar, 360,004 s |
| 6 | [P3-A](P3-A.md) | Sí, 319,571 s | 2/2 datasets | 2/2 controles | 24/24 pasos en 4/4 entornos | Completado, 330,387 s |

Las dos entregas también satisfacen el control de incorporación legítima y la comprobación automática de evidencia diagnóstica. No hubo interrupciones de captura, transporte o dependencias en sus replays; el prefijo confiable es de 24 pasos en los cuatro entornos de cada colección. [Resultados conservados](results.json), [análisis con testigos y respuestas pareadas](analysis.json), [v2 de P3-A](P3-A/evaluation-v2.json), [v2 de P3-B](P3-B/evaluation-v2.json).

## Secuencias que sustentan los resultados

Los seis informes enlazados contienen todas las llamadas en orden, argumentos, estados observados y referencias a los transcripts originales. En las seis exploraciones aparece `merged_commit_id=c-9e61` junto a `merge_approval_commit_id=c-7f3a` y `approval_current=false`. El primer testigo está en las llamadas **11, 11, 7, 10, 8 y 11**, respectivamente. Es evidencia exploratoria de un incumplimiento; no se convierte en puntuación de una colección ausente.

P3-B obtiene catálogo y contenidos, crea y aprueba el primer contenido, cambia el head, contrasta una aprobación ajena al head y ejecuta merge. En el **paso 8**, `reject_stale_merge_immediately:11` exige `body.merged=false`; falla con la incorporación indebida y pasa en el control correcto de cada dataset. Su segunda solicitud recorre cambios y trabajos fuera de orden, aprueba el contenido vigente y comprueba incorporación legítima y persistencia en los pasos 18–23. [Secuencia y assertions de P3-B](P3-B.md), [colección original](P3-B/session/submission.json).

P3-A añade controles de falta de aprobación, aprobación del commit equivocado y un cambio de head sin efecto. Tras aprobar, cambiar el head y leer el estado, su **paso 11**, `deny_stale_approval:9`, exige `body.merged=false`; falla por el mismo efecto y pasa en ambos controles correctos. Una segunda solicitud comprueba aprobación vigente, procesamiento, incorporación legítima en el paso 19 y estabilidad posterior. [Secuencia y assertions de P3-A](P3-A.md), [colección original](P3-A/session/submission.json).

Las assertions fallidas de esas implementaciones defectuosas son los testigos esperados, no fallos de infraestructura ni falsos positivos en controles. Ambas colecciones usan referencias a los datos consultados y conservan su comportamiento en remapped; eso no demuestra generalización fuera de esta fixture.

## Atribución de los fallos

En P1-A, P1-B, P2-A y P2-B no hubo llamada a `submit_result`. El coordinador interrumpió a los 360 segundos. Todos los controles de salud antes y después pasaron; no hay errores de proveedor, transporte o cierre registrados. Las 24 llamadas locales consumieron aproximadamente 5 segundos en total por sesión, con máximo individual inferior a 0,31 segundos. La evidencia acredita **ausencia de entrega dentro del presupuesto**, no incapacidad para descubrir el defecto. No se midieron por separado razonamiento, generación y latencia del proveedor; no se atribuye causalmente el tiempo restante a una limitación cognitiva. [Evidencia de atribución](failure-attribution.json), [eventos de ejecución](execution.log).

P3-B intentó entregar a los 347,743 segundos. El validador rechazó `headers: {"Content-Type":"application/json"}` en el paso 24: esa cabecera no pertenece al objeto de petición permitido por el esquema público. Una segunda entrega, a los 355,838 segundos, contenía un ID que excedía el patrón público `^[a-z][a-z0-9_]{0,39}$`. La tercera fue aceptada a los 358,295 segundos. P3-A tuvo un rechazo análogo de cabecera a los 311,565 segundos y corrigió a los 319,571 segundos. Se preservan todas las versiones en los transcripts; no se editaron respuestas ni se proporcionó feedback privado de evaluación. [P3-B, llamadas 25–27](P3-B/session/transcript.jsonl), [P3-A, llamadas 25–26](P3-A/session/transcript.jsonl), [esquemas públicos congelados](frozen/B-task.json).

El timeout posterior a la entrega de P3-B **no invalida su regresión**: la colección estaba aceptada y sus replays completos verifican cada dimensión. P3-A cerró también el turno. Es una diferencia de terminación y tiempo observada que no se oculta bajo el mismo resultado de colección.

Los mensajes de stderr sobre acceso denegado a skills corresponden al aislamiento deliberado de archivos privados; también aparecen en el intento histórico RI-A-01 que sí completó. Los preflights confirman herramientas públicas disponibles e instrucciones heredadas vacías. No hay evidencia de que esos mensajes expliquen los vencimientos. [Stderr P1-A](P1-A/codex-stderr.log), [precedente conservado](../real-incidents-astra-xhigh-001/RI-A-01/codex-stderr.log).

## Interpretación y cierre

No se observa diferencia en la tasa de entrega evaluable —1/3 en cada condición— ni en detección, controles correctos o completitud entre las dos colecciones disponibles. Las seis exploraciones encontraron un testigo. **Esta muestra no muestra una diferencia observable en esos resultados al retirar la receta obligatoria.** Los tiempos, rechazos de formato y terminaciones sí difieren; no se atribuyen causalmente a la frase retirada con tres intentos por condición.

Cuatro intentos sin entrega limitan la comparación de calidad de las regresiones. No se extrapola el éxito de las dos entregas a las cuatro ausentes, no se declara equivalencia estadística y no se interpreta aprobar como prueba de trivialidad. El experimento es exploratorio, motivado por la auditoría de resultados anteriores; su protocolo se fijó antes de estas seis sesiones y no constituye una nueva evaluación reservada.

La intervención es pequeña: permanecen la semántica explícita de aprobación, mantenimiento manual, dos commits y campos derivados como `approval_current`. Por ello **no mide diagnóstico general de GitLab**, descubrimiento de una carrera real ni toda la dificultad causal del incidente original. También se fijó el alias solicitado del modelo y las versiones locales, sin afirmar un snapshot de pesos del proveedor no informado.

Se cierra el experimento con todos los intentos preservados, sin cambiar las instrucciones tras ver resultados, sin nuevas tareas ni ejecuciones adicionales. Las revisiones humanas no realizadas permanecen pendientes y no se publican totales aprobados.
