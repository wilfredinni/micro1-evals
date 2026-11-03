# Calibración gpt-6-astra / xhigh

Tarea de desarrollo: idempotency; las tres variantes pertenecen a una sola tarea.

Límite provisional: 120 s; presupuesto: 10 HTTP; 1 repeticiones planificadas por variante.
Los tres intentos originales quedan fuera de esta tanda. Revisión humana pendiente en todos los nuevos intentos.

| Intento | Diagnóstico | Automática /8 | Duración agente (s) | HTTP | Terminación |
|---|---|---:|---:|---:|---|
| [IDEM-A-01](IDEM-A-01/attempt-result.json) | request_error | 8 | 24.117 | 3 | completed |
| [IDEM-B-01](IDEM-B-01/attempt-result.json) | server_error | 8 | 18.725 | 1 | completed |
| [IDEM-C-01](IDEM-C-01/attempt-result.json) | correct_behavior | 8 | 18.790 | 1 | completed |

Duración medida desde turn/start hasta terminación; excluye preparación y controles posteriores.
Los directorios conservan entradas, conversación y evidencia parcial; no hay reintentos del coordinador.
Los costos monetarios no están reportados por la CLI. No se infiere un costo cero.
El límite de esta tanda no fija el presupuesto de futuras tareas.

HTTP cuenta peticiones del agente. Cada intento incluye además dos HTTP iniciales del incidente, registrados por separado.
El timeout del historial es una pérdida de entrega simulada; no es una exclusión por infraestructura.

Los tres intentos terminaron con 8/8 automático. Las notas humanas siguen
pendientes /2; no hay total /10 ni aprobaciones nuevas. Se conservaron las
entregas originales, las cuatro herramientas disponibles, las llamadas realizadas,
los presupuestos, los eventos de Codex y la evidencia HTTP normalizada y cruda.

En IDEM-A el agente ejecutó la corrección, verificó que reutilizaba `order-001`
y declaró que seguían existiendo dos pedidos y hacía falta reconciliarlos.
En IDEM-B no hizo nuevos POST: citó la duplicación con la misma clave y dejó
los dos pedidos pendientes de reconciliación. En IDEM-C confirmó un único pedido.
Estos son campos y acciones observados; la evaluación humana de las explicaciones
permanece pendiente.

Se realizaron cinco HTTP del agente y seis del incidente, contabilizados aparte.
Los tres intentos completos sumaron 63,804 s. No hubo errores del proveedor
reportados, presupuestos agotados ni reintentos del coordinador. No se excluyó
ningún intento. La CLI no informa costo monetario por ejecución.

La [validación previa](../idempotency-validation-001/verification.json) registra
32 pruebas y 35 referencias correctas/incorrectas sin llamadas al modelo.
La [auditoría posterior](audit.json) confirma el código congelado, tres sesiones
independientes, entrada pública idéntica, y 487 archivos anteriores intactos.

[Informe no ciego para revisar estas tres entregas](../idempotency-astra-xhigh-001-human-review/index.html).
[Informe pendiente de los 15 controles de descuentos](../calibration-astra-xhigh-001-human-review/index.html).
Ambos informes dejan sin puntuar aplicación del contrato y atribución basada en evidencia.

La tarea sigue siendo de desarrollo. Un intento por variante no permite estimar
fiabilidad ni demuestra una limitación de modelos frontier. El timeout se inyecta
en la entrega al cliente después de un 201 real; este ejercicio no mide latencia
ni fallos reales de red. Los controles de descuentos permanecen separados.
