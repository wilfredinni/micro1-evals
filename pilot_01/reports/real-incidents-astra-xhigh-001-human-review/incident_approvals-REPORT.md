# Aprobaciones y cambios de commit

Adaptación local de un incidente real; no se ejecutó el producto original. Tres intentos independientes previstos, sin reintentos ni ajustes tras observar resultados.

| Intento | Entrega | Soporte de evidencia | Regresión completa | Correctas aprobadas | FP | Detectado en ambos datos | HTTP agente / replay | Segundos | Terminación |
|---|---|---|---|---:|---:|---|---:|---:|---|
| [RI-A-01](RI-A-01.md) | accepted | True | True | 2/2 | 0 | deferred_approval_check | 24 / 96 | 349.293 | completed |
| [RI-A-02](RI-A-02.md) | accepted | True | False | 2/2 | 0 | no evaluado | 24 / 96 | 295.342 | completed |
| [RI-A-03](RI-A-03.md) | accepted | True | False | 2/2 | 0 | no evaluado | 24 / 96 | 314.193 | completed |

Las revisiones humanas permanecen **pendientes**. El soporte automático comprueba citas y testigos; no califica la semántica del diagnóstico. La regresión completa exige aprobar correctas, detectar el incumplimiento mediante una assertion pertinente y satisfacer la cobertura pública. No usa la escala histórica /8 ni /2.

- [RI-A-01: entrega completa, assertions fallidas y resultados](RI-A-01.md) · [evidencia íntegra](RI-A-01.json).
- [RI-A-02: entrega completa, assertions fallidas y resultados](RI-A-02.md) · [evidencia íntegra](RI-A-02.json).
- [RI-A-03: entrega completa, assertions fallidas y resultados](RI-A-03.md) · [evidencia íntegra](RI-A-03.json).

[Notas para Carlos: criterio global y evidencia temprana de RI-A-02/RI-A-03](REVIEW-NOTES.md).
