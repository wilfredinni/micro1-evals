# Observaciones antes de consultar soluciones privadas

Revisor independiente. Fecha: 2026-10-31. En este momento solo se leyeron los tres JSON públicos y las instrucciones de revisión.

## Interfaz y obligaciones inferidas

- Webhooks: el proveedor manda; cada entrega válida debe reconciliar su estado vigente, incluso si el evento es antiguo, repetido o tiene timestamp empatado. Debe haber estado/acceso correcto y efectos de transición únicos en activación y cancelación. Debe comprobarse activación seguida de creación, repetición y evento antiguo tras cancelación. GET /local y la respuesta /deliver permiten comprobar efectos; fixture, provider, events y deliveries permiten atribución. El contrato no obliga a ordenar timestamps ni esperar. La colección debería usar IDs capturados y tolerar importes y timestamps distintos.
- Approvals: la aprobación pertenece a un commit/contenido exacto; la caché administrativa puede conservar la histórica. Cambiar el head invalida su uso inmediatamente aunque el trabajo siga pendiente. Es esencial observar ausencia de contenido incorporado tras intento indebido y contenido persistido correcto tras una aprobación vigente. El catálogo y snapshots incluyen todo lo necesario; las lecturas completas y las respuestas de mutación deberían ser alternativas válidas para comprobación. Procesar trabajos antes de aprobar y aprobar antes de procesarlos son rutas legítimas distintas. Hay soporte explícito para no-op, repetición e independencia entre solicitudes.
- Storage: ausencia comprobada, versión incompatible y metadatos no verificables son estados distintos. Lecturas no disponibles obligan a 503 sin efectos para ambas condiciones y para existente/ausente. Debe leerse tras recuperación para verificar identidad, valor y ETag preservados, y probar creación/actualización legítimas. Captura de objeto completo o sus tres campos debe ser equivalente. Dos rutas PUT con distintas cabeceras pueden ser suficientes si el esquema de herramientas permite escoger y validar cada variante.

## Riesgos a contrastar sin inferir solución privada

1. El contrato de storage exige muchos fenómenos bajo un máximo de 24 pasos: comprobar que una colección completa entra sin depender de datos privados.
2. Rechazar solo por HTTP, rechazar siempre y ver solo estado anterior no deben obtener crédito de cobertura.
3. Las respuestas de mutación y GET posteriores deben recibir crédito equivalente cuando preserven el mismo testigo observable.
4. Una cita válida pero ajena al fenómeno o a la solicitud/objeto no prueba diagnóstico. Evaluar relaciones de identidad y cronología, no coincidencias textuales.
5. La interfaz no declara un esquema de assertions completo dentro de estos JSON; verificar que las herramientas publican operadores, captura y plantillas necesarios.
6. El texto de cobertura es prescriptivo sobre fenómenos (deliberadamente) pero no contiene enlaces a issues, nombres de defectos privados, una implementación, ni una secuencia completa de diagnóstico. Los nombres de los adaptadores y los fixtures no bastan por sí solos para descubrir la causa.

No se han ejecutado pruebas ni emitido un dictamen en esta etapa.
