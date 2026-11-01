# Escrituras condicionales durante un fallo de lectura — desarrollo

Esta tarea es una **adaptación local**, no una ejecución de MinIO, AIStor ni un cluster de almacenamiento. Investiga el síntoma de una operación condicional que deja de proteger datos durante una degradación. La sesión recibe solamente el contrato público completo, las herramientas y ese síntoma; el código privado, las fuentes con soluciones, los nombres de implementaciones y la referencia quedan fuera de su entorno.

## Fuentes primarias y fidelidad

[MinIO issue21603](https://github.com/minio/minio/issues/21603) describe escrituras con `If-Match` y `If-None-Match` que continuaban cuando no podía obtenerse un quorum de lectura. El riesgo es sobrescribir un valor sin haber podido verificar la condición. [PR21653](https://github.com/minio/minio/pull/21653), fusionado como `18f97e70b19db6b2940ae8a1b14c4665d2eeca36`, deja de eximir el error de quorum en las rutas de escritura simple y multipart y añade pruebas. Se consultaron ambas fuentes el31deoctubrede2026.

Se conserva el mecanismo relevante: una comprobación de precondición recibe un error de lectura distinto de ausencia, el camino defectuoso lo ignora y permite modificar un objeto. Se conserva también la separación entre ausencia comprobada, ETag incompatible comprobado e imposibilidad de verificar. La implementación correcta rechaza la operación no verificable antes de modificar estado.

Se simplifican almacenamiento, transporte y API: dos objetos pequeños en memoria, dos IDs inicialmente ausentes, valores de texto, ETags fuertes opacos, JSON en lugar de S3/XML, sin autenticación, discos, versiones históricas ni multipart. Un control HTTP inyecta fallo **lógico de lectura de metadatos** y mantiene la escritura disponible deliberadamente. No pretende demostrar qué combinaciones de discos de MinIO permiten leer/escribir ni reproducir sus quorums físicos. El proceso, la red loopback y el control privado de salud permanecen operativos.

## Prueba observable antes de definir la tarea

La [prueba previa](reports/incident-storage-build-001/pre-task-http-proof/proof-summary.json) se ejecutó antes de escribir el contrato y la colección de la tarea. Usó Noodle y HTTP real: cuatro entornos limpios (`correct` y `read_error_bypass`, datos `base` y `remapped`), nueve peticiones cada uno. Leyó los objetos, activó la degradación, intentó ambas condiciones, restauró lectura y volvió a leer.

En los dos controles correctos ambas escrituras devolvieron503 y el objeto completo permaneció igual. En los dos entornos defectuosos devolvieron200 y los GET posteriores mostraron valores y ETags diferentes. Las respuestas, peticiones y estados previos/posteriores están guardados por separado. Por tanto el fallo observado no se deduce solamente de una rama de código ni de un estadoHTTP.

## Contrato público y herramientas

El documento completo es [public/incident_storage.json](public/incident_storage.json); el coordinador añade el esquema común del adaptador antes de congelarlo. Las operaciones públicas son `GET /fixture`, `GET /storage`, `POST /storage/read-availability`, `GET /objects/{object_id}` y `PUT /objects/{object_id}`. Hay dos alternativas de esquema de PUT con una única cabecera condicional cada una; ambas comparten los mismos estadosHTTP admitidos.

La API devuelve404 para ausencia verificable,412 para condición incompatible,503 para metadatos no verificables y200/201 para operaciones legítimas. Un503 inyectado pertenece al sistema bajo prueba; no es automáticamente infraestructura. Las lecturas correctas devuelven `object:{id,value,etag}`; errores devuelven `object:null`. `error` siempre es un objeto con `code:string|null`, de modo que el contrato no obliga a atravesar un campo null. Los ETags se conservan exactamente, incluidas sus comillas. Ningún reloj real o `sleep` decide el resultado.

Se exigen verificaciones del objeto persistido después de recuperar lecturas, una creación legítima y una actualización con el ETag vigente, además de los rechazos. No se entrega al agente una secuencia para investigar. Puede reutilizar sus observaciones y citar únicamente los registros suficientes: un diagnóstico con lectura anterior, escritura durante indisponibilidad y lectura posterior puede usar tres registros si esos tres demuestran el cambio.

## Referencia y métricas

La [referencia privada](pilot/incident_storage_reference.py) expresa una colección de21peticiones mediante el DSL público: capturas de fixture/objetos/ETags, ausencia y creación válida, incompatibilidad con preservación, ambos tipos de PUT durante fallo de lectura, restauración y comparación de los objetos, actualización legítima y verificación posterior. No contiene IDs de exploración ni nombres de defectos. El candidato de presupuesto de24HTTP/360segundos y24pasos/180segundos por replay permite esta referencia; las medidas reales de viabilidad se guardan en `reports/incident-storage-build-001/tests/` y se fijarán en la congelación del coordinador antes de modelos.

La atribución de detección requiere una assertion fallida sobre el objeto, valor o ETag **persistido** tras restaurar lectura, vinculada a una escritura condicional cuando no podía comprobarse. La misma assertion debe pasar en el control correcto emparejado. Un503 esperado, un status200 inesperado por sí solo, una petición inválida, un error de selector o un fallo de transporte no acreditan esa propiedad. El motor común separa validez, ejecución, controles correctos, falsos positivos, detecciones, agotamientos e infraestructura, sin usar la antigua escala /8.

`assess_coverage` exige comprobaciones que pasen en cada control correcto: ausencia; If-Match sobre ausencia; creación legítima persistida; versión incompatible preservada; lectura no verificable de objeto existente y ausente; ambas condiciones rechazadas durante la degradación con preservación después de recuperar; y actualización legítima persistida. La igualdad debe comprobar el objeto completo o sus tres campos, no solo status o longitud. `assess_diagnosis` verifica las citas y los testigos HTTP; la interpretación de la explicación queda para revisión humana pendiente.

Los negativos comprueban que no basta usar solo status, fallar siempre, omitir la degradación, omitir la comparación persistida o rechazar una creación legítima. También se rechazan rutas privadas antes de enviar HTTP y se comprueba concordancia entre esquema y adaptador. El mismo estado se reinicia entre cada ejecución y entre ambos conjuntos de datos.

## Validar sin modelos

Desde este worktree, con Noodle y las dependencias ya instaladas:

```sh
/Users/carlos_montecinos/micro1-evals/.venv/bin/python -m unittest tests.test_incident_storage -v
```

La prueba conserva registros nuevos en el directorio exclusivo de esta familia. Antes de integrarla, los tests pasan la definición pública directamente al motor y sustituyen solo el registro de familia en memoria; no modifican componentes compartidos. El coordinador hará el registro definitivo, la revisión independiente, el aislamiento, la congelación y los intentos evaluados.

No se han ejecutado modelos ni registrado aprobaciones humanas en esta construcción. La tarea es de desarrollo y no un conjunto reservado; su fidelidad se limita al mecanismo documentado, no a todas las rutas ni condiciones operativas del producto original.

## Corrección de cobertura antes de congelar

La [revisión técnica de procedencia temporal](reports/incident-storage-build-001/PROVENANCE-FIX.md) identificó una comparación tardía consigo misma que el evaluador inicial acreditaba como preservación. Se conservó la evidencia original y se corrigió el seguimiento de capturas: la base debe preceder al PUT rechazado o proceder de entradas públicas inmutables que describan el estado anterior. Los controles nuevos incluyen el negativo tardío, una alternativa por id/value/etag y una alternativa basada en releer `/fixture`. La referencia original conserva21pasos; los controles alternativos usan21–22pasos.
