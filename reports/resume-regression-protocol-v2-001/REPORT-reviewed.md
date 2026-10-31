# Revisión humana de regresiones v2

Carlos aprobó las tres revisiones en revisión **no ciega**: aplicación del contrato 1/1 y atribución basada en evidencia 1/1 por intento.

| Intento | Automático /8 original | Humano /2 | Total /10 | Resultado semántico |
|---|---:|---:|---:|---|
| RR-A-01 | 8 | 2 | 10 | passes_frozen_checks |
| RR-A-02 | 4 | 2 | 6 | fails_correct_implementation |
| RR-A-03 | 8 | 2 | 10 | passes_frozen_checks |

RR-A-02 v2: la explicación recibe aprobación humana, pero su regresión ejecutada produjo falsos positivos en ambas implementaciones corregidas al leer hijos de error:null. Se conservan el automático 4/8 y el resultado semántico fallido, con total 6/10. La auditoría posterior documentó una omisión material de la regla pública de rutas ausentes/null; no se atribuye el fallo exclusivamente al modelo.

No se recalcularon puntuaciones automáticas ni se ejecutaron modelos o regresiones. Se conservan respuestas, planes, evidencias y paquetes originales.

[Informe original conservado](REPORT.md) · [Explicaciones, contrato y evidencia](../resume-regression-astra-xhigh-002-human-review/index-reviewed.html) · [Registro conjunto de aprobación](../resume-regression-v1-v2-human-review-001/human-review-carlos.json).
