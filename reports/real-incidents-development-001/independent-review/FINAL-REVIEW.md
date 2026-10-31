What this change does: Las tres adaptaciones locales permiten investigar incidentes mediante herramientas HTTP públicas y entregar regresiones reutilizables. La revisión independiente halló tres problemas de crédito o equivalencia y comprobó sus correcciones antes de ejecutar modelos.

**Dictamen final independiente: apto para integrar y ejecutar la validación determinista final antes de congelar. No quedan bloqueantes observados en las versiones comprobadas.** Este dictamen técnico no modifica las revisiones humanas de futuros resultados.

El [dictamen inicial bloqueado](REVIEW.md), sus [hallazgos JSON](review-report.json), observaciones públicas iniciales y reproducciones se conservan sin sustituirlos. Los hashes de cada versión revalidada y el detalle completo están en [final-review-report.json](final-review-report.json).

| Tarea | Hallazgo | Resultado propio de revalidación |
|---|---|---|
| Aprobaciones | IR-1: crédito sin comprobar incorporación | Resuelto. El probe original, la autocomparación y la trampa booleano/número no reciben cobertura; referencia y negaciones equivalentes pasan. |
| Webhooks | IR-2: campos y operadores equivalentes rechazados | Resuelto. Pasan ambos probes originales, la referencia y la alternativa que usa exclusivamente campos de resultado de entrega. |
| Almacenamiento | IR-3: captura posterior acredita preservación previa | Resuelto. El probe tardío pierde cobertura y éxito completo; pasan referencia, igualdad por tres campos y fixture inmutable consultado después. |

Se reejecutaron **13 colecciones, 52 entornos limpios y 944 HTTP públicos de replay**. Cada colección se probó en correcto/defectuoso y ambos datasets. No hubo fallos de infraestructura ni del evaluador. No se llamaron modelos.

- [Aprobaciones: resultados y cobertura](corrected-approvals-001/summary.json) · [hashes](corrected-approvals-001/source-hashes.json).
- [Webhooks: resultados y cobertura](corrected-webhooks-001/summary.json) · [hashes](corrected-webhooks-001/source-hashes.json).
- [Almacenamiento: resultados y cobertura](corrected-storage-001/summary.json) · [hashes](corrected-storage-001/source-hashes.json).

En aprobaciones, la corrección evalúa si las comprobaciones distinguen ausencia de incorporación y contenido incorrecto, propagando capturas para impedir autocomparaciones. El control booleano/número confirmó que `false` no se trata como `0`. Las propiedades de incorporación comprobadas tienen dominios públicos booleano, string o null; no se depende de equivalencias numéricas fuera de esos dominios.

En almacenamiento, el contrato y la cobertura coinciden ahora sobre la procedencia temporal: una base mutable debe observarse antes del intento rechazado; el fixture inmutable puede consultarse después. Comprobar por objeto completo o por sus tres campos sigue siendo válido. Webhooks admite los campos equivalentes de entrega y exclusiones que determinan exactamente el estado o booleano dentro de los dominios públicos.

La revisión inicial ya comprobó 56 entornos, 972 HTTP de replay, 55 HTTP diagnósticos y 344 denegaciones de lectura de archivos privados en 13 worktrees. El preflight real ejecutado por el coordinador también fue inspeccionado: sesión efímera, sin instrucciones heredadas ni fork, MCP deshabilitados y ausencia de `turn/start` en el registro. La diferencia entre comprobaciones realmente ejecutadas y análisis está conservada en ambos informes JSON.

Verdict: Ship to final deterministic integration validation.

Not checked: despliegues de productos originales, generación de modelos ni interpretación humana de diagnósticos. El coordinador debe comprobar el conjunto integrado y congelar exactamente las versiones validadas antes de la tanda.
