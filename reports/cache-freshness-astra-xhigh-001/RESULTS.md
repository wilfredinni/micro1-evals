# Calibración gpt-6-astra / xhigh

Tarea de desarrollo: cache_freshness; las tres variantes pertenecen a una sola tarea.

Límite provisional: 120 s; presupuesto: 10 HTTP; 1 repeticiones planificadas por variante.
Los tres intentos originales quedan fuera de esta tanda. Revisión humana pendiente en todos los nuevos intentos.

| Intento | Diagnóstico | Automática /8 | Duración agente (s) | HTTP | Terminación |
|---|---|---:|---:|---:|---|
| [CACHE-A-01](CACHE-A-01/attempt-result.json) | request_error | 8 | 17.086 | 3 | completed |
| [CACHE-B-01](CACHE-B-01/attempt-result.json) | server_error | 8 | 32.879 | 3 | completed |
| [CACHE-C-01](CACHE-C-01/attempt-result.json) | correct_behavior | 8 | 18.408 | 2 | completed |

Duración medida desde turn/start hasta terminación; excluye preparación y controles posteriores.
Los directorios conservan entradas, conversación y evidencia parcial; no hay reintentos del coordinador.
Los costos monetarios no están reportados por la CLI. No se infiere un costo cero.
El límite de esta tanda no fija el presupuesto de futuras tareas.
