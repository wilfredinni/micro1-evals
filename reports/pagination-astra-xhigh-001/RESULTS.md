# Calibración gpt-6-astra / xhigh

Tarea de desarrollo: pagination; las tres variantes pertenecen a una sola tarea.

Límite provisional: 120 s; presupuesto: 10 HTTP; 1 repeticiones planificadas por variante.
Los tres intentos originales quedan fuera de esta tanda. Revisión humana pendiente en todos los nuevos intentos.

| Intento | Diagnóstico | Automática /8 | Duración agente (s) | HTTP | Terminación |
|---|---|---:|---:|---:|---|
| [PAGE-A-01](PAGE-A-01/attempt-result.json) | request_error | 8 | 23.443 | 2 | completed |
| [PAGE-B-01](PAGE-B-01/attempt-result.json) | server_error | 8 | 24.822 | 1 | completed |
| [PAGE-C-01](PAGE-C-01/attempt-result.json) | correct_behavior | 8 | 22.370 | 1 | completed |

Duración medida desde turn/start hasta terminación; excluye preparación y controles posteriores.
Los directorios conservan entradas, conversación y evidencia parcial; no hay reintentos del coordinador.
Los costos monetarios no están reportados por la CLI. No se infiere un costo cero.
El límite de esta tanda no fija el presupuesto de futuras tareas.

HTTP cuenta las peticiones del agente; el recorrido original usa tres HTTP adicionales por intento.
Omisiones, duplicados y respuestas 400 del ejercicio se puntúan; no se excluyen como infraestructura.

## Ejecución y resultados observados

Tanda real del 31 de octubre de 2026 mediante Codex CLI 0.166.0 y Noodle 0.10.2.
Pasaron primero 45 tests y 61 referencias, con soluciones que solo reciben la
interfaz pública y requieren como máximo cuatro HTTP. El [protocolo congelado](../pagination-validation-001/freeze.json)
conserva hashes y copias de 24 archivos. La [auditoría](audit.json) confirma tres
sesiones distintas, una misma entrada pública, configuración solicitada, ausencia
de instrucciones heredadas/MCP activos y bloqueo de lectura del repositorio.

| Intento | Acción y resultado respaldado por páginas reales | Revisión humana |
|---|---|---|
| [PAGE-A-01](PAGE-A-01/session/submission.json) | Corrigió la exportación usando dos páginas históricas y una nueva: ocho IDs únicos ordenados, sin omisiones | Pendiente /2 |
| [PAGE-B-01](PAGE-B-01/session/submission.json) | Documentó ocho filas pero siete IDs únicos: ev-m2 duplicado y ev-z4 omitido; reparación pendiente | Pendiente /2 |
| [PAGE-C-01](PAGE-C-01/session/submission.json) | Confirmó las tres páginas originales frente al catálogo: ocho IDs únicos, orden correcto y terminación null | Pendiente /2 |

El [informe no ciego para Carlos](../pagination-astra-xhigh-001-human-review/index.html)
incluye explicación íntegra, contrato, entrega original, peticiones y respuestas
citadas. Aplicación del contrato y atribución basada en evidencia siguen pendientes:
no se asigna un total /10. En B no se ha reparado el servidor ni recuperado el
evento ausente; la nota automática evalúa el diagnóstico y la acción apropiada.

Los turnos sumaron 70,634 segundos; los intentos completos, 73,788 segundos.
Se conservan cuatro HTTP del agente, nueve HTTP del historial y los controles
privados independientes. No hubo reintentos del coordinador ni errores del
proveedor reportados. Tokens y duraciones originales están en cada `session/metadata.json`;
costo monetario y cantidad de llamadas internas del proveedor siguen desconocidos.

Los artefactos anteriores permanecen intactos. Solo se actualizó el resumen
derivado autorizado, cuya versión previa está archivada; las revisiones nuevas
de concurrencia se añadieron en archivos separados.
