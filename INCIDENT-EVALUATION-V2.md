# Evaluación de incidentes v2: detección y completitud

`real-incidents-metrics-2` es una revisión **posterior a observar los resultados** de RI-A-02 y RI-A-03. No es una evaluación nueva reservada, una tanda de modelos nueva ni una aprobación humana. La [regla pública legible por máquina](public/incident-evaluation-v2.json) es parte de esta versión, no del enunciado histórico que recibieron los agentes.

## Dimensiones independientes

| Dimensión | Criterio |
|---|---|
| Detección | Una assertion pertinente realmente fallida demuestra un incumplimiento observable mediante una petición válida. Debe pasar en el control correcto del mismo dataset. Se comprueban las peticiones y dependencias del prefijo, la evidencia HTTP y la atribución específica de la familia. |
| Controles correctos | La colección **completa** ejecuta peticiones, capturas y assertions, y todas las assertions pasan en los dos controles correctos. Se conservan los falsos positivos por separado. |
| Completitud | Por entorno: pasos previstos, HTTP ejecutados, último HTTP, prefijo fiable, primera interrupción de continuidad, causa y fallos posteriores. Completar los HTTP no implica completar capturas o dependencias. |

Un fallo de captura posterior no borra una detección anterior verificada. Una captura o transporte fallidos no son por sí mismos detección. Las assertions fallidas por sí solas no rompen la continuidad: son observaciones que se atribuyen, o no, al defecto.

El prefijo elegible acaba **antes** del primer paso con captura ilegible, dependencia/petición inválida, transporte fallido o tests incompletos. No se recupera crédito más adelante ni se modifica la colección para continuar. Las discrepancias entre entrega, Noodle y diario HTTP, o controles privados no verificados, invalidan la atribución del entorno. Un fallo de transporte al final solo permite conservar testigos anteriores si su evidencia y los controles privados son fiables.

`detected=true` significa testigo verificado; `false`, ejecución y control comparables completos sin detección; `null`, ausencia de testigo con ejecución/evidencia incompleta. Una familia detecta solo si ambos datasets tienen testigo. Cobertura pública, falsos positivos y soporte diagnóstico siguen separados. Se reutilizan las reglas de atribución de las familias congeladas. La cobertura v1 de los controles completos y el soporte diagnóstico se conservan sin recalcular: esta revisión cambia detección y completitud, no sus criterios.

No hay puntuación numérica, nuevo `full_success` global ni total aprobado v2. `approved=null`, `numeric_score=null` y la revisión humana sigue `pending`. El `full_success` v1 se conserva como resultado histórico. Informar 9 detecciones no significa aprobar 9 entregas ni validar toda su explicación.

Para approvals, la lectura conjunta del contrato vincula `job_id` al éxito de `head` (null en el no-op). El rechazo `409 already_merged` no crea un trabajo. Esta aclaración es posterior: no se atribuye retroactivamente al agente, y la ausencia de ese campo no recibe crédito como detección. Los testigos relevantes son las assertions anteriores sobre el contenido incorporado.

## Ejecución y preservación

La versión es **opt-in**: `incident-regrade` utiliza el nuevo evaluador sobre registros existentes. Los comandos y el evaluador v1 conservan su comportamiento. Una futura tanda deberá publicar esta regla en su protocolo y congelarlo antes de ejecutar modelos; no puede reutilizar la congelación v1 como si fuese v2.

```sh
.venv/bin/python -m pilot incident-regrade \
  --batch reports/real-incidents-astra-xhigh-001 \
  --output reports/incident-evaluation-v2-001
```

El comando exige un directorio nuevo fuera de la tanda original. Primero valida cuatro colecciones de referencia con HTTP/Noodle real en ambas implementaciones y ambos datasets. Después procesa **las nueve entregas** y coteja los resultados normalizados con el JSON crudo de Noodle y el diario HTTP. No invoca modelos ni vuelve a ejecutar sus colecciones; no cambia sus respuestas, enunciados, colecciones compiladas, scores o revisiones. Los hashes de todas las fuentes de la tanda se comprueban antes y después, y se guardan junto a los hashes del nuevo evaluador.

Las referencias cubren: detección válida seguida de captura fallida causada por el defecto; captura fallida sin detección; assertion incorrecta que también falla en controles correctos; colección completa sin detección. Los tests adicionales cubren transporte antes/después de un testigo y discrepancias de evidencia/controles privados.

Resultados de la [validación con HTTP real](reports/incident-evaluation-v2-001/references/validation.json), en ambos datasets:

| Referencia | Detección | Controles correctos | Completitud en todos los entornos |
|---|---|---|---|
| Detección seguida de captura fallida por el defecto | Sí, desde el paso 7 | Pasan | No; captura fallida en el paso 18, con `409 already_merged` |
| Captura fallida sin detección previa | No acreditada (`null`) | Pasan | No; misma interrupción en el paso 18 |
| Assertion incorrecta que también falla en controles | No (`false`) | Fallan | Sí |
| Colección completa sin detectar | No (`false`) | Pasan | Sí |

[Comparación de las nueve entregas](reports/incident-evaluation-v2-001/REPORT.md) · [Auditoría que motivó la revisión](reports/incident-approvals-capture-audit-001/REPORT.md).
