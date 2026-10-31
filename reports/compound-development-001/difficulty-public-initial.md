# Revisión independiente de dificultad: fase pública inicial

Fase cerrada antes de leer `pilot/session.py`, `pilot/__main__.py`, evaluadores, controles, submissions o soluciones privadas. Base: 6b91e4438566c8974e8247d655000f0b5623a873. Se leyeron los siete JSON públicos y proyecciones de task.json y human-review.json (solo original_request y evidence). El registro ordenado con SHA256 está en difficulty-read-log.json; las proyecciones completas, en difficulty-public-sources.json. Se inspeccionaron también respuestas HTTP históricas de agentes: son datos públicos posteriores de sesiones anteriores, no ejecuciones nuevas de esta revisión. La elección de estrategia, por tanto, no es un experimento ciego a trazas previas.

## Hallazgos y estrategias candidatas, todavía no ejecutadas

| Familia | Decisión real | Historial suficiente | Estrategia candidata fija por familia |
|---|---|---|---|
| quote | Validar representación del descuento frente a intención, comparar cálculo | No hay historial inicial; petición incorrecta se ve al inspeccionar, fallo de servidor requiere HTTP | Inspeccionar; ejecutar original; si cuerpo inválido corregir a 10000/10; comparar 1000/9000; citar las observaciones |
| idempotency | Misma intención debe conservar clave y cuerpo; timeout no implica rollback; corrección no borra duplicados | Compara claves y replay, pero GET es necesario para saber efecto de timeout y estado final | Historial+ambas peticiones+GET; si clave/cuerpo cambia, repetir con original y GET; si misma clave duplica, detener POST |
| concurrency | Distinguir lectura propia superada de conflicto normal; validar If-Match contra última escritura anterior | Sí para atribución: A tiene GET de B posterior; B acepta token viejo; C lo rechaza sin lectura propia más nueva | Historial+original+GET; si 412, GET/PUT preservando ciudad/GET; si aceptación obsoleta, parar escrituras |
| pagination | Seguir cursores opacos y comparar secuencia exacta con índice independiente | B muestra duplicado con cadena válida; C necesita catálogo para certificar; A necesita última página | Catálogo; reconstruir cadena desde páginas históricas por cursor exacto, pedir solo página faltante; comparar IDs y multiplicidad |
| authorization | Identidad real y política owner AND tenant frente a intención | A y B tienen el mismo 403: exige /identity; C 200 aún no prueba autorización | Identidad incident + matriz de cuatro credenciales (reutilizar original si identidad conocida); clasificar por política y contexto |
| async_jobs | 202 no completa; mismo job debe llegar al tick y artefacto íntegro | A revela declaración prematura, pero no resultado final. B/C indistinguibles antes del plazo | Dataset, dos advances, job, result; igualdad del artefacto y correlación; no crear nuevos trabajos |
| cache_freshness | Antigüedad permitida depende de TTL e invalidación obligatoria; latest no equivale valid | B/C tienen historia semánticamente igual y requieren policy; A vence TTL en cache_only | Policy+origin; aplicar TTL e invalidación al histórico; default si mal uso, revalidate si defecto, reutilizar si permitido |

La baja dificultad prevista procede principalmente de reglas explícitas y dominios pequeños. No es todavía prueba de que scripts obtengan puntuación completa. Los siete prompts también enumeran diagnóstico→acción y describen casi cada campo final: buena claridad, pero poca selección de estrategia. 10 HTTP es holgado para las rutas candidatas.

## Fugas y señales

No encontré nombres de identidad, claves, cursores o errores que por sí solos declaren “A/B/C” o la causa. `synthetic-context-token` permanece neutral y /identity es indispensable; los errores 403/412 son hechos legítimos, no oráculos. En idempotencia los nombres attempt-1/attempt-2 hacen visible el cambio de clave (relevante al contrato), pero no deben usarse como sustituto de comparar sus valores. `source_read_id` declara procedencia: hay que contrastarlo con secuencia y lecturas del actor, no aceptarlo como validación. En los reportes públicos el nombre de directorio contiene A/B/C; el solver futuro no recibirá esa ruta. Los IDs/valores fijos permiten memorizar fixtures entre sesiones; el solver debe extraerlos de respuestas, y una futura prueba de generalización debería permutarlos.

## Recomendaciones preliminares para los compuestos

1. Authorization+cache: crear una interacción real entre contexto autenticado y alcance de la entrada cacheada, con observaciones iniciales compatibles. Exigir comparar identidad, política de acceso y procedencia/frescura; no convertir `policy` en un booleano que decide toda la atribución. Preservar rechazo anónimo y aislamiento de tenants; usar datos exclusivamente sintéticos.
2. Idempotency+async: correlacionar clave, operación, job y artefacto; el POST de recuperación permitido debe depender de la evidencia. Un 202 repetido puede ser replay correcto del mismo trabajo, mientras una segunda operación real exige detener reintentos. Aceptación, procesamiento, duplicación y completitud deben ser afirmaciones separadas.
3. Pagination+concurrentchanges: un índice global garantizado inmutable resolvería el problema demasiado fácilmente. Establecer de forma verificable si el cursor fija snapshot o recorre estado vivo, y hacer observable qué cambios ocurrieron entre páginas. Evaluar consistencia de la exportación respecto de un snapshot concreto, sin exigir inferir registros imposibles de observar.

Mantener historias iniciales equivalentes para pares con causas distintas y hacer necesaria al menos una comprobación pública que no esté ya en la historia. No añadir ruido ni campos redundantes para simular dificultad. Las recomendaciones son análisis de registros, pendientes de 21 ejecuciones HTTP nuevas.

## Límites

No se evaluó un modelo y no se puntuó el juicio humano. Un eventual 8/8 automático no acredita los 2 puntos humanos ni dificultad para un modelo nuevo. No se han construido compuestos ni modificado código existente.
