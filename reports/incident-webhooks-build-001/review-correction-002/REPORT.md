# Segunda corrección de IR-2: suficiencia semántica y baselines independientes

Antes de congelar, el revisor reprodujo otra forma del falso rechazo: sustituir igualdad de estado por las dos exclusiones del dominio incompatibles, y la igualdad booleana por desigualdad del opuesto, pasaba correctas y detectaba el incidente pero no recibía cobertura. La causa era exigir `op == equals` en vez de comprobar qué propiedad garantizaban las assertions. No había intentos de modelos afectados.

## Cambio

La cobertura mantiene los valores posibles de cada propiedad pública (`status`: incomplete/active/canceled; `access_allowed`: false/true). Las assertions aprobadas equals/not_equals los reducen usando igualdad JSON tipada. Solo acredita la propiedad cuando queda exactamente el valor contractual. Se combinan aliases equivalentes y lecturas sin otra entrega intermedia. Cada entrega reinicia la comprobación para su resultado.

Un `not_equals` contra un sentinel ajeno al dominio no elimina ningún estado; una sola exclusión de un estado deja dos posibilidades y es insuficiente. Las capturas del proveedor y de snapshots independientes pueden servir como esperados. Un valor obtenido de la propia proyección solo se vuelve confiable después de comprobar independientemente esa propiedad. Capturarlo después del fenómeno y compararlo consigo mismo no acredita cobertura. Se registran testigos del dominio restante y los fenómenos cubiertos.

El contrato publicó explícitamente los dominios exhaustivos y el requisito de una comprobación independiente. Son precisiones previas a congelación de las reglas descritas; no se ampliaron las herramientas ni cambió la API, el defecto, los datos o el presupuesto. La atribución de detección ya aceptaba not_equals; se mantiene la exigencia de fallo real pertinente y assertion emparejada que pasa en el control correcto.

## HTTP real y controles

La [validación004](../validation-004/validation.json) pasó31 comprobaciones, con Noodle en ambos datos. Pasaron6 tests, incluidos los tres positivos alternativos en los cuatro entornos y los tres nuevos negativos en ambos controles correctos. La referencia original y todos los negativos previos se conservaron.

| Colección | Correctos pasan | Defectos detectados (ambos datos) | Cobertura completa | Éxito completo |
|---|---|---:|---|---|
| equivalent_domain_exclusions | True | 1 | True | True |
| authoritative_captured_baseline | True | 1 | True | True |
| trivial_not_equals | True | 1 | False | False |
| incomplete_domain_exclusion | True | 1 | False | False |
| post_result_self_reference | True | 1 | False | False |

Los tres nuevos negativos mantienen las comprobaciones legítimas iniciales que detectan el defecto, pero no garantizan los fenómenos posteriores: su falta de cobertura se refleja aunque pasen ambos correctos y detecten el incidente. Esto verifica que el criterio no se limita a presencia de assertions ni a que la colección falle alguna vez.

[Hashes y verificación](verification.json); las cinco fuentes previas están conservadas en `before/`. No se sobrescriben validation001–003 ni sus informes. La comprobación final de formato valida todos los planes contra el contrato público actualizado. La evidencia HTTP de004 usa las mismas rutas, esquemas y código; las precisiones de texto no cambiaron la ejecución.

No se añadieron aprobaciones humanas, commits, fusiones ni ejecuciones de modelos. El revisor independiente volverá a comprobar la integración compartida antes de congelar.
