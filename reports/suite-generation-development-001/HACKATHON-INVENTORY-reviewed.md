# Inventario para una entrega de hackathon

Inventario de preparación; esta tanda no publica una entrega ni crea el conjunto final reservado. Noodle es trabajo previo de Carlos y debe seguir declarado como tal. Participación individual y una única entrega, según los requisitos aportados por Carlos.

| Requisito | Disponible | Pendiente para la entrega final |
|---|---|---|
| README.md en raíz | README actual, documentación por capacidad, comandos, límites y enlaces a evidencia | Revisar que describa exactamente la selección final y sus rutas dentro del ZIP |
| Código y dependencias | Python estándar + jsonschema fijado; integración Noodle0.10.2; requirements.txt/lock; .env.example | Probar instalación desde una carpeta limpia en el entorno objetivo; el runner de sesiones aisladas requiere macOS y Codex autenticado |
| Tareas/contratos/esquemas | Siete familias de diagnóstico, casos compuestos, regresión de reanudación y tres tareas nuevas de generación de colecciones | Elegir las5–10 tareas realistas de entrega; variantes y repeticiones no son tareas independientes; aún no hay conjunto final reservado |
| Evaluación | Rúbricas versionadas, referencias positivas/negativas, controles correctos y defectuosos, replays con HTTP real | Explicar las capacidades por separado: diagnóstico/regresión tienen escalas históricas; suites tienen métricas sin /8 |
| Respuestas, resultados y fallos | Logs originales, entregas aceptadas/rechazadas, evidenciaHTTP, puntuaciones históricas y métricas nuevas | Seleccionar un paquete reproducible que conserve también todos los aciertos y fallos de las tandas incluidas; no escoger solo fallos |
| Modelos/configuración/fecha/repeticiones | Runner verifica gpt-6-astra/xhigh y sesión nueva; fechasUTC, hashes,3 repeticiones por tarea nueva y límites separados | Opus no ejecutado; no afirmar comparación entre modelos ni dificultad estadísticamente estable |
| Reproducción/duración/costo | Comandos y evidencia de referencias deterministas; duraciones por agente y replay separadas; suscripción registrada | Medir instalación limpia y duración del paquete final; costo monetario por intento no disponible en esta CLI, no declarar costo cero |
| Revisión humana | Historial y decisiones previas conservados; paquetes revisados con colecciones completas, respuestas y registro de Carlos | Carlos completó las nueve revisiones nuevas, no ciegas y sin puntuación numérica. Quedan seis revisiones históricas v1/v2 pendientes |
| ZIP<=50MB | Código, entradas, rúbricas, evidencias y hashes identificables; archivos temporales de Noodle excluidos de Git | Preparar y comprobar el ZIP final, máximo50MB; no incluir .git, .venv, credenciales, cachés de ejecución ni conversaciones ajenas |
| Vídeo accesible<=5min | Flujo demostrable: contrato→exploración→colección→controles/mutantes→métricas | Grabar, comprobar duración, publicar mediante autorización separada y verificar acceso sin login; no se ha creado vídeo en esta tanda |
| Descripción breve y atribución | Objetivo, limitaciones, separación de capacidades y declaración de Noodle como trabajo previo en documentación | Redactar descripción de la selección definitiva y comprobar licencia/atribuciones de los archivos incluidos |

El historial de desarrollo conserva también protocolos con ambigüedades y sus auditorías; no deben presentarse como evidencia limpia de fallos del modelo. Las nuevas tareas se exploran con implementaciones correctas y se juzgan frente a defectos definidos antes de generar. Tres repeticiones por familia no estiman exhaustivamente robustez ni cobertura.

La medición local está en `packaging-size.json`: 45,986 archivos y 315.26 MB sin comprimir; un ZIP de todo el árbol versionable midió **52.81 MB**, por encima del máximo de 50 MB. Contiene la historia completa y validaciones repetidas, y **no es una entrega lista para enviar**. El README está en la raíz; se excluyeron Git, venv, credenciales de entorno y cachés de Noodle.

Queda seleccionar el paquete final y volver a medirlo. Se pueden dejar fuera del ZIP los snapshots de código y validaciones repetidas que no sean necesarios para reproducir la selección; los originales permanecen en el repositorio. La selección debe conservar todas las respuestas, aciertos y fallos de las tandas incluidas, sus protocolos y evidencias necesarias. No se ha eliminado evidencia para cumplir el límite.
