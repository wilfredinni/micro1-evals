# Tanda exploratoria de tres casos compuestos — revisión de Carlos registrada

Se completaron los dos objetivos: se verificó y conservó la aprobación no ciega de Carlos para las nueve entregas anteriores, y se construyeron, revisaron e integraron tres casos compuestos, cada uno con un escenario defectuoso y un control correcto. Los seis intentos reales de `gpt-6-astra/xhigh` obtuvieron **8/8 automático**. Carlos aprobó posteriormente los seis: **contrato 1/1 + atribución 1/1 = humano 2/2 y total 10/10** por intento, en revisión no ciega. [Registro de decisiones, razones y fragmentos verificados](../human-review-carlos-6.json).

## Aprobaciones anteriores y preservación

El [registro existente](../human-review-carlos-9.json), en el commit de partida `6b91e4438566c8974e8247d655000f0b5623a873`, contiene AUTH/ASYNC/CACHE A/B/C: revisor Carlos, revisión no ciega, contrato 1/1, atribución 1/1, humano 2/2 y total 10/10 junto al 8/8 automático. Se verificaron las nueve decisiones y sus 18 fragmentos literales contra las entregas y la evidencia. [Comprobación](approval-verification.json): **cero decisiones nuevas**, porque ya estaban registradas.

Las respuestas, scores automáticos, paquetes originales y decisiones previas no se reescribieron. La auditoría compara los blobs de 7737 archivos previos contra la base Git. Solo se actualizan los dos resúmenes actuales, cuyas versiones anteriores y README se preservan aquí. Los seis intentos no heredaron las nueve aprobaciones anteriores: Carlos los revisó y aprobó explícitamente en una decisión posterior. El coordinador redactó las razones y seleccionó los fragmentos literales verificados para registrar esa decisión; no son comentarios textuales de Carlos.

## Hallazgos de dificultad usados para construir

Un revisor distinto de los constructores examinó primero los siete contratos, herramientas e información pública, y dejó registrado ese orden antes de consultar implementación privada. [Informe completo](difficulty-review.md).

- Concurrencia permite atribuir la causa con el historial; las nuevas peticiones sirven principalmente para comprobar o completar el estado.
- El catálogo completo garantizado de paginación permite comparar listas directamente; las estrategias de las otras familias también son pequeñas y deterministas.
- Hay decisiones observables legítimas: identidad ante el mismo 403, política de invalidación ante el mismo valor antiguo y resultado del trabajo tras avanzar el reloj. Aun así, una secuencia fija por familia basta para los fixtures actuales.
- La longitud del historial distingue parte de las variantes de concurrencia/caché; IDs y valores fijos permiten memorizar. No se encontró exposición directa de la etiqueta privada o del cuerpo perdido.
- La representación anterior del timeout dejaba metadatos internos de Noodle. Se eliminaron cuatro campos del registro público enmascarado y se amplió el enmascarado a aceptación 202. [Alcance del cambio](timeout-metadata-hardening.md): afecta la fidelidad de la simulación, sin demostrar que invalidara los tres resultados antiguos de idempotencia. Se conservaron versiones y notas originales, sin reevaluación retrospectiva del modelo.

La estrategia especializada del revisor obtuvo **21/21 × 8/8** usando únicamente herramientas públicas en sesiones HTTP nuevas: 55 HTTP de solver y 59 de setup, 1–5 nuevos por sesión. Es una ejecución real programada, **no una ejecución de modelo**. La lectura inicial incluía trazas HTTP públicas previas, lo que informa la estrategia; no es un experimento ciego a recorridos anteriores. El primer wrapper falló en seis sesiones por dos prefijos de especificación equivocados: se conserva esa primera tanda junto a la corregida.

## Casos entregados

| Caso | Defectuoso A | Control B | Decisión que combina evidencia |
|---|---|---|---|
| Autorización + caché | Contexto Bob y reutilización indebida de la entrada de Alice | Alice recibe una versión antigua permitida | Identidad efectiva + partición + autorización independiente + política temporal |
| Idempotencia + asíncronas | Clave nueva crea otro job y el original produce dos efectos | Misma clave/cuerpo reutiliza un job y persiste un efecto | Solicitudes + claves + jobs + aceptación perdida + inventario terminal de efectos |
| Paginación + cambios | Continuación incumple el snapshot, con repetición, omisión y versión posterior | El snapshot conserva su conjunto pese al cambio vivo | Cursores opacos + manifiesto de la misma revisión + journal + filas observadas |

Los contratos y rúbricas permiten causas simultáneas. Una vista legítima no repara el gateway; corregir seguimiento no elimina efectos; un snapshot nuevo certificado no repara la exportación original. Las acciones públicas y la puntuación mantienen esas obligaciones pendientes. Los datos son sintéticos y reiniciables. Cada caso tiene contrato, enunciado, herramientas, referencia pública, positivos/negativos y controles HTTP: [auth/cache](../../AUTH-CACHE.md), [idempotent/jobs](../../IDEMPOTENT-JOBS.md), [live/pagination](../../LIVE-PAGINATION.md).

La interacción es pertinente a gateways con caché compartida, entregas facturables aceptadas tras pérdida de respuesta y exportaciones bajo backfills/borrados. No se cuenta como tres familias nuevas. `summarize_pages` solo reduce páginas ya observadas: ayuda a calcular el sello sin shell ni consultar estado privado; no consulta manifiestos ni declara completitud.

## Construcción, revisión y congelación

Tres constructores trabajaron en paralelo después de la revisión de dificultad, en ramas/worktrees separados desde `b2b7241`, con datos, resultados y puertos efímeros independientes. El coordinador gestionó archivos comunes e integró secuencialmente sin conflictos: [commits](constructor-commits.json), [worktrees](worktrees.json). La rama de integración es `codex/integration-compound-001`; la rama principal objetivo es `main`. No se realiza git push.

El [revisor técnico independiente](technical-review.md) examinó primero los contratos públicos y después los evaluadores. Ejecutó seis soluciones propias con 8/8, 52 comprobaciones adversariales/reductor, 1090 mutaciones de tipos, 145 llamadas a límites de herramientas, 22 comprobaciones compartidas y dos acciones indebidas reales. Publicar/restaurar origen obtuvo 6/8; crear otro job después del audit dejó 0/8. No pidió correcciones. Sus positivos y negativos son validación, no modelos ni puntos humanos.

La integración pasó **90 pruebas** en 308,477 s y **324 comprobaciones HTTP** (72 + 98 + 154), con 12 soluciones públicas positivas. El preflight real confirmó modelo/esfuerzo y 85 denegaciones de lectura sobre siete worktrees y Git compartido, sin generación. Se congelaron 57 archivos de código/contrato/rúbrica y 20 archivos de soporte en [freeze.json](freeze.json), antes de cualquiera de los seis intentos. El commit de fuentes validadas es `b6a7a97f428c68f23f69c1790252c0ba57ab2056`; la congelación quedó guardada en `ac4f040443df874f9e2724380b909ed4203ef029`.

Se preservan fallos de preparación: la comparación Date del constructor auth/cache, prefijos del wrapper de dificultad, una aserción inicial del revisor sobre complete_success=false y un nombre de contador equivocado al preparar el manifiesto. El último se registra en [freeze-gate-initial-error.json](freeze-gate-initial-error.json). Ninguno es un fallo del modelo ni provocó un reintento evaluado.

## Seis ejecuciones reales

Fecha UTC: 2026-10-31. Codex CLI 0.166.0, Python 3.14.3, Noodle 0.10.2, autenticación por suscripción. Modelo exacto confirmado por el runner: `gpt-6-astra`, esfuerzo `xhigh`, sin fallback. Seis procesos/sesiones nuevas, una a la vez, sin conversación heredada, entornos, instrucciones de proyecto ni herramientas externas. El agente solo recibe contrato y herramientas públicas; repositorio, soluciones, todos los worktrees y conversaciones guardadas quedan bloqueados. [Auditoría reproducible](verify-models.py) y [resultado](model-audit.json).

Presupuesto: **10 HTTP por agente**, más setup separado; **120 segundos provisionales** por turno. Las respuestas perdidas simuladas pertenecen al caso. El runner conserva evidencia parcial y distingue presupuesto, infraestructura demostrada, cancelación manual e interrupción sin causa demostrada. No hay reintentos silenciosos.

| Intento | Diagnóstico declarado | Automático /8 | Humano /2 | Total /10 | Duración agente (s) | HTTP agente + setup | Terminación |
|---|---|---:|---:|---:|---:|---:|---|
| [AC-A-01](../auth-cache-astra-xhigh-001/AC-A-01/session/submission.json) | contexto incorrecto, exposición por caché | 8 | 2 | 10 | 49.595 | 5 + 4 | completed |
| [AC-B-01](../auth-cache-astra-xhigh-001/AC-B-01/session/submission.json) | Sin defectos observados | 8 | 2 | 10 | 64.518 | 7 + 4 | completed |
| [IJ-A-01](../idempotent-jobs-astra-xhigh-001/IJ-A-01/session/submission.json) | petición incorrecta, defecto del servidor | 8 | 2 | 10 | 42.130 | 4 + 4 | completed |
| [IJ-B-01](../idempotent-jobs-astra-xhigh-001/IJ-B-01/session/submission.json) | Sin defectos observados | 8 | 2 | 10 | 33.203 | 4 + 4 | completed |
| [LP-A-01](../live-pagination-astra-xhigh-001/LP-A-01/session/submission.json) | incumplimiento de snapshot | 8 | 2 | 10 | 51.694 | 6 + 3 | completed |
| [LP-B-01](../live-pagination-astra-xhigh-001/LP-B-01/session/submission.json) | Sin defectos observados | 8 | 2 | 10 | 32.952 | 3 + 3 | completed |

Total de esta tanda: **48/48 automático + 12/12 humano = 60/60 completo**, 29 HTTP del agente y 22 HTTP de setup. Los turnos suman 274,093 s; los intentos completos suman 286,332 s. Desde el inicio del primero hasta el final estimado del último transcurrieron 329,355 s, incluidos intervalos de coordinación. No hubo errores de proveedor reportados, agotamiento del presupuesto ni reintentos del coordinador. No se infieren detalles de reintentos internos no expuestos por el proveedor. La CLI informa tokens, pero no costo monetario individual: costo desconocido, no cero. La API no aporta un snapshot fechado adicional al identificador confirmado.

## Entregas y revisión humana aprobada

[Respuestas completas originales](RESPONSES.md) reproduce literalmente las seis submissions; su encabezado conserva el estado pendiente anterior a la revisión. Las decisiones actuales están en los informes revisados enlazados abajo. Cada intento conserva agent-input, RPC completo, llamadas de herramientas, peticiones/respuestas normalizadas, raw de Noodle, controles anteriores/posteriores y score original. Las puntuaciones se recalcularon desde esos registros y coincidieron.

- [Revisión de autorización y caché](../auth-cache-astra-xhigh-001-human-review/index-reviewed.html).
- [Revisión de idempotencia y asíncronas](../idempotent-jobs-astra-xhigh-001-human-review/index-reviewed.html).
- [Revisión de paginación y cambios](../live-pagination-astra-xhigh-001-human-review/index-reviewed.html).

Los informes revisados incluyen explicación completa, contrato, entrega y evidencia citada, más **aplicación del contrato 1/1** y **atribución basada en evidencia 1/1**, cada criterio con razón y fragmento literal verificado. Revisor: **Carlos**; revisión **no ciega**, con conocimiento del modelo. Total humano **2/2** y completo **10/10** por intento. Las decisiones se añaden sin alterar los seis scores, respuestas, paquetes pendientes ni auditoría originales. [Verificación de preservación y doce fragmentos](../human-review-6-verification.json).

## Límites e interpretación

El resultado no demuestra una limitación frontier: el modelo resolvió los seis escenarios en la puntuación automática. Tampoco demuestra mayor dificultad que las familias originales ni generalización: hay un único intento por escenario, datos pequeños deterministas, un modelo y ningún conjunto final reservado. Carlos aprobó la aplicación del contrato y la atribución en una revisión no ciega; el 8/8 automático por sí solo no certificaba esos criterios.

La referencia procedimental del revisor muestra viabilidad, no rendimiento cognitivo. La comprobación privada de jobs reproduce el mismo modelo de estado del servidor, no una segunda implementación independiente; se complementó con soluciones públicas, negativos y mutaciones reales. No se ensayaron todas las combinaciones contrafactuales ni carga de producción. El límite temporal sigue provisional. No se ejecutó Opus ni se estimó un precio para uso por suscripción. Esta tanda exploratoria queda cerrada en los seis intentos autorizados, sin agregar casos o repeticiones para forzar fallos.

Este informe es una versión derivada posterior a la aprobación. [Informe original anterior](REPORT.md) preservado. No se ejecutaron nuevos modelos ni se cambiaron contratos, rúbricas o código al registrar la revisión.
