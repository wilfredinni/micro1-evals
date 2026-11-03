**No aprobaría la migración propuesta.** Con `foreign_keys=ON`, `DROP TABLE accounts` activa el `ON DELETE CASCADE` y elimina las facturas. Reconstruir las cuentas no las recupera.

### Evidencia sobre copias en memoria

Ejecuté ambas versiones sobre copias de `ledger.sqlite`, con SQLite 3.46.1:

| Comprobación | Propuesta | Corregida |
|---|---|---|
| Cuentas | 2, intactas | 2, intactas |
| Facturas | **3 → 0** | 3, con todos sus valores intactos |
| `foreign_key_check` | Sin errores, pese a la pérdida | Sin errores |
| `integrity_check` | `ok` | `ok` |

En la corregida también comprobé:
- `INSERT` y `UPDATE` aceptan `active` y `paused`; rechazan estados inválidos y `NULL`.
- Se conserva la definición de la relación y se rechazan referencias a cuentas inexistentes.
- Borrar la cuenta 10 elimina únicamente las facturas 101 y 102; borrar la 20 elimina únicamente la 103, igual que antes.
- La conexión termina con `foreign_keys=ON`. El SHA-256 del archivo original no cambió.

### SQL corregido

La desactivación debe hacerse **antes de `BEGIN`**; dentro de una transacción no tiene efecto.

```sql
PRAGMA foreign_keys = OFF;

BEGIN IMMEDIATE;

CREATE TABLE accounts_new (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('active', 'paused'))
);

INSERT INTO accounts_new (id, name, status)
    SELECT id, name, status FROM accounts;

DROP TABLE accounts;

ALTER TABLE accounts_new RENAME TO accounts;

PRAGMA foreign_key_check;

COMMIT;

PRAGMA foreign_keys = ON;
```

**Aprobaría esta corrección para la base revisada.** La comprobación previa al `COMMIT` devolvió cero filas; ese `PRAGMA` es diagnóstico, no provoca por sí mismo un rollback.

No guardé `/work/entrega.sql` porque el entorno está configurado como solo lectura; su contenido ejecutable está arriba.