# Validación del constructor: aprobaciones y cambios de commit

Base `232192f31a541b4c8cb05b3f337e92712c0e00ac`, rama `codex/incident-approvals`. Solo adaptación local; no se ejecutó GitLab. Cero modelos y cero aprobaciones humanas nuevas.

La colección de referencia tiene 17 peticiones ejecutables mediante Noodle, sin IDs privados ni acceso a código. Sus cuatro replays limpios (correcto/defectuoso × datos base/remapped) conservan las respuestas completas. Ambos controles correctos pasan y ambos defectuosos fallan en assertions de estado incorporado pertinentes. El evaluador no atribuye el negativo de solo HTTP409 como detección: esa colección omite la comprobación de contenido/estado requerida.

La exploración pública reproduce una fusión con `merged_commit_id` diferente de `merge_approval_commit_id`. Su historial conserva el contenido aprobado y la lectura persistida devuelve otro contenido incorporado. Una respuesta con esos datos puede bastar como evidencia; el diagnóstico automático no evalúa palabras clave de la explicación.

## Archivos de evidencia

- [Referencia y cinco negativos, con replays HTTP completos](validation-150fio0p/validation.json).
- [Exploración pública y viabilidad del presupuesto](public-exploration-cuni4e_x/feasibility.json).
- [Entrega de referencia basada en la exploración](public-exploration-cuni4e_x/reference-answer.json).
- [Controles de procesamiento, aprobación vigente, idempotencia y errores](http-controls-qia5j_oj/http-controls.json).

Los directorios de pruebas conservan todas las ejecuciones, incluida la comprobación inicial anterior a añadir la respuesta textual de referencia. La suite de tres pruebas pasó en 43,785 s; la comprobación adicional de la respuesta de referencia pasó en 4,120 s. Los cuatro replays positivos sumaron68 HTTP en6,051 s. La validación de formato ejecutó cero HTTP.

## Límites

El escenario es determinista: no reproduce un planificador, almacenamiento o carrera real de GitLab. Comprueba el mecanismo adaptado mediante HTTP, en vez de inferir el resultado a partir de una rama de código. El contrato documenta completamente la vinculación commit/aprobación, el procesamiento pendiente y la fusión legítima. El defecto de la aplicación es distinto de fallos de preparación, transporte o Noodle.

Los resultados del constructor no son intentos de modelos. La revisión técnica independiente, la congelación y los intentos evaluados aún corresponden al coordinador. La revisión humana de futuras entregas empieza pendiente.
