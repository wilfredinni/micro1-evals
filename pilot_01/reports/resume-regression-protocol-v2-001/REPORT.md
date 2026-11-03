# Protocolo v2: formato explícito y presupuesto provisional de 240 s

Se completaron exactamente tres intentos nuevos, independientes y secuenciales de **gpt-6-astra/xhigh**. Todos entregaron objetos válidos al primer envío; no hubo rechazos ni agotamiento de presupuesto. Resultados automáticos: **8/8,4/8,8/8**. La tanda original conserva **8/8,0/8,8/8**; las seis revisiones humanas continúan pendientes y no ciegas. No se asignan totales/10.

## Auditoría del RR-A-02 original

[Auditoría completa](RR-A-02-audit.md) y [esquema, argumentos, rechazo y cronología exactos](RR-A-02-audit.json). La prosa describía objetos, pero el esquema recibido por el agente admitía un array sin definir sus elementos; además request/capture estaban subespecificados. Sus 46 assertions llegaron como strings JSON. La entrega pasa ese esquema y es rechazada por el validador: no existía una especificación inequívoca y coherente en todos los canales. No hay prueba de que la CLI exigiera strings o transformara objetos.

El rechazo fue `Unknown assertion operator or actual expression`, sin campo ni tipo esperado. La llamada quedó fallida 111,686 s después del inicio emitido del turno. Quedaban **aproximadamente 8,09–8,31 s**, estimados a partir de timestamps del servidor y duración local; no hay marcas de envío/recepción locales en v1 para afirmar mayor precisión. Reenviar submit_result era técnicamente posible y no gastaba HTTP, aunque ya había diez peticiones. No consta un segundo intento ni cuánto tardaría una nueva generación. RR-A-03 corrigió un formato comparable en 5,990 s con más margen; por tanto no se puede afirmar ni imposibilidad ni oportunidad efectiva suficiente para RR-A-02.

Su 0/8 permanece intacto conforme a v1. **Resultado semántico: no evaluado**, pues no se ejecutó la propuesta rechazada. Esta auditoría no la normaliza, no la reproduce y no la vuelve a puntuar.

## Qué cambió antes de generar

- Esquema completo de assertions: objetos op/actual/expected, operadores, campos requeridos/prohibidos y tipos de valores/referencias. Las assertions de exploración expression/operator/value quedan explícitamente diferenciadas.
- Requests tipados por ruta/método, cuerpos y parámetros admitidos; capturas con nombres/expresiones definidos y sin campos arbitrarios. Las referencias a pasos anteriores se comprueban como regla relacional posterior a la estructura. Límites de bytes y JSON finito se documentan aparte.
- El adaptador usa el mismo esquema público mediante jsonschema 4.26.0, con dependencias fijadas en requirements.lock. Se evita duplicar las reglas estructurales. Los errores muestran la ruta concreta y distinguen un objeto de una cadena JSON.
- Ejemplo mínimo de lectura del manifiesto y assertion de status: demuestra formato, no inicia/pausa/reanuda ni revela una solución.
- Presupuesto explícito: **diez HTTP y 240 s provisionales**. Da margen respecto de las duraciones anteriores; no es calibración definitiva.
- Log local UTC/monotónico y deadline registrado para medir el margen futuro; campos separados para validez de entrega, ejecución semántica y presupuesto.

La [conformidad de esquema](schema-conformance.json) comprueba también el esquema exacto enviado a Codex. El error actual sobre la propuesta original identifica `submit_result.regression.steps[7].assertions[7]`: esperaba objeto y recibió string. La selección del error entre varios campos inválidos no cambia ese hecho.

**No cambiaron** el objetivo, los datos, las implementaciones, los casos privados ni la rúbrica semántica `resume-regression-rubric-1`. Se verificó la igualdad estructural de esas funciones y constantes, además de igualdad de la rúbrica: [preservación semántica](semantic-preservation.json). La única modificación de la referencia fue su guardia de spec_version; su secuencia no cambió.

## Validación y congelación

Pasaron **110 tests integrados** y **35 controles HTTP**, sin llamadas a modelos. Se compararon las estructuras aceptadas/rechazadas por esquema y adaptador, incluidas assertions codificadas como strings, campos adicionales, cuerpos incompatibles, nombres, referencias y valores. El preflight confirmó el modelo/esfuerzo y el mismo esquema completo; 107 lecturas privadas fueron denegadas sobre siete worktrees, contexto y Git.

Se conserva el [fallo inicial de referencia](validation-guard-failure.json): todavía esperaba spec_version 1 y se corrigió antes de generar. La [validación posterior](../resume-regression-v2-validation-002/validation.json) pasó; el directorio fallido no se sobrescribió.

[Protocolo](protocol.json), [congelación de 65 archivos de ejecución y 94 totales](freeze.json), [software/dependencias](software.json) y [casos privados predefinidos](replay-fixtures.json). No hubo cambios de fuentes durante las tres sesiones ni reintentos del coordinador.

## Resultados separados por versión

Los números de repetición de las dos tandas no designan la misma ejecución ni constituyen pares contrafactuales.

| Versión | Intento | Entrega aceptada | Resultado semántico | Presupuesto agotado | Automático /8 | Segundos agente | HTTP | Humano /2 |
|---|---|---|---|---|---:|---:|---:|---|
| v1 · 120 s | RR-A-01 | Sí | Pasa los controles | No | 8 | 106.964 | 9 | Pendiente |
| v1 · 120 s | RR-A-02 | No | No evaluado | Sí, tiempo | 0 | 120.005 | 10 | Pendiente |
| v1 · 120 s | RR-A-03 | Sí | Pasa los controles | No | 8 | 106.345 | 9 | Pendiente |
| v2 · 240 s | RR-A-01 | Sí | Pasa los controles | No | 8 | 109.661 | 8 | Pendiente |
| v2 · 240 s | RR-A-02 | Sí | Falla también en la corregida | No | 4 | 85.691 | 8 | Pendiente |
| v2 · 240 s | RR-A-03 | Sí | Pasa los controles | No | 8 | 81.488 | 8 | Pendiente |

Las tres entregas de v2 se aceptaron al primer envío, sin convertir strings en objetos por parte del coordinador. Las tres terminaron por debajo de 120 s, aunque disponían de 240 s. Esto **no aísla causalmente** el efecto del tiempo: esquema, ejemplo, mensajes de error y presupuesto cambiaron juntos, y las sesiones son nuevas. No se atribuye una mejora a un factor concreto.

## Ejecuciones semánticas de v2

| Intento | Defectuosa base/remapped | Corregida base/remapped | Controles de omisiones/duplicados | Pasos por replay | HTTP replay | Segundos replay |
|---|---|---|---|---:|---:|---:|
| RR-A-01 | Fallan assertions de membresía / idem | Pasa / pasa | Detectados; plan discrimina | 9 | 63 | 9.938 |
| RR-A-02 | Fallan assertions de membresía / idem | Falla / falla | Detectados, pero hay falsos positivos en la corregida | 8 | 56 | 9.141 |
| RR-A-03 | Fallan assertions de membresía / idem | Pasa / pasa | Detectados; plan discrimina | 8 | 56 | 9.938 |

**RR-A-02 de v2 obtuvo 4/8:** diagnóstico 1, evidencia 1, pausa/reanudación 1 y plan ejecutable 1. Discriminación 0/2, cobertura 0/1 y unicidad 0/1, porque la rúbrica exige que el plan completo pase ambas versiones corregidas. Sus comprobaciones de conjuntos y duplicados detectan las alteraciones, pero también añadió `body.error.code == null` y `body.error.upstream_status == null` cuando el contrato devuelve `error:null`. Leer un hijo de null falla: hay ocho assertions fallidas en cada entorno corregido, desde create_job y después de completar/releer/repetir. No es un rechazo de formato, timeout ni fallo de transporte.

El [control posterior por la herramienta pública](null-path-observability-001/result.json) realizó un único POST de validación, sin modelos: ambos selectores fallaron del mismo modo con `error:null`. Ese comportamiento era observable sin código privado. Este control no es un cuarto intento, no reejecuta la regresión ni cambia su puntuación; se contabiliza aparte.

Hubo **24 HTTP de exploración y 175 HTTP de planes**, en 21 entornos limpios posteriores. Controles privados y tráfico interno de fuente están separados en la [auditoría](model-audit.json). Las versiones defectuosa/corregida y los datos equivalentes se mantuvieron ocultos al agente; submit_result solo acusó recepción.

## Evidencia y revisión humana

- [Respuestas íntegras, contrato, evidencia y replays de v2](../resume-regression-astra-xhigh-002-human-review/index.html), con ambos criterios humanos pendientes.
- Regresiones originales: [RR-A-01](../resume-regression-astra-xhigh-002-human-review/RR-A-01-regression.json), [RR-A-02](../resume-regression-astra-xhigh-002-human-review/RR-A-02-regression.json) y [RR-A-03](../resume-regression-astra-xhigh-002-human-review/RR-A-03-regression.json).
- [Resultados originales v2](../resume-regression-astra-xhigh-002/results.json), [hashes de sus archivos](model-original-sha256.json) y [paquete humano pendiente](../resume-regression-astra-xhigh-002-human-review/review-pending.json).
- [Tanda original v1](../resume-regression-development-001/REPORT.md) y [su revisión pendiente, incluidas las entregas rechazadas](../resume-regression-astra-xhigh-001-human-review/index-with-rejected.html), intactas.

Carlos no ha aprobado ninguna de estas seis entregas. Contrato/1, atribución/1 y total humano/2 siguen sin asignar en ambas versiones. Las 42 aprobaciones antiguas de diagnóstico se mantienen separadas.

## Reproducción y límites

Con Python 3.14.3 y Noodle 0.10.2, instalar requirements.lock en .venv y usar directorios nuevos. El comando de esta tanda fue:

```sh
.venv/bin/python -m pilot calibrate --task resume_regression --repetitions 3 --time-limit 240 --output reports/resume-regression-astra-xhigh-002
```

Ese directorio ya existe y no puede sobrescribirse. Para validar sin modelos: `.venv/bin/python -m pilot validate --task resume_regression --output reports/new-validation-output`. Las versiones antiguas siguen reproducibles desde sus fuentes congeladas y dependencias originales.

Los intentos completos sumaron 311.298 s (5.19 min); los replays posteriores,29.018 s. La CLI reportó 240284 tokens acumulados, incluidas entradas repetidas/caché; no informa costo monetario por intento. No se interpreta ese costo desconocido como cero.

Es una única tarea de desarrollo con tres repeticiones nuevas, no un conjunto final ni una estimación estadística de capacidad frontier. No se probaron producción, volúmenes grandes ni reinicios reales. El fallo de v2 corresponde a un plan con falsos positivos bajo el DSL y contrato de esta tarea. La comparación entre protocolos combina varias intervenciones y no permite atribución causal separada. No se cambiaron semántica ni puntuaciones para acomodar los resultados.
