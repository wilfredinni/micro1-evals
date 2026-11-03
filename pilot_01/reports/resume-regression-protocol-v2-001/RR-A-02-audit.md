# Auditoría de RR-A-02 — protocolo original intacto

El formato no quedó inequívoco y coherente en todos los canales: la prosa describe assertions como objetos, pero el esquema exacto recibido declaró `assertions: {"type":"array"}`, sin `items`. También dejó request/capture sin sus campos internos. La entrega original pasa ese esquema JSON Schema y es rechazada por el validador privado. La herramienta no exigía strings; tampoco los excluía en su esquema.

Se verificaron directamente thread/start, la entrada pública, los argumentos de item/tool/call (línea184), el rechazo (185) y tool/completed (186). Los46elementos eran strings JSON ya al llegar al coordinador. El rechazo fue `Unknown assertion operator or actual expression`: no señalaba el paso/índice, el tipo recibido ni el tipo esperado. No se ha demostrado que la CLI transformara objetos o que su presentación interna exigiera strings.

## Cronología comprobada

- Turno iniciado por el servidor: 2026-10-31T18:02:44.882000+00:00.
- Llamada submit iniciada: 2026-10-31T18:04:36.564000+00:00.
- La herramienta figura fallida a 2026-10-31T18:04:36.568000+00:00,111,686s después del inicio emitido; duración de herramienta3ms. El rechazo se envió entre estos eventos.
- Quedaban aproximadamente **8.09–8.31segundos**, no una medición exacta del coordinador: el runner original no registraba timestamps de envío/recepción. El intervalo asume reloj de pared estable, usa duración de sesión/turno y excluye márgenes imposibles de preparación/limpieza.
- Después aparecen eventos de moderación/consumo/límites y luego turn/interrupt al agotarse120s. No hay segunda entrega.

## Oportunidad de corregir

Había posibilidad técnica: un submit rechazado no cerraba la sesión ni gastaba HTTP, por lo que agotar las diez peticiones no impedía reenviar. El margen era breve y el error poco específico. RR-A-03 corrigió el mismo tipo de formato en5.990s, con un margen mayor; por tanto no cabe afirmar que corregir en ocho segundos fuera imposible. Tampoco puede asegurarse que RR-A-02 tuviera una oportunidad efectiva suficiente: no constan el inicio de una nueva generación tras el rechazo, su latencia ni una corrección parcial utilizable.

Se conservan **0/8**, terminación `budget_exhausted/wall_time` y humano pendiente/2. Resultado semántico: **no evaluado**. No hubo entrega aceptada ni replay. Esta auditoría no normaliza ni puntúa otra versión del plan y no atribuye una causa exclusiva al modelo, al tiempo o a la interfaz.

[Esquema, argumentos, rechazo, cronología y hashes exactos](RR-A-02-audit.json).
