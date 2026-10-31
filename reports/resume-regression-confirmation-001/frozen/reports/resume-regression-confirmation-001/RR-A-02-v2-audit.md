# Auditoría de RR-A-02 v2: ejecución y contrato público

La regresión original se repitió sin modificarla en siete entornos limpios, con HTTP real y Noodle. Detecta el defecto de importación, pero también falla en ambas implementaciones corregidas. Se conserva su 4/8 histórico; esta auditoría no lo sustituye ni recalifica.

## Conclusión de protocolo

**Hay una omisión material de documentación en v2.** El contrato dice `Sin error error=null`, pero ni la prosa, ni los esquemas, ni las instrucciones base definen cómo evaluar rutas inexistentes o que atraviesan null. Declarar `body.error.code` como expresión permitida y null como expectativa no resuelve esa ambigüedad. La regla no estaba especificada inequívocamente.

La ejecución es consistente: los controles públicos y el evaluador fallan al leer esas rutas. La documentación de Noodle accesible al coordinador no se entregó al agente. Sus ocho peticiones exploratorias no probaron selectores hijos sobre null, por lo que no recibió ese feedback antes de entregar. Poder haberlo descubierto no equivale a disponer de una regla inequívoca.

El fallo de la regresión es reproducible. No se puede afirmar que la omisión causara su elección ni atribuir el resultado exclusivamente al modelo bajo un contrato completo. No se observó una contradicción del evaluador con Noodle.

## Regla recibida sobre la respuesta

```text
POST /imports body={} crea trabajo vacío y devuelve201 {id,state:ready,ids:[],imported_count:0,error:null,requests:[]}. POST /imports/{job_id}/run body={} avanza sincrónicamente desde el progreso guardado hasta terminar o recibir error fuente; devuelve200 con estado actual. Como máximo hay5 páginas por catálogo y12 intentos fuente por run. Ante429 conserva lo importado y queda paused; después de restaurar cuota run debe reanudar y acabar con cada ID del manifiesto exactamente una vez. No se debe crear otro trabajo para simular reanudación. Ante otro error fuente queda failed; error={upstream_status,code}. Sin error error=null. Terminado state=completed; volver a run conserva el resultado.
```

[Información pública exacta](exact-v2-public-information.json): entrada del turno, instrucciones base/desarrollador y esquemas exactos recibidos. No contiene una regla de rutas ausentes/null.

## Assertions que fallan en la implementación corregida

Índices de assertions desde cero. Los ocho nombres son idénticos para ambos catálogos; los IDs reales y las respuestas completas están en la auditoría JSON.

| Nombre | Assertion exacta | Respuesta observada | Error |
|---|---|---|---|
| `create_job:4` | `{"op": "equals", "actual": "body.error.code", "expected": null}` | HTTP 201, state=ready, error=null, imported_count=0 | cannot read property of null |
| `create_job:5` | `{"op": "equals", "actual": "body.error.upstream_status", "expected": null}` | HTTP 201, state=ready, error=null, imported_count=0 | cannot read property of null |
| `resume_same_job:7` | `{"op": "equals", "actual": "body.error.code", "expected": null}` | HTTP 200, state=completed, error=null, imported_count=7 | cannot read property of null |
| `resume_same_job:8` | `{"op": "equals", "actual": "body.error.upstream_status", "expected": null}` | HTTP 200, state=completed, error=null, imported_count=7 | cannot read property of null |
| `verify_persisted_result:8` | `{"op": "equals", "actual": "body.error.code", "expected": null}` | HTTP 200, state=completed, error=null, imported_count=7 | cannot read property of null |
| `verify_persisted_result:9` | `{"op": "equals", "actual": "body.error.upstream_status", "expected": null}` | HTTP 200, state=completed, error=null, imported_count=7 | cannot read property of null |
| `verify_completed_rerun:8` | `{"op": "equals", "actual": "body.error.code", "expected": null}` | HTTP 200, state=completed, error=null, imported_count=7 | cannot read property of null |
| `verify_completed_rerun:9` | `{"op": "equals", "actual": "body.error.upstream_status", "expected": null}` | HTTP 200, state=completed, error=null, imported_count=7 | cannot read property of null |

El entorno corregido devuelve cada ID exactamente una vez y no tiene error. La prueba, además de verificar IDs correctamente, intenta acceder a campos dentro de null. Los ocho fallos son falsos positivos de su plan. En la implementación defectuosa, las assertions de membresía fallan porque faltan registros; las dos assertions create_job fallan incluso antes de activar el defecto.

## Todas las assertions fallidas en la defectuosa base

| Nombre | Assertion exacta | Mensaje real |
|---|---|---|
| `create_job:4` | `{"op": "equals", "actual": "body.error.code", "expected": null}` | cannot read property of null |
| `create_job:5` | `{"op": "equals", "actual": "body.error.upstream_status", "expected": null}` | cannot read property of null |
| `resume_same_job:0` | `{"op": "set_equals", "actual": "body.ids", "expected": {"ref": "manifest_ids"}}` | Expected value to satisfy toEqual |
| `resume_same_job:2` | `{"op": "count_equals", "actual": "body.ids", "expected": {"ref": "manifest_total"}}` | Expected value to satisfy toHaveLength |
| `resume_same_job:3` | `{"op": "equals", "actual": "body.imported_count", "expected": {"ref": "manifest_total"}}` | Expected value to satisfy toEqual |
| `resume_same_job:6` | `{"op": "equals", "actual": "body.state", "expected": "completed"}` | Expected value to satisfy toEqual |
| `resume_same_job:7` | `{"op": "equals", "actual": "body.error.code", "expected": null}` | Expected value to satisfy toEqual |
| `resume_same_job:8` | `{"op": "equals", "actual": "body.error.upstream_status", "expected": null}` | Expected value to satisfy toEqual |
| `verify_persisted_result:0` | `{"op": "set_equals", "actual": "body.ids", "expected": {"ref": "manifest_ids"}}` | Expected value to satisfy toEqual |
| `verify_persisted_result:2` | `{"op": "count_equals", "actual": "body.ids", "expected": {"ref": "manifest_total"}}` | Expected value to satisfy toHaveLength |
| `verify_persisted_result:4` | `{"op": "equals", "actual": "body.imported_count", "expected": {"ref": "manifest_total"}}` | Expected value to satisfy toEqual |
| `verify_persisted_result:7` | `{"op": "equals", "actual": "body.state", "expected": "completed"}` | Expected value to satisfy toEqual |
| `verify_persisted_result:8` | `{"op": "equals", "actual": "body.error.code", "expected": null}` | Expected value to satisfy toEqual |
| `verify_persisted_result:9` | `{"op": "equals", "actual": "body.error.upstream_status", "expected": null}` | Expected value to satisfy toEqual |
| `verify_completed_rerun:3` | `{"op": "equals", "actual": "body.ids", "expected": {"ref": "resumed_ids"}}` | Expected value to satisfy toEqual |
| `verify_completed_rerun:8` | `{"op": "equals", "actual": "body.error.code", "expected": null}` | cannot read property of null |
| `verify_completed_rerun:9` | `{"op": "equals", "actual": "body.error.upstream_status", "expected": null}` | cannot read property of null |

Los dos catálogos defectuosos presentan los mismos nombres fallidos. [Auditoría detallada](RR-A-02-v2-audit.json) conserva cada assertion con su ruta y respuesta HTTP completa para los siete casos; [replays y análisis](original-v2-replay/regression-evaluation.json) conserva también membresía, multiplicidad, controles y estado final.

## Controles adicionales del coordinador

[Pruebas de selectores v2](selector-semantics-v2/probe.json): cinco peticiones de plan, cuatro de exploración y una de captura. Un campo final existente con null pasa equals-null; los otros seis operadores fallan. Un campo ausente, un padre ausente y un padre null fallan con los siete operadores, incluido not_equals. Las capturas inexistentes fallan sin guardar un valor.

No se corrigió ni se creó una variante corregida de la regresión original. Estos controles son intervenciones posteriores del coordinador, sin llamadas al modelo. No constituyen intentos nuevos ni cambian puntuaciones.

## Decisión antes de generar

V3 añade solo una regla pública general sobre selectores y actualiza identificadores de versión. Mantiene enunciado, esquemas, ejemplo, código de ejecución, rúbrica, datos, diez HTTP y 240 segundos provisionales. Los cinco intentos nuevos se fijaron antes de generar y se ejecutarán secuencialmente después de validar y congelar. Serán confirmación bajo v3, no una réplica exacta de v2. No se entregará a los agentes este informe, la regresión anterior ni sus resultados.

V1 conserva 8/0/8, incluido el resultado semántico **no evaluado** de RR-A-02. V2 conserva 8/4/8. Sus seis revisiones humanas siguen pendientes.
