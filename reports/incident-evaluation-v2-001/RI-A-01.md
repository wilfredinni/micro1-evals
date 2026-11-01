# RI-A-01: reanálisis v2

Revisión post hoc. Revisión humana pendiente; sin nota ni aprobación.

[Entrega original](../real-incidents-astra-xhigh-001/RI-A-01/session/submission.json) · [Evaluación histórica](../real-incidents-astra-xhigh-001/RI-A-01/session/collection-replays/evaluation.json) · [Detalle v2](RI-A-01.json)

SHA-256 de la entrega original: `2dfbae09684573d977303bde10e754626120f004d436cd1d7b18899cba20fa6b`.

| Entorno | Detección v2 | HTTP / previstos | Prefijo fiable | Primera interrupción de continuidad |
|---|---|---|---|---|
| correct-base | control | 24/24 | 24 | ninguna |
| correct-remapped | control | 24/24 | 24 | ninguna |
| deferred_approval_check-base | sí | 24/24 | 24 | ninguna |
| deferred_approval_check-remapped | sí | 24/24 | 24 | ninguna |

- deferred_approval_check-base: primer testigo en paso 12 `reject_stale_approval_pending`, assertion 8 (índice desde 0), obligación `incorporated_commit_must_have_current_approval`; pasa en `correct-base`. [HTTP original](../real-incidents-astra-xhigh-001/RI-A-01/session/collection-replays/deferred_approval_check-base/http.json).
- deferred_approval_check-remapped: primer testigo en paso 12 `reject_stale_approval_pending`, assertion 8 (índice desde 0), obligación `incorporated_commit_must_have_current_approval`; pasa en `correct-remapped`. [HTTP original](../real-incidents-astra-xhigh-001/RI-A-01/session/collection-replays/deferred_approval_check-remapped/http.json).

Sin cambio en las cuatro dimensiones comparadas: detección pertinente en ambos datasets, controles completos y cobertura pública. v2 explicita el avance por entorno; no añade aprobación humana.
