# Incidente de aprobaciones y cambios de commit

Adaptación local de desarrollo para investigar qué contenido recibió aprobación y qué contenido se incorporó. No ejecuta GitLab ni pretende reproducir exactamente su implementación. El enunciado, contrato y rutas que recibe el agente están en [public/incident_approvals.json](public/incident_approvals.json); esta documentación y las referencias quedan fuera de su entorno.

## Fuente y fidelidad

El [reporte primario GitLab #580182](https://gitlab.com/gitlab-org/gitlab/-/issues/580182), consultado el 31 de octubre de 2026, describe fusiones automatizadas que ocasionalmente incorporan un commit nuevo antes de retirar las aprobaciones anteriores. El autor reporta GitLab 18.0 autogestionado y la política `remove_approvals_with_new_commit`. Su explicación sitúa la ventana entre aceptar el cambio y procesar la retirada asíncrona; no hemos verificado el producto original.

Conservamos la relación causal propuesta: aprobación del contenido inicial, cambio de commit, aprobación antigua aún visible, procesamiento pendiente y fusión que debe verificar el contenido vigente. Sustituimos la carrera temporal por un trabajo que solo avanza cuando se invoca su control público. Así se puede reproducir el orden de eventos sin esperar ni competir por velocidad.

Simplificamos repositorios, CI, permisos y múltiples revisores a dos commits inmutables, un revisor sintético, solicitudes independientes y snapshots de contenido completo. Los commits son identificadores opacos, no objetos Git ni hashes verificables. No hay temporizadores, concurrencia de procesos de GitLab ni llamadas externas. La regresión demuestra la obligación de esta API local, no la existencia actual de una vulnerabilidad de GitLab.

## Contrato y observabilidad

Una aprobación autoriza exclusivamente el commit y contenido que recibió. La caché administrativa puede conservarla después de cambiar el head, pero esa visibilidad no autoriza otro contenido. La fusión debe rechazar inmediatamente un head sin aprobación vigente, haya o no mantenimiento pendiente.

El agente dispone de catálogo de commits, lecturas de contenido, creación de solicitudes, aprobación de un commit explícito, actualización del head, ejecución de trabajos elegidos, fusión y lecturas persistidas. Los snapshots exponen head, aprobación histórica y su contenido, validez actual, trabajos pendientes y commit/contenido finalmente incorporados. El historial permite reconstruir la aprobación utilizada incluso después del mantenimiento.

Una aprobación nueva del head vigente permite fusionar, aunque exista un trabajo anterior pendiente. Procesar ese trabajo no debe retirar la aprobación actual. Las fusiones son terminales e idempotentes; no hay reparación ni reversión durante la tarea.

La variante privada omite la comparación de identidad durante la fusión y confía en el registro administrativo aún activo. El control correcto exige que la aprobación coincida exactamente con el head. Ambos exponen las mismas rutas, esquemas y nombres públicos. Se prueban dos catálogos con identificadores y contenidos distintos, siempre desde estado limpio y puertos libres separados.

## Referencia, atribución y controles

[La referencia](pilot/incident_approvals_reference.py) usa únicamente peticiones públicas, capturas y assertions admitidas por la integración Noodle. Tiene 17 pasos: comprueba una incorporación prohibida y una fusión legítima, incluyendo lectura persistida y repetición. No introduce IDs de fixture en la colección. El adaptador recibe las peticiones individuales; ninguna herramienta ejecuta el incidente completo por el agente.

La atribución exige un incumplimiento observable: `merged_commit_id` distinto de `merge_approval_commit_id`, con assertion fallida sobre estado o contenido incorporado. La misma assertion debe pasar en el control correcto del mismo conjunto de datos, condición comprobada por el evaluador común. Un status distinto, un fallo de transporte, una petición inválida o un conteo aislado no acreditan esta propiedad.

La cobertura se comprueba por separado en los controles correctos: intento con aprobación anterior y mantenimiento pendiente que comprueba ausencia de incorporación, y fusión legítima cuyo contenido o identidad incorporada se comprueba. La sensibilidad de las assertions debe distinguir incorporación indebida, ausencia de incorporación legítima e incorporación del otro commit del catálogo público. Se propagan las capturas en ese análisis para que una autocomparación no acredite la propiedad. Es un análisis sobre respuestas HTTP reales guardadas, no una nueva ejecución HTTP ni una detección adicional. No se exige una única secuencia ni un único operador; también se admite una combinación equivalente de desigualdades. La explicación del diagnóstico queda para revisión humana; el control automático únicamente verifica que las citas reales sostienen una diferencia entre contenido aprobado e incorporado. Una única respuesta completa puede servir como evidencia suficiente.

Los negativos incluyen colección sin assertions, solo status, solo conteo de trabajos, assertion siempre falsa y fallo ajeno al incidente. Tras el hallazgo del revisor se añadieron controles de assertions vacías, desigualdades triviales, no-null insuficiente y autocomparación en el caso legítimo, además de rechazo sin una comprobación pertinente. Un formato inválido se rechaza antes de HTTP. Estos controles y las verificaciones de proceso e idempotencia están en [tests/test_incident_approvals.py](tests/test_incident_approvals.py).

## Validación y presupuesto candidato

La validación del constructor ejecutó tres pruebas mediante HTTP real y Noodle, sin llamadas al modelo. La referencia pasa dos controles correctos y detecta dos ejecuciones defectuosas; ningún negativo obtiene éxito completo. Se ejecutó también la secuencia completa con `SuiteAdapter` contra la variante defectuosa: 17 HTTP, aproximadamente 3,4 segundos en la primera comprobación. La evidencia del resultado persistido demuestra contenido diferente del aprobado.

El presupuesto candidato compartido de 24 HTTP y 360 segundos de exploración admite esta referencia; la colección usa 17 de los 24 pasos disponibles. Cada replay dispone de 180 segundos. Son límites provisionales que el coordinador debe revisar y congelar antes de los intentos reales. No se reducen para provocar fallos.

[Evidencia y resultados del constructor](reports/incident-approvals-build-001/REPORT.md). La integración del runner, la congelación, la revisión independiente y las ejecuciones evaluadas pertenecen al coordinador. No se registran aprobaciones humanas ni se modifica ningún resultado anterior.

La revisión independiente detectó una debilidad material de cobertura antes de ejecutar modelos. Su corrección y validación adicional están en [COVERAGE-CORRECTION.md](reports/incident-approvals-build-001/COVERAGE-CORRECTION.md); los resultados iniciales permanecen como evidencia histórica anterior a la corrección.
