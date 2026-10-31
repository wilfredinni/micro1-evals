# Generación de colecciones de contrato — desarrollo

Esta capacidad mide si una colección generada acepta implementaciones correctas y detecta incumplimientos del contrato. Es independiente del diagnóstico de incidentes y del diseño de una única regresión. No usa la escala /8 ni modifica las regresiones v1/v2/v3. No es el conjunto final reservado.

## Tres tareas y evaluación privada

Cada sesión recibe el contrato completo, el esquema de herramientas y una implementación correcta. Debe investigar y entregar `collection` y `explanation`. No recibe código, nombres de defectos, referencias, resultados privados ni contexto de otras sesiones. La solución se expresa con pasos, capturas y assertions JSON; el adaptador genera y ejecuta la colección Noodle. No se exige YAML ni se permite código libre.

| Familia | Obligaciones que se ejercitan | Incumplimientos privados |
|---|---|---|
| Paginación y reanudación | Cursores opacos; identidades y orden con timestamps empatados; pausa por cuota; reanudación sin releer; reejecución final sin efectos | Identidad perdida/duplicada en frontera; cursor reiniciado tras pausa; aplicación repetida de última página al reejecutar |
| Idempotencia y operaciones asíncronas | Misma clave/cuerpo conserva trabajo; conflicto no modifica; aceptación y resultado diferidos; una entrega persistida | Nuevo trabajo al repetir clave; mutación tras conflicto409; entrega duplicada |
| Autorización y caché | Autorización en cada lectura; partición por recurso; cambios de origen; caducidad exclusiva a edad=TTL | Contexto de usuario omitido; caché mezclada entre recursos; entrada aún válida en el instante exacto de expiración |

Por familia se usan ocho entornos limpios: implementación correcta y tres defectuosas, cada una con datos `base` y `remapped`. Cambian identificadores y valores permitidos, incluidos tiempos lógicos. Los tres defectos se ejecutan por separado; no se exige elegir una causa única. La evidencia privada mantiene respuestas, estado y testigos específicos de cada incumplimiento.

Son incidentes plausibles: perder un cursor al persistir/reanudar; confundir idempotencia de la solicitud con unicidad de efectos; omitir usuario/recurso de una clave de caché o equivocarse en el límite de su TTL. Son adaptaciones pequeñas y deterministas, no réplicas de sistemas de producción.

## Recursos y protocolo fijados antes de modelos

- `gpt-6-astra`, esfuerzo `xhigh`, Codex CLI0.166.0 mediante suscripción; nueve sesiones nuevas y secuenciales, tres por tarea, orden P/J/AC repetido tres veces. Sin reintentos del coordinador.
- Exploración: **24 HTTP y 360 segundos provisionales**. Los pasos públicos de referencia son20,15y13; antes de fijar el límite se ejecutaron completos mediante el adaptador. El margen admite comprobaciones adicionales; no se reduce después de observar resultados.
- Colección: hasta24 pasos,16 assertions/capturas por paso,65536bytesJSON; explicación hasta8000caracteres. Una ejecución posterior admite180segundos y un HTTP público por paso. Ocho ejecuciones limpias por colección, separadas de la exploración. El HTTP interno del importador se conserva y cuenta aparte.
- No se promete abarcar solicitudes de bytes JSON malformados ni afirmar ausencia de campos: no son capacidades de esta interfaz. Sí se documentan exactamente las estructuras admitidas, los errores observables y la diferencia entre campos ausentes y null.
- La pausa por cuota429 es comportamiento del ejercicio, no transporte. Los rechazosHTTP documentados se comprueban normalmente; no se confunden con infraestructura.
- `unique` usa igualdad de valoresJSON; `set_equals` admite arrays de escalares y no comprueba multiplicidad. Para completitud deben combinarse identidad y duplicados o comprobarse igualdad exacta.
- El aislamiento bloquea todos los worktrees, código privado, Git, sesiones, memorias y plugins del coordinador. La sesión hija no tiene shell, archivos, navegador ni otras herramientas: solo `run_request` y `submit_result`.

El esquema completo se obtiene de `pilot.session.public_task(nombre)`, se guarda en cada sesión y en la congelación. LosJSON de `public/` contienen la parte propia de cada familia; el motor añade esquema y reglas comunes. La congelación incluye ambos, referencias, datos, defectos, pruebas, métricas, versiones y hashes, antes de cualquier intento real.

## Métricas sin escala heredada

La definición versionada está en `rubrics/suite_generation.json`:

1. Entrega válida: aceptada por el esquema y las reglas de referencias; una entrega no aceptada no tiene resultado semántico.
2. Ejecución válida: se ejecutaron todos los pasos sin errores de formato, preparación, captura o transporte. Un error de estos no demuestra detección.
3. Falsos positivos: assertions fallidas en controles correctos. Se publican por conjunto de datos, con assertion, respuesta y valores. Cualquier falso positivo impide éxito completo.
4. Detección: una assertion realmente falló sobre una propiedad afectada por un incumplimiento demostrado en el registro HTTP/estado, y la misma assertion pasó en el control correcto emparejado por datos. Las funciones `attribute` de cada familia proponen testigos; el motor comprueba ambos resultados. Un simple estadoHTTP esperado incorrecto, un fallo ajeno o una petición inválida no bastan.
5. Un defecto se considera detectado en la métrica familiar solo si se atribuye en ambos conjuntos. También se publica cada resultado individual. Si falta una ejecución fiable, es **no evaluado**, no un defecto omitido demostrado. Una colección que se ejecuta y no contiene comprobación pertinente omite ese defecto.
6. Éxito completo: ejecución válida, ambos controles correctos aprobados, los tres defectos detectados en ambos conjuntos. No se convierte en /8 ni se suma a capacidades previas.
7. Tiempo, HTTP públicos/internos, terminación, agotamientos, cancelación, infraestructura y errores del evaluador se informan aparte. Los errores internos del evaluador invalidan la tanda afectada; no se corrigen silenciosamente después de modelos.

La atribución es automática y basada en testigos definidos antes de los modelos; no equivale a probar que la colección cubre cualquier defecto imaginable. Se preservan todos los aciertos, omisiones, falsos positivos y entregas rechazadas. Las revisiones humanas nuevas permanecen pendientes y no heredan puntuaciones /2.

## Reproducir

Con Python>=3.11, dependencias de `requirements.lock`, Noodle0.10.2 y macOS para el runner aislado:

```sh
.venv/bin/python -m pilot validate --task suite_pagination --output reports/nueva-validacion-paginacion
.venv/bin/python -m pilot validate --task suite_jobs --output reports/nueva-validacion-jobs
.venv/bin/python -m pilot validate --task suite_auth_cache --output reports/nueva-validacion-cache
.venv/bin/python -m unittest discover -s tests -v
```

Esas verificaciones no llaman al modelo. Las carpetas deben ser nuevas para conservar evidencia. Los replays pueden ejecutarse directamente con `pilot.suite_core.evaluate_suite(familia, collection, directorio_nuevo)` desde una copia confiable; arrancan sus propios servidores en puertos libres.

La tanda real se inicia únicamente después de controles, revisión independiente y congelación:

```sh
.venv/bin/python -m pilot suite-batch --repetitions 3 --output reports/nueva-tanda-suites
```

La CLI usa una suscripción existente; no informa un costo monetario por ejecución. No se interpreta como costo cero. No hay git push ni comunicación externa aparte de las sesiones del modelo autorizadas.
