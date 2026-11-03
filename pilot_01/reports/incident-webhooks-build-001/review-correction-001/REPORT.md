# Corrección tras revisión independiente: campos equivalentes de entrega

El revisor identificó antes de congelar un **falso rechazo del evaluador**: el contrato admite verificar el estado de una entrega, pero cobertura solo reconocía `body.local.status/access_allowed`. Una colección que comprobaba los campos equivalentes `body.delivery.local_status/access_allowed` podía pasar controles correctos y detectar el incidente, pero no recibir cobertura completa. La atribución tampoco acreditaba esos dos campos por sí solos. No hubo intentos de modelos afectados.

Se ampliaron ambas comprobaciones a los resultados equivalentes ya publicados. No se cambiaron servidor, contrato público, datos, defecto ni obligaciones. La atribución exige que el campo concreto de estado/acceso diverja realmente, que la assertion falle en la defectuosa y pase en el control correcto emparejado. No se atribuye una detección por un campo ajeno del objeto delivery.

Se añadió `positive_plans()['equivalent_delivery_state']`, con14 pasos. Elimina GET `/local` y todas las assertions `body.local.*` de `/deliver`, conservando comprobaciones de estado y acceso únicamente en `delivery`; así evita obtener crédito accidental por campos anteriores. La referencia original de17 pasos sigue sin cambios.

## Validación mediante HTTP real y Noodle

- Cinco tests pasan, incluido el positivo alternativo contra correcto/defectuoso y ambos datasets.
- La [validación final](../validation-003/validation.json) pasa21 comprobaciones: referencia, alternativa, seis negativos, formato inválido, evidencia y presupuesto.
- La alternativa pasa los dos correctos y detecta ambas defectuosas; cumple los cinco fenómenos de cobertura en ambos correctos. Los testigos de detección usan `body.delivery.*`.
- Los seis negativos siguen sin éxito completo; los errores de formato se rechazan sin HTTP ni crédito de detección. Sin incidencias de infraestructura.

Se conservan íntegramente validation-001, validation-002 y el manifest de construcción original. [Verificación y hashes anteriores/actuales](verification.json). La evidencia inicial del revisor sigue en el repositorio coordinador, en `reports/real-incidents-development-001/independent-review/initial-probes/incident_webhooks/equivalent_delivery_state`.

Esta corrección resuelve una inconsistencia del evaluador antes de la congelación; no cambia resultados de modelos ni agrega aprobaciones humanas. Falta que el revisor confirme la integración compartida. No se hicieron commits, fusiones ni llamadas al modelo.
