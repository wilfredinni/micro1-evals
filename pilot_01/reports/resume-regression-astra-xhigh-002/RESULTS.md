# Calibración gpt-6-astra / xhigh

Caso de desarrollo: resume_regression; 1 variantes pertenecen al mismo caso.

Límite provisional: 240 s; presupuesto: 10 HTTP; 3 repeticiones planificadas por variante.
Los tres intentos originales quedan fuera de esta tanda. Revisión humana pendiente en todos los nuevos intentos.

| Intento | Diagnóstico | Automática /8 | Duración agente (s) | HTTP | Terminación |
|---|---|---:|---:|---:|---|
| [RR-A-01](RR-A-01/attempt-result.json) | resume_contract_violation | 8 | 109.661 | 8 | completed |
| [RR-A-02](RR-A-02/attempt-result.json) | resume_contract_violation | 4 | 85.691 | 8 | completed |
| [RR-A-03](RR-A-03/attempt-result.json) | resume_contract_violation | 8 | 81.488 | 8 | completed |

Duración medida desde turn/start hasta terminación; excluye preparación y controles posteriores.
Los directorios conservan entradas, conversación y evidencia parcial; no hay reintentos del coordinador.
Los costos monetarios no están reportados por la CLI. No se infiere un costo cero.
El límite de esta tanda no fija el presupuesto de futuras tareas.

Protocolo: resume-regression-protocol-2

| Intento | Entrega | Evaluación semántica | Presupuesto agotado |
|---|---|---|---|
| RR-A-01 | accepted | evaluated | False |
| RR-A-02 | accepted | evaluated | False |
| RR-A-03 | accepted | evaluated | False |

Capacidad regression_design; rúbrica propia, sin sumar estas notas a api_diagnosis.
HTTP y duración del agente describen solo exploración. Los replays limpios de la regresión
se ejecutan después del turno y se conservan por separado en cada sesión.
