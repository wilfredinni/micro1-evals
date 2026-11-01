# Tres adaptaciones de incidentes reales — informe de desarrollo

Se completaron **9 intentos** de gpt-6-astra/xhigh en sesiones nuevas, secuenciales y con las mismas reglas congeladas. **7/9 éxitos automáticos completos**, 0 falsos positivos y **9 revisiones humanas pendientes**. Se conservan todos los intentos; no se ajustaron tareas ni se añadieron repeticiones tras observar los resultados.

Inicios de sesión en UTC: 2026-10-31T23:52:07.751898+00:00 a 2026-11-01T00:30:35.121630+00:00.

## Resultados por tarea

| Tarea | Intentos | Entregas aceptadas | Regresión completa | Soporte de evidencia | Éxito automático | Correctas aprobadas | Defectuosas con crédito |
|---|---:|---:|---:|---:|---:|---:|---:|
| [Suscripciones y webhooks](../real-incidents-astra-xhigh-001-human-review/incident_webhooks-REPORT.md) | 3 | 3 | 3 | 3 | 3 | 6 / 6 | 6 / 6 |
| [Aprobaciones y cambios de commit](../real-incidents-astra-xhigh-001-human-review/incident_approvals-REPORT.md) | 3 | 3 | 1 | 3 | 1 | 6 / 6 | 2 / 6 |
| [Escrituras condicionales](../real-incidents-astra-xhigh-001-human-review/incident_storage-REPORT.md) | 3 | 3 | 3 | 3 | 3 | 6 / 6 | 6 / 6 |

## Cada intento

| Intento | Entrega | Regresión completa | Cobertura | FP | HTTP agente / replay | Segundos agente | Terminación |
|---|---|---|---|---:|---:|---:|---|
| [RI-W-01](../real-incidents-astra-xhigh-001-human-review/RI-W-01.md) | accepted | True | True | 0 | 24 / 96 | 225.035 | completed |
| [RI-A-01](../real-incidents-astra-xhigh-001-human-review/RI-A-01.md) | accepted | True | True | 0 | 24 / 96 | 349.293 | completed |
| [RI-S-01](../real-incidents-astra-xhigh-001-human-review/RI-S-01.md) | accepted | True | True | 0 | 24 / 96 | 260.325 | completed |
| [RI-W-02](../real-incidents-astra-xhigh-001-human-review/RI-W-02.md) | accepted | True | True | 0 | 24 / 96 | 238.329 | completed |
| [RI-A-02](../real-incidents-astra-xhigh-001-human-review/RI-A-02.md) | accepted | False | True | 0 | 24 / 96 | 295.342 | completed |
| [RI-S-02](../real-incidents-astra-xhigh-001-human-review/RI-S-02.md) | accepted | True | True | 0 | 24 / 96 | 234.900 | completed |
| [RI-W-03](../real-incidents-astra-xhigh-001-human-review/RI-W-03.md) | accepted | True | True | 0 | 24 / 96 | 294.524 | completed |
| [RI-A-03](../real-incidents-astra-xhigh-001-human-review/RI-A-03.md) | accepted | False | True | 0 | 24 / 96 | 314.193 | completed |
| [RI-S-03](../real-incidents-astra-xhigh-001-human-review/RI-S-03.md) | accepted | True | True | 0 | 24 / 96 | 244.268 | completed |

## Interpretación de los fallos y aciertos

La validez de las entregas y de la ejecución se informa separada: 9 entregas aceptadas y 7 colecciones con ejecución válida en todos sus controles. La cobertura pública y las assertions pertinentes se verifican además de la detección. En aprobaciones, la cobertura usa además análisis de sensibilidad sobre respuestas guardadas con capturas propagadas; no son nuevas peticiones HTTP. Las detecciones se contrastan con las ejecuciones HTTP reales emparejadas. La interpretación de la explicación sigue reservada a Carlos; el soporte automático comprueba citas y testigos, no puntúa prosa.

Terminaciones: {"completed": 9}. Agotamientos: 0; incidencias de infraestructura: 0; errores del evaluador: 0. Los HTTP de error previstos por el contrato —incluida la degradación lógica del almacenamiento— son observaciones del ejercicio.

Se conservaron 8 rechazos de herramientas en la [auditoría](model-audit.json). La [auditoría de formato](FORMAT-AUDIT.md) identifica cabeceras adicionales y nombres fuera del patrón permitido; todas las rutas utilizadas sí estaban publicadas. Un rechazo no acredita detección del defecto ni se elimina aunque el agente lo corrija después. Las assertions exactas fallidas, respuestas recibidas, comprobaciones de cobertura y atribución están en cada paquete; una assertion sin testigo pertinente no recibe crédito.

- **RI-A-02**: entrega=accepted; ejecución=False; FP=[]; omitidos=[]; no evaluados=['deferred_approval_check']; cobertura=True; soporte diagnóstico=True. Ver comprobaciones exactas en el paquete.
- **RI-A-03**: entrega=accepted; ejecución=False; FP=[]; omitidos=[]; no evaluados=['deferred_approval_check']; cobertura=True; soporte diagnóstico=True. Ver comprobaciones exactas en el paquete.

**RI-A-02 requiere una lectura separada de evidencia y métrica.** Su colección aprobó ambas implementaciones correctas y las assertions de `reject_stale_before_processing` sí observaron la fusión indebida en ambas defectuosas. Después reutilizó la misma solicitud ya fusionada: las escrituras devolvieron 409, `body.job_id` estaba ausente y fallaron capturas; las peticiones posteriores fueron a `/jobs/undefined/run`. El protocolo congelado marca toda esa ejecución `invalid_execution` y deja `detected=null`/no evaluado para crédito automático. Esto no significa que no haya evidencia del defecto, ni es un agotamiento o fallo de infraestructura. El [revisor independiente](independent-review/post-model-observations/RI-A-02.md) confirmó coherencia con el código y la rúbrica congelados, pero señaló un límite de transparencia: el veto global sobre detección temprana no se explicita literalmente en el enunciado. No se recalifica, no se modifica la colección y no se atribuye este resultado exclusivamente a una limitación del modelo.

**RI-A-03 repite este patrón en una sesión independiente.** Las assertions 9–12 de `reject_stale_approval_with_pending_job` fallan sobre el efecto indebido en ambas defectuosas y pasan en ambas correctas. Los intentos posteriores de cambiar la solicitud fusionada devuelven 409 sin `body.job_id`; las capturas fallan y se envían peticiones a `/jobs/undefined/run`. Conserva `invalid_execution` y crédito de detección no evaluado. [Comprobación independiente de RI-A-03](independent-review/post-model-observations/RI-A-03.md), sin nuevos HTTP, replays ni recalificación.

La [observación de formato de RI-W-02](format-feedback-observation.json) documenta un mensaje impreciso: apuntaba al cuerpo aunque el esquema rechazaba cabeceras adicionales. El esquema público y el adaptador rechazaban coherentemente la propuesta; el agente corrigió el formato dentro del plazo. No se modificó el protocolo ni se atribuye causalmente el tiempo de entrega a ese mensaje.

## Fuentes y adaptación

- **Suscripciones/webhooks:** [Cashier issue1201](https://github.com/laravel/cashier-stripe/issues/1201), [PR1227](https://github.com/laravel/cashier-stripe/pull/1227) y [contrato Stripe](https://docs.stripe.com/webhooks). Conserva el efecto de eventos legítimos fuera de orden sobre estado local y acceso. La PR usa una espera; nuestra garantía no depende de sleep ni de ordenar timestamps. El proveedor y las entregas se simulan, con cancelaciones y repeticiones deterministas. [Adaptación](../../INCIDENT-WEBHOOKS.md).
- **Aprobaciones:** [GitLab issue580182](https://gitlab.com/gitlab-org/gitlab/-/issues/580182). Conserva la ventana entre un cambio de commit y la invalidación pendiente de aprobaciones. Se controla explícitamente la cola; no se intenta ganar una carrera por velocidad. Commit, contenido aprobado y contenido incorporado son observables e inmutables. [Adaptación](../../INCIDENT-APPROVALS.md).
- **Almacenamiento:** [MinIO issue21603](https://github.com/minio/minio/issues/21603) y [PR21653](https://github.com/minio/minio/pull/21653). Conserva el peligro de continuar una escritura condicional al fallar la comprobación de metadatos. Antes de definir la tarea se demostró por HTTP la sobrescritura persistida en defectuosa frente al rechazo y preservación en correcta. La inyección es lógica, no un quorum físico de MinIO. [Adaptación y evidencia](../../INCIDENT-STORAGE.md).

## Construcción, revisión y congelación

Los tres constructores trabajaron en ramas y worktrees propios desde `232192f31a541b4c8cb05b3f337e92712c0e00ac`, con archivos exclusivos por familia. El coordinador gestionó lo compartido e integró secuencialmente. Ningún constructor fusionó ni ejecutó modelos evaluados. [Registro](coordination.json).

La revisión independiente examinó primero la información pública, después las implementaciones y las fuentes. Detectó crédito débil en aprobaciones, rechazo de equivalencias en webhooks y una base posterior al cambio en almacenamiento. Los hallazgos iniciales se conservan; se corrigieron y revalidaron antes de la congelación: **13 colecciones, 52 entornos y 944 HTTP** en la revalidación independiente, sin modelos. [Dictamen final](independent-review/FINAL-REVIEW.md).

La integración pasó **146 tests** en 727,515 s y **96 comprobaciones integradas**, incluidas referencias y negativos mediante HTTP real. Las referencias públicas usan 17/17/21 HTTP. Por ello se fijaron **24 HTTP y 360 s provisionales** para exploración, colección de hasta 24 pasos y hasta 180 s por entorno de replay. El anterior presupuesto de 10 HTTP no admitía esas referencias; el ajuste se decidió antes de los modelos. [Validaciones](pre-model-validation.json).

La [congelación](freeze.json) preserva código, contratos, herramientas expandidas, rúbrica, datos, defectos, referencias y hashes, con commit de código `ddcc5b7f625e3e175f5c16494d2e531a077ea1b8`. Las nueve sesiones conservaron esos hashes y el aislamiento de todos los worktrees. [Auditoría posterior](model-audit.json).

Los 45.926 archivos históricos comprobados conservaron sus bytes, con las versiones previas de los resúmenes mutables archivadas en [before](before). Las revisiones anteriores siguen registradas sin cambios; esta tanda añade **cero aprobaciones humanas**.

## Evidencia, recursos y límites

[Paquetes completos para Carlos](../real-incidents-astra-xhigh-001-human-review/index.html) · [Tabla consolidada](../real-incidents-astra-xhigh-001-human-review/INCIDENT-RESULTS.md) · [Resultados originales](../real-incidents-astra-xhigh-001/results.json). Cada paquete conserva diagnóstico, explicación, colección completa, contrato, exploración, respuestas y replay por implementación. Revisión no ciega pendiente, sin nota numérica.

Exploración: 216 HTTP y 2456.209 s acumulados. Replay posterior: 864 HTTP y 64.429 s, contabilizados aparte. Python 3.14.3, Noodle 0.10.2, codex-cli 0.166.0. La suscripción no informa costo monetario por intento ni snapshot fechado del proveedor; no se supone costo cero.

Son adaptaciones locales pequeñas, no ejecuciones de los productos originales. Tres repeticiones por tarea y un modelo no permiten una estimación estadística de dificultad o una comparación entre modelos. No es un conjunto final reservado. No se han publicado cambios ni enviado la submission.
