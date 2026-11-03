# Primera ejecución real: gpt-6-astra / xhigh

Fecha: 2026-10-30T12:28:05.253748-03:00 (America/Santiago). Variante privada A, una repetición.

| Medición | Resultado |
|---|---|
| Modelo solicitado y confirmado | gpt-6-astra |
| Esfuerzo solicitado y confirmado | xhigh |
| Cliente | codex-cli 0.166.0 |
| Autenticación | Suscripción ChatGPT |
| Puntuación automática | 8/8 |
| Revisión humana | Pendiente /2 |
| Duración del agente | 27.325 s |
| Duración de la sesión local | 27.547 s |
| Peticiones HTTP del agente | 2 |
| Tokens totales reportados por CLI | 28300 |
| Costo monetario de esta ejecución | No reportado por CLI; no se declara cero |

El agente independiente inspeccionó la petición, ejecutó dos peticiones HTTP
(la segunda con assertions) y entregó `server_error` / `report_server_bug`.
La explicación y los IDs originales se conservan sin edición. El coordinador
no resolvió la tarea en su lugar ni envió pistas entre llamadas.

## Evidencia original

- [Entrega original del agente](astra-xhigh-001/session/submission.json)
- [Puntuación automática y revisión pendiente](astra-xhigh-001/session/score.json)
- [Paquete para revisión humana](astra-xhigh-001/session/human-review.json)
- [Conversación del protocolo app-server](astra-xhigh-001/codex-rpc.jsonl)
- [Peticiones y resultados del adaptador](astra-xhigh-001/session/transcript.jsonl)
- [Metadatos, tokens y hashes](astra-xhigh-001/session/metadata.json)
- [Controles privados antes y después](astra-xhigh-001/session/controls.json)
- [Aislamiento confirmado](astra-xhigh-001/preflight.json)
- [Perfil de sandbox y configuración](astra-xhigh-001/isolation.json)
- [Entrada exacta enviada al agente](astra-xhigh-001/agent-input.json)

La sesión 01a18d6c-de80-7562-a04d-03e30617339f fue nueva y efímera, sin padre ni fork,
sin instrucciones externas, sin entornos ni raíces de workspace accesibles.
Los MCP del host estaban desactivados. El sandbox bloqueó la lectura del
repositorio y del AGENTS.md global; ese último bloqueo produce una advertencia
esperada en el log, no una lectura del archivo. No se cambió la configuración
global ni se transmitió la conversación de diseño.

La validación previa pasó 16 tests, incluidas las tres variantes con 23
respuestas de referencia y controles de aislamiento. Cuatro preflights de
preparación abortaron antes de iniciar generación hasta resolver la carga de
instrucciones y MCP del host; el quinto pasó. No se cuentan como intentos del
modelo ni se les asigna cero.

No se impuso el candidato de 120 segundos. Esta observación de una sola
variante no calibra el presupuesto, no prueba dificultad y no demuestra
fallos de modelos frontier. La revisión humana no se ha realizado.
