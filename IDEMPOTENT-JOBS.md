# Idempotencia + operaciones asíncronas

Caso exploratorio con dos escenarios privados A/B y un único contrato público. Una exportación facturable pierde el 202 original después de aceptación real. El cliente reintenta, el trabajo avanza y el equipo debe decidir qué terminó y qué debe reconciliarse. Todos los datos son sintéticos.

A cambia la clave al reintentar: el servidor crea legítimamente un segundo job. Además, el worker del job original persiste dos entregas, aunque la clave original conserva un solo job. B conserva la clave, obtiene un replay 202 del mismo job y termina con una entrega. Ambos historiales contienen cuatro HTTP del mismo tipo y estados iniciales comparables; el ledger terminal falta del historial. La diferencia de clave explica la causa cliente, pero no permite inferir si el servidor duplicó efectos.

La composición exige atribución conjunta: contar tres entregas no distingue por sí mismo la creación causada por el cliente de la duplicación dentro del job original. El audit público correlaciona clave/cuerpo → job → artefacto y efectos reales. No devuelve diagnóstico, validez ni flags privados. El agente debe conservar las tres entregas observadas en el inventario de reconciliación; cambiar el seguimiento no borra ninguna.

## Interfaz

- `IdempotentJobsSession` y `serve_idempotent_jobs(variant)` en `pilot/idempotent_jobs.py`; variantes seleccionables exactamente A/B.
- `validate_references(output)` en `pilot/idempotent_jobs_validation.py`.
- `solve(tool, packet)` en `pilot/idempotent_jobs_reference.py`: no importa ningún módulo y solo recibe herramientas públicas y el paquete público. No recibe sesión, variante, fixtures ni oráculos.
- `public/idempotent_jobs.json` publica todos los schemas, garantías, reloj, causas independientes, acciones y límites.
- `rubrics/idempotent_jobs.json` separa 8 puntos automáticos de 2 puntos humanos pendientes.

La API local usa `127.0.0.1:0`, estado por sesión y reloj lógico. Cada lectura y avance del agente pasa por Noodle 0.10.2 y cuenta hacia diez HTTP. No hay sleeps de negocio. El setup usa cuatro HTTP separados y enmascara el primer 202 solo después de recibir aceptación real. El raw privado conserva la respuesta; las herramientas no muestran cuerpo perdido ni métricas internas del transporte.

`GET audit` es una consulta segura, exhaustiva y atómica para la intención. Un solo audit suficiente puede apoyar varios criterios. No se exige replay ni una receta de consultas. Si el agente elige replay, debe recuperar antes la correlación original mediante audit y conservar exactamente clave/cuerpo/job. Un 202 repetido es legal; un estado succeeded o un artefacto correcto aislados no prueban efecto único.

Los controles privados hacen GET HTTP real antes, tras el incidente y después; reconstruyen la evolución esperada con la traza de peticiones. La reconstrucción reutiliza el modelo de fixture; las pruebas de límites y los controles contrafactuales comprueban además obligaciones de idempotencia, finalización e inventarios. No es una implementación independiente del servidor.

## Reproducción

Desde el checkout asignado, con Python 3.11 o posterior y Noodle 0.10.2:

```sh
TMPDIR="$PWD/runs/tmp-idempotent_jobs" PYTHONDONTWRITEBYTECODE=1 /Users/carlos_montecinos/.pyenv/versions/3.14.3/bin/python3 -m unittest discover -s tests -p test_idempotent_jobs.py -v
TMPDIR="$PWD/runs/tmp-idempotent_jobs" PYTHONDONTWRITEBYTECODE=1 /Users/carlos_montecinos/.pyenv/versions/3.14.3/bin/python3 -m pilot validate --task idempotent_jobs --output reports/build-idempotent-jobs-001/validation-new
```

Crear previamente `runs/tmp-idempotent_jobs`; la carpeta de salida de validación debe ser nueva. La validación conserva errores, submissions, scores, transcript, HTTP requests/responses y raw de Noodle. No reintenta silenciosamente. Los controles contrafactuales aíslan cliente/servidor solo dentro del validador; no registran escenarios adicionales para evaluación.

La segunda validación completó 98 comprobaciones, sin fallos: A/B 8/8 en cuatro HTTP nuevos cada uno; la ruta alternativa con avances antes del audit usa tres. Se cubren causas coexistentes y aisladas, deduplicación del job con efectos duplicados, nuevo key inseguro, IDs inventados/ajenos, tipos estrictos, aceptación o estado tomados por efecto, reparación no probada, inventario de reconciliación incompleto, replay seguro y auditoría desactualizada tras avance. El resumen de construcción conserva las duraciones medidas y hashes.

## Alcance y límites

La revisión de dificultad previa motivó la correlación completa clave/job/efectos, la ausencia inicial del discriminante, el replay opcional y la reconciliación explícita. Esto corresponde a incidentes de exportación/envío facturable con pérdida de respuesta y worker que vuelve a confirmar un efecto. No es la suma de dos preguntas independientes: la misma lista de efectos debe separarse por la identidad conservada o cambiada de la operación.

La referencia es corta y determinista; sus cuatro HTTP no demuestran un aumento de dificultad ni generalización. IDs, dataset, tamaño y plazos son fijos. No se simulan múltiples workers reales, jitter, otros escritores o fallos de transporte no clasificados. No hay cancelación ni compensación. Los 120 segundos siguen siendo un presupuesto provisional, sin calibración de modelos en esta construcción. No se ejecutaron modelos ni se concedieron puntos humanos. La evaluación automática valida campos estructurados; la prosa corresponde al humano.
