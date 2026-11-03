# Fase pública de revisión técnica de compuestos

Se leyeron exclusivamente los tres JSON nuevos por sus rutas de worktree antes de abrir sus evaluadores o soluciones. Los hashes iniciales no congelan fuentes mientras los constructores terminan. La copia pública y el registro están en technical-public-sources.json y technical-read-log.json.

Auth/cache: contrato separa identidad, autorización en cada lectura, partición efectiva de fill y permiso temporal. Exige origen owner y nonowner comparado con reuse de cache; revalidate denegado no prueba reuse. Verificaré que vías válidas cache_only, read histórico y avances posteriores no se rechacen por un orden oculto, y que un 200 owner mitigado no borre exposición histórica.

Idempotent/jobs: ledger exhaustivo permite correlacionar la aceptación perdida y distingue duplicación por clave nueva de efectos duplicados por mismo job. Debe ser posible terminar con audit final después de avances sin exigir GET individuales redundantes. Replay opcional seguro requiere audit previo; comprobaré que no se exija replay para puntuar y que el inventario incluya todos los jobs/efectos. Pending puede ser veraz parcial, pero no 8/8 de control completado.

Live/pagination: snapshot, revisión viva y journal están separados; manifest compromete filas completas y summarize_pages calcula hash exclusivamente sobre páginas observadas. Reutilizar la primera página original, pedir continuaciones y journal/manifiesto debe bastar para demostrar drift o corrección. Un replacement certificado conserva repair_pending ante defecto original. Verificaré diferencias de contenido kind, IDs omitidos probados por before-images, concatenación literal, mezclas de snapshots y que el reducer nunca consulte estado oculto. La ausencia en una página viva no demuestra una omisión.

Estrategias candidatas propias recibirán solo tool callable y packet. Todavía no hay ejecución independiente ni juicio favorable sobre evaluadores. Todos los puntos humanos permanecerán pendientes. No se han leído referencias de constructores.
