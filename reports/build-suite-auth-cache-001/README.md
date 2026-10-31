# Suite de autorización y caché — entrega del constructor

Capacidad nueva `suite_generation`; no modifica las rúbricas ni resultados de regresiones anteriores. Ninguna ejecución de modelo ni decisión humana realizada por este constructor.

## Contrato y entorno

El agente explora siempre una implementación correcta y recibe el contrato de `public/suite_auth_cache.json`. Dos documentos pertenecen a un mismo propietario; un segundo principal conocido no tiene permisos. `/fixture` aporta credenciales sintéticas, IDs, contenidos, versiones y TTL. Las rutas permiten leer origen/caché, escribir origen y avanzar un reloj lógico. El primer conjunto usa TTL 2; el segundo TTL 3, con todos los IDs, tokens, contenidos y versiones cambiados. Cada `serve_case` crea estado independiente y puerto local aleatorio. `/_health` es exclusivamente un control del coordinador, no una ruta pública.

La política autoriza en cada acceso, conserva identidad del documento y usa `0 <= age < TTL`. Escribir no invalida la caché: una versión anterior dentro del TTL es legítima. En el límite `age == TTL` la lectura debe refrescarla. Esto permite distinguir un falso positivo por exigir siempre el último valor de una detección real.

## Defectos privados y atribución prefijada

| Implementación privada | Incumplimiento observable | Assertion pertinente |
|---|---|---|
| principal_partition | Un principal conocido sin permisos recibe un documento cacheado con HTTP 200 | status o body.error.code en esa respuesta; witness exige token ajeno y recurso existente |
| resource_partition | La respuesta de caché pertenece a otro document_id | body.document o un campo documental realmente distinto del recurso solicitado |
| expiry_boundary | Se sirve hit con age_ticks >= max_age_ticks | cache_status, age_ticks, cached_at o campo documental distinto del origen vigente |

Cada candidato requiere petición/respuesta HTTP real y assertion fallida. El motor compartido exige además que esa misma assertion haya pasado en el control correcto del mismo dataset. Estados inválidos, errores de preparación/transporte y campos no afectados no acreditan detección. Un test de HTTP real comprueba que una assertion status=599 no se atribuye al defecto de identidad.

## Referencia pública

`pilot/suite_auth_cache_reference.py::reference_plan()` usa trece peticiones y un máximo de ocho capturas en un paso. Solo usa las rutas y datos públicos, referencias a respuestas anteriores y operators documentados. No contiene IDs, tokens de fixture concretos, nombres de defectos, código del servidor ni estado exploratorio. La colección valida separación de recursos, denegaciones tanto de origen como caché/escritura, persistencia tras denegación, escritura autorizada, copia anterior legítima dentro del TTL, expiración exacta y hit de la nueva copia.

El presupuesto propuesto por el coordinador (20 HTTP/360s de exploración, 24 pasos/180s por replay) admite la referencia: 13 HTTP por entorno, 104 HTTP de colección en ocho entornos y aproximadamente 11,68s totales para sus ocho replays. Los 16 HTTP privados de salud se contabilizan aparte.

## Comprobaciones realizadas

Tres tests mediante HTTP real pasaron en 5,251s. La validación adicional con Noodle 0.10.2 ejecutó referencia y cinco negativos en los ocho entornos cada uno, sin modelos. Se conserva cada colección compilada, JSON de entrega, salida original de Noodle, capturas, tests, journal HTTP, controles, análisis y checkpoints.

| Colección | Correctas aprobadas | Defectos detectados /3 | Falsos positivos | Éxito completo |
|---|---|---:|---:|---|
| reference | Sí | 3 | 0 | Sí |
| status_only | Sí | 1 | 0 | No |
| always_false | No | 0 | 2 | No |
| without_edges | Sí | 0 | 0 | No |
| without_expiry | Sí | 2 | 0 | No |
| always_latest | No | 3 | 2 | No |

[Resultados estructurados](noodle-validation-001/validation.json), [resumen y hashes](builder-summary.json), [log de tests HTTP](http-tests-001.log) y [log de Noodle](noodle-validation-001.log). Las ejecuciones HTTP unitarias se conservan en `http-tests/`.

## Relevancia y límites

Los fallos representan una caché compartida cuyo key omite contexto de usuario, colisiones entre recursos y un límite de expiración mal comparado. Son incidentes plausibles de gateways/BFF y se detectan por señales que un cliente autorizado puede observar. La simulación elimina proveedores de identidad reales, latencia, reloj de pared y concurrencia: mide diseño de colecciones frente a este contrato pequeño, no seguridad de producción.

La revisión independiente y la congelación global corresponden al coordinador. El archivo compartido suite_core.py fue copiado por él para validar y no es propiedad de este constructor. No se modificaron archivos compartidos ni históricos.

## Integration correction: JSON integer representations

The public JSON Schema already accepts integral numbers such as `2.0`. The HTTP clock previously rejected that representation because it required Python `int`. The clock now accepts finite, mathematically integral `int`/`float` values within 1–10 and normalizes the increment to `int`. Public inputs and semantic rules are unchanged.

`clock-integration-tests-001.log` records four passing tests (10.962 seconds). The new HTTP control runs all eight fixtures, accepts `2.0`, and rejects 13 invalid values per fixture while verifying unchanged clock, documents and warmed cache. Full request/response journals are under `clock-validation/`; `clock-integration-fix-001.json` records changed-source hashes. Earlier Noodle validation and provenance remain intact. This correction has no model calls; the coordinator will perform integration validation and the final freeze.
