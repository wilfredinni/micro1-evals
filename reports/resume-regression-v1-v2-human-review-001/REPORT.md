# Aprobación humana de los seis intentos históricos v1/v2

Carlos aprobó las seis revisiones pendientes: aplicación del contrato **1/1**, atribución basada en evidencia **1/1**, humano **2/2** por intento. Revisión **no ciega**; Carlos conocía el modelo gpt-6-astra/xhigh. Las razones fueron redactadas por el coordinador a partir de doce fragmentos literales verificados y de los registros HTTP originales; no son citas de Carlos.

| Protocolo | Intento | Automático original /8 | Contrato /1 | Atribución /1 | Humano /2 | Total /10 | Semántica original |
|---|---|---:|---:|---:|---:|---:|---|
| v1 | RR-A-01 | 8 | 1 | 1 | 2 | 10 | passes_frozen_checks |
| v1 | RR-A-02 | 0 | 1 | 1 | 2 | 2 | not_evaluated |
| v1 | RR-A-03 | 8 | 1 | 1 | 2 | 10 | passes_frozen_checks |
| v2 | RR-A-01 | 8 | 1 | 1 | 2 | 10 | passes_frozen_checks |
| v2 | RR-A-02 | 4 | 1 | 1 | 2 | 6 | fails_correct_implementation |
| v2 | RR-A-03 | 8 | 1 | 1 | 2 | 10 | passes_frozen_checks |

RR-A-02 v1: la aprobación humana cubre la explicación y la evidencia exploratoria de su propuesta rechazada. No hubo entrega aceptada ni replay: resultado semántico no evaluado; automático original 0/8 y total 2/10. Se conserva la ambigüedad de formato documentada, sin normalizar ni ejecutar su propuesta.

RR-A-02 v2: la explicación recibe aprobación humana, pero su regresión ejecutada produjo falsos positivos en ambas implementaciones corregidas al leer hijos de error:null. Se conservan el automático 4/8 y el resultado semántico fallido, con total 6/10. La auditoría posterior documentó una omisión material de la regla pública de rutas ausentes/null; no se atribuye el fallo exclusivamente al modelo.

Los totales por protocolo son v1 **22/30** y v2 **26/30**; no se suman entre versiones ni capacidades. Los 62 intentos del proyecto tienen revisión humana completada: 42 de diagnóstico, 11 de regresiones y nueve de generación de colecciones. Las nueve colecciones conservan su revisión sin escala numérica. **Cero revisiones humanas pendientes.**

## Evidencia y conservación

- [Decisiones por intento y doce fragmentos](human-review-carlos.json).
- [V1: explicaciones completas, contrato, peticiones y respuestas](../resume-regression-astra-xhigh-001-human-review/index-reviewed.html).
- [V2: explicaciones completas, contrato, peticiones y respuestas](../resume-regression-astra-xhigh-002-human-review/index-reviewed.html).
- [Auditoría original del formato de v1](../resume-regression-protocol-v2-001/RR-A-02-audit.md).
- [Auditoría de falsos positivos y documentación v2](../resume-regression-confirmation-001/RR-A-02-v2-audit.md).
- [Hashes originales](original-artifact-sha256.json) y [comprobaciones de esta revisión](verification.json).

Se añaden decisiones separadas y versiones revisadas; no se sobrescriben entregas, propuestas rechazadas, evidencia, notas automáticas, protocolos congelados ni informes originales. Las versiones anteriores del README y los resúmenes actuales se archivan en `before/`. No se ejecutaron modelos, HTTP ni regresiones. Las comprobaciones son sobre registros guardados, no nuevas ejecuciones. No se afirma que la aprobación humana subsane un formato rechazado o una regresión con falsos positivos. La revisión sigue siendo no ciega y el conjunto, de desarrollo.
