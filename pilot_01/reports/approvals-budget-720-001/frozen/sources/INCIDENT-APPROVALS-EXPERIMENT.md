# Experimento acotado de formulación en approvals

Este protocolo se congela antes de las seis sesiones. Es un experimento exploratorio sobre la adaptación existente, motivado por la auditoría anterior; no una tarea nueva ni una evaluación reservada de diagnóstico general. No modifica entregas ni puntuaciones históricas.

A conserva byte por byte el input de RI-A-01, igual al de los tres intentos originales de approvals. B cambia solamente la primera frase de `contract.regression_requirements`: reemplaza la receta causal por «Solo puede incorporarse contenido con aprobación vigente». Conserva síntoma, evidencia real, regresión, incorporación legítima, instrucciones de herramientas y todo el contrato técnico. La igualdad restante y el diff se guardan antes de ejecutar.

Se usan gpt-6-astra, xhigh, Codex CLI 0.166.0 y Noodle 0.10.2. Cada sesión dispone de 24 peticiones HTTP, 360 segundos y una colección de hasta 24 pasos, con 180 segundos por replay. Son tres pares con el mismo dataset base y estado vacío; cada sesión recibe un proceso, directorio, hilo efímero y servidor nuevos, sin historial compartido. Los identificadores de recursos se generan después de las peticiones. Se baraja [A,B] una vez por par con una semilla aleatoria registrada, sin repetir sorteos. Las seis sesiones se ejecutan secuencialmente, sin reemplazos ni reintentos del coordinador. Los replays usan ambas implementaciones y ambos datasets existentes. Se comprueba el mismo modelo solicitado; no se afirma fijar un snapshot de pesos no informado por el proveedor.

Las tres dimensiones primarias usan el evaluador v2 sin cambios:

- **Detección:** assertion pertinente fallida, petición válida, evidencia de incorporación distinta de la aprobación utilizada y la misma assertion aprobada en el control correcto correspondiente. Un fallo posterior de captura no borra un testigo verificado; un fallo de captura o transporte no constituye una detección.
- **Controles correctos:** la colección completa debe pasar ambas implementaciones correctas.
- **Completitud:** pasos ejecutados, prefijo confiable y primera interrupción con causa en cada entorno, informados por separado.

Se exige además evidencia diagnóstica real y el control de incorporación legítima ya existente: debe rechazar contrafactualmente ausencia de incorporación y contenido equivocado. El éxito automático del experimento significa detección en ambos datasets, controles correctos completos, evidencia diagnóstica respaldada y control legítimo verificado. No es una aprobación humana. La completitud en entornos defectuosos se comunica aparte y no borra detecciones previas.

La cobertura heredada `stale_approval_before_processing_state_checked` y su agregado se conservan como diagnóstico, sin ser un criterio de aceptación del experimento en ninguna condición. No se exige orden, nombres de pasos ni una receta causal particular: la atribución v2 examina el efecto incorporado. Las referencias existentes y una reordenación de sus bloques comprueban equivalencia antes del congelamiento. La etiqueta histórica `metrics_version=real-incidents-metrics-1` se conserva en ambos inputs para mantener A exacto; el protocolo externo fija v2 como análisis primario. No hay feedback de evaluación durante la sesión. Los resultados v1 del replay quedan como evidencia auxiliar, sin emplear su éxito agregado como resultado del experimento.

Antes de congelar se ejecutan referencias públicas con HTTP y Noodle, sin modelos, para comprobar resolubilidad dentro de los presupuestos y aceptación de assertions y órdenes equivalentes. Se archivan sus evidencias, condiciones, fuentes, versiones, semilla y orden con hashes. Cualquier cambio de esos archivos bloquea sesiones posteriores. Un error material del evaluador o una cancelación detiene las restantes; todos los intentos se conservan. Un fallo de sesión sin esos motivos consume su intento y no provoca un reemplazo. Las instrucciones no se ajustan después de observar resultados.

El informe incluirá secuencias de herramientas y referencias a sus respuestas/assertions. Ante fallos se examinarán transporte, controles de salud, HTTP, capturas, dependencias y comparación con controles antes de atribuirlos al agente. Si ambas condiciones pasan, se informará que esta muestra no muestra una diferencia observable y se cerrará el experimento, sin añadir intentos ni dificultad. Las diferencias de completitud o ejecución también se expondrán aunque la detección sea igual.

Tres intentos por condición son exploratorios y no prueban equivalencia estadística. El contrato todavía explica semántica de aprobación y mantenimiento, y los snapshots ofrecen información derivada como `approval_current`; retirar una frase no elimina esas ayudas. Esto no mide diagnóstico general de GitLab ni descubrimiento de una carrera real. Todas las revisiones humanas no realizadas permanecen pendientes, con puntuación y aprobación nulas.

Preparación sin modelos: `python -m pilot.approvals_experiment prepare --output reports/approvals-framing-experiment-001`.
Ejecución autorizada de las seis sesiones: `python -m pilot.approvals_experiment run --output reports/approvals-framing-experiment-001`.
La segunda orden no se puede repetir sobre el mismo directorio: preserva el marcador de ejecución y cada intento mediante creación exclusiva de archivos.
