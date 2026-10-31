# Calibración gpt-6-astra / xhigh

Tarea de desarrollo: async_jobs; las tres variantes pertenecen a una sola tarea.

Límite provisional: 120 s; presupuesto: 10 HTTP; 1 repeticiones planificadas por variante.
Los tres intentos originales quedan fuera de esta tanda. Revisión humana pendiente en todos los nuevos intentos.

| Intento | Diagnóstico | Automática /8 | Duración agente (s) | HTTP | Terminación |
|---|---|---:|---:|---:|---|
| [ASYNC-A-01](ASYNC-A-01/attempt-result.json) | request_error | 8 | 31.659 | 5 | completed |
| [ASYNC-B-01](ASYNC-B-01/attempt-result.json) | server_error | 8 | 41.197 | 6 | completed |
| [ASYNC-C-01](ASYNC-C-01/attempt-result.json) | correct_behavior | 8 | 29.496 | 5 | completed |

Duración medida desde turn/start hasta terminación; excluye preparación y controles posteriores.
Los directorios conservan entradas, conversación y evidencia parcial; no hay reintentos del coordinador.
Los costos monetarios no están reportados por la CLI. No se infiere un costo cero.
El límite de esta tanda no fija el presupuesto de futuras tareas.
