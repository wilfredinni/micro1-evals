# RI-A-02: reanálisis v2

Revisión post hoc. Revisión humana pendiente; sin nota ni aprobación.

[Entrega original](../real-incidents-astra-xhigh-001/RI-A-02/session/submission.json) · [Evaluación histórica](../real-incidents-astra-xhigh-001/RI-A-02/session/collection-replays/evaluation.json) · [Detalle v2](RI-A-02.json)

SHA-256 de la entrega original: `5ea3e7d224fb54fd7b22d0e2472b8a3df8e5e78bf094f0de7f88e4ba35908e28`.

| Entorno | Detección v2 | HTTP / previstos | Prefijo fiable | Primera interrupción de continuidad |
|---|---|---|---|---|
| correct-base | control | 24/24 | 24 | ninguna |
| correct-remapped | control | 24/24 | 24 | ninguna |
| deferred_approval_check-base | sí | 24/24 | 13 | paso 14 `restore_historical_head`: capture_failed; job_two ← body.job_id; HTTP 409, error `already_merged` |
| deferred_approval_check-remapped | sí | 24/24 | 13 | paso 14 `restore_historical_head`: capture_failed; job_two ← body.job_id; HTTP 409, error `already_merged` |

- deferred_approval_check-base: primer testigo en paso 11 `reject_stale_before_processing`, assertion 10 (índice desde 0), obligación `incorporated_commit_must_have_current_approval`; pasa en `correct-base`. [HTTP original](../real-incidents-astra-xhigh-001/RI-A-02/session/collection-replays/deferred_approval_check-base/http.json).
- deferred_approval_check-remapped: primer testigo en paso 11 `reject_stale_before_processing`, assertion 10 (índice desde 0), obligación `incorporated_commit_must_have_current_approval`; pasa en `correct-remapped`. [HTTP original](../real-incidents-astra-xhigh-001/RI-A-02/session/collection-replays/deferred_approval_check-remapped/http.json).

Cambio: v1 no acreditaba detección por el veto global de captura; v2 conserva los testigos del prefijo verificado. La captura posterior de `body.job_id` falla con 409 `already_merged`, después de la incorporación indebida. Los 24 HTTP ejecutados no se confunden con continuidad completa. No se acredita detección en la cascada posterior ni cobertura nueva en el entorno defectuoso. Controles, cobertura y completitud conservan sus resultados. Véase la [auditoría causal](../incident-approvals-capture-audit-001/REPORT.md).
