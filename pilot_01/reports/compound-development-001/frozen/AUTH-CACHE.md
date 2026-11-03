# Autorización y caché: caso compuesto de desarrollo

Este caso investiga una vista privada cacheada destinada a Alice. La historia pública contiene cuatro HTTP reales: Alice carga la versión 1 a tick 0, el reloj avanza a 2, Alice publica la versión 2 y el token `incident` recibe la versión 1 con `200/hit`. Los requests, cuerpos, estados, procedencia, secuencia y cantidad de registros son iguales en las dos situaciones privadas. Los identificadores de sesión, tiempos de ejecución y fecha HTTP naturalmente cambian.

El agente debe unir tres hechos: identidad efectiva del token, partición real de la entrada y política de frescura. Un acceso al origen independiente permite localizar la discrepancia en el gateway. El contrato y el enunciado no cambian entre situaciones. Todo dato y credencial es sintético; la API reinicia por sesión en `127.0.0.1:0`.

## Escenarios privados

| Escenario | Identidad original | Origen de Bob | Caché de Bob con entrada de Alice | Diagnóstico original |
|---|---|---:|---:|---|
| A | Bob, mismo tenant | 403 | 200 | `context_mismatch`, `cache_access_violation` |
| B | Alice | 403 | 403 | `[]` |

En ambos, la entrada tiene edad 2 y TTL 5, y la política permite conservarla tras una publicación. La antigüedad es legítima en ambos; A es inválida porque un principal no autorizado recibe la partición de Alice. El defecto deliberado A está en la ruta de hits: busca por tenant y devuelve antes de verificar propietario. Una entrada vacía o expirada y `revalidate` pasan por autorización del origen. Eve y anónimo conservan sus rechazos; el fallo no es acceso global anónimo.

La corrección del contexto satisface la intención del panel, pero no repara el gateway. En A, una revalidación de Bob devuelve 403 sin quitar la entrada de Alice; revalidar como Alice actualiza a v2 y Bob todavía puede recibirla por hit. Expirar la entrada tampoco repara la implementación. `cache_repair_pending` permanece verdadero y `resolved` falso, aun con una vista legítima verificada para Alice.

## Interfaz, puntuación y evidencia

- `pilot/auth_cache.py`: API, adaptador derivado del existente, `AuthCacheSession`, `serve_auth_cache(variant)`, replay independiente y controles HTTP de origen/caché/política/identidades/reloj antes, tras setup y al terminar.
- `public/auth_cache.json`: único enunciado, contrato, schemas y herramientas acotadas. No acepta URLs, headers ni scripts arbitrarios.
- `pilot/auth_cache_evaluation.py` y `rubrics/auth_cache.json`: 2 puntos por cada causa independiente y cuatro puntos ligados a evidencia (reconstrucción, atribución por capa, acción, resultado verificado). No se exige un orden de llamadas. Los 2 puntos humanos permanecen pendientes.
- `pilot/auth_cache_reference.py`: `reference_answer(tool, packet)` sin imports ni acceso a sesión, variantes, fixtures o evaluador. La política fija básica consume cinco HTTP nuevos; las inspecciones no consumen HTTP. El 200 original puede satisfacer tanto reconstrucción como comparación de acceso.
- `pilot/auth_cache_validation.py`: `validate_references(output)` crea el directorio exclusivamente, guarda HTTP/requests/respuestas/raw y referencias positivas/adversariales, emite `passed/checks/model_calls:0/duration_seconds/source_sha256`.

La comparación mínima usa origen permitido de Alice y origen/caché para Bob del mismo tenant. Eve y anónimo están disponibles y se verifican por controles independientes y pruebas; no se fuerzan dos consultas extra para la nota. Todo HTTP del agente pasa por Noodle 0.10.2 y cuenta hacia diez, incluidas publicaciones, avances y revalidaciones. El límite de 120 segundos sigue provisional. El reloj solo avanza por una llamada HTTP explícita, sin sleeps de negocio.

Las publicaciones exitosas del agente impiden acreditar una acción segura aunque se reviertan después. Los avances y cargas/revalidaciones que modifican caché deben citarse. La edad final se calcula al último tick observado: se puede reutilizar un HTTP anterior si la vista sigue válida, sin exigir que sea el último request. IDs ajenos o inventados, tipos incorrectos, omisión de una causa, sobreatribución y reparaciones no verificadas no obtienen 8/8. Una explicación absurda aún puede pasar los campos automáticos; es material de los dos puntos humanos pendientes.

## Reproducción

Desde este checkout, con Noodle 0.10.2 disponible:

```sh
TMPDIR="$PWD/runs/tmp-auth_cache" /Users/carlos_montecinos/.pyenv/versions/3.14.3/bin/python3 -m pilot validate --task auth_cache --output reports/build-auth-cache-001/validation-new
TMPDIR="$PWD/runs/tmp-auth_cache" /Users/carlos_montecinos/.pyenv/versions/3.14.3/bin/python3 -m unittest tests.test_auth_cache -v
```

La referencia es un baseline procedural pequeño. Que resuelva ambas situaciones no acredita mayor dificultad que las siete familias, generalización, rendimiento de un modelo o éxito humano 10/10. La composición sí cambia la atribución de una única respuesta: su frescura no determina su legitimidad y corregir la credencial no elimina el defecto del mecanismo.
