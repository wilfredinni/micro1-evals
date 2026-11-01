# Incidentes: comparación de evaluación v1 y v2

**Revisión posterior a observar resultados (post hoc), no una evaluación nueva reservada.**

Se analizaron las nueve entregas originales y sus 36 entornos usando sus registros íntegros. No se ejecutaron modelos, no se editaron respuestas ni colecciones y no se reemplazaron resultados históricos. Las cuatro referencias nuevas sí se ejecutaron con HTTP/Noodle real.

La versión v2 publica detección, controles correctos y completitud por separado. No produce un total aprobado. Las nueve revisiones humanas permanecen pendientes. El `full_success` v1 conserva su significado y su valor históricos.

| Entrega | Detección v1 → v2 (ambos datasets) | Controles v1 → v2 | Completitud v1 → v2 | Cobertura v1 → v2 |
|---|---|---|---|---|
| [RI-W-01](RI-W-01.md) | sí → sí | sí → sí | sí → sí | sí → sí |
| [RI-A-01](RI-A-01.md) | sí → sí | sí → sí | sí → sí | sí → sí |
| [RI-S-01](RI-S-01.md) | sí → sí | sí → sí | sí → sí | sí → sí |
| [RI-W-02](RI-W-02.md) | sí → sí | sí → sí | sí → sí | sí → sí |
| [RI-A-02](RI-A-02.md) | no evaluado → sí | sí → sí | no → no | sí → sí |
| [RI-S-02](RI-S-02.md) | sí → sí | sí → sí | sí → sí | sí → sí |
| [RI-W-03](RI-W-03.md) | sí → sí | sí → sí | sí → sí | sí → sí |
| [RI-A-03](RI-A-03.md) | no evaluado → sí | sí → sí | no → no | sí → sí |
| [RI-S-03](RI-S-03.md) | sí → sí | sí → sí | sí → sí | sí → sí |

Solo cambia la atribución de detección de RI-A-02 y RI-A-03: de no evaluada a verificada en ambos datasets. Los siete casos restantes mantienen sus resultados. En RI-A-02/03 la primera captura fallida está en el paso 14: el prefijo fiable llega al 13, aunque Noodle ejecutó los 24 HTTP. Los testigos de los pasos 11 y 12 respectivamente son anteriores.

Por dimensión: **9/9 detectan en ambos datasets; 9/9 pasan controles correctos; 7/9 completan todos los entornos**. Son dimensiones distintas, no nueve aprobaciones. El 7/9 de éxito completo v1 permanece histórico e intacto.

[Regla pública v2](../../public/incident-evaluation-v2.json) · [Referencia metodológica](../../INCIDENT-EVALUATION-V2.md) · [Validación de las cuatro referencias](references/validation.json) · [Comparación JSON](comparison.json) · [Hashes de integridad](manifest.json).

Límites: adaptación local, dos datasets por familia, un solo modelo y nueve respuestas de desarrollo ya observadas. Este reanálisis reutiliza su evidencia guardada; no demuestra generalización ni reproduce los productos originales.
