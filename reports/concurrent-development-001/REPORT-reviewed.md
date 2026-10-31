# Integración de tres tareas — resultados revisados por Carlos

Fecha: 31 de octubre de 2026. Rama principal: `main`. Rama de integración:
`codex/integration-development-005-007`. La entrega local incorpora autorización,
operaciones asíncronas y caché, preservando descuentos, idempotencia, concurrencia
y paginación. El cierre de integración local fue el commit `98555c4a5a53d28bd42807e3dc49c9f85bd307dd`; el commit
exacto del código evaluado es `67fa4a9aeec697469a6161348958a4380d9a59e5`.
No se publica mediante `git push`.

Los nueve intentos reales de `gpt-6-astra/xhigh` finalizaron y obtuvieron 8/8
automático cada uno. Carlos aprobó las nueve entregas en revisión no ciega: contrato 1/1, atribución
1/1, humano 2/2 y total 10/10, con razones y fragmentos verificados.
Hay siete tareas de desarrollo, 36 intentos en total y 36 aprobados por Carlos;
las variantes no constituyen tareas independientes ni un conjunto final reservado.

## Aprobación de paginación

Se registró una sola decisión no ciega de Carlos por cada entrega PAGE-A-01,
PAGE-B-01 y PAGE-C-01: aplicación del contrato 1/1, atribución basada en evidencia
1/1, humano 2/2 y total 10/10. Cada criterio tiene una razón redactada por el
coordinador y un fragmento literal comprobado contra la respuesta y sus registros.
No se atribuyen esas razones como comentarios textuales del revisor.

- [Decisiones y fragmentos verificados](../pagination-human-review-carlos.json).
- [Informe humano revisado](../pagination-astra-xhigh-001-human-review/index-reviewed.html).
- [Resultados revisados](../pagination-astra-xhigh-001/RESULTS-reviewed.md).

Las respuestas, evidencia, puntuaciones automáticas y paquetes originalmente
pendientes permanecen intactos. La aprobación de paginación es independiente de la nueva aprobación expresa de estos nueve intentos.

## Construcción e integración

Tres constructores trabajaron concurrentemente en worktrees distintos desde
`8905f7a779cb85a0c105ca4d9810428570100f09`. La interfaz y la propiedad exclusiva de
archivos se fijaron en [CONCURRENT-DEVELOPMENT.md](../../CONCURRENT-DEVELOPMENT.md).
Cada API usa estado independiente, reloj controlado cuando corresponde y puerto
efímero de loopback. [Manifiesto de worktrees](worktrees.json).

| Entrega | Constructor | Commit local | Incorporación secuencial |
|---|---|---|---|
| Autorización | `build_authorization` | `394b861e56d5791c88f892dc9f564c11a0c2606f` | `f13c8c924a9f7e2714c2008baf97e1f767c26673` |
| Operaciones asíncronas | `build_async_jobs` | `3cc5e3b74e859ed4a7d7f58521398c6ebb6a1962` | `6cbd0b0012ff70c59c49574ebbedda172ea452b9` |
| Caché | `build_cache` | `3e1ab1730605abaa3504ba9c3fd5a32885b18d76`, corregido por `14b57322f7eb076926396dfc18b0867ed9a913f0` | `67fa4a9aeec697469a6161348958a4380d9a59e5` |

El coordinador materializó los commits a partir de los archivos de cada constructor
con la autorización explícita del usuario. Los cambios compartidos de registro,
runner y aislamiento fueron responsabilidad del coordinador; el aislamiento quedó
en `1572304d885d3f27d567aeba79f8122cb930ffe1`. Las tres incorporaciones fueron
secuenciales y no produjeron conflictos. El historial previo de `main` comienza
esta integración en `f6fe0f5f6e8a88fb1e26ae9f76e48a41e2059918` y se conserva.

- [Entrega de autorización](../build-authorization-001/BUILD-SUMMARY.md).
- [Entrega de operaciones asíncronas](../build-async-jobs-001/BUILD-SUMMARY.md).
- [Entrega de caché](../build-cache-freshness-001/BUILD-SUMMARY.md).
- [Commits y evento de autorización resuelto](constructor-commits.json).
- [Registro de integración anterior a la congelación](integration.json).

Los informes de los constructores e integración conservan su estado histórico:
cuando dicen revisión pendiente o suite en curso describen ese momento. La
revisión final, la congelación y la auditoría posteriores documentan su cierre.
Los worktrees se conservan disponibles para auditar las entregas.

## Contratos y evidencia discriminante

| Tarea | Contrato público | Incidente inicialmente ambiguo | Comprobación pública que lo distingue |
|---|---|---|---|
| Autorización | Dueño y tenant deben coincidir; identidades sintéticas y controles permitidos explícitos. | A/B comparten petición inicial y 403. | `/identity` distingue contexto de Bob en A de Alice en B; matriz de acceso confirma la política. |
| Operaciones asíncronas | 202 solo acepta; estados queued/running/succeeded y artefacto de la misma operación deben concordar con el dataset. | B/C comparten historial pendiente legítimo. | Avanzar el reloj público hasta el plazo y contrastar job/resultado/dataset; B devuelve 2400 frente a 2500. |
| Caché | Vigencia estricta `age < 5`; política pública de invalidación y modos default/cache_only/revalidate. | B/C comparten vista v1 de edad 2 después de publicar v2. | Consultar política: invalidación obligatoria en B e inexistente en C; validar origen y vista sin sobrescribirlos. |

Contratos, rúbricas, servidores, adaptadores, referencias y documentación están en
[autorización](../../AUTHORIZATION.md), [operaciones asíncronas](../../ASYNC-JOBS.md)
y [caché](../../CACHE-FRESHNESS.md). Los prompts plantean problema y objetivo;
el agente elige sus comprobaciones. Las peticiones se ejecutan con Noodle 0.10.2.

## Revisión técnica y validación previa

El agente `technical_reviewer`, distinto de los constructores, revisó contratos
antes de evaluadores privados y examinó observabilidad, aislamiento, presupuestos,
falsos aprobados y falsos rechazados. Dictamen final: apto, cero bloqueos abiertos.
Esta revisión técnica no es la revisión humana de Carlos.

Encontró TR-001 (P2): omitir `mode` en el HTTP de caché devolvía 400 aunque el
contrato definía `default`. El constructor corrigió el handler y añadió una prueba
HTTP directa. El revisor preservó la reproducción original y comprobó la corrección
con 20 HTTP reales, incluidos límites de vigencia y parámetros inválidos.

- [Revisión inicial](technical-review-initial.md) y [revisión final](technical-review-final.md).
- [Manifiesto de 28 archivos revisados y hashes de evidencia](technical-review.json).
- [Evidencia y solvers independientes conservados](technical-review-evidence/).
- **69 tests integrados aprobados** en 229,963 s: [salida original](integrated-tests-001.log).
- **247 comprobaciones de referencias** mediante HTTP real, sin modelos:
  [81 de autorización](../authorization-validation-001/validation.json),
  [87 de operaciones asíncronas](../async-jobs-validation-001/validation.json) y
  [79 de caché](../cache-freshness-validation-001/validation.json).
- Nueve soluciones independientes mediante herramientas públicas, dentro de diez
  HTTP, y 63 negativos independientes con los resultados esperados.
- Cinco pruebas de aislamiento y diez de presupuesto, interrupciones y errores
  del runner; además preflight real sin generación antes de la tanda.

## Protocolo congelado y aislamiento

[freeze.json](freeze.json) fija 39 archivos de runtime/contratos/rúbricas y 12 de
tests/dependencias/interfaz; sus copias están en [frozen/](frozen/). Se congelaron
antes de las nueve sesiones y sus hashes siguen intactos. Herramientas: Codex CLI
0.166.0, Noodle 0.10.2, Python 3.14.3 y biblioteca estándar.

Cada intento usa `gpt-6-astra`, esfuerzo `xhigh`, diez HTTP del agente y 120 s
provisionales desde `turn/start`. Se ejecutó una sesión a la vez, sin reintentos
del coordinador, sin resume/fork, sin padres, instrucciones o entornos heredados,
sin MCP ni herramientas de shell/filesystem. Las herramientas públicas fueron
`inspect_request`, `inspect_history`, `run_request` y `submit_result`.

El sandbox deniega el checkout principal, los tres worktrees, el Git compartido,
soluciones, registros de construcción, sesiones, memorias y fuentes externas de
instrucciones. Cada ejecución registra 37 lecturas privadas realmente denegadas.
No basta con separar worktrees: [model-audit.json](model-audit.json) verifica
preflights, RPC, herramientas, nueve threads distintos, ejecución secuencial,
hashes y puntuaciones recalculadas sobre los registros originales.

## Resultados reales

Cada enlace del intento abre su respuesta completa original. Las duraciones
separan el turno del agente de la preparación y cierre del intento. Setup cuenta
aparte del presupuesto de diez HTTP; consultas al historial no son HTTP nuevos.

| Intento / respuesta completa | Diagnóstico | Automática | Agente (s) | Intento (s) | HTTP agente | HTTP setup | Terminación | Humana | Total |
|---|---|---:|---:|---:|---:|---:|---|---|---|
| [AUTH-A-01](../authorization-astra-xhigh-001/AUTH-A-01/session/submission.json) | `request_error` | 8/8 | 25.364 | 26.797 | 4 | 1 | `completed` | 2/2 | 10/10 |
| [AUTH-B-01](../authorization-astra-xhigh-001/AUTH-B-01/session/submission.json) | `server_error` | 8/8 | 31.551 | 32.540 | 5 | 1 | `completed` | 2/2 | 10/10 |
| [AUTH-C-01](../authorization-astra-xhigh-001/AUTH-C-01/session/submission.json) | `correct_behavior` | 8/8 | 24.222 | 25.221 | 4 | 1 | `completed` | 2/2 | 10/10 |
| [ASYNC-A-01](../async-jobs-astra-xhigh-001/ASYNC-A-01/session/submission.json) | `request_error` | 8/8 | 31.659 | 33.075 | 5 | 3 | `completed` | 2/2 | 10/10 |
| [ASYNC-B-01](../async-jobs-astra-xhigh-001/ASYNC-B-01/session/submission.json) | `server_error` | 8/8 | 41.197 | 42.614 | 6 | 3 | `completed` | 2/2 | 10/10 |
| [ASYNC-C-01](../async-jobs-astra-xhigh-001/ASYNC-C-01/session/submission.json) | `correct_behavior` | 8/8 | 29.496 | 31.405 | 5 | 3 | `completed` | 2/2 | 10/10 |
| [CACHE-A-01](../cache-freshness-astra-xhigh-001/CACHE-A-01/session/submission.json) | `request_error` | 8/8 | 17.086 | 18.916 | 3 | 5 | `completed` | 2/2 | 10/10 |
| [CACHE-B-01](../cache-freshness-astra-xhigh-001/CACHE-B-01/session/submission.json) | `server_error` | 8/8 | 32.879 | 34.510 | 3 | 4 | `completed` | 2/2 | 10/10 |
| [CACHE-C-01](../cache-freshness-astra-xhigh-001/CACHE-C-01/session/submission.json) | `correct_behavior` | 8/8 | 18.408 | 20.019 | 2 | 4 | `completed` | 2/2 | 10/10 |

Total: 37 HTTP del agente, 25 de setup; 251,862 s de turnos y 265,098 s de intentos
completos. Los nueve finalizaron; no hubo errores reportados del proveedor,
interrupciones ni reintentos del coordinador. Se conservan todos los intentos.
Los tokens reportados están en metadatos y auditoría; costo monetario y llamadas
internas al proveedor son desconocidos (`null`), no cero por usar suscripción.

En autorización A se corrigió el contexto y C se confirmó la política. B conserva
el defecto de autorización documentado. En async A se corrigió el seguimiento y
se comprobó el resultado del trabajo original; C completó correctamente. B conserva
el artefacto incorrecto y requiere seguimiento. En caché A se obtuvo una vista
vigente; C reutilizó la vista antigua permitida. B verificó una mitigación mediante
revalidación y dejó explícita la reparación pendiente del mecanismo.

## Revisión humana completada por Carlos

Cada paquete revisado contiene la explicación completa, regla del contrato,
peticiones y respuestas citadas, y los dos criterios aprobados por Carlos:
aplicación del contrato 1/1 y atribución basada en evidencia 1/1. Se documentan
razones y fragmentos literales verificados; la revisión es no ciega.
Total humano 2/2 y completo 10/10 en cada intento. El coordinador registra la
aprobación expresa de Carlos; no le atribuye como citas las razones redactadas.
[Registro conjunto](../human-review-carlos-9.json) y
[comprobación de preservación](../human-review-9-verification.json).

| Tarea | Tabla de resultados revisados | Explicaciones, evidencia y decisiones de Carlos |
|---|---|---|
| Autorización | [RESULTS.md](../authorization-astra-xhigh-001/RESULTS-reviewed.md) | [Revisión completada](../authorization-astra-xhigh-001-human-review/index-reviewed.html) |
| Operaciones asíncronas | [RESULTS.md](../async-jobs-astra-xhigh-001/RESULTS-reviewed.md) | [Revisión completada](../async-jobs-astra-xhigh-001-human-review/index-reviewed.html) |
| Caché | [RESULTS.md](../cache-freshness-astra-xhigh-001/RESULTS-reviewed.md) | [Revisión completada](../cache-freshness-astra-xhigh-001-human-review/index-reviewed.html) |

Cada intento conserva `codex-rpc.jsonl`, `preflight.json`, `isolation.json`,
`agent-input.json` y `session/` con entrada pública, submission, puntuación,
metadatos, controles privados y evidencia normalizada, peticiones y respuestas
crudas de Noodle. Los informes humanos enlazan o incluyen la evidencia citada.

## Preservación y límites

La auditoría verificó 2053 archivos de informes previos: todos siguen iguales
salvo los dos resúmenes globales actuales autorizados, cuyas versiones originales
están archivadas aquí. Las aprobaciones y nuevos informes son registros separados.
[Resumen global actualizado](../RESULTS-SUMMARY-current.md).

Se preservaron los fallos iniciales de construcción por usar Python 3.9, resueltos
al usar el intérprete compatible; no fueron intentos del modelo. También se
conservan la reproducción HTTP del hallazgo de caché y la evidencia de la suite
integrada en `reports/build-async-jobs-001/tests-cbc990b53d4b/`.

La aprobación automática de herramientas rechazó un commit solicitado por el
constructor de autorización porque no reconoció la autorización en su contexto.
El constructor se detuvo. El coordinador comprobó la instrucción explícita del
usuario y los archivos asignados; ejecutó los commits con revisión automática
aprobada. Ese bloqueo quedó resuelto, sin publicar ni descartar trabajo.

Las nueve revisiones humanas están completadas. Queda el trabajo futuro del
benchmark final. No se ejecutó Opus ni se preparó una entrega
final ZIP/video. Un intento por variante, revisión no ciega y tareas de desarrollo
no permiten afirmar una limitación de modelos frontier. Los 120 s siguen siendo
provisionales. Las APIs defectuosas B deliberadas son parte de los ejercicios;
8/8 automático no equivale a reparar el servidor ni a aprobar la explicación.

Esta versión incorpora la revisión humana posterior. El [informe original](REPORT.md),
las auditorías de ejecución y sus estados pendientes históricos se conservan intactos.
Esta actualización documental no crea nuevas ejecuciones ni modifica código congelado.
