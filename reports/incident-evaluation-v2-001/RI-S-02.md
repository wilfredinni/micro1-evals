# RI-S-02: reanálisis v2

Revisión post hoc. Revisión humana pendiente; sin nota ni aprobación.

[Entrega original](../real-incidents-astra-xhigh-001/RI-S-02/session/submission.json) · [Evaluación histórica](../real-incidents-astra-xhigh-001/RI-S-02/session/collection-replays/evaluation.json) · [Detalle v2](RI-S-02.json)

SHA-256 de la entrega original: `7a9fabbca06ebd3db317fd0d641c771c166ae5099fc0241dc99f9556fe8ba48f`.

| Entorno | Detección v2 | HTTP / previstos | Prefijo fiable | Primera interrupción de continuidad |
|---|---|---|---|---|
| correct-base | control | 24/24 | 24 | ninguna |
| correct-remapped | control | 24/24 | 24 | ninguna |
| read_error_bypass-base | sí | 24/24 | 24 | ninguna |
| read_error_bypass-remapped | sí | 24/24 | 24 | ninguna |

- read_error_bypass-base: primer testigo en paso 19 `verify_a_preserved_after_fault`, assertion 3 (índice desde 0), obligación `unverifiable_conditional_write_preserves_object`; pasa en `correct-base`. [HTTP original](../real-incidents-astra-xhigh-001/RI-S-02/session/collection-replays/read_error_bypass-base/http.json).
- read_error_bypass-remapped: primer testigo en paso 19 `verify_a_preserved_after_fault`, assertion 3 (índice desde 0), obligación `unverifiable_conditional_write_preserves_object`; pasa en `correct-remapped`. [HTTP original](../real-incidents-astra-xhigh-001/RI-S-02/session/collection-replays/read_error_bypass-remapped/http.json).

Sin cambio en las cuatro dimensiones comparadas: detección pertinente en ambos datasets, controles completos y cobertura pública. v2 explicita el avance por entorno; no añade aprobación humana.
