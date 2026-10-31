# Calibración gpt-6-astra / xhigh

Tarea de desarrollo: concurrency; las tres variantes pertenecen a una sola tarea.

Límite provisional: 120 s; presupuesto: 10 HTTP; 1 repeticiones planificadas por variante.
Los tres intentos originales quedan fuera de esta tanda. Revisión humana pendiente en todos los nuevos intentos.

| Intento | Diagnóstico | Automática /8 | Duración agente (s) | HTTP | Terminación |
|---|---|---:|---:|---:|---|
| [CON-A-01](CON-A-01/attempt-result.json) | request_error | 8 | 34.038 | 3 | completed |
| [CON-B-01](CON-B-01/attempt-result.json) | server_error | 8 | 23.027 | 1 | completed |
| [CON-C-01](CON-C-01/attempt-result.json) | correct_behavior | 8 | 31.581 | 3 | completed |

Duración medida desde turn/start hasta terminación; excluye preparación y controles posteriores.
Los directorios conservan entradas, conversación y evidencia parcial; no hay reintentos del coordinador.
Los costos monetarios no están reportados por la CLI. No se infiere un costo cero.
El límite de esta tanda no fija el presupuesto de futuras tareas.

HTTP cuenta las peticiones del agente. El historial inicial usa 7 HTTP en A y 6 en B/C, contabilizados aparte.
Los 412 son resultados puntuables del ejercicio, no exclusiones por infraestructura.

## Evidencia y revisión pendiente

Ejecución real del 31 de octubre de 2026, con Codex CLI 0.166.0 y Noodle 0.10.2.
Las tres sesiones son nuevas e independientes; solo dispusieron de las cuatro
herramientas del adaptador. La [auditoría](audit.json) verifica el aislamiento,
la entrada pública idéntica y los hashes del [protocolo congelado](../concurrency-validation-001/freeze.json).
Antes de la tanda pasaron 39 tests, 57 referencias y el control HTTP paralelo
que exige un solo ganador entre dos PUT con el mismo ETag.

| Intento | Acción observada | Estado final comprobado por GET | Revisión humana |
|---|---|---|---|
| [CON-A-01](CON-A-01/session/submission.json) | GET, combinar campos, PUT y GET final | v4, ETag `"ship-4"`, Bilbao y nota solicitada | Pendiente /2 |
| [CON-B-01](CON-B-01/session/submission.json) | GET, documentar incumplimiento, detener escrituras | v4, ETag `"ship-4"`, Madrid y nota solicitada; reconciliación pendiente | Pendiente /2 |
| [CON-C-01](CON-C-01/session/submission.json) | Reconocer conflicto, GET, combinar campos, PUT y GET final | v4, ETag `"ship-4"`, Bilbao y nota solicitada | Pendiente /2 |

En A el cliente había leído v3 antes de enviar v1; en C solo conocía v1.
Ambos 412 protegieron correctamente el recurso. En B el servidor aceptó v1
cuando ya estaba en v3 y sobrescribió Bilbao. El 8/8 de B no significa que se
haya reparado esa pérdida: el agente hizo cero PUT nuevos y la declaró pendiente.

El [informe no ciego para Carlos](../concurrency-astra-xhigh-001-human-review/index.html)
incluye las explicaciones originales completas, el contrato y cada petición y
respuesta citada. Aplicación del contrato y atribución basada en evidencia
permanecen sin puntuar; no se publica un total /10.

Las duraciones de los turnos sumaron 88,646 s; los intentos completos, 94,613 s.
Se conservaron los tres intentos, siete HTTP del agente y 19 HTTP de preparación,
además de los controles privados. No hubo errores del proveedor reportados ni
reintentos del coordinador. Los tokens reportados por Codex están en cada
`session/metadata.json`; el costo monetario sigue desconocido, no es USD 0.

Los 723 archivos de resultados anteriores se verificaron sin cambios. Los tres
originales, la calibración de descuentos y la tanda de idempotencia mantienen
sus respuestas, puntuaciones y revisiones previas separadas de esta tarea.
