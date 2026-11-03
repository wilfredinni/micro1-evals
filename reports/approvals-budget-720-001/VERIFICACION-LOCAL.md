# Verificación local de la tanda B720

El 3 de noviembre de 2026, Carlos aprobó las cinco entregas B720 en revisión no ciega. Su confirmación fue «revisado y aprobado», sin puntuación numérica ni valoraciones individuales por criterio. [Paquete revisado](review/index-reviewed.html) · [Registro de aprobación](review/review-reviewed.json)

El commit `9ae2b9702` es antecesor de `43be9de8a`, que ya contiene los cinco intentos, el informe y el paquete original. En la verificación local se abrieron cero sesiones de modelo y se hicieron cero peticiones HTTP de replay. [Informe original](REPORT.md)

| Resultado | B histórica, 360 s | B posterior, 720 s |
| --- | --- | --- |
| Entregas a tiempo / intentos | 1/3 | 5/5 |
| Detección en ambos datasets / colecciones entregadas | 1/1 | 5/5 |
| Ambos controles correctos pasaron / colecciones entregadas | 1/1 | 5/5 |
| Completas en los cuatro entornos / colecciones entregadas | 1/1 | 2/5 |

P1-B y P2-B agotaron el plazo sin llamar a `submit_result`. Su calidad semántica queda sin evaluar. P3-B entregó antes del vencimiento. En B720 las cinco aceptaciones ocurrieron después del segundo 360. B720-03 y B720-05 completaron los cuatro entornos. B720-01, B720-02 y B720-04 detectaron primero la incorporación indebida. Cuando intentaron cambiar de nuevo la solicitud ya fusionada, la API devolvió `409 already_merged` sin el identificador de trabajo que esperaban capturar. Los prefijos confiables en ambos datasets defectuosos fueron de 14, 12 y 12 pasos sobre 24, respectivamente. Las cohortes se ejecutaron en momentos distintos y la comparación es descriptiva. [Resultados por intento](comparison.json)

## Entorno de ejecución y de revisión

| Entorno | Sistema registrado | Codex CLI | Noodle | Python |
| --- | --- | --- | --- | --- |
| Sesiones B360 y B720 del 1 de noviembre | macOS 27.0.0, arm64 | 0.166.0 | 0.10.2 | 3.14.3 |
| Comprobación local del 3 de noviembre | macOS 27.0.1, arm64 | 0.166.0 | 0.10.3 en PATH | 3.15.2 en PATH. Para recalcular v2 se usó 3.14.0 con las cinco dependencias del archivo de versiones fijadas. |

La segunda fila describe únicamente la revisión de archivos. La plataforma de las sesiones procede de sus registros de inicio, y las versiones originales constan en los protocolos y en la comprobación operativa. [Protocolo B360](../approvals-framing-experiment-001/frozen/protocol.json) · [Protocolo B720](frozen/protocol.json) · [Versiones comprobadas antes de B720](operational-check.json)

## Alcance de la comprobación

- Coinciden los hashes de 139 archivos congelados, 134 fuentes del proyecto y 1.399 archivos históricos. La congelación precedió al primer turno. En los mensajes enviados se verificaron cinco hilos efímeros independientes, turnos sin solapamiento, el modelo `gpt-6-astra` con esfuerzo `xhigh`, las mismas herramientas y el mismo input B salvo los dos campos de plazo. Cada sesión usó 24 HTTP de exploración. El límite de colección fue de 24 pasos y el de replay fue de 180 segundos por entorno. [Manifiesto](freeze.json) · [Intervalos](verification.json)
- Se recalcularon los tiempos de aceptación desde los registros del cliente y la evaluación v2 desde las salidas crudas de Noodle y los diarios HTTP. Los resultados coincidieron con los archivados para las cinco colecciones B720 y para P3-B. Los cinco paquetes de revisión coinciden con sus entregas, transcripciones, evidencia y métricas. Se verificaron sus enlaces y los del informe. [Estado al cierre de la ejecución](review/review-pending.json) · [Decisión posterior de Carlos](review/review-reviewed.json)
- De las 1.115 entradas del manifiesto de evidencia B720, 1.095 están presentes y coinciden con su SHA-256. Las otras 20 corresponden a copias de una misma biblioteca temporal de Bun, una por replay, bajo `tmp/.bun-502-33eea43aef98a673.dylib`. Git las excluye y no están en este checkout. El evaluador pudo leer los 20 replays B720 y reproducir las cinco evaluaciones con los archivos conservados. [Manifiesto de cierre](closure-verification.json)
