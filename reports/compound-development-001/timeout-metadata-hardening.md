# Alcance de la pista técnica de respuestas perdidas

La revisión pública independiente observó que el HTTP inicial de idempotencia
estaba enmascarado con response=null y transport.outcome=timeout, pero conservaba
noodle_exit_code=0, failure_categories=[], http_time_ms y duración del HTTP interno.
El cuerpo y el status 201 solo estaban en el archivo raw privado. No se observó que
el bridge público entregara ese archivo o su contenido.

Los mismos indicadores aparecen en A/B/C; no identifican la variante ni el pedido,
pero dan una pista artificial de transporte interno exitoso en un ejercicio que
representa pérdida de entrega. No se puede medir retrospectivamente cuánto ayudó
esa pista a un modelo. Afecta a los tres intentos previos de idempotencia y a sus
referencias enmascaradas, no a las nueve aprobaciones de autorización/async/caché.
Los datos, notas automáticas, decisiones de Carlos y versiones congeladas previas
se conservan. No se recalificaron ni se declaró inválido un resultado por inferencia.

Para las futuras ejecuciones, Adapter.execute(mask_response=True) elimina esas
cuatro métricas del registro normalizado visible y mantiene el raw privado intacto.
Ahora admite también aceptación 202 para la composición idempotencia+async. El
timeout continúa siendo un hecho simulado del ejercicio y no infraestructura.

Validación previa a construir: un test HTTP real de 202 perdido demuestra cuerpo
privado, ausencia de métricas, setup separado y contador del agente sin consumo.
Seis tests de compatibilidad de idempotencia, incluidas 35 referencias y presupuesto,
pasan conservando sus diagnósticos y puntuaciones. Logs: lost-acceptance-tests.log
e idempotency-compatibility-tests.log. La matriz independiente 21/21 se ejecutó
ANTES del endurecimiento; no se presenta como una prueba del formato nuevo.
