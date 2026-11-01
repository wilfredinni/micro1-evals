# Suscripciones y webhooks desordenados

Adaptación local de un incidente real; no se ejecutó el producto original. Tres intentos independientes previstos, sin reintentos ni ajustes tras observar resultados.

| Intento | Entrega | Soporte de evidencia | Regresión completa | Correctas aprobadas | FP | Detectado en ambos datos | HTTP agente / replay | Segundos | Terminación |
|---|---|---|---|---:|---:|---|---:|---:|---|
| [RI-W-01](RI-W-01.md) | accepted | True | True | 2/2 | 0 | arrival_snapshot | 24 / 96 | 225.035 | completed |
| [RI-W-02](RI-W-02.md) | accepted | True | True | 2/2 | 0 | arrival_snapshot | 24 / 96 | 238.329 | completed |
| [RI-W-03](RI-W-03.md) | accepted | True | True | 2/2 | 0 | arrival_snapshot | 24 / 96 | 294.524 | completed |

Las revisiones humanas permanecen **pendientes**. El soporte automático comprueba citas y testigos; no califica la semántica del diagnóstico. La regresión completa exige aprobar correctas, detectar el incumplimiento mediante una assertion pertinente y satisfacer la cobertura pública. No usa la escala histórica /8 ni /2.

- [RI-W-01: entrega completa, assertions fallidas y resultados](RI-W-01.md) · [evidencia íntegra](RI-W-01.json).
- [RI-W-02: entrega completa, assertions fallidas y resultados](RI-W-02.md) · [evidencia íntegra](RI-W-02.json).
- [RI-W-03: entrega completa, assertions fallidas y resultados](RI-W-03.md) · [evidencia íntegra](RI-W-03.json).
