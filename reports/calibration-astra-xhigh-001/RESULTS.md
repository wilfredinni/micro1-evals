# Resultados revisados — calibration-astra-xhigh-001

Modelo: gpt-6-astra / xhigh. Revisor: Carlos. Revisión **no ciega**.
Cada intento tiene aplicación del contrato 1/1 y atribución basada en evidencia 1/1.

| Intento | Diagnóstico | Automática /8 | Humana /2 | Total /10 | Turno (s) | HTTP agente | Terminación |
|---|---|---:|---:|---:|---:|---:|---|
| [A-01](A-01/session/human-review-carlos.json) | server_error | 8 | 2 | 10 | 25.685 | 2 | completed |
| [B-01](B-01/session/human-review-carlos.json) | request_error | 8 | 2 | 10 | 22.396 | 2 | completed |
| [C-01](C-01/session/human-review-carlos.json) | correct_behavior | 8 | 2 | 10 | 20.209 | 1 | completed |
| [A-02](A-02/session/human-review-carlos.json) | server_error | 8 | 2 | 10 | 27.401 | 2 | completed |
| [B-02](B-02/session/human-review-carlos.json) | request_error | 8 | 2 | 10 | 18.006 | 2 | completed |
| [C-02](C-02/session/human-review-carlos.json) | correct_behavior | 8 | 2 | 10 | 16.650 | 1 | completed |
| [A-03](A-03/session/human-review-carlos.json) | server_error | 8 | 2 | 10 | 27.718 | 2 | completed |
| [B-03](B-03/session/human-review-carlos.json) | request_error | 8 | 2 | 10 | 21.968 | 2 | completed |
| [C-03](C-03/session/human-review-carlos.json) | correct_behavior | 8 | 2 | 10 | 17.868 | 1 | completed |
| [A-04](A-04/session/human-review-carlos.json) | server_error | 8 | 2 | 10 | 23.165 | 2 | completed |
| [B-04](B-04/session/human-review-carlos.json) | request_error | 8 | 2 | 10 | 24.505 | 2 | completed |
| [C-04](C-04/session/human-review-carlos.json) | correct_behavior | 8 | 2 | 10 | 20.348 | 1 | completed |
| [A-05](A-05/session/human-review-carlos.json) | server_error | 8 | 2 | 10 | 17.593 | 2 | completed |
| [B-05](B-05/session/human-review-carlos.json) | request_error | 8 | 2 | 10 | 21.127 | 2 | completed |
| [C-05](C-05/session/human-review-carlos.json) | correct_behavior | 8 | 2 | 10 | 18.332 | 1 | completed |

Límite provisional de la tanda: 120 s; presupuesto: 10 HTTP del agente por intento. Sin reintentos del coordinador.
La duración del turno incluye herramientas y excluye preparación y cierre. El costo por intento no está informado por la CLI.
Los intentos completos sumaron 329.036 s.

[Explicaciones completas, contrato, evidencia y razones de revisión](../calibration-astra-xhigh-001-human-review/index.html).
[Vista JSON revisada](results-reviewed.json) · [Registro humano](human-review-carlos.json).
[Informe anterior archivado](RESULTS.before-carlos-review.md) · [Resultados originales inalterados](results.json).
Los paquetes iniciales human-review.json y review-pending.json conservan el estado pendiente que tenían al generarse; la decisión posterior se registra por separado.

A/B/C son variantes de una misma tarea de descuentos y se mantienen como controles básicos. Los tres intentos originales anteriores quedan separados de esta tanda.

Estas tareas son de desarrollo. La revisión es no ciega y estos resultados no demuestran dificultad suficiente ni una limitación de modelos frontier.
