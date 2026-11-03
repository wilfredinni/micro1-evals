What this change does: Las tres tareas convierten incidentes públicos en APIs locales controladas. El agente investiga por HTTP y entrega un diagnóstico con evidencia y una regresión; la evaluación separa soporte observable, discriminación, cobertura y revisión humana.

Revisión técnica independiente del 31 de octubre de 2026. Primero se leyeron exclusivamente los tres contratos públicos y se guardaron [observaciones](public-first-observations.md); después se consultaron implementaciones, referencias, fuentes y HTTP. Los hashes del código inicialmente probado están en [reviewed-hashes.json](reviewed-hashes.json).

## Must fix

1. **Aprobaciones acredita un control legítimo que no comprueba incorporación** (`incident_approvals.py:228–235`, worktree d6d9).
   - Qué es: la cobertura exige que una aprobación vigente pueda incorporar su contenido y que este corresponda al aprobado.
   - Problema: `no_legitimate_incorporation_check` elimina todas las comprobaciones legítimas salvo `merged_content not_equals "__unrelated_sentinel__"`; consigue éxito completo en ambos datasets. Esa prueba también pasa con `merged_content=null`.
   - Corrección mínima: evaluar el significado del operador y esperado, y requerir correspondencia observable con lo aprobado. No basta que una assertion mencione un campo.
   - Riesgo si se omite: crédito completo para una regresión que aceptaría rechazar toda fusión legítima.
   - [Prueba HTTP y resultado](initial-probes/incident_approvals/no_legitimate_incorporation_check/evaluation.json).

2. **Webhooks rechaza campos públicos equivalentes de resultado** (`incident_webhooks.py:210,236–238`; atribución también limita campos en162; worktree4d4c).
   - Qué es: cada entrega devuelve el resultado tanto en `local` como en `delivery`.
   - Problema: comprobar `delivery.local_status/access_allowed` en todas las entregas, manteniendo efectos y transiciones, aprueba correctas y detecta el defecto pero recibe cobertura falsa en ambos datasets. El contrato permite comprobar la respuesta de entrega.
   - Corrección mínima: reconocer esos campos equivalentes y operadores semánticamente equivalentes; conservar el vínculo a la entrega concreta.
   - Riesgo si se omite: se penaliza una regresión válida por no copiar la selección privada de campos.
   - [Prueba HTTP y resultado](initial-probes/incident_webhooks/equivalent_delivery_state/evaluation.json).

3. **Almacenamiento confunde estabilidad posterior con preservación previa** (`incident_storage.py:143–149,162–171,203–205`; worktree0230).
   - Qué es: una escritura durante fallo de lectura debe preservar el objeto que existía antes.
   - Problema: capturar B después de recuperar lecturas y comparar un segundo GET contra esa captura tardía acredita preservación de If-Match. La detección de A mantiene éxito completo, aunque B se compara contra su estado ya corrompido. La colección usa22 pasos.
   - Corrección mínima: conservar el origen temporal de la captura y exigir una base anterior al intento cuando se evalúa preservación.
   - Riesgo si se omite: crédito de una obligación no comprobada, aun con una colección parcialmente sensible al defecto.
   - [Prueba HTTP y resultado](storage-controls/late_capture_cannot_prove_preservation/evaluation.json).

## Seguimiento antes de pausar la revisión

El constructor corrigió los campos `delivery` de IR-2. Sobre esa versión, una nueva [prueba HTTP](webhooks-operator-equivalence/evaluation.json) reemplaza las igualdades por negación del booleano opuesto y negación de los otros dos estados públicos. Es equivalente bajo los dominios del contrato; pasa correctas y detecta el defecto, pero sigue sin cobertura. IR-2 permanece parcialmente abierto por exigir `op=equals`. No se lanzaron modelos.

Se inspeccionó además el [preflight ejecutado por el coordinador](../preflight-environment-001/preflight.json): confirma modelo/esfuerzo, sesión efímera sin herencia ni fork y MCP deshabilitados. Su registro RPC no contiene `turn/start`. Esta ejecución pertenece al coordinador, no al revisor.

## Comprobaciones ejecutadas

Se ejecutaron 14 evaluaciones de regresión, 56 entornos limpios y 972 HTTP públicos de replay, más 55 HTTP de exploración diagnóstica. Ninguna llamada a modelos. Cada entorno conserva colección, salida Noodle, respuestas, control privado y análisis. Las únicas mutaciones del revisor fueron archivos en esta carpeta y estados efímeros de laboratorio.

- Las tres referencias pasan correctas y detectan sus defectos en `base` y `remapped`:17 pasos en webhooks,17 en aprobaciones y21 en almacenamiento. Las exploraciones diagnósticas tardaron4,54/5,13/5,63 s; entran holgadamente en24 HTTP/360 s. Los replays por entorno quedan lejos de180 s.
- `status_only` y `always_false/always_fail` no reciben detección ni éxito completo en ninguna familia. Las rutas privadas se rechazan antes de enviar HTTP.
- Las tres exploraciones aportan soporte observable; citas inventadas y solo una cita de fixture/catálogo no lo aportan. El texto de explicación permanece pendiente de revisión humana.
- Al quitar una fila de un replay HTTP real, atribución y cobertura rechazan la traza desparejada en las tres familias. Esto fue una comprobación determinista de las funciones sobre registros reales, no un nuevo HTTP.
- En almacenamiento, sustituir igualdad del objeto completo por comparación de sus tres campos capturados previamente sí logra éxito completo. La regla está publicada en el contrato.
- `sandbox-exec` denegó344 lecturas de archivos privados de 13 worktrees, incluidos los tres constructores, referencias, fuentes y Git común. La configuración construida publica únicamente `run_request` y `submit_result`, crea sesión efímera y vacía raíces/entornos. No se abrió una sesión de modelo.

[Resumen inicial](initial-probes-summary.json) · [Controles adicionales](additional-controls-summary.json) · [Controles de almacenamiento](storage-controls-summary.json) · [Aislamiento](isolation-review.json).

## Análisis de fidelidad y contrato

- Cashier: el [issue1201](https://github.com/laravel/cashier-stripe/issues/1201) reporta actualización antes de creación y estado `incomplete` pese al pago; el [PR1227](https://github.com/laravel/cashier-stripe/pull/1227/files) añadió `sleep(1)`. La adaptación conserva la degradación por llegada de snapshots y declara que su reconciliación local es un contrato propio. No reproduce ni acepta la espera como garantía. La [documentación Stripe](https://docs.stripe.com/webhooks#event-ordering) respalda desorden, duplicados, timestamps compartidos y consulta de recursos. Cancelación y efectos de acceso son controles locales declarados.
- Aprobaciones: [GitLab580182](https://gitlab.com/gitlab-org/gitlab/-/issues/580182) es un reporte de carrera de retirada de aprobaciones en18.0. La adaptación conserva el orden causal observable y sustituye el tiempo por procesamiento explícito. Su documentación trata la causa original como explicación del reportante y no afirma haber ejecutado GitLab ni demostrado una vulnerabilidad actual.
- Almacenamiento: [MinIO21603](https://github.com/minio/minio/issues/21603) y [PR21653](https://github.com/minio/minio/pull/21653/files) documentan la omisión de errores de quorum al comprobar condiciones. La adaptación conserva error distinto de ausencia, condición incompatible y modificación persistida. Declara el control lógico de metadatos, memoria, JSON y ausencia de discos/multipart. Su503 de lectura es contrato local; no debe confundirse con reproducción literal del GET del producto. Se revisó el resumen previo del constructor y se confirmó el mecanismo con replays independientes.

Los contratos son suficientes para los escenarios dentro del alcance declarado. Los esquemas permiten seleccionar eventos/trabajos, condiciones de escritura, capturar valores y comprobar estados. No se hallaron fuentes de soluciones, IDs de defecto ni secuencia privada completa en los JSON públicos. Las obligaciones de cobertura sí orientan deliberadamente qué propiedades comprobar. No se usan reloj real, orden estricto de timestamps ni una inferencia de rama de código como prueba del incidente.

La lógica compartida exige paso correcto emparejado para atribución y mantiene separadas respuestas503/409 documentadas de fallos de transporte. Los informes mantienen revisión humana pendiente y no dan crédito automático a la semántica del texto. Este punto se revisó en código, no con una ejecución real de modelo.

Verdict: fix 1, 2 and 3 before freeze/model runs.

Not checked: productos originales, preflight real de app-server, generación de modelos ni revisión semántica humana. La integración definitiva debe volver a validar y congelar los archivos corregidos.
