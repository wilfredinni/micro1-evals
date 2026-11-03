# Constructor A — autorización

Entrega sobre `8905f7a779cb85a0c105ca4d9810428570100f09`, rama
`codex/build-authorization`. Todos los comandos se ejecutaron con cwd explícito
`/Users/carlos_montecinos/.codex/worktrees/eval-authorization/micro1-evals`.

## Diseño e interfaz

API sintética de solo lectura, `AuthorizationSession` y
`serve_authorization(variant)`, integrados con `Session`/`Adapter` existentes.
`authorization_validation.validate_references(output)` crea evidencia de forma
exclusiva y devuelve `passed`, `checks`, `model_calls: 0`, `duration_seconds` y
`source_sha256`. No se modificaron archivos compartidos.

- A: token contextual de Bob rechaza legítimamente una intención de Alice.
- B: token de Alice; política de recurso defectuosa rechaza Alice y permite Bob.
- C: acceso de Alice y rechazos de Bob, Eve y anónimo correctos.
- A/B tienen incidente inicial idéntico. `/identity` fiable distingue el contexto
  sin revelar variante. El contrato explicita identidades, política y límites.
- La referencia solo recibe callable público. Necesita 5 HTTP nuevos o 4 si
  reutiliza el historial; setup = 1 HTTP, límite agente = 10.
- Los checks se vinculan a principal efectivo; historial contextual puede
  sustituir una credencial nombrada. Cada afirmación se coteja con HTTP real.
- /8 automático; /2 humano siempre pendiente. Prosa sin respaldo no recibe
  aprobación humana automática. La etiqueta sola puede sumar 4/8, como los
  patrones existentes; evidencia falsa no puede obtener 8/8.

## Comandos y evidencia

Python usado en los runs completos: `/opt/homebrew/bin/python3.13`.
Noodle verificado: `/Users/carlos_montecinos/.local/bin/noodle`, versión `0.10.2`.
No se cambiaron dependencias ni versiones; no hubo llamadas a modelos.
`TMPDIR` absoluto para validaciones/tests:
`/Users/carlos_montecinos/.codex/worktrees/eval-authorization/micro1-evals/runs/tmp-authorization`.
También se usó `PYTHONDONTWRITEBYTECODE=1`.

1. `python3 -m pilot validate --task authorization --output reports/build-authorization-001/validation-001`
   falló al importar el código base: `python3` del sistema es 3.9 y no tiene
   `tomllib`. No hubo HTTP ni salida de validación; el intento se conserva en
   `validation-command-001.log`.
2. `/opt/homebrew/bin/python3.13 -m pilot validate --task authorization --output reports/build-authorization-001/validation-002`
   pasó 81/81 checks en 47.53 segundos. Seis soluciones correctas = 8/8, con
   5/4 HTTP por variante. `validation-command-002.log` y `validation-002/`
   conservan resumen, controles reales antes/después, entregas, HTTP y raw Noodle.
3. `/opt/homebrew/bin/python3.13 -m unittest discover -s tests -p test_authorization.py -v`
   pasó los 6 tests en 56.347 segundos; resultado en `tests-001.log`.

Los negativos cubren diagnóstico/acción equivocados, IDs inventados y ajenos,
original no citado, identidad no acreditada, otra identidad usada como prueba,
credencial/usuario/tenant falsamente atribuidos, estado HTTP inventado, ocultación
de documento, falta de controles, resultados falsos y cambio inseguro real a Bob
con HTTP 200 en B. Tests adicionales cubren límites de herramientas, diez HTTP,
assertions fallidas, cabecera inválida, reinicio, sesiones ajenas reales,
infraestructura y resultados parciales. Los fallos esperados permanecen en la
evidencia, no se excluyen como infraestructura.

## Integración y límites

Archivos exclusivos: `pilot/authorization.py`,
`pilot/authorization_evaluation.py`, `pilot/authorization_validation.py`,
`public/authorization.json`, `rubrics/authorization.json`,
`tests/test_authorization.py`, `AUTHORIZATION.md` y este directorio de reportes.
Los entry points ya están registrados en la base; no se necesita cambio común
adicional. El coordinador ejecutará suite completa, revisión independiente y
calibración separada; comprobará que el agente no pueda leer este archivo ni los
worktrees/Git compartidos. No se ejecutaron modelos ni se asignó puntuación humana.

Límite deliberado del ejercicio: un documento y una política estable; no pretende
modelar ACL mutantes, sesiones de login, revocación ni permisos delegados. La
reparación del servidor no está disponible: en B solo se documenta la violación.

## Commit bloqueado por revisión automática

El commit local del constructor fue solicitado al terminar las pruebas, pero
`auto_review` rechazó la operación antes de ejecutarla. Su motivo fue que los
mensajes de usuario confiables autorizan el commit final del coordinador, no un
commit de este constructor, y que `AGENTS.md` exige instrucción explícita antes de
cada commit. No se reintentó ni se eludió el bloqueo. El HEAD continúa en la base
`8905f7a779cb85a0c105ca4d9810428570100f09`; los archivos propios quedan preparados en
staging para revisión e integración. Hace falta resolver la autorización
específica para crear este commit. La auditoría posterior confirmó alcance
exclusivo, hashes de fuentes iguales a la validación y `git diff --cached --check`
sin errores.
