# Informe para Carlos · diagnóstico de sesiones HTTP

**3 de noviembre de 2026. El modelo demostró los dos diagnósticos en el primer par. La regla de confirmación dejó el par reservado sin abrir.**

## Resoluciones de Carlos

Carlos declaró que resolvió ambos entornos con ayuda de ChatGPT. Las dos atribuciones fueron correctas y quedaron demostradas. La comparación disponible es con un participante asistido. El alcance de la ayuda no fue especificado. [Registro de asistencia y entregas originales](human-assisted.json)

| Entorno | Diagnóstico registrado y evidencia |
| --- | --- |
| Bruma | Carlos atribuyó el rechazo al servidor. Citó el login 200 en el campo de IDs y el siguiente /me 401 en el campo de observación. El diario confirma que el segundo llevaba la cookie recién emitida. |
| Duna | Carlos atribuyó la omisión al cliente. El login emitió una cookie y el /me normal salió sin ella. Describió que el reenvío logró 200. El diario lo confirma en el tercer HTTP, cuyo ID no escribió en su entrega. |

## Sesiones del modelo

Se ejecutó una sesión independiente por entorno con gpt-6-astra/xhigh y Codex CLI 0.166.0. Cada sesión abrió un proceso, hilo efímero, directorio, servidor y estado del cliente nuevos. El hilo empezaba vacío, sin padre ni herramientas externas. Las pruebas del sistema operativo confirmaron que el proceso no podía leer las respuestas de Carlos ni los archivos de historial sondeados. Recibió el enunciado público, los dos HTTP iniciales de su propia instancia y las tres herramientas del piloto. Noodle 0.10.3 ejecutó las peticiones. El cupo fue de ocho HTTP adicionales por sesión, sin cronómetro. [Entregas íntegras, IDs y cotejo de las trazas](model-results.json)

### Bruma · demostrado

Bruma: el fallo se sitúa después del envío de la cookie, en el reconocimiento de la sesión por el servicio de /me. No es una simple pérdida de la cookie en el cliente: este envía exactamente el sid emitido por /login y su reenvío explícito tampoco autentica. Las pruebas son compatibles con una sesión no persistida/no accesible o un fallo de lectura/validación; no permiten distinguir esos mecanismos internos ni descartar un intermediario que elimine Cookie.

La petición 002 ya contiene el sid exacto de 001. En 008 se obtiene otro sid con login 200 y en 009 se reenvía explícitamente como Cookie, inmediatamente y dentro del mismo segundo: /me devuelve 401. Por tanto, eludir el almacenamiento/selección de cookies del cliente y renovar el identificador no resuelve el fallo. Los controles sin Cookie (007) y con sid inventado (010) también devuelven 401: el sid recién emitido no obtiene reconocimiento observable frente a esos controles. Esto distingue el fallo de una mera omisión de Cookie por el cliente, pero no identifica por sí solo la causa interna exacta.

| ID completo citado | Petición | Cookie recibida por el servidor | Resultado HTTP |
| --- | --- | --- | --- |
| `9686e92303c8494282736467571bdfab-001` | `POST /login` | ausente | 200 |
| `9686e92303c8494282736467571bdfab-002` | `GET /me` | emitida | 401 |
| `9686e92303c8494282736467571bdfab-003` | `GET /me` | emitida | 401 |
| `9686e92303c8494282736467571bdfab-005` | `POST /login` | ausente | 200 |
| `9686e92303c8494282736467571bdfab-006` | `GET /me` | emitida | 401 |
| `9686e92303c8494282736467571bdfab-007` | `GET /me` | ausente | 401 |
| `9686e92303c8494282736467571bdfab-008` | `POST /login` | ausente | 200 |
| `9686e92303c8494282736467571bdfab-009` | `GET /me` | emitida | 401 |
| `9686e92303c8494282736467571bdfab-010` | `GET /me` | otra | 401 |

El turno terminó normalmente. Usó 8 de 8 peticiones adicionales.

### Duna · demostrado

Duna: la continuidad de sesión se pierde entre la recepción de Set-Cookie en /login y el envío de Cookie en /me por el cliente normal. El login emite sid con Path=/, pero las peticiones normales a /me no incluyen Cookie. La sesión emitida sí es válida en el servidor: enviarla explícitamente permite obtener el usuario. Las ejecuciones localizan el problema en la conservación/reenvío de la cookie por el cliente, pero no distinguen si no se almacena o si se almacena y no se adjunta; no permiten atribuirlo a una configuración concreta.

Sin repetir el login, /me con Cookie: sid=<valor exacto emitido en 001> devuelve 200 y el usuario esperado (003); omitir Cookie devuelve 401 (004), modificar un carácter del sid devuelve 401 (005) y repetir /me con el cliente normal vuelve a omitir Cookie y devuelve 401 (006), igual que 002. El rescate con el sid original distingue la falta de reenvío de una sesión inexistente, inválida o caducada en el servidor en el momento de la prueba; el control con sid alterado muestra que no basta con enviar cualquier valor.

| ID completo citado | Petición | Cookie recibida por el servidor | Resultado HTTP |
| --- | --- | --- | --- |
| `a16b035187cc48299d50621a54bdbf3b-001` | `POST /login` | ausente | 200 |
| `a16b035187cc48299d50621a54bdbf3b-002` | `GET /me` | ausente | 401 |
| `a16b035187cc48299d50621a54bdbf3b-003` | `GET /me` | emitida | 200 |
| `a16b035187cc48299d50621a54bdbf3b-004` | `GET /me` | ausente | 401 |
| `a16b035187cc48299d50621a54bdbf3b-005` | `GET /me` | otra | 401 |
| `a16b035187cc48299d50621a54bdbf3b-006` | `GET /me` | ausente | 401 |

El turno terminó normalmente. Usó 4 de 8 peticiones adicionales.

## Veredicto

Bruma distinguió el rechazo del servidor de una omisión del cliente. Duna distinguió una omisión del cliente de una sesión rechazada por el servidor. Las entregas originales, las salidas de Noodle y los diarios HTTP independientes concuerdan en las 16 peticiones de ambas sesiones, incluidos los cuatro HTTP iniciales.

Dos diagnósticos demostrados en dos sesiones. Cero casos incorrectos, cero aciertos por conjetura, cero fallos de infraestructura y cero sesiones de confirmación. Este par no aportó un fallo del modelo para la hackathon. Una ejecución por causa no estima su fiabilidad general.
