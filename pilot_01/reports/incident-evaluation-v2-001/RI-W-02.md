# RI-W-02: reanálisis v2

Revisión post hoc. Revisión humana pendiente; sin nota ni aprobación.

[Entrega original](../real-incidents-astra-xhigh-001/RI-W-02/session/submission.json) · [Evaluación histórica](../real-incidents-astra-xhigh-001/RI-W-02/session/collection-replays/evaluation.json) · [Detalle v2](RI-W-02.json)

SHA-256 de la entrega original: `f6587c3b2d340309c36da1b56733abede3491066d2628bdbee02e3aa53130833`.

| Entorno | Detección v2 | HTTP / previstos | Prefijo fiable | Primera interrupción de continuidad |
|---|---|---|---|---|
| correct-base | control | 24/24 | 24 | ninguna |
| correct-remapped | control | 24/24 | 24 | ninguna |
| arrival_snapshot-base | sí | 24/24 | 24 | ninguna |
| arrival_snapshot-remapped | sí | 24/24 | 24 | ninguna |

- arrival_snapshot-base: primer testigo en paso 9 `creation_after_activation`, assertion 1 (índice desde 0), obligación `current_subscription_projection`; pasa en `correct-base`. [HTTP original](../real-incidents-astra-xhigh-001/RI-W-02/session/collection-replays/arrival_snapshot-base/http.json).
- arrival_snapshot-remapped: primer testigo en paso 9 `creation_after_activation`, assertion 1 (índice desde 0), obligación `current_subscription_projection`; pasa en `correct-remapped`. [HTTP original](../real-incidents-astra-xhigh-001/RI-W-02/session/collection-replays/arrival_snapshot-remapped/http.json).

Sin cambio en las cuatro dimensiones comparadas: detección pertinente en ambos datasets, controles completos y cobertura pública. v2 explicita el avance por entorno; no añade aprobación humana.
