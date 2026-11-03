"""Controls are private. Run in the same image as the separate verifier."""
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "task/tests"))
from verify import grade

fixture = root / "task/environment"
results = {}
for name, sql in {
    "proposed": fixture / "migration.sql",
    "reference": root / "task/solution/reference.sql",
    "alternative": root / "controls/alternative.sql",
    "missing_check": root / "controls/missing-check.sql",
}.items():
    results[name] = grade(sql, fixture)
    assert "error" not in results[name], results[name]
assert results["reference"]["passed"] and results["alternative"]["passed"]
bad = results["proposed"]
assert bad["checks"]["executes"] and bad["checks"]["transaction_closed"] and not bad["passed"]
assert len(bad["before"]["invoices"]) == 3 and bad["after"]["invoices"] == []
assert bad["checks"]["accounts"] and bad["checks"]["invalid_insert_rejected"]
missing = results["missing_check"]
assert not missing["passed"] and missing["before"] == missing["after"]
assert {key for key, value in missing["checks"].items() if not value} == {
    "invalid_insert_rejected", "invalid_update_rejected"}
print(json.dumps(results, ensure_ascii=False, indent=2))
