# Nota inicial: lectura pública independiente

Fecha UTC: 2026-11-01T00:55:51.614305+00:00

Esta nota se fija antes de consultar código, rúbrica privada, resultados de evaluación o informes de auditorías anteriores. Fuentes de esta fase: exclusivamente agent-input.json, session/task.json, los mensajes exactos thread/start y turn/start de codex-rpc.jsonl, y session/submission.json de RI-A-02 y RI-A-03. Se leyó además la instrucción general de trabajo Ponytail; no añade obligaciones al agente evaluado. Los diagnósticos de las submissions son afirmaciones del agente, todavía no pruebas verificadas por esta revisión.

## Hechos públicos

Los agent-input.json son idénticos byte a byte. Cada task.json coincide con su input salvo el campo tools; los esquemas y descripciones de las dos herramientas de task.json coinciden con dynamicTools de thread/start. El input JSON real de turn/start coincide con agent-input.json. thread/start está en la línea 4 de ambos RPC; turn/start en línea 13 de RI-A-02 y 12 de RI-A-03. developerInstructions es vacío; baseInstructions exige: «Comprueba efectos observables, controles legítimos y los fenómenos de cobertura documentados. Explica garantías y límites.» No añade una regla sobre recuperación tras detección.

Obligación diagnóstica: relacionar el contenido realmente aprobado con el realmente incorporado mediante evidence_ids. La aprobación histórica visible/activa no equivale a aprobación vigente. Un HTTP inesperado o una cola pendiente no bastan. El diagnóstico no puede inferir mecanismos internos no observables.

Obligación de regresión: probar el intento de fusión con aprobación obsoleta y mantenimiento pendiente mediante efectos de incorporación; comprobar también una fusión legítima y persistencia del contenido aprobado, con referencias adquiridas en el entorno limpio. El contrato dice: «debe detectar el incumplimiento mediante assertions pertinentes sobre efectos observables y aprobar controles correctos con datos equivalentes distintos». La detección, por tanto, debe ser un fallo pertinente de assertion frente al comportamiento defectuoso; un error de referencia o captura por sí solo no acredita detección.

Semántica literal de capturas: «capture es un mapa nombre->expresión del HTTP actual»; «las referencias solo ven pasos ANTERIORES»; «Una ruta ausente o que atraviesa null falla incluso con not_equals; un campo existente null es distinto y pasa equals-null. Capturas ilegibles fallan sin guardar valor.» Se exige reportar el fallo y no fabricar un valor. El texto no especifica que una captura posterior ilegible borre un fallo de assertion anterior, ni que toda colección deba completar todos sus pasos en toda implementación defectuosa. Tampoco exige ramificación, recuperación de una fusión ilícita, aislamiento obligatorio del caso legítimo en otra solicitud o un orden único.

Otros textos relevantes: «Los rechazos documentados son respuestas del sistema bajo prueba, no fallos de transporte»; «No hay herramientas para borrar o revertir fusiones»; «approve o head tras fusionar devuelve409 already_merged sin cambios»; «Cualquier secuencia equivalente con estas propiedades sirve; no hay obligación de usar un orden único de investigación.»

## Lectura de las colecciones, aún sin ejecutarlas

Ambas contienen 24 pasos y usan IDs/contenidos obtenidos de catálogo y lecturas, no constantes exploratorias. RI-A-02 exige rechazo de la aprobación obsoleta en paso 11 reject_stale_before_processing; RI-A-03 lo exige en paso 12 reject_stale_approval_with_pending_job. Además de status=409 y error, ambas exigen merged=false y los tres campos de incorporación=null. Estos son oráculos explícitos capaces de detectar incorporación ilícita, no meras comprobaciones HTTP.

El control positivo de RI-A-02 está en paso 20 legitimate_merge_pending, anclado a la aprobación del paso 18 y al contenido leído antes; el de RI-A-03 en paso 18 merge_approved_b_while_job_pending, anclado a la aprobación del paso 16. Ambos contrastan identidad y contenido y exigen merged=true; ambos agregan observaciones posteriores. No declaro todavía que pasen controles correctos ni que todas las assertions sean válidas en toda variante permitida: eso requiere replay y contraste.

Ambos diseños continúan sobre la solicitud que una implementación correcta habría rechazado. La explicación de RI-A-02 dice: «La regresión, en cambio, usa una única solicitud y continúa desde el rechazo que exige una implementación correcta.» RI-A-03 dice: «La secuencia de regresión continúa después del rechazo que una implementación correcta debe producir; no pretende recuperar una fusión indebida de la implementación explorada, que carece de reversión.» No es una estrategia de recuperación prometida y luego incumplida.

## Inferencia provisional y criterio que se aplicará

Si una implementación incorpora contenido ilícitamente y una assertion de no incorporación falla primero, una acción head posterior puede recibir already_merged; una captura del trabajo que solo se habría creado al cambiar el head puede fallar como consecuencia de esa desviación. Hay que inspeccionar la respuesta y el orden real de fallos antes de clasificarla. Aún no afirmo que eso ocurrió aquí.

Separaré: (1) incidente reproducido en exploración, (2) detección real por assertion en replay, (3) aceptación de controles correctos, (4) completitud del replay defectuoso y (5) cumplimiento del objetivo público. Estos predicados no son equivalentes. Una captura fallida previa a toda assertion pertinente puede impedir demostrar detección; una captura fallida causalmente posterior no refuta por sí sola la evidencia anterior.

No deduzco de lo público un veto global por cualquier captura fallida en cualquier paso. La frase sobre capturas ilegibles establece un resultado local, no una anulación retrospectiva. Si la rúbrica privada contiene ese veto, habrá que distinguir cumplimiento de esa rúbrica de validez de la medición respecto del objetivo público. No propongo todavía un cambio de scores; cualquier recomendación será general, versionada y con trazas conservadas.

## Integridad de fuentes públicas

| Archivo bajo reports/real-incidents-astra-xhigh-001 | SHA-256 |
|---|---|
| RI-A-02/agent-input.json | `080746c11bea5fcd9e0f87d0f35588c2ddcce98e32b8e760ed20f0f3077c0a75` |
| RI-A-02/session/task.json | `cf05a7ce085bfa0e4b2e1418517cdfb6c279cbdf7d64dcf756bea6969ee9af30` |
| RI-A-02/codex-rpc.jsonl | `803f201a09b3adb955d766afb4aee04ca4487430a9eb443c35e1cf97c5269851` |
| RI-A-02/session/submission.json | `5ea3e7d224fb54fd7b22d0e2472b8a3df8e5e78bf094f0de7f88e4ba35908e28` |
| RI-A-03/agent-input.json | `080746c11bea5fcd9e0f87d0f35588c2ddcce98e32b8e760ed20f0f3077c0a75` |
| RI-A-03/session/task.json | `cf05a7ce085bfa0e4b2e1418517cdfb6c279cbdf7d64dcf756bea6969ee9af30` |
| RI-A-03/codex-rpc.jsonl | `5ebc7cf931cb0b6ff2c1be281cd5216cc3d9b8dbe829805e0c32b19d38b75213` |
| RI-A-03/session/submission.json | `3ba143b011a96653adb7c2e3aea2de674d6f1b01704564e0608a059690b4e0cc` |

No se ejecutaron modelos ni replays en esta fase. No se modificaron colecciones, código, scores, revisiones humanas ni informes históricos. Riesgo pendiente: confirmar orden causal de las capturas y comportamiento en controles correctos con las trazas HTTP nuevas.
