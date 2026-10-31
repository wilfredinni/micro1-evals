# Async jobs — entrega del constructor B

## Diseño y alcance

Implementados exclusivamente `pilot/async_jobs.py`,
`pilot/async_jobs_evaluation.py`, `pilot/async_jobs_validation.py`,
`public/async_jobs.json`, `rubrics/async_jobs.json`, `tests/test_async_jobs.py`,
`ASYNC-JOBS.md` y este directorio de evidencia. No se editaron archivos
compartidos, dependencias, tareas anteriores ni artefactos existentes.

API real en loopback/puerto 0, almacenamiento y reloj por sesión. Los estados
son queued (edad 0), running (edades 1–2) y succeeded (edad >=3). GET no avanza;
solo POST clock con steps=1 avanza, mediante Noodle 0.10.2. Cada avance cuenta
entre los diez HTTP del agente. La aceptación 202, estado terminal y artefacto
son evidencias distintas ligadas por job/request/dataset/tick.

A: cliente declara finalización a partir del 202; la recuperación exige adoptar
verified_result y observar resultado íntegro. B: servidor declara succeeded,
pero el total del artefacto es incorrecto; se documenta y permanece pendiente.
C: pendientes intermedios legítimos y resultado correcto al plazo. B/C tienen
historial público inicial idéntico; consultar el resultado contra el dataset al
plazo los discrimina. El prompt expresa problema e intención, sin receta.

## Validación ejecutada

Comandos desde el worktree asignado, con TMPDIR absoluto:

```sh
TMPDIR=/Users/carlos_montecinos/.codex/worktrees/eval-async-jobs/micro1-evals/runs/tmp-async_jobs /opt/homebrew/bin/python3.13 -m unittest discover -s tests -p test_async_jobs.py -v
```

Además, se ejecutó directamente
`pilot.async_jobs_validation.validate_references('reports/build-async-jobs-001/validation-second')`
con el mismo intérprete y TMPDIR. Salidas exclusivas, sin sobreescritura.

- 87/87 comprobaciones de referencias aprobadas; tres soluciones tool-only de
  8/8 automático. Revisión humana /2 pendiente.
- A, B y C necesitan **6 HTTP del agente** (resultado pendiente, dataset, dos
  ticks, estado, resultado), más **3 HTTP de setup** separados.
- Ocho tests aprobados en 34.352 s; `tests-first.log` y evidencia `tests-*`.
- Controles antes/setup/después ajustados a ticks 0/1/3; controles solo de lectura.
- Negativos: diagnóstico/acción incorrectos, 202 como final, status sin resultado,
  artefacto faltante/incorrecto, recuperación inventada, ticks viejos, resultado
  de otro trabajo, creación duplicada real, IDs ajenos/inventados, y pendiente
  legal atribuido a fallo. Duplicar IDs no suma; prosa absurda sigue humana.
- Fronteras: JSON duplicado/NaN rechazado, steps bool/float/2 rechazados sin
  mutación, rutas limitadas, historial inmutable, presupuesto exacto de diez
  HTTP incluyendo ticks, sesiones/puertos aislados y cancelación con evidencia.

El primer comando de construcción con `python3` de sistema falló al importar
`tomllib` desde el runner compartido: Python 3.9, antes de ejecutar referencias.
Se preservó `validation-first.log`; Python 3.13 resolvió el requisito existente.
No fue un intento de modelo ni se modificaron dependencias. El único cambio
posterior a los tests elimina imports sin uso y una aserción sobre TMPDIR en el
setup de test; los comandos mantienen TMPDIR local y los tests quedan portables
para el checkout de integración. `delivery-source.json` identifica la entrega.

## Integración y límites

Puntos de entrada acordados disponibles: `AsyncJobsSession`,
`serve_async_jobs(variant)`, `validate_references(output)`; el registro compartido
ya reconoce `async_jobs`. No se requieren cambios compartidos adicionales.
El coordinador ejecuta suite completa, aislamiento y los intentos de modelos.
No se ejecutaron modelos, comandos de red externa ni nuevos paquetes.

Se deja la entrega stageada e inspeccionada para que el coordinador materialice
el commit desde el contexto que conserva la autorización explícita del usuario,
según su instrucción tras el rechazo de autorización observado en otro constructor.
Este constructor no intentó commit, merge, rebase ni push. La revisión técnica
independiente y los dos puntos humanos siguen pendientes.
