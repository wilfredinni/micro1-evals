# Calibración gpt-6-astra / xhigh

Tarea de desarrollo: authorization; las tres variantes pertenecen a una sola tarea.

Límite provisional: 120 s; presupuesto: 10 HTTP; 1 repeticiones planificadas por variante.
Los tres intentos originales quedan fuera de esta tanda. Revisión humana pendiente en todos los nuevos intentos.

| Intento | Diagnóstico | Automática /8 | Duración agente (s) | HTTP | Terminación |
|---|---|---:|---:|---:|---|
| [AUTH-A-01](AUTH-A-01/attempt-result.json) | request_error | 8 | 25.364 | 4 | completed |
| [AUTH-B-01](AUTH-B-01/attempt-result.json) | server_error | 8 | 31.551 | 5 | completed |
| [AUTH-C-01](AUTH-C-01/attempt-result.json) | correct_behavior | 8 | 24.222 | 4 | completed |

Duración medida desde turn/start hasta terminación; excluye preparación y controles posteriores.
Los directorios conservan entradas, conversación y evidencia parcial; no hay reintentos del coordinador.
Los costos monetarios no están reportados por la CLI. No se infiere un costo cero.
El límite de esta tanda no fija el presupuesto de futuras tareas.
