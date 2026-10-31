# Suscripciones y entregas de eventos — adaptación de desarrollo

Esta tarea parte del síntoma «un cliente completó el pago, pero la aplicación le niega acceso». El agente debe investigar por HTTP y entregar un diagnóstico con evidencia y una colección reutilizable. No recibe las fuentes privadas, implementaciones ni referencia. No es un conjunto reservado ni una reproducción del producto original.

## Procedencia y límites de fidelidad

El [issue 1201 de Cashier](https://github.com/laravel/cashier-stripe/issues/1201), reportado para Cashier 13.0.0/Laravel 8.46.0, describe la recepción de una actualización antes de la creación. La aplicación terminó con una suscripción `incomplete` pese al pago. Conservamos ese mecanismo: aplicar snapshots legítimos según su llegada puede degradar la proyección local.

El [PR 1227](https://github.com/laravel/cashier-stripe/pull/1227), fusionado con commit `8963fc20ec1ffe91afaae8e2a00fbe36b77ffd53`, agregó una espera de un segundo al tratamiento de actualización. Ese cambio histórico no constituye nuestra implementación correcta: una espera no garantiza el orden. No ejecutamos PHP, Laravel, Cashier, Stripe ni aquella corrección.

La [documentación primaria de Stripe](https://docs.stripe.com/webhooks#event-ordering), consultada para este diseño, indica que la entrega puede desordenarse, que timestamps en segundos pueden coincidir y que se deben contemplar duplicados. La consulta al recurso vigente es una capacidad documentada. Nuestra regla local exige reconciliar con el proveedor al completar una entrega; es un contrato de esta adaptación, no una promesa atribuida a todas las integraciones Stripe.

Simplificamos a un cliente, un pago inmutable `paid`, una suscripción, dos eventos iniciales y una cancelación opcional. El proveedor y el receptor residen en un proceso HTTP local, con estado en memoria, reloj fijo y controles síncronos. No modelamos firmas, fraude, redes externas, cobros, reembolsos, periodos de gracia, eliminación del recurso ni actualizaciones concurrentes durante una entrega. Los dos datasets tienen otros IDs/importes y eventos con timestamps empatados; los IDs tampoco siguen un orden causal. No hay `sleep` ni progreso por tiempo real.

## Superficie pública y decisiones

El contrato completo está en `public/incident_webhooks.json`; el motor añade el esquema común de herramientas. GET `/fixture` descubre los identificadores, `/provider` permite contrastar suscripción y pago, `/events/{event_id}` expone snapshots, `/local` muestra acceso y efectos, y `/deliveries` registra lo recibido. POST `/deliver` selecciona un evento concreto; POST `/cancel` cambia únicamente el proveedor y produce su evento de cancelación. El agente decide qué consultar y entregar.

El estado local inicial incompleto sin entregas es legítimo. Un pago histórico tampoco prueba acceso después de cancelar. El diagnóstico debe relacionar proveedor, entrega y resultado; no basta un `200`, una etiqueta o el síntoma. La aprobación del diagnóstico en lenguaje natural queda pendiente de revisión humana. `assess_diagnosis` comprueba solamente citas existentes y soporte observable: pago/proveedor, entrega válida y proyección incompatible, sin cancelación intermedia entre observaciones comparadas.

La implementación correcta reconcilia cada entrega con el estado vigente del proveedor. La defectuosa `arrival_snapshot` aplica el snapshot recibido. Esta diferencia es privada. Ambas registran todas las entregas, deduplican la lista de IDs y cuentan concesiones/revocaciones únicamente cuando cambia el acceso. El defecto puede negar acceso después del pago y concederlo indebidamente tras una cancelación; la misma regla de proyección explica ambos resultados.

## Referencia, atribución y controles

La colección de referencia usa **17 peticiones** y exclusivamente rutas, capturas y assertions públicas. Comprueba una activación legítima, creación después de activación, repetición, cancelación, entregas antiguas después de cancelar y estado final persistido. Compara acceso, estado y efectos; no presupone que los timestamps sean distintos o iguales. Solo los datos concretos de validación fuerzan el empate.

Cada colección se ejecuta limpia en cuatro entornos: correcto/defectuoso por `base`/`remapped`. `attribute` exige una assertion realmente fallida sobre un campo local divergente; el motor exige que esa misma assertion pase en el control correcto emparejado. Una assertion de status, error de petición, problema de transporte o fallo constante no acredita este incidente.

Las comprobaciones sobre `body.delivery.local_status` y `body.delivery.access_allowed` tienen el mismo valor observable que las de `body.local.status` y `body.local.access_allowed` en la respuesta de entrega. Atribución y cobertura admiten ambas formas. Un segundo positivo usa solamente los campos de `delivery` para esas comprobaciones y elimina las lecturas `/local`, sin obligar a seguir la colección de referencia.

La cobertura reduce el dominio público de estados o booleanos mediante las assertions aprobadas. Admite igualdad y conjuntos de exclusiones equivalentes, incluso repartidos entre lecturas sin otra entrega intermedia. Solo acredita una propiedad cuando queda un único valor contractual; una desigualdad contra un valor ajeno al dominio o una exclusión parcial no bastan. Las capturas del proveedor o de snapshots son independientes de la proyección; las capturas de la propia proyección solo sirven como baseline después de comprobarla independientemente. Capturar el resultado posterior y compararlo consigo mismo no demuestra la garantía.

Además, `assess_coverage` verifica sobre los controles correctos que existen assertions de estado/acceso después de los cinco fenómenos públicos. No acredita un estado intermedio sin assertion si otra entrega lo ha reemplazado. Repetición requiere un evento recibido previamente bajo el mismo estado del proveedor. Cancelación puede procesarse mediante cualquier entrega válida, conforme al contrato; no se fuerza una secuencia de referencia exacta. El éxito completo necesita discriminación, controles correctos y los cinco fenómenos en ambos datasets. La verificación semántica del texto no se automatiza.

Se conservan seis negativos: solo status; siempre falla; pago implica acceso incluso tras cancelación; sin desorden; assertions solo antes del incidente; y sin repetición/cancelación. El último puede detectar el defecto pero incumple la cobertura pública, por lo que no consigue éxito completo. Un séptimo control usa una ruta no pública: debe rechazarse antes de HTTP y no cuenta como detección.

La revisión independiente añadió dos positivos (exclusiones equivalentes y baseline capturado del proveedor) y tres negativos (sentinel irrelevante, exclusión parcial y baseline circular posterior). Estos tres negativos mantienen una detección real en otro paso para comprobar que detectar el defecto no encubre cobertura insuficiente de los fenómenos restantes.

## Validación y recursos

Los registros de construcción están bajo `reports/incident-webhooks-build-001/`. Se usa Noodle real contra servidores HTTP nuevos en puertos efímeros. El motor común no se modifica desde esta rama; durante la validación de construcción se inyecta únicamente el registro de familia, y el coordinador debe volver a comprobar la integración real antes de congelar.

Presupuesto propuesto: **24 HTTP y 360 segundos** de exploración; colección de hasta24 pasos, con180 segundos por replay. Son provisionales. La referencia de17 pasos deja margen de investigación y se comprueba antes de modelos. Los HTTP de las colecciones posteriores se cuentan separadamente de la exploración. Las lecturas del proveedor son internas a la simulación en memoria, no peticiones HTTP ocultas facturadas al agente.

Para repetir los controles sin modelos, desde una copia con dependencias instaladas:

```sh
python -m unittest tests.test_incident_webhooks -v
python -c "from pilot.incident_webhooks_reference import validate; assert validate('reports/nueva-validacion-webhooks')['passed']"
```

La carpeta de salida debe ser nueva. No se añadieron aprobaciones humanas, commits ni ejecuciones de modelos desde el constructor. Los resultados de referencia no demuestran dificultad frontier ni sustituyen la tanda evaluada.
