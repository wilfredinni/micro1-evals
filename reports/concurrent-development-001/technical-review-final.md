# Revisión técnica independiente final

What this change does: Las tres tareas permiten diagnosticar un incidente de API y respaldar la acción con HTTP observado, dentro de diez solicitudes nuevas. Los evaluadores separan los ocho puntos automáticos de los dos puntos humanos pendientes, y el runner protege la construcción privada de los agentes evaluados.

**Dictamen técnico: apto para ejecutar modelos sobre las fuentes revisadas.** No quedan bloqueos abiertos. El coordinador debe integrar los hashes revisados —incluida la corrección de caché—, completar su suite global y conservar el preflight aislado de cada ejecución. Este dictamen no concede aprobación humana ni puntos de Carlos.

Se leyeron los contratos públicos antes de las fuentes privadas. La revisión cubrió contratos y schemas, handlers, adaptadores, evaluadores, referencias, negativos, tests y controles HTTP de las tres familias; también el runner compartido y sus pruebas de aislamiento y terminación. No hubo llamadas a modelos ni cambios del revisor en las fuentes evaluadas.

## Hallazgo cerrado

**TR-001, P2 — modo omitido en caché.** El contrato permitía omitir `mode`, pero el handler rechazaba `GET /cache/cache-item-001` con 400. El constructor cambió el handler para usar `default` cuando no hay query y conservó el rechazo de parámetros desconocidos, duplicados o inválidos. La prueba HTTP del constructor reproduce el 400 antes de corregirlo; sus ocho tests y 79 referencias posteriores pasan.

El revisor repitió 20 HTTP reales sobre dos servidores C independientes. Las rutas con modo omitido y explícito coinciden con caché vacía, hit de edad 4 después de publicar y miss de edad 5; cuatro queries inválidas siguen devolviendo 400. Evidencia original: `technical-review-evidence/independent-002-cache_freshness/omitted-mode.json`. Retest: `technical-review-evidence/cache-mode-recheck.json`.

Hash del handler corregido: `af9979876b967877fc624c398be2fc2dda9f51fe6575969bfc53d856a6e6d5b2`. Hash del test corregido: `c86cc895da9d77d5a8910ae2a8bbb4237c55bcef4157311baa4589146934f04a`.

## Verificación independiente

| Tarea | A: cliente incorrecto | B: servidor defectuoso | C: comportamiento correcto |
| --- | --- | --- | --- |
| authorization | 8/8, 4 HTTP | 8/8, 4 HTTP | 8/8, 4 HTTP |
| async_jobs | 8/8, 5 HTTP | 8/8, 5 HTTP | 8/8, 5 HTTP |
| cache_freshness | 8/8, 3 HTTP | 8/8, 3 HTTP | 8/8, 2 HTTP |

Los solvers propios solo reciben un callable público y no importan referencias de constructores. El wrapper privado crea la sesión/variante, sin transmitírsela al solver. Se ensayaron recorridos distintos: controles de autorización en otro orden y reutilización del original; resultado async antes del último estado, sin consulta pendiente redundante; origen de caché consultado después de la vista final y reutilización del historial válido C. El setup se contó aparte: uno, tres y cinco/cuatro/cuatro HTTP respectivamente. Noodle conserva request, raw output, response e IDs de sesión.

Los 63 negativos propios dieron el resultado esperado y ninguno alcanzó 8/8: identidad y documento intercambiados, principales ausentes, política no citada, estado usado como resultado, origen usado como caché, resolución o reparación inventadas, evidencia vacía/inventada y bool/int incorrectos. Se revisaron además los negativos y controles reales de los constructores: 81 referencias de autorización, 87 de async y 79 de caché, incluyendo duplicación de trabajos, cambio inseguro de usuario, sobreescritura del origen, acuses sin efecto y evidencia de otras sesiones.

La puntuación humana de todas las comprobaciones permaneció `pending`; `complete_success` permaneció nulo. Una etiqueta correcta sin evidencia puede sumar 4/8 conforme a la rúbrica existente. La prosa requiere juicio humano incluso cuando los campos verificables suman 8/8.

## Observabilidad y límites

- Autorización A/B comparte petición y 403 original. `/identity` fiable distingue contexto equivocado de política incumplida. La intención y los cuatro casos de acceso se pueden probar sin ampliar permisos.
- Async B/C comparte historial pendiente y declaración del cliente. Al alcanzar el tick público de vencimiento, el artefacto de la misma operación se compara con el dataset público. Las consultas no adelantan el reloj; los avances pasan por Noodle y consumen presupuesto.
- Caché B/C comparte historial. La política pública e inmutable distingue antigüedad permitida de invalidación obligatoria incumplida. Una vista mitigada puede ser válida y mantener reparación del mecanismo pendiente.
- Los hechos exigidos están disponibles mediante las herramientas públicas. Los prompts plantean problema y objetivo; los contratos explicitan semántica, acciones y evidencia. Los recorridos independientes confirman que no hay una única receta escondida.
- Los evaluadores vinculan citas a la sesión y a peticiones reales. Los controles privados de infraestructura no aportan por sí solos evidencia de recuperación a la respuesta del agente. Los defects deliberados B se puntúan como tales, sin reclasificarlos como infraestructura.

## Aislamiento

Se reejecutaron los cinco tests de aislamiento con probes reales `sandbox-exec`: los cuatro checkouts, sus evaluadores/referencias/reportes y Git común quedan bajo raíces de lectura denegada. El inventario Git falla cerrado y se exige una denegación comprobada por worktree y en Git común. Se inspeccionaron los diez tests de terminación y el preflight real ya registrado por el coordinador, sin volver a generar un turno.

El preflight preservado acredita contexto efímero, sin padre ni fork, sin entornos, raíces de workspace o fuentes de instrucciones heredadas, y MCP deshabilitados sin herramientas ni recursos. El runner limita el dispatch a herramientas públicas; los adaptadores no exponen shell, sistema de ficheros, URL libre, variante ni oráculo privado. Las raíces protegidas incluyen los temporales del revisor por estar dentro del checkout común.

Hash del runner revisado: `b0026dcb1a3364ff1e9e58439ab5b084793f051ada5fda93303c501954dedda8`. El manifiesto `technical-review.json` fija los 28 archivos de fuentes, contratos, rúbricas y tests revisados, sus roots/HEAD y los hashes de resúmenes de evidencia. El hash de contenido es la referencia exacta para la corrección de caché, que estaba stageada al cerrar esta revisión.

## Evidencia a conservar

El coordinador conservará bajo `technical-review-evidence/` estos elementos procedentes de `runs/tmp-technical-review/`:

- `independent_probes.py`, `negative_probes.py`, `cache_mode_recheck.py`.
- `independent-002-authorization/`, `independent-002-async_jobs/`, `independent-002-cache_freshness/`, completos: contienen los nueve recorridos, 63 negativos y el 400 original.
- `cache-mode-recheck.json` e `isolation-tests.log`.

El revisor no hizo staging, commits, merges ni pushes. El informe inicial se conserva como registro del hallazgo antes de su corrección.

Verdict: Ship. Apto técnico para las fuentes identificadas; cero bloqueos abiertos.

Not checked: no generación de modelos, suite global posterior a integrar ni puntuación humana. El riesgo pendiente es experimental: estos controles no predicen el desempeño del modelo y 8/8 automático no reemplaza los dos criterios humanos.
