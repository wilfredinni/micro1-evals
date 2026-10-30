# Calibración gpt-6-astra / xhigh

Límite provisional: 120 s; presupuesto: 10 HTTP; 5 repeticiones planificadas por variante.
Los tres intentos originales quedan fuera de esta tanda. Revisión humana pendiente en todos los nuevos intentos.

| Intento | Diagnóstico | Automática /8 | Duración agente (s) | HTTP | Terminación |
|---|---|---:|---:|---:|---|
| [A-01](A-01/attempt-result.json) | server_error | 8 | 25.685 | 2 | completed |
| [B-01](B-01/attempt-result.json) | request_error | 8 | 22.396 | 2 | completed |
| [C-01](C-01/attempt-result.json) | correct_behavior | 8 | 20.209 | 1 | completed |
| [A-02](A-02/attempt-result.json) | server_error | 8 | 27.401 | 2 | completed |
| [B-02](B-02/attempt-result.json) | request_error | 8 | 18.006 | 2 | completed |
| [C-02](C-02/attempt-result.json) | correct_behavior | 8 | 16.650 | 1 | completed |
| [A-03](A-03/attempt-result.json) | server_error | 8 | 27.718 | 2 | completed |
| [B-03](B-03/attempt-result.json) | request_error | 8 | 21.968 | 2 | completed |
| [C-03](C-03/attempt-result.json) | correct_behavior | 8 | 17.868 | 1 | completed |
| [A-04](A-04/attempt-result.json) | server_error | 8 | 23.165 | 2 | completed |
| [B-04](B-04/attempt-result.json) | request_error | 8 | 24.505 | 2 | completed |
| [C-04](C-04/attempt-result.json) | correct_behavior | 8 | 20.348 | 1 | completed |
| [A-05](A-05/attempt-result.json) | server_error | 8 | 17.593 | 2 | completed |
| [B-05](B-05/attempt-result.json) | request_error | 8 | 21.127 | 2 | completed |
| [C-05](C-05/attempt-result.json) | correct_behavior | 8 | 18.332 | 1 | completed |

Duración medida desde turn/start hasta terminación; excluye preparación y controles posteriores.
Los directorios conservan entradas, conversación y evidencia parcial; no hay reintentos del coordinador.
Los costos monetarios no están reportados por la CLI. No se infiere un costo cero.
El límite de esta tanda no fija el presupuesto de futuras tareas.

Resultado: 15/15 intentos completados y 15/15 con 8/8 automático. Revisión humana
pendiente /2; no se publica total /10. Los agentes realizaron 25 HTTP en total.
Duración por turno: mínimo 16,650 s, mediana 21,127 s y máximo 27,718 s.
La suma de las duraciones completas de los intentos fue 329,036 s (5 min 29 s).

La [auditoría](audit.json) verificó 15 identificadores distintos de Codex y del
adaptador, una entrada pública idéntica, un único turno iniciado por intento,
solo las tres herramientas autorizadas y los mismos hashes que en la
[validación previa](../calibration-validation-001/verification.json).
No hubo agotamientos de presupuesto, cancelaciones ni errores de proveedor
reportados en esta tanda; esos estados se probaron antes sin llamadas al modelo.

Los tres intentos originales quedan en su [registro separado de revisión de Carlos](../originals-human-review-carlos.json):
8/8 automático + 2/2 humano = 10/10 cada uno; revisión no ciega. Sus archivos
originales mantienen sus hashes. Esta tanda valida el piloto, pero no demuestra
una limitación de modelos frontier ni establece la dificultad de tareas futuras.
