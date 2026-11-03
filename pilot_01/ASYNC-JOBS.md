# Operaciones asíncronas — tarea de desarrollo

La tarea enlaza una petición de exportación, su trabajo y el artefacto efectivo.
El agente solo ve el contrato público y cuatro herramientas. Las solicitudes
reales se ejecutan con Noodle 0.10.2; no se llama a modelos durante construcción
ni validación. `AsyncJobsSession` y `serve_async_jobs(variant)` son los puntos de
entrada; el evaluador queda fuera del entorno del agente.

## Contrato y variantes

La aceptación `POST /async/exports` devuelve 202 y un job nuevo. `request_key`
correlaciona, pero no deduplica: repetir POST crea trabajo adicional. El objetivo
siempre es la operación original. La evidencia inicial contiene esa aceptación,
un avance del reloj y un GET que muestra `running` en tick 1.

Solo `POST /async/clock` con `{steps:1}` avanza el reloj global de la sesión.
Todos los avances del agente pasan por Noodle y consumen uno de sus diez HTTP.
GET, inspecciones, controles y tiempo real no producen progreso. Cada trabajo
pasa por `queued` en su tick de aceptación, `running` en edades 1 y 2, y
`succeeded` desde edad 3. El resultado es 202/null mientras está pendiente y
200/artefacto completo desde el plazo. El dataset público es inmutable.

| Variante | Cliente | Servidor | Acción correcta |
|---|---|---|---|
| A | Declaró terminado sobre el 202 original | Procesa correctamente | Adoptar `verified_result` y verificar el artefacto original |
| B | Mantiene la operación pendiente de verificación | Declara `succeeded` pero produce total incorrecto | Reportar defecto, sin recrear el trabajo ni declarar reparación |
| C | Mantiene la operación pendiente de verificación | Pendientes intermedios legales y resultado final correcto | Aceptar procesamiento con resultado verificado |

B y C tienen exactamente el mismo historial público inicial y declaración del
cliente, aparte de identificadores de evidencia/telemetría propios de sesión.
La hipótesis de procesamiento correcto y la de resultado defectuoso requieren
una comprobación posterior al plazo. El solver recibe **solo** el callable de
herramientas públicas; no recibe sesión, variante, dataset privado ni estado del
servidor. Consulta el resultado pendiente y el dataset, avanza dos ticks, obtiene
estado y resultado: **6 HTTP** en A, B y C, más tres originales contabilizados
aparte. El resultado posterior decide entre B y C.

## Evaluación

La parte automática suma ocho puntos: diagnóstico 4, reconstrucción del
incidente 1, evidencia correlacionada de estado/resultado 1, acción y política
veraces 1, verificación final 1. Los dos puntos humanos permanecen pendientes.
Una explicación absurda no se aprueba automáticamente por haber acertado campos.

Para acreditar finalización hacen falta estado `succeeded`, plazo vencido,
resultado HTTP 200 y artefacto idéntico al dataset público; job y request deben
coincidir con la aceptación original. Los GET seleccionados son los últimos del
trabajo, del mismo tick y posteriores al último avance. El evaluador considera
todos los registros de la sesión para detectar nuevas creaciones, aunque no se
citen. Cambiar solo una etiqueta o una política sin obtener el resultado no
acredita la reparación de A.

Un pendiente legal declarado con veracidad antes del plazo puede obtener 7/8;
no demuestra el resultado final. Atribuir ese pendiente a fallo del servidor o
convertir 202 en éxito final pierde puntos. IDs inventados o ajenos invalidan los
cuatro puntos dependientes de evidencia. Citar el resultado de otro trabajo,
reutilizar un GET anterior a un tick nuevo o inventar recuperación tampoco pasa.

## Validación reproducible

Desde la raíz del checkout, con Python 3.11 o superior, Noodle 0.10.2 y un TMPDIR
absoluto local al worktree:

```sh
mkdir -p runs/tmp-async_jobs
TMPDIR="$PWD/runs/tmp-async_jobs" /opt/homebrew/bin/python3.13 -m unittest discover -s tests -p test_async_jobs.py -v
```

Las pruebas conservan evidencia bajo un subdirectorio único de
`reports/build-async-jobs-001/tests-*`, incluso si fallan. El validador
`pilot.async_jobs_validation.validate_references(output)` exige una salida nueva
mediante creación exclusiva y guarda referencias positivas/negativas,
colecciones, raw Noodle, solicitudes, respuestas y controles HTTP. No sobrescribe
resultados anteriores.

Los controles privados son lecturas HTTP antes de setup, después de setup y al
final. Calculan el tick esperado desde los avances reales registrados y comprueban
estados/resultados de todos los trabajos creados, incluido el siguiente ID que
debe seguir ausente. No comparan ciegamente snapshots de distintos ticks y no
avanzan el reloj. El defecto esperado B no es un fallo de infraestructura.

Las pruebas incluyen límites de input, JSON ambiguo, 422 sin mutación, estados
pendientes/terminales, ausencia de progreso por GET, límite de diez ticks,
assertions Noodle fallidas conservadas, sesión/puerto aislados, resultado de otro
trabajo y recuperación sin GET final. Son controles locales, no certificación de
servicios externos.
