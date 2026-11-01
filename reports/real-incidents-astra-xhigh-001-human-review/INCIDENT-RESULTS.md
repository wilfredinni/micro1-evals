# Tanda de adaptaciones de incidentes reales

| Intento | Entrega | Soporte de evidencia | Regresión completa | Correctas aprobadas | FP | Detectado en ambos datos | HTTP agente / replay | Segundos | Terminación |
|---|---|---|---|---:|---:|---|---:|---:|---|
| [RI-W-01](RI-W-01.md) | accepted | True | True | 2/2 | 0 | arrival_snapshot | 24 / 96 | 225.035 | completed |
| [RI-A-01](RI-A-01.md) | accepted | True | True | 2/2 | 0 | deferred_approval_check | 24 / 96 | 349.293 | completed |
| [RI-S-01](RI-S-01.md) | accepted | True | True | 2/2 | 0 | read_error_bypass | 24 / 96 | 260.325 | completed |
| [RI-W-02](RI-W-02.md) | accepted | True | True | 2/2 | 0 | arrival_snapshot | 24 / 96 | 238.329 | completed |
| [RI-A-02](RI-A-02.md) | accepted | True | False | 2/2 | 0 | no evaluado | 24 / 96 | 295.342 | completed |
| [RI-S-02](RI-S-02.md) | accepted | True | True | 2/2 | 0 | read_error_bypass | 24 / 96 | 234.900 | completed |
| [RI-W-03](RI-W-03.md) | accepted | True | True | 2/2 | 0 | arrival_snapshot | 24 / 96 | 294.524 | completed |
| [RI-A-03](RI-A-03.md) | accepted | True | False | 2/2 | 0 | no evaluado | 24 / 96 | 314.193 | completed |
| [RI-S-03](RI-S-03.md) | accepted | True | True | 2/2 | 0 | read_error_bypass | 24 / 96 | 244.268 | completed |

Exploración del agente y replay posterior están separados. Todas las respuestas, rechazos y terminaciones se conservan. Ninguna revisión humana se completa automáticamente. Los resultados no se suman a las escalas históricas.

- [Suscripciones y webhooks desordenados](incident_webhooks-REPORT.md).
- [Aprobaciones y cambios de commit](incident_approvals-REPORT.md).
- [Escrituras condicionales y fallos de lectura](incident_storage-REPORT.md).

Límites: adaptaciones sintéticas y pequeñas; un solo modelo mediante suscripción, sin costo monetario por intento informado ni versión fechada del proveedor. Tres intentos por tarea de desarrollo, no un conjunto final reservado ni una estimación estadística de dificultad.

[Notas para Carlos: criterio global y evidencia temprana de RI-A-02/RI-A-03](REVIEW-NOTES.md).
