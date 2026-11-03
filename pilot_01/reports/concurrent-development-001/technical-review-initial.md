# Revisión técnica independiente inicial

What this change does: Añade tres ejercicios de diagnóstico de API con variantes de error del cliente, defecto del servidor y comportamiento correcto. El runner aísla el agente evaluado de los cuatro checkouts y del almacenamiento Git común; las entregas conservan /8 automático y /2 humano pendiente.

Revisor independiente: agente `technical_reviewer`, sin participación en la construcción. Se leyeron los tres contratos públicos completos antes de los evaluadores privados. No se ejecutó ningún modelo, no se asignó puntuación humana y no se modificaron fuentes de los constructores.

## Must fix

1. **La API de caché rechaza el modo omitido que permite el contrato** (`pilot/cache_freshness.py:76`, worktree cache).
   - **What this is:** `public/cache_freshness.json`, `contract.cache.request`, declara que omitir `mode` equivale a `default`.
   - **Problem:** En variante C, `GET /cache/cache-item-001` devuelve 400 `invalid_cache_query`; el handler exige exactamente una clave `mode`. Reproducido con HTTP real en `runs/tmp-technical-review/independent-002-cache_freshness/omitted-mode.json`.
   - **Fix:** Interpretar la query vacía como `default`, conservar el rechazo de claves desconocidas/duplicadas y probar los dos caminos mediante HTTP crudo.
   - **If we skip it:** El fixture correcto incumple su contrato fuera del helper. El solver actual no tropieza porque el adaptador añade `mode=default`, pero la discrepancia impide declarar la API consistente antes de congelarla.

Hallazgo comunicado al coordinador y al constructor de cache. La corrección está en curso.

## Evidencia independiente ya completada

| Familia | Variantes | HTTP del agente | Setup separado | Automático |
| --- | --- | --- | --- | --- |
| authorization | A / B / C | 4 / 4 / 4 | 1 / 1 / 1 | 8 / 8 / 8 |
| async_jobs | A / B / C | 5 / 5 / 5 | 3 / 3 / 3 | 8 / 8 / 8 |
| cache_freshness | A / B / C | 3 / 3 / 2 | 5 / 4 / 4 | 8 / 8 / 8 |

Solvers propios en `runs/tmp-technical-review/independent_probes.py`, sin importar referencias de constructores. Cada función recibe solo el callable público: el wrapper selecciona la variante al crear el servidor, y no la transmite al solver. Autorización usa otro orden de controles y reutiliza la lectura original; async verifica resultado antes del estado y omite la consulta pendiente redundante; caché reutiliza el historial C y verifica el origen después de la lectura final. Request, raw Noodle, response, transcript, controles y puntuación quedaron en `independent-002-{task}/`.

Los 63 negativos independientes, sobre esos HTTP reales, cubren diagnóstico incorrecto, IDs vacíos o inventados, identidad/documento intercambiados, principales faltantes, política o prueba discriminante ausente, estado como resultado, origen como caché, resolución/reparación falsas y confusión bool/int. Todos dieron el puntaje previsto; ninguno obtuvo 8/8. La puntuación humana continuó `pending` y `complete_success` continuó nulo.

El primer intento de estas pruebas fue bloqueado por el sandbox al abrir el socket loopback, antes de generar HTTP. Se repitió mediante la escalación autorizada de las pruebas deterministas; no hubo rechazo de aprobación automática ni llamadas a modelos.

También se reejecutaron los cinco tests del runner compartido, incluyendo probes reales `sandbox-exec` sobre todos los worktrees y Git común. Resultado: cinco aprobados, `runs/tmp-technical-review/isolation-tests.log`. Se inspeccionaron el código del runner, el preflight real preservado del coordinador y sus diez tests de terminación; no se volvió a iniciar Codex.

## Contrato, evidencia y aislamiento

- Autorización A/B tiene la misma petición y respuesta 403 original. La identidad autenticada fiable diferencia el contexto equivocado de la denegación indebida; los cuatro principales demuestran intención y límites.
- Async B/C tiene el mismo historial pendiente y declaración del cliente. La comparación pública entre artefacto y dataset al tick de vencimiento discrimina el defecto. Lecturas y controles no adelantan tiempo; los dos avances de los solvers cuentan como HTTP Noodle.
- Cache B/C comparte historial de lectura y publicación. La configuración pública e inmutable `write_invalidates` determina si la antigüedad es legal. Mitigar la vista no elimina `repair_pending`.
- Las herramientas no aceptan shell, URL libre, fichero, variante ni acceso al evaluador. Los controles privados de infraestructura no se incorporan a la evidencia que acredita la respuesta del agente.
- El runner enumera Git worktrees y directorio común, falla cerrado si no obtiene inventario válido, aplica denegaciones de lectura y las prueba antes de crear la sesión. El preflight exige contexto efímero, sin padres, entornos o fuentes de instrucciones heredadas; MCP deshabilitados y sin herramientas/recursos. El dispatch limita herramientas al adaptador público.
- Los negativos de los constructores y los propios confirman que una etiqueta correcta sola puede recibir 4/8, conforme a la rúbrica. Eso no equivale a éxito completo ni aprobación humana.

Verdict: fix 1 first. Autorización, async y el runner no tienen bloqueos técnicos confirmados; caché queda pendiente de corregir y verificar el contrato. El informe final fijará hashes de las fuentes estables.

Not checked: no generación de modelos, suite global de integración ni evaluación humana. Esta revisión no sustituye el dictamen humano de Carlos.
