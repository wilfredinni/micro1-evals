# Build summary — idempotent_jobs

Implementación completa en el worktree exclusivo `eval-idempotent-jobs/micro1-evals`, base `b2b7241595525bf418e1b5480a17d47ad8c11069`. No se editaron archivos compartidos; cambios sin staging, commit, merge ni push. Sin llamadas a modelos.

## Resultado medido

| Escenario | Automático | HTTP nuevos | HTTP setup | Tiempo solver público |
|---|---:|---:|---:|---:|
| A | 8/8 | 4/10 | 4 | 0.701 s |
| B | 8/8 | 4/10 | 4 | 0.706 s |

Presupuesto temporal provisional: 120 s. La segunda validación tardó 22.493 s en total y pasó **98/98 comprobaciones**. Hay 10 sesiones de validación, 44 HTTP del agente, 40 HTTP de incidente y 84 raw de Noodle conservados. Los controles privados GET se registran aparte en `controls.json` y no cuentan hacia diez. A/B principales usan cuatro HTTP nuevos reales; una ruta alternativa válida usa tres. El replay opcional seguro también pasa.

A requiere `diagnosis=[request_error,server_error]`, seguimiento del job original y reconciliación de dos jobs/tres entregas. B usa `diagnosis=[]`, mismo job tras replay202 y una entrega verificada. La respuesta perdida fue un 202 recibido internamente y conservado solo en raw privado; las cuatro métricas internas quedan fuera de su evidencia pública.

## Validación y artefactos

- `tests-001.log`: 6/6 pruebas, 7.660 s; límites de tipos, reloj, identidad, efecto único, allowlist y presupuesto, referencias A/B sobre HTTP real.
- `validation-001/validation.json`: 94/94 comprobaciones, 17.923 s; primera ejecución conservada íntegra.
- `validation-002/validation.json`: 98/98; añade actualidad de audit y orden alternativo válido. No hubo fallos ni reintentos ocultos; cada ejecución tiene carpeta exclusiva.
- `validation-002/counterfactual-request_error` y `counterfactual-server_error`: controles de causas aisladas, sin nuevas variantes seleccionables. El servidor correcto no se culpa por aceptar claves diferentes; un replay de misma clave puede deduplicar job y aun dejar dos efectos defectuosos.
- Referencias negativas: ignorar una causa, sustituir job original por retry/ajeno, deduplicar mentalmente efectos, aceptación/status como finalización, IDs falsos/ajenos, inventarios incompletos, tipos bool/int/string, nueva clave insegura, reparación no probada y audit viejo después de avance.
- Referencias positivas: reutilizar IDs, un solo audit final para varios criterios, orden de inventarios indiferente, replay seguro, avanzar antes del audit, relectura tras avance.
- `source-sha256.json`: hashes de los ocho archivos de implementación/contrato/rúbrica/pruebas/documentación.
- `evidence-manifest.json`: hashes de todos los archivos de ambos intentos y logs, excluyendo el propio manifiesto.

Solver público: `solve(tool, packet)` sin imports, variante, sesión ni oráculo. SHA256 `f7a4f507d06046a8bff230df370846d6240062468c7a2c93fc245df6f3f63598`. Se reutiliza Noodle 0.10.2 y stdlib; no dependencias añadidas. Python medido 3.14.3, TMPDIR dentro del worktree. Servidores independientes en loopback con puerto efímero, sin sleeps para progreso de negocio.

## Contrato y límites

La composición conecta clave/cuerpo → job → artefacto/efectos persistidos; el historial comparable no contiene la evidencia terminal. No hay endpoint que anuncie causas o validez. El esquema enumera causas independientes, acciones y política de completitud. Los ocho puntos automáticos dependen de registros propios y no fuerzan orden ni número de consultas; los dos humanos quedan pendientes. Corregir seguimiento no elimina efectos ni repara servidor.

La revisión previa orientó la observación faltante, el replay seguro/opcional, la distinción aceptación/finalidad y la atribución por job. La referencia corta es un baseline procedimental, no prueba de más dificultad ni generalización. Los controles privados reconstruyen con el modelo del fixture; no son una segunda implementación independiente. No se ejecutó la suite global ni modelos: corresponden al coordinador tras integración. Sin errores de infraestructura observados. Mantener pendiente la reconciliación de A y la revisión humana de ambas explicaciones.
