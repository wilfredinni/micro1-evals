# Prueba de diagnóstico de APIs

Desde la raíz del repositorio, con Python 3.11 o posterior y Noodle 0.10.3 disponibles, ejecuta `python3 -m pilot.session_diagnosis`. Escribe **Bruma** o **Duna**. Puedes resolverlos en cualquier orden.

> El login devuelve 200, pero la siguiente petición a /me devuelve 401. Determina dónde se pierde la sesión y demuestra tu diagnóstico con peticiones que permitan distinguir tu explicación de otra causa plausible

La terminal muestra las peticiones iniciales, sus respuestas y sus IDs. Escribe `historial` para volver a verlas. Tienes ocho peticiones adicionales por entorno, sin cronómetro. La interfaz permite repetir o variar peticiones. Usa exclusivamente los datos ficticios de la prueba.

En cada entorno, escribe `registrar` e introduce tu diagnóstico, los IDs que lo sustentan y la observación decisiva. Si se trata de una hipótesis sin evidencia, puedes dejar vacíos los IDs. La respuesta es definitiva. El comprobante queda en `runs/session-diagnosis-001/respuestas/Bruma.json` o `runs/session-diagnosis-001/respuestas/Duna.json`. Puedes usar `volver` y retomar luego con el mismo comando.

El protocolo y los casos se congelaron el 3 de noviembre de 2026, antes de abrir la prueba humana. El SHA-256 del manifiesto privado es `c5c09624c4797df9a6e97b1b18747b303fcfd1fce84fc83bda4966695a676824`. La validación empleó diez peticiones HTTP reales sobre instancias de referencia. La asignación, los resultados de referencia y los datos reservados se conservan en el lado del coordinador.
