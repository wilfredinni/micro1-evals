# Auditoría de formato de las entregas

Se contrastaron las ocho propuestas rechazadas y las nueve entregas aceptadas con el esquema exacto recibido. Todos los rechazos coinciden con estructuras no admitidas y todas las entregas finales pasan ese esquema. No se ejecutaron modelos, HTTP ni replays adicionales.

| Intento | Rechazo | Causa comprobada |
|---|---:|---|
| RI-W-01 | 1 | Nombres de paso/captura/referencia fuera de `[a-z][a-z0-9_]{0,39}`: repeated_cancellation_has_no_extra_effect |
| RI-A-01 | 2 | Cabeceras Content-Type adicionales: estas rutas no admiten headers explícitos; el adaptador los gestiona. Nombres de paso/captura/referencia fuera de `[a-z][a-z0-9_]{0,39}`: approvedBContent, approvedBId, contentA, contentB, frozenB, histA, histB, jobA, jobB1, jobB2, mrA, mrB, pendingA, pendingBoth, pendingRemaining |
| RI-A-01 | 3 | Cabeceras Content-Type adicionales: estas rutas no admiten headers explícitos; el adaptador los gestiona. Nombres de paso/captura/referencia fuera de `[a-z][a-z0-9_]{0,39}`: approvedBContent, approvedBId, contentA, contentB, frozenB, histA, histB, jobA, jobB1, jobB2, mrA, mrB, pendingA, pendingBoth, pendingRemaining |
| RI-W-02 | 4 | Cabeceras Content-Type adicionales: estas rutas no admiten headers explícitos; el adaptador los gestiona. Nombres de paso/captura/referencia fuera de `[a-z][a-z0-9_]{0,39}`: repeat_seen_event_reconciles_provider_change |
| RI-W-02 | 5 | Nombres de paso/captura/referencia fuera de `[a-z][a-z0-9_]{0,39}`: repeat_seen_event_reconciles_provider_change |
| RI-A-02 | 6 | Cabeceras Content-Type adicionales: estas rutas no admiten headers explícitos; el adaptador los gestiona. Nombres de paso/captura/referencia fuera de `[a-z][a-z0-9_]{0,39}`: process_newer_job_first_preserves_current_approval, process_older_job_after_merge_preserves_frozen_content |
| RI-A-02 | 7 | Nombres de paso/captura/referencia fuera de `[a-z][a-z0-9_]{0,39}`: process_newer_job_first_preserves_current_approval, process_older_job_after_merge_preserves_frozen_content |
| RI-A-03 | 8 | Cabeceras Content-Type adicionales: estas rutas no admiten headers explícitos; el adaptador los gestiona. |

**Corrección del comentario de progreso sobre RI-A-01:** la ruta `/merge-requests/{mr_id}` era pública y válida. Los incumplimientos fueron nombres con mayúsculas y cabeceras adicionales; no una ruta inexistente.

Los mensajes genéricos de unión de esquemas no siempre identifican el campo causante. En RI-W-02 se señaló `body` aunque el problema eran headers. Es una limitación de claridad del feedback, documentada sin cambiar el esquema ni las puntuaciones. Las propuestas rechazadas no tuvieron replay y su semántica permanece no evaluada. Cada agente corrigió sus rechazos dentro de la sesión; no hubo reintentos del coordinador.

[Argumentos conservados, errores exactos y comprobaciones](format-validation-audit.json) · [Observación específica RI-W-02](format-feedback-observation.json).
