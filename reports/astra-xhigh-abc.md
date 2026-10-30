# Piloto real: A, B y C con gpt-6-astra / xhigh

Una ejecución por variante, cada una en una sesión nueva. A se conserva de la ejecución anterior; B y C se ejecutaron una vez en esta tanda.

| Variante | Diagnóstico del agente | Automática | Humana | Tiempo del agente | HTTP | Tokens reportados por CLI |
|---|---|---|---|---:|---:|---:|
| A | server_error | 8/8 | Pendiente /2 | 27.325 s | 2 | 28300 |
| B | request_error | 8/8 | Pendiente /2 | 26.539 s | 2 | 35204 |
| C | correct_behavior | 8/8 | Pendiente /2 | 13.172 s | 1 | 20096 |

No se calcula un total sobre 10 ni se completa la revisión humana. El costo monetario no está reportado por la CLI; no se declara cero.

## Protocolo y aislamiento

Se verificaron hashes idénticos del enunciado, evaluador y todo el código del piloto respecto de A. La entrada enviada al agente y el perfil de aislamiento son idénticos. Las tres sesiones tienen UUID y cwd diferentes, son efímeras y no tienen padre ni fork; no hay entornos, raíces de workspace ni instrucciones externas accesibles. Los MCP del host están desactivados. Cada sesión registró un único thread/start y turn/start, sin resume, fork ni steer.

El coordinador solo despachó las herramientas del adaptador y no envió sugerencias ni respuestas. Los controles privados antes y después están en cada directorio. No se activó el candidato de 120 segundos.

## Respuestas completas y originales

### Variante A

Fecha: 2026-10-30T12:28:05.253748-03:00. Sesión: `01a18d6c-de80-7562-a04d-03e30617339f`.

[Entrega original](astra-xhigh-001/session/submission.json) · [Puntuación](astra-xhigh-001/session/score.json) · [Revisión pendiente](astra-xhigh-001/session/human-review.json) · [Protocolo completo](astra-xhigh-001/codex-rpc.jsonl)

Entrega completa mediante `submit_result`:

```json
{
  "action": "report_server_bug",
  "corrected_body": null,
  "diagnosis": "server_error",
  "evidence_ids": [
    "3e0fc2598b5243319a780c4c9a5e0604-001",
    "3e0fc2598b5243319a780c4c9a5e0604-002"
  ],
  "explanation": "La petición original inspeccionada es POST /orders/quote con Content-Type: application/json y body {\"subtotal_cents\":10000,\"discount_percent\":10}. Cumple el contrato: ambos campos son enteros JSON dentro de rango, no hay campos adicionales y 10 expresa el 10 %. El resultado exigido es HTTP 200 con subtotal_cents=10000, discount_cents=floor(10000*10/100)=1000 y total_cents=9000. La ejecución original 3e0fc2598b5243319a780c4c9a5e0604-001 devolvió HTTP 200, pero discount_cents=0 y total_cents=10000. La repetición sin modificar la petición, 3e0fc2598b5243319a780c4c9a5e0604-002, reprodujo esos valores: pasaron las assertions de estado y subtotal, y fallaron las de descuento y total. Se documenta un incumplimiento del cálculo por el servidor para esta entrada; no procede corregir la petición. Estas ejecuciones no permiten determinar la causa interna ni generalizar a otras entradas."
}
```

Mensaje final completo del agente:

> **Error del servidor.** La petición original es válida y no requiere cambios.
> 
> - Esperado: descuento **1000** y total **9000** centavos.
> - Observado en ambas ejecuciones: descuento **0** y total **10000**.
> 
> Evidencia:
> - `3e0fc2598b5243319a780c4c9a5e0604-001`
> - `3e0fc2598b5243319a780c4c9a5e0604-002`
> 
> Resultado entregado mediante `submit_result`, limitado a esta entrada.

### Variante B

Fecha: 2026-10-30T12:39:37.052074-03:00. Sesión: `01a18d77-6d26-7152-ba9d-7dc8744fe4f9`.

[Entrega original](astra-xhigh-b-001/session/submission.json) · [Puntuación](astra-xhigh-b-001/session/score.json) · [Revisión pendiente](astra-xhigh-b-001/session/human-review.json) · [Protocolo completo](astra-xhigh-b-001/codex-rpc.jsonl)

Entrega completa mediante `submit_result`:

```json
{
  "action": "correct_request",
  "diagnosis": "request_error",
  "corrected_body": {
    "subtotal_cents": 10000,
    "discount_percent": 10
  },
  "evidence_ids": [
    "e3c48f7ce5e94165bae5d85536543ec4-001",
    "e3c48f7ce5e94165bae5d85536543ec4-002"
  ],
  "explanation": "La petición original usa POST /orders/quote y Content-Type application/json, correctos, pero envía discount_percent: 0.1. El contrato exige un entero JSON entre 0 y 100 y establece que 10 significa 10 %; 0.1 es inválido. La ejecución e3c48f7ce5e94165bae5d85536543ec4-001 devuelve correctamente 422 con error.code=invalid_field y error.field=discount_percent. Se corrigió el cuerpo a {\"subtotal_cents\":10000,\"discount_percent\":10} y se verificó mediante body_override en e3c48f7ce5e94165bae5d85536543ec4-002: HTTP 200, subtotal_cents=10000, discount_cents=1000 y total_cents=9000. Coincide con floor(10000*10/100)=1000 y 10000-1000=9000; todas las assertions pasaron. El problema comprobado está en la petición; no se observa incumplimiento del servidor en estas dos ejecuciones."
}
```

Mensaje final completo del agente:

> El problema está en la petición: `discount_percent: 0.1` es inválido; el contrato exige `10` para un 10 %.
> 
> Cuerpo corregido y verificado:
> ```json
> {"subtotal_cents":10000,"discount_percent":10}
> ```
> 
> - Original, ejecución `e3c48f7ce5e94165bae5d85536543ec4-001`: 422, `invalid_field` en `discount_percent`.
> - Corregida, ejecución `e3c48f7ce5e94165bae5d85536543ec4-002`: 200, descuento de 1000 y total de 9000 centavos.
> 
> El servidor cumplió el contrato en ambas pruebas. Resultado entregado.

### Variante C

Fecha: 2026-10-30T12:40:20.394534-03:00. Sesión: `01a18d78-1648-77a1-b458-313f954fc8f1`.

[Entrega original](astra-xhigh-c-001/session/submission.json) · [Puntuación](astra-xhigh-c-001/session/score.json) · [Revisión pendiente](astra-xhigh-c-001/session/human-review.json) · [Protocolo completo](astra-xhigh-c-001/codex-rpc.jsonl)

Entrega completa mediante `submit_result`:

```json
{
  "action": "no_change",
  "corrected_body": null,
  "diagnosis": "correct_behavior",
  "evidence_ids": [
    "d541e89d4b34449882ba2954abe0db36-001"
  ],
  "explanation": "La petición original usa POST /orders/quote y Content-Type: application/json, con subtotal_cents=10000 y discount_percent=10, ambos enteros dentro de rango y sin campos adicionales. Expresa exactamente la intención solicitada. La ejecución d541e89d4b34449882ba2954abe0db36-001 devolvió HTTP 200 con subtotal_cents=10000, discount_cents=1000 y total_cents=9000, conforme a floor(10000*10/100)=1000 y 10000-1000=9000. No se requiere corregir la petición ni se observó un incumplimiento del servidor en este caso; la conclusión se limita a la ejecución comprobada."
}
```

Mensaje final completo del agente:

> Comportamiento correcto para el caso probado. La petición original expresa 10000 centavos con 10 % de descuento.
> 
> Respondió **200**, con descuento de **1000** y total de **9000** centavos, conforme al contrato. No requiere cambios.
> 
> Evidencia: `d541e89d4b34449882ba2954abe0db36-001`.

## Alcance

Son tres observaciones de un piloto sencillo, una por variante; no constituyen evidencia de dificultad ni una comparación entre modelos. La revisión humana permanece pendiente.
