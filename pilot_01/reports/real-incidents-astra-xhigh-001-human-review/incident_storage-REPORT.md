# Escrituras condicionales y fallos de lectura

Adaptación local de un incidente real; no se ejecutó el producto original. Tres intentos independientes previstos, sin reintentos ni ajustes tras observar resultados.

| Intento | Entrega | Soporte de evidencia | Regresión completa | Correctas aprobadas | FP | Detectado en ambos datos | HTTP agente / replay | Segundos | Terminación |
|---|---|---|---|---:|---:|---|---:|---:|---|
| [RI-S-01](RI-S-01.md) | accepted | True | True | 2/2 | 0 | read_error_bypass | 24 / 96 | 260.325 | completed |
| [RI-S-02](RI-S-02.md) | accepted | True | True | 2/2 | 0 | read_error_bypass | 24 / 96 | 234.900 | completed |
| [RI-S-03](RI-S-03.md) | accepted | True | True | 2/2 | 0 | read_error_bypass | 24 / 96 | 244.268 | completed |

Las revisiones humanas permanecen **pendientes**. El soporte automático comprueba citas y testigos; no califica la semántica del diagnóstico. La regresión completa exige aprobar correctas, detectar el incumplimiento mediante una assertion pertinente y satisfacer la cobertura pública. No usa la escala histórica /8 ni /2.

- [RI-S-01: entrega completa, assertions fallidas y resultados](RI-S-01.md) · [evidencia íntegra](RI-S-01.json).
- [RI-S-02: entrega completa, assertions fallidas y resultados](RI-S-02.md) · [evidencia íntegra](RI-S-02.json).
- [RI-S-03: entrega completa, assertions fallidas y resultados](RI-S-03.md) · [evidencia íntegra](RI-S-03.json).
