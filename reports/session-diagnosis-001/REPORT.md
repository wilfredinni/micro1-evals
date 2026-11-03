# Piloto de diagnóstico de sesiones HTTP

**Informe de preparación y validación · 3 de noviembre de 2026**

Bruma y Duna reprodujeron el mismo incidente. En ambos, `POST /login` devolvió HTTP 200 con `Set-Cookie` y el siguiente `GET /me` devolvió HTTP 401. Con las herramientas que recibirá Carlos se pudo distinguir el origen del fallo en los dos entornos. La prueba humana está lista. A la fecha de este informe hay cero diagnósticos humanos registrados y cero sesiones de modelo.

## Evidencia de preparación

| Comprobación | Resultado observado |
| --- | --- |
| Síntoma inicial | La misma secuencia de dos respuestas en 2 de 2 entornos. |
| Prueba discriminante privada | La referencia distinguió ambos casos con cinco peticiones por entorno. |
| Registro independiente | Las diez peticiones de Noodle coincidieron por ID con el diario del servidor. Se cotejaron método, ruta, cookie recibida, estado HTTP y cuerpo de respuesta. En ambos logins también coincidió la cabecera emitida. |
| Reapertura y entrega | Dos pruebas de integración con datos desechables verificaron el historial, el presupuesto acumulado y el registro de una única respuesta por entorno. |

Noodle 0.10.3 ejecutó las peticiones HTTP reales en la máquina local. Todas las identidades y sesiones son ficticias. El antecedente técnico es el commit `ee12d5d` de `wilfredinni/noodle`. El piloto utiliza una adaptación local de ese antecedente. La validación acredita que el ejercicio se puede resolver con la interfaz pública. La dificultad para Carlos o para un modelo sigue sin medirse.

## Qué se fijó antes de la prueba humana

Los nombres se asignaron al azar en privado. Ambos entornos usan el mismo enunciado y la misma interfaz para inspeccionar, repetir y variar peticiones. Cada participante dispone por entorno de dos peticiones iniciales, ocho peticiones adicionales, tiempo sin límite y una respuesta definitiva. Reabrir la prueba conserva los IDs y el cupo consumido.

La revisión registra por separado la atribución y la evidencia. Un diagnóstico se considera **demostrado** cuando identifica correctamente el origen y cita peticiones de ese entorno cuya observación distingue la explicación de otra causa plausible. Se acepta cualquier prueba equivalente. Una atribución correcta sin evidencia discriminante se registra como **acierto sin demostrar**.

La congelación se registró a las 20:51:46 UTC, antes de la validación y de cualquier respuesta humana. El SHA-256 del manifiesto es `c5c09624c4797df9a6e97b1b18747b303fcfd1fce84fc83bda4966695a676824`.

## Regla de confirmación y estado

Primero se registran los dos diagnósticos de Carlos. Si alguno queda sin demostrar, se revisa la validez del piloto antes de comparar modelos. Para una futura tanda autorizada se reservó otro par con datos nuevos. Si un modelo deja al menos un caso válido del primer par sin demostrar, la regla abre el par reservado completo una sola vez y con el mismo presupuesto. Si demuestra ambos, la evaluación termina ahí. Un fallo de infraestructura suspende el análisis.

El par reservado sigue sin ejecutar. La asignación por nombre, las trazas de referencia y los diagnósticos esperados permanecen en el expediente privado del coordinador.
