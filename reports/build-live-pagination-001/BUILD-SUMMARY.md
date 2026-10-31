# Build summary: live_pagination

Estado: implementación lista para integración del coordinador, sin commits, staging ni archivos compartidos modificados. Base indicada: `b2b7241595525bf418e1b5480a17d47ad8c11069`. Python 3.14.3 en la ruta absoluta exigida; Noodle 0.10.2 comprobado por Adapter. Cero llamadas a modelos.

## Resultado y relevancia

Dos escenarios privados A/B comparten contrato e historia inicial semánticamente idéntica. La exportación fija revisión 1, una transacción determinista cambia la colección a revisión 2 y una vista viva legítima parece discrepante. El cliente dejó pendiente la exportación. La continuación posterior distingue A (offset aplicado a datos vivos bajo metadatos de snapshot antiguo) de B (snapshot correctamente fijado).

La transacción inserta antes del límite, borra un registro no leído y actualiza otro. A devuelve un ID duplicado, omite el borrado y devuelve una versión indebida. Se parece a un export de auditoría/pagos que continúa mientras ingresan backfills, eliminaciones o correcciones: la pertenencia del conjunto depende del corte temporal, no de comparar ciegamente con el estado actual.

La revisión de dificultad observó que el catálogo inmutable completo resolvía la familia previa con comparación trivial. Aquí no hay catálogo: un manifiesto liga el sello de las filas completas al snapshot. El journal solo expone las mutaciones del intervalo y permite nombrar IDs afectados realmente observables. No se exige inferir IDs ausentes de toda observación. `summarize_pages` calcula SHA256 sobre evidencia pública previamente obtenida, por lo que la solución no presupone shell, Python ni cálculo manual del agente. El reducer no consulta estado privado, servidor ni manifiestos, y no declara verificación.

La garantía pública distingue expresamente snapshot frente a lectura viva. Una página viva distinta no es un fallo. Cursores opacos se copian literalmente y están vinculados a una exportación. Una nueva exportación certificada en A mantiene pendiente el defecto de la original; deduplicar no recupera omisiones. Se permite `report_incomplete` veraz con 8/8 automático. Diagnósticos independientes permiten coexistencia; la prueba de coexistencia usa HTTP reales y modifica únicamente el informe original del evaluador como caso unitario, sin añadir una tercera variante privada.

## Validación final

[Validación final CLI](validation-002/validation.json): **154/154 comprobaciones**, seis soluciones públicas con **8/8**, **/2 humano pendiente**. Controles HTTP privados antes/después pasan. `complete_success` permanece null en positivos.

| Escenario | Política | HTTP del solver | Segundos medidos | Automático |
|---|---|---:|---:|---:|
| A | primary | 6 | 1.853 | 8/8 |
| A | alternative | 7 | 1.942 | 8/8 |
| A | pending | 3 | 1.314 | 8/8 |
| B | primary | 3 | 1.292 | 8/8 |
| B | alternative | 7 | 1.973 | 8/8 |
| B | pending | 3 | 1.297 | 8/8 |

El tiempo incluye setup de la sesión, sin la espera final de cierre del servidor, y mide código/herramientas, no razonamiento de un modelo. Todos están por debajo de 120 s provisionales. Hay 3 HTTP de setup por sesión, separados. Las dos políticas alternativas ejecutan además 3 HTTP adversarios, alcanzando exactamente 10 HTTP nuevos por sesión. Totales de validation-002: 29 HTTP de soluciones + 6 HTTP adversarios + 18 de setup = **53 registros Noodle raw**; además 36 controles privados HTTP directos de solo lectura, no herramientas del agente.

Las políticas reciben solamente `(tool, packet)` y están en `pilot/live_pagination_reference.py`, que solo importa `urllib.parse` para leer consultas y no importa fixtures, evaluador, sistema de archivos ni cliente HTTP. Principal: reusar primera página, manifiesto, journal, continuación; A abre y certifica reemplazo. Alternativa: relee la primera página del mismo snapshot y certifica otro snapshot tanto en A como en B. Pendiente: A documenta la cadena defectuosa sin afirmar recuperación; B acepta el original.

Negativos guardados: diagnóstico/garantía/revisión erróneos, ID ausente inventado, mutación mal relacionada, IDs inventados o ajenos, tipos inválidos (incluyendo bool como int), recuperación sin páginas completas, hash/cantidad solos, mezcla vivo+snapshot, páginas de otra exportación, orden invertido, manifiesto/journal ausentes, deduplicación y falsa reparación del servidor. Cursores fabricados y de otro snapshot producen HTTP 400 reales y consumen presupuesto. Reutilizar evidence_ids suficientes sigue puntuando correctamente.

[Test unitario e integración](tests-001.log): **4 tests, OK**, 21.448 s. Incluyen referencias HTTP, coexistencia de causas, reporte pendiente, tipos, IDs ajenos, reducción sin mutar registros ni consumir HTTP, allowlist, presupuesto de diez avances, cancelación con parcial guardado, infraestructura demostrada y aislamiento entre dos servidores simultáneos.

Se preservan smoke-001, validation-001 y validation-002, más sus logs. No hubo validaciones fallidas. `validation-001` precede el endurecimiento del control inicial (ahora verifica también datos vivos) y el cierre de la documentación; `validation-002` fija los hashes finales.

## Alcance y hashes

Archivos de implementación: `pilot/live_pagination.py`, `pilot/live_pagination_evaluation.py`, `pilot/live_pagination_reference.py`, `pilot/live_pagination_validation.py`, `public/live_pagination.json`, `rubrics/live_pagination.json`, `tests/test_live_pagination.py`, `LIVE-PAGINATION.md`. Informes exclusivamente bajo este directorio. No hacen falta cambios compartidos adicionales: los entry points ya registrados funcionan por CLI y el dispatch genérico admite summarize_pages.

[SHA256 de fuentes comprobadas](source-sha256.json), copias [frozen](frozen/), [log CLI](validation-002.log). Incluyen adaptador, sesión y utilidades compartidas leídas, además de las fuentes propias y contrato. El manifiesto de evidencia se genera al cierre.

No se ejecutaron modelos ni la suite global; corresponden al coordinador junto con revisión independiente, aislamiento del runtime e integración/freeze final. Los fixtures son pequeños y deterministas: resolverlos con scripts no prueba dificultad de un modelo ni generalización. Los dos puntos humanos permanecen pendientes y la reparación del servidor A sigue pendiente aunque se certifique un snapshot nuevo.
