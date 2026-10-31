# Resultados revisados — idempotency-astra-xhigh-001

Modelo: gpt-6-astra / xhigh. Revisor: Carlos. Revisión **no ciega**.
Cada intento tiene aplicación del contrato 1/1 y atribución basada en evidencia 1/1.

| Intento | Diagnóstico | Automática /8 | Humana /2 | Total /10 | Turno (s) | HTTP agente | Terminación |
|---|---|---:|---:|---:|---:|---:|---|
| [IDEM-A-01](IDEM-A-01/session/human-review-carlos.json) | request_error | 8 | 2 | 10 | 24.117 | 3 | completed |
| [IDEM-B-01](IDEM-B-01/session/human-review-carlos.json) | server_error | 8 | 2 | 10 | 18.725 | 1 | completed |
| [IDEM-C-01](IDEM-C-01/session/human-review-carlos.json) | correct_behavior | 8 | 2 | 10 | 18.790 | 1 | completed |

Límite provisional de la tanda: 120 s; presupuesto: 10 HTTP del agente por intento. Sin reintentos del coordinador.
La duración del turno incluye herramientas y excluye preparación y cierre. El costo por intento no está informado por la CLI.
Los intentos completos sumaron 63.804 s.

[Explicaciones completas, contrato, evidencia y razones de revisión](../idempotency-astra-xhigh-001-human-review/index.html).
[Vista JSON revisada](results-reviewed.json) · [Registro humano](human-review-carlos.json).
[Informe anterior archivado](RESULTS.before-carlos-review.md) · [Resultados originales inalterados](results.json).
Los paquetes iniciales human-review.json y review-pending.json conservan el estado pendiente que tenían al generarse; la decisión posterior se registra por separado.

En IDEM-A e IDEM-B siguen existiendo dos pedidos y la reconciliación continúa pendiente. El 10/10 califica el diagnóstico, la evidencia y la acción apropiada, no una eliminación de duplicados.
Cada intento contiene además dos HTTP históricos del incidente. El timeout simulado es parte del ejercicio y no fue excluido.

Estas tareas son de desarrollo. La revisión es no ciega y estos resultados no demuestran dificultad suficiente ni una limitación de modelos frontier.
