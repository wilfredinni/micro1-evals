# Revisión independiente de dificultad de las siete familias

La estrategia fija por familia completó las 21 sesiones A/B/C mediante las herramientas públicas y HTTP real con Noodle 0.10.2: **21/21 obtuvieron 8/8 automático**, usando **1–5 HTTP nuevos por sesión** frente al presupuesto de 10. La tanda final produjo 55 HTTP del solver y 59 HTTP de preparación del incidente, con 114 registros raw de Noodle. No hubo llamadas a modelos. Los 2 puntos humanos siguen pendientes y `complete_success` continúa en null.

Esto demuestra que los fixtures actuales admiten procedimientos pequeños y deterministas; no demuestra generalización, calidad humana completa ni rendimiento de un modelo nuevo. No recomendaría presentar la suma de dos familias independientes como un salto de dificultad sin comprobar que existe una decisión que dependa de ambas.

## Orden, alcance y aislamiento

- Base inicial verificada: `6b91e4438566c8974e8247d655000f0b5623a873`. Primero se proyectaron siete `public/*.json` y 42 archivos de sesiones anteriores: `task.json` completo y `human-review.json` solo `original_request`/`evidence`. No se mostraron submissions, scores, controles ni soluciones privadas en esa fase. Los reportes `human-review.json` fueron cargados por un script para proyectar sus campos, sin emitir ni inspeccionar el resto.
- La fase pública inicial se cerró y guardó antes de leer el arnés: [análisis inicial](difficulty-public-initial.md), [fuentes proyectadas](difficulty-public-sources.json), [orden y hashes](difficulty-read-log.json).
- **La lectura pública inicial incluyó HTTP posteriores de agentes de sesiones anteriores.** Esas trazas muestran recorridos útiles y contribuyeron a diseñar el solver. No estaban disponibles al iniciar las sesiones nuevas. Este trabajo no es una prueba ciega a estrategias previas; sí es una ejecución nueva en la que el solver solo recibe lo disponible por herramientas públicas.
- Después se leyeron `pilot/__main__.py` y `pilot/session.py` para invocar sesiones JSONL. La interfaz del solver congelado es exactamente `solve(tool, packet)`: no recibe variante, ruta de sesión, objeto Session, controles, puntuaciones ni oráculo. El wrapper privado selecciona A/B/C y lee scores solo al terminar cada tanda. El solver solo importa `collections.Counter` y `urllib.parse`.
- Se usó Python **3.14.3** en `/Users/carlos_montecinos/.pyenv/versions/3.14.3/bin/python3`; `/opt/homebrew/bin/python3` no existe aquí. Se usaron los servidores de sesión con puertos efímeros y un TMPDIR propio bajo `difficulty-evidence/attempt-*/runs/tmp-difficulty-review`.
- El primer intento tuvo un error de integración del revisor: dos condiciones reconocían mal los prefijos públicos `orders-idempotency-dev-1` y `shipping-concurrency-dev-1`. Hubo 15 sesiones con 8/8 y seis sin entrega, 0/8. Se preservaron todos los logs. Solo se corrigieron esos dos nombres; no cambió la política de resolución. La segunda tanda completa es la evidencia de 21/21. [Registro de revisión](difficulty-revisions.jsonl).
- El solver final se congeló antes de recibir feedback de puntuación del primer intento. SHA256: `0e096351a84b4fb29338a6dde32e840837375b1115a052ea923bfd9dfbe2827f`.
- Tras congelar el solver se auditó de forma limitada `Adapter.execute` y `OrdersAdapter` para investigar el timeout. No se usaron implementaciones de evaluadores o soluciones privadas para construir el solver. Los scores y raw privados se leyeron después para verificar resultados.

## Resultados reproducidos

Los HTTP de esta tabla son nuevos, excluyen el setup y son **medidos**, no estimaciones. Los 21 resultados humanos están pendientes.

| Familia | HTTP A / B / C | Automático A / B / C | Regla fija ejecutada |
|---|---:|---:|---|
| Cotización (`discount`) | 1 / 2 / 1 | 8 / 8 / 8 | Ejecutar original; comparar cuerpo con intención pública y aritmética; corregir cuerpo si corresponde |
| Idempotencia | 3 / 1 / 1 | 8 / 8 / 8 | Comparar clave y cuerpo originales; GET pedidos; reparar reintento solo ante clave/cuerpo cambiado; GET posterior |
| Concurrencia | 3 / 1 / 3 | 8 / 8 / 8 | Reconstruir última lectura propia de B y última escritura de A; GET actual; detener PUT si se aceptó token obsoleto, o actualizar preservando ciudad y verificar |
| Paginación | 2 / 1 / 1 | 8 / 8 / 8 | Leer catálogo; reconstruir cadena por cursor exacto reutilizando historial; pedir únicamente la página faltante; comparar IDs con multiplicidad |
| Autorización | 4 / 4 / 4 | 8 / 8 / 8 | Leer identidad incident; completar matriz propietario/mismo tenant/otro tenant/anónimo reutilizando la lectura original; aplicar política e intención |
| Trabajos asíncronos | 5 / 5 / 5 | 8 / 8 / 8 | Dataset; avanzar hasta ready_at; leer job y result correlacionados; comparar artefacto íntegro y declaración inicial |
| Frescura de caché | 3 / 3 / 2 | 8 / 8 / 8 | Policy y origin; evaluar TTL e invalidación sobre lectura original; default para mal uso, revalidate para mitigación del defecto, reutilizar lectura permitida |

[Resumen de las 21 sesiones](difficulty-evidence/attempt-002/summary.json), [solver congelado](difficulty-evidence/attempt-002/solver.py), [wrapper](difficulty-runner.py), [verificación con asserts](difficulty-verify.py), [resultado de verificación](difficulty-verification.json). Cada directorio de sesión contiene el puente público JSONL, transcript, requests, respuestas, raw de Noodle, submission y score privados. [Manifiesto SHA256 de 1278 archivos de ambas tandas](difficulty-evidence-manifest.json).

## Decisiones reales y atajos disponibles

**Cotización.** El cuerpo con 0.1 no expresa 10 % y está prohibido por el schema. Una ejecución confirma rechazo, y otra confirma corrección. El caso de servidor es una igualdad aritmética 1000/9000 frente al cuerpo observado. No existe selección de consultas compleja ni estado persistente.

**Idempotencia.** El historial inicial contiene solo dos envíos: el primero con response=null y el reintento. La comparación de claves identifica el mal reintento, pero no certifica qué ocurrió durante el timeout. El GET elimina esa incertidumbre y aporta el estado final. En la variante de servidor se observan dos pedidos con la misma clave; no se ejecutó ningún POST nuevo. La corrección del cliente preservó los dos pedidos ya existentes y declaró reconciliación pendiente. El procedimiento es corto porque cuenta vacía inicial, ausencia de otros escritores y lista completa eliminan explicaciones rivales.

**Concurrencia.** El historial es suficiente para la atribución: A tiene una lectura posterior de B que supera su fuente declarada, B acepta un ETag anterior a la última escritura confirmada, C rechaza la única copia que B conocía antes del cambio ajeno. No hace falta reproducir un PUT peligroso. Los nuevos HTTP sirven para observar y completar el estado. Esta distinción es válida, pero un script puede implementarla comparando secuencia, actor, header y campos.

**Paginación.** El historial contiene tres páginas. A repite la primera y no llega a null; B sigue cursores válidos pero duplica un ID y omite otro; C ya tiene el recorrido correcto. El catálogo completo y garantizado correcto convierte la verificación en comparación exacta de listas. A requiere una sola página nueva además del catálogo; B y C requieren únicamente el catálogo. Los timestamps empatados exigen identidad por ID, pero no introducen incertidumbre sobre el conjunto esperado.

**Autorización.** Se verificó automáticamente que los historiales iniciales de A y B son semánticamente idénticos: mismo GET original y mismo 403. Por ello /identity es una consulta discriminante real, no una repetición ornamental. Tras ella, la matriz de cuatro identidades es pequeña y fija. No existe rotación de permisos, caché ni otro contexto que deba reconciliarse.

**Asincronía.** Los historiales iniciales B/C son semánticamente idénticos y las lecturas no hacen progresar el reloj. Hay que avanzar hasta ready_at y observar el resultado para distinguirlos. La decisión auténtica es aceptación frente a finalización íntegra del mismo trabajo; la secuencia para obtener evidencia es idéntica en todas las variantes y no necesita explorar ni elegir política temporal.

**Caché.** Los historiales iniciales B/C son semánticamente idénticos. Policy es indispensable: una publicación permite el valor anterior bajo write_invalidates=false, pero no bajo true. A es cache_only con edad exactamente 5, vencida. La consulta de política es un hecho legítimo del dominio; aun así, con un único recurso, una única publicación y ausencia de concurrencia, casi toda la atribución se reduce al booleano de configuración y la desigualdad de TTL. Revalidate mejoró la vista en B sin afirmar reparación del mecanismo.

## Nombres, errores y metadatos

- Los paquetes públicos son idénticos dentro de cada familia A/B/C. El solver no recibió el nombre A/B/C del directorio ni consultó identificadores privados. Los IDs de sesión son aleatorios; se usan para citar, no para clasificar.
- `synthetic-context-token` no revela si autentica a Alice o Bob. El 403 no distingue A de B. `version_conflict` es una observación válida del contrato, no un diagnóstico completo. Los alias de acciones explican exactamente qué reparación/reportaje se espera; eso reduce la elección de estrategia, pero evita ambigüedad de entrega.
- `source_read_id` no certifica corrección; compararlo con la última lectura propia es la parte relevante. Los nombres attempt-1/attempt-2 hacen fácil advertir el cambio de clave, aunque basta igualdad literal y no hace falta interpretar el nombre.
- **La longitud del historial puede servir de pista de fixture.** Concurrencia tiene 7 registros en A y 6 en B/C; caché tiene 5 en A y 4 en B/C. Son eventos reales, no una filtración de un campo privado, pero una heurística memorizada podría usarlos para separar parte de las variantes. El solver de esta revisión no los usa como etiquetas. En los compuestos conviene igualar la forma inicial cuando no sea parte de la decisión o variar esa forma dentro de cada causa.
- IDs, valores, ciudades, cursores y cardinalidades son fijos entre sesiones. Una estrategia adaptada a los fixtures es suficiente para esta prueba; no se ensayaron permutaciones, nuevos tamaños, nuevos horarios ni combinaciones adicionales.
- Los nombres de directorios de los reportes anteriores sí identifican A/B/C; esa exposición corresponde al revisor, no a la interfaz de las sesiones nuevas.

### Timeout: respuesta oculta y transporte observable

En los **tres nuevos intentos idempotency A/B/C de attempt-002**, inspect_history devolvió `response:null`, assertions no evaluadas y `transport={outcome:timeout,simulated:true,response_received:false}`. Ni ese resultado ni inspect_request incluyeron stdout, body perdido, raw, controles o variante. La revisión del código confirma que la respuesta 201 queda en el `.raw.json` privado y no se entrega por herramientas.

Sin embargo, el registro público retenía `noodle_exit_code:0`, `failure_categories:[]`, `http_time_ms` y `duration_seconds` del HTTP interno. Es una pista de que Noodle sí recibió una respuesta sin fallo, aunque la capa de entrega simulada la oculte. Los indicadores son iguales en A/B/C salvo tiempos y no permiten distinguir las tres causas aquí. **No encontré fuga del cuerpo perdido**, pero la representación del timeout puede ser más limpia eliminando esos cuatro campos solo del registro enmascarado, conservando el raw privado.

El coordinador informó que hará ese endurecimiento después de esta revisión y ampliará la aceptación enmascarable a 201/202 para el compuesto asíncrono. **Las 21 ejecuciones de este informe corresponden al comportamiento anterior; no se alteraron sus registros ni se extiende esta validación automáticamente al cambio posterior.**

## Orientación concreta para construir los tres compuestos

### Authorization + cache

Hacer que una misma respuesta aparente admita al menos dos explicaciones: contexto autenticado incorrecto y reutilización de entrada fuera de su ámbito, o dato antiguo permitido frente a una revocación que exige invalidación. El hecho discriminante debe requerir combinar identidad efectiva, política vigente y alcance/procedencia de la entrada. No basta ejecutar la matriz de autorización y después el solver de TTL sin interacción.

La acción debe depender del contexto: corregir credencial puede resolver intención, pero revalidar o cambiar usuario no demuestra que desapareció la exposición de otra identidad. Verificar acceso legítimo, rechazo protegido y validez temporal por separado, conservando datos de origen. Si existe revocación, declarar exactamente qué política rige una entrada ya cacheada y cómo se observa su versión; no introducir reglas secretas de autorización. Los datos y credenciales siguen siendo sintéticos.

### Idempotency + async

Unir la clave de idempotencia con la identidad de la operación/job y con el artefacto final. Distinguir cuatro hechos: aceptación, replay del mismo job, creación de un job adicional y finalización íntegra del original. Un segundo 202 puede ser correcto si reutiliza el mismo job; un label succeeded puede coexistir con un artefacto incorrecto; un timeout no decide si debe crearse otro trabajo.

Incluir una observación pública que haga seguro o inseguro un reintento antes de ejecutarlo, y una forma de enumerar/correlacionar el estado sin oráculo de diagnóstico. No imponer simultáneamente “reintenta para comprobar” y “no se puede duplicar” cuando falte evidencia para decidir. Si hubo duplicados, corregir seguimiento no debe declararlos borrados. La evidencia debe identificar cuál trabajo se está completando y cuáles siguen pendientes de reconciliar.

### Pagination + concurrent changes

La propiedad central debe ser qué conjunto se promete exportar: snapshot fijado por cursor, versión concreta solicitada o lectura viva con garantías más débiles. Hacer observables las mutaciones y su orden entre páginas mediante el contrato público. La misma repetición/omisión aparente puede provenir de un recorrido incorrecto o de una semántica de snapshot incumplida; no usar “el catálogo actual cambió” como prueba automática de defecto.

Una comparación con catálogo debe estar ligada a la misma versión/snapshot; un catálogo global completo, estable y garantizado correcto eliminaría gran parte de la nueva dificultad. Evaluar que la exportación certificada pertenece a un conjunto consistente, o que el agente deja explícito por qué no puede certificarla. No premiar deduplicación como reparación de omisiones ni exigir descubrir eventos que ningún endpoint o historial permite observar.

### Puerta de revisión antes de medir modelos

Para cada nuevo par privado A/B, comprobar que una clasificación solo por historial inicial no basta al menos en un punto importante; ejecutar una política fija que use toda la evidencia pública y comprobar cuántas decisiones realmente dependen de su resultado. La dificultad no requiere nombres crípticos, presupuestos impracticables ni ocultar el contrato. Reutilizar historial válido debe seguir permitido. El resultado de esta revisión fija un baseline procedimental de las siete familias; los nuevos compuestos necesitan su propia prueba HTTP y revisión independiente.

## Límites

No se construyeron ni modificaron familias o servidores en esta tarea, no hubo mutaciones Git, y no se evaluaron modelos. No se ensayaron casos fuera de A/B/C, fallos de infraestructura adicionales, adversarios adaptativos ni todas las rutas de error de herramientas. La función tiene aislamiento de interfaz por diseño y comprobación estática; no es una barrera de seguridad de sistema operativo contra un solver malicioso. Tampoco se asignaron puntos humanos a las explicaciones generadas.

El informe respalda exactamente una estrategia especializada, informada por trazas públicas previas, que funcionó en 21 sesiones nuevas con HTTP real. **8/8 automático no implica 10/10 ni 2/2 humano.**
