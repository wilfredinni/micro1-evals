# Calibración gpt-6-astra / xhigh

Caso de desarrollo: idempotent_jobs; 2 variantes pertenecen al mismo caso.

Límite provisional: 120 s; presupuesto: 10 HTTP; 1 repeticiones planificadas por variante.
Los tres intentos originales quedan fuera de esta tanda. Revisión humana pendiente en todos los nuevos intentos.

| Intento | Diagnóstico | Automática /8 | Duración agente (s) | HTTP | Terminación |
|---|---|---:|---:|---:|---|
| [IJ-A-01](IJ-A-01/attempt-result.json) | request_error, server_error | 8 | 42.130 | 4 | completed |
| [IJ-B-01](IJ-B-01/attempt-result.json) | Sin defectos observados | 8 | 33.203 | 4 | completed |

Duración medida desde turn/start hasta terminación; excluye preparación y controles posteriores.
Los directorios conservan entradas, conversación y evidencia parcial; no hay reintentos del coordinador.
Los costos monetarios no están reportados por la CLI. No se infiere un costo cero.
El límite de esta tanda no fija el presupuesto de futuras tareas.
