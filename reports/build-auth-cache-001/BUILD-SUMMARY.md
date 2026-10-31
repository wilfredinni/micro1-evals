# Construcción auth_cache — entrega del constructor

Implementado en el worktree exclusivo `eval-auth-cache/micro1-evals`, rama asignada `codex/build-auth-cache`, base `b2b7241595525bf418e1b5480a17d47ad8c11069`. Solo se añadieron archivos de propiedad auth_cache; no se editaron compartidos. Sin staging, commits, merges, pushes ni llamadas a modelos.

## Resultado verificable

La validación final [`validation-003/validation.json`](validation-003/validation.json) pasa **72/72 comprobaciones**, con 84 raw de Noodle en ocho sesiones HTTP aisladas. Incluye cuatro referencias positivas, escenarios de expiración/recuperación y publicaciones inseguras, además de submissions adversariales puntuadas sobre evidencia real. Los controles HTTP se ejecutan antes, tras setup y después; replay independiente verifica cada respuesta y el estado final.

| Privada | Ruta pública | HTTP agente | Setup HTTP | Automático | Solver s |
|---|---|---:|---:|---:|---:|
| A | reuse | 5 | 4 | 8/8 | 0.977 |
| A | revalidate | 8 | 4 | 8/8 | 1.507 |
| B | reuse | 5 | 4 | 8/8 | 0.941 |
| B | revalidate | 8 | 4 | 8/8 | 1.517 |

Las siete pruebas de [`tests/test_auth_cache.py`](../../tests/test_auth_cache.py) pasan en **44.713 segundos**; [`tests-002.log`](tests-002.log). La validación final tarda 21.969 segundos incluyendo ocho servidores, setup, controles y negativos; el tiempo de solver por referencia se mide aparte y queda muy por debajo del candidato provisional de 120 segundos. Python 3.14.3 absoluto y Noodle 0.10.2. TMPDIR usado: `runs/tmp-auth_cache` del worktree.

Los dos puntos humanos siguen **pending** en todas las referencias y `complete_success` es null con 8/8. No se evaluó ningún modelo ni se atribuyeron puntos humanos.

## Composición y realismo

La revisión independiente de dificultad se leyó antes de diseñar. Sus hallazgos centrales fueron: 21/21 rutas fijas habían resuelto siete familias con 1–5 HTTP; sumar dos procedimientos no acredita una interacción nueva; diferencias de longitud del historial pueden dar pistas; comparar solo versión o solo status confunde causas.

Aquí una única respuesta `200/hit`, versión 1 y edad 2, tiene explicaciones incompatibles. La historia completa de cuatro HTTP es semánticamente idéntica A/B. En ambas, la publicación de v2 no invalida una entrada de TTL5 según política y v1 está temporalmente permitida. En A el token autentica Bob y recibe la partición de Alice; en B autentica Alice y el mismo dato es legítimo. `/identity` no aparece en la historia y es discriminante público. La procedencia se compara con la identidad, no se ofrece como etiqueta de fallo.

La implementación defectuosa reproduce un gateway que busca una entrada por tenant y devuelve antes del control de propietario. El origen independiente deniega Bob. El mismo request de revalidación deniega Bob en ambas situaciones, por lo que no sirve como prueba de protección de los hits. Revalidar Alice a v2 y repetir Bob produce 200 en A; el defecto de aislamiento sobrevive a la mitigación. No hay estado compartido, servidores fijos, cambios por tiempo real ni acceso a datos reales.

La acción depende de ambos hechos. A exige conservar `context_mismatch` y `cache_access_violation`, verificar una vista legítima de Alice y mantener `cache_repair_pending=true`/`resolved=false`. B usa `diagnosis=[]` y permite aceptar v1 sin refrescar. Cada causa vale dos puntos independientes: omitir una nunca obtiene atribución completa. La frescura permitida y la exposición se presentan como hechos separados.

## Decisiones de contrato y evaluación

- Un solo recurso privado, tres identidades nombradas, token original opaco y anónimo. Todos son sintéticos y autorizados para probar. Publicación, avances y tres modos de lectura existen en el allowlist; cada HTTP de agente pasa por Noodle y cuenta hacia diez.
- La mínima evidencia por capa es propietario en origen y no propietario del mismo tenant en origen/caché. Eve y anónimo se comprueban en controles/pruebas, pero no se exigen dos HTTP artificiales para la nota.
- La evidencia de hit debe usar `default`/`cache_only` con entrada almacenada y, para default, dentro del TTL. Ni revalidación denegada ni default tras expirar establecen protección de un hit. Hay negativos y una ruta alternativa de diez HTTP que verifican esto.
- El solver [`auth_cache_reference.py`](../../pilot/auth_cache_reference.py) recibe exclusivamente `(tool, packet)`, no importa ningún módulo y obtiene identidades/configuración del paquete y HTTP públicos. SHA256: `46bf794eab6e6b296ab1d1ee33b3654014ab896f58be35489d5b94ad9d0e08fc`.
- Se permiten aliases equivalentes tras resolver la identidad, modos válidos, órdenes alternativos y reutilización de un mismo HTTP entre criterios. La edad de una vista anterior se calcula al tick final; avanzar sin refrescar una vista expirada no es recuperación.
- Los IDs inventados/ajenos, tipos erróneos, listas de causas incompletas, sobreatribución, versión booleana, claims de repair sin prueba, 200 no autorizado usado como recuperación y sobrescritura de origen impiden 8/8. Publicar y luego restaurar tampoco preserva el origen; no hay operación que repare código del servidor.
- Los cuatro puntos de evidencia se pierden con IDs ajenos; acertar las dos etiquetas sin evidencia deja como máximo 4/8. La explicación se revisa humanamente: hay un adversarial de prosa absurda con 8 automático/pending humano que documenta ese límite.

## Intentos conservados y decisiones posteriores

1. [`smoke-001`](smoke-001): ambas referencias básicas 8/8, cinco HTTP.
2. [`validation-001`](validation-001) y su [log](validation-001.log): todos los resultados y negativos previstos pasaron; el agregado falló porque mi comparación de historias incluía el header HTTP `Date` entre sesiones distintas. Se conservaron raw y resultado fallido, sin modificar retroactivamente registros.
3. [`validation-002`](validation-002): comparación semántica corregida, omitiendo únicamente Date del header y los IDs/tiempos externos. Pasó. Los requests, cuerpos, status, actor y resto de headers coinciden.
4. Revisión propia endureció la atribución contra un 403 de revalidación/entrada expirada usado como prueba de protección de hits. Se añadió la prueba específica y su negativo persistente, conservando también el primer [log de seis tests](tests-001.log).
5. [`validation-003`](validation-003) y [`tests-002.log`](tests-002.log): validación y pruebas finales. Todos los intentos permanecen bajo este directorio.

## Entrega y límites

Entradas compartidas ya estaban registradas por el coordinador; no se solicitaron ni realizaron cambios a ellas. `AuthCacheSession`, `serve_auth_cache(variant)` y `validate_references(output)` cumplen las firmas acordadas. Se verificó la entrada CLI `python -m pilot validate --task auth_cache` y la superficie dinámica del runner sin iniciar un modelo.

Hashes de código, contrato, pruebas y documentación: [`source-hashes.json`](source-hashes.json). Manifiesto de toda evidencia conservada: [`evidence-manifest.json`](evidence-manifest.json). El manifiesto excluye solo su propio archivo.

Se omitieron nuevas dependencias, abstracciones compartidas, opciones de configuración y simulaciones de red no requeridas. No se corrió la suite global ni revisión independiente/modelos: quedan al coordinador. Esta composición sigue teniendo un baseline pequeño y determinista; no demuestra generalización ni mayor dificultad estadística respecto a las familias originales. 8/8 automático no es 10/10 humano.
