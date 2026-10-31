# Regresiones de incidentes reales — desarrollo

Tres adaptaciones locales pequeñas miden la investigación de un síntoma y la construcción de una regresión que detecte un incumplimiento y acepte una implementación correcta. No se ejecutan Cashier/Stripe, GitLab ni MinIO. No son tareas finales reservadas ni modifican los resultados de diagnóstico, regresiones v1/v2/v3 o generación de colecciones anteriores.

## Procedencia y alcance

| Tarea | Fuente primaria | Mecanismo conservado | Simplificación |
|---|---|---|---|
| Suscripciones/webhooks | [Cashier1201](https://github.com/laravel/cashier-stripe/issues/1201), [PR1227](https://github.com/laravel/cashier-stripe/pull/1227), [Stripe](https://docs.stripe.com/webhooks) | Eventos legítimos llegan fuera de orden y cambian incorrectamente la proyección local | Un cliente, proveedor sintético y entregas HTTP explícitas; no cobros, firmas ni colas reales. Timestamps empatados y cancelación documentada. No se usa sleep como garantía. |
| Aprobaciones/commits | [GitLab580182](https://gitlab.com/gitlab-org/gitlab/-/issues/580182) | Nuevo contenido puede fusionarse mientras la invalidación de aprobaciones está pendiente | Commits inmutables, cola manual y merge local; el orden se controla sin carreras de velocidad ni ejecutar GitLab. |
| Condiciones/lecturas | [MinIO21603](https://github.com/minio/minio/issues/21603), [PR21653](https://github.com/minio/minio/pull/21653) | Un error al verificar metadatos permite omitir precondiciones y cambiar datos | Fallo lógico de lectura con escritura disponible; no discos, quorum físico, multipart ni MinIO real. El efecto se demuestra por HTTP y lectura posterior. |

Cada familia documenta fidelidad, diferencias y controles en `INCIDENT-WEBHOOKS.md`, `INCIDENT-APPROVALS.md` e `INCIDENT-STORAGE.md`. Los enlaces y soluciones quedan en el entorno del coordinador. La sesión evaluada recibe únicamente el contrato público, el síntoma, herramientas y esquema de entrega.

## Protocolo

- `gpt-6-astra`, esfuerzo `xhigh`, Codex CLI0.166.0 mediante la suscripción existente. No sustitución de modelo. Noodle0.10.2.
- Tres sesiones nuevas por tarea validada: orden webhooks, aprobaciones, almacenamiento, repetido tres veces. Nueve intentos si las tres tareas pasan. Sesiones secuenciales y sin reintentos del coordinador; cualquier bloqueo se documenta antes de congelar las tareas válidas.
- Exploración: **24 HTTP y 360 segundos provisionales**. Las referencias necesitan17,17y21 peticiones, por lo que diez HTTP no permiten cubrir razonablemente todas las obligaciones. El límite temporal mantiene el margen actual de generación y se verifica con referencias; no constituye calibración definitiva.
- Colección: **hasta24 pasos,16 assertions/capturas por paso y65536bytes JSON**; hasta **180segundos por replay**. La ejecución posterior se cuenta aparte y no consume el presupuesto exploratorio.
- Por tarea: una implementación defectuosa y una correcta, cada una con datos `base` y `remapped`. Cada replay inicia un servidor nuevo y estado limpio en un puerto libre. Los identificadores y valores cambian; no se reutilizan datos de la exploración.
- El adaptador expone solo `run_request` y `submit_result`. El agente entrega `diagnosis` libre, `evidence_ids`, `collection` y `explanation`. No necesita YAML; el compilador existente genera tests y capturas Noodle.
- El contrato especifica tipos, rutas, campos, errores y cobertura. Un ejemplo mínimo ilustra formato sin dar la solución. Campos ausentes o atravesar null fallan; no equivalen a un campo existente con null. Las reglas no dependen de conocimientos privados.
- Sin shell, archivos, navegador, plugins, memorias ni conversación heredada en sesiones evaluadas. Se bloquean todos los worktrees y Git, y se prueban accesos a código, soluciones e informes privados antes de cada sesión. Las fuentes externas no se muestran al modelo.
- Se guardan argumentos antes de ejecutar herramientas, respuestas, rechazos, eventos de CLI, checkpoints y todos los intentos. Agotamiento, cancelación, interrupción sin causa demostrada, infraestructura y error del evaluador se registran por separado.

## Métricas y revisión humana

`rubrics/real_incidents.json` define métricas sin escala /8 ni /2:

1. Validez de entrega y ejecución. Una propuesta no aceptada tiene regresión **no evaluada**; un error de petición, captura, transporte o preparación no recibe crédito por detectar el defecto.
2. Soporte diagnóstico: verifica citas existentes y un testigo observable definido por la familia. No juzga automáticamente la semántica del texto ni exige frases concretas. Una misma ejecución puede aportar varias comprobaciones cuando contiene suficiente evidencia.
3. Detección: assertion realmente fallida sobre el efecto afectado por una violación demostrada en HTTP/estado y que pasa en el control correcto emparejado. Status HTTP por sí solo no demuestra el efecto persistido. Se reporta cada implementación/dataset; detección familiar exige ambos datos.
4. Falsos positivos: cualquier assertion fallida en una implementación correcta. Cualquier falso positivo impide éxito completo.
5. Cobertura: los fenómenos exigidos públicamente se comprueban sobre ejecuciones correctas. Se publican los checks omitidos. No basta detectar por accidente un defecto sin probar los controles legítimos y casos documentados.
6. Éxito de regresión: ejecución válida, ambos controles correctos aprobados, defecto detectado en ambos datos y cobertura pública completa. Éxito automático del intento añade soporte diagnóstico; sigue sin equivaler a aprobación humana.
7. Tiempo, llamadas exploratorias, llamadas de replay, terminación e incidencias permanecen separados.

La revisión humana queda pendiente para cada nuevo intento: aplicación del contrato, atribución de la explicación a la evidencia y garantías/límites de la regresión. No se asignan puntos ni aprobaciones por el coordinador. Los resultados históricos permanecen intactos.

## Validación, congelación y reproducción

Antes de modelos se ejecutan por HTTP real referencias correctas, negativas, controles legítimos, cambios de datos y pruebas del evaluador. Un revisor independiente examina contratos, fidelidad, observabilidad y aislamiento. Los hallazgos se resuelven y documentan antes de congelar.

```sh
.venv/bin/python -m pilot validate --task incident_webhooks --output reports/nueva-validacion-webhooks
.venv/bin/python -m pilot validate --task incident_approvals --output reports/nueva-validacion-aprobaciones
.venv/bin/python -m pilot validate --task incident_storage --output reports/nueva-validacion-almacenamiento
.venv/bin/python -m unittest discover -s tests -v
```

Estas comprobaciones no llaman al modelo. Los directorios deben ser nuevos. La congelación incluye código, contratos, herramientas expandidas, rúbrica, referencias, datasets, defectos, tests, presupuestos y hashes. `incident-batch` exige una congelación validada y comprueba sus hashes antes de cada intento:

```sh
.venv/bin/python -m pilot incident-batch --freeze reports/real-incidents-development-001/freeze.json --output reports/real-incidents-astra-xhigh-001
```

No se ajustan tareas después de observar respuestas. Un error material del evaluador detiene la tanda afectada y se conserva como tal; no se corrige silenciosamente ni se atribuye al modelo. Un bloqueo previo de una tarea permite continuar con las demás válidas. La CLI informa tokens pero no costo monetario por intento ni una versión fechada del modelo; no se supone costo cero. No se publica ni envía una submission.
