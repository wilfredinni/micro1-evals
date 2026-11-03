# Additional independent finding — generated assertion literal corruption

Priority: Must fix before freeze.

The first suite-specific `suite_tests` correction rewrote generated JavaScript with global string replacement. Those replacements also touch JSON literals supplied as expected values.

Real HTTP reproduction: fixture, then authorized PUT of `value: ".sort())"` with `equals(body.document.value, ".sort())"`. The correct API persists and returns exactly `.sort())`. The generated test replaces its expected string with `.sort((x,y)=>JSON.stringify(x).localeCompare(JSON.stringify(y))))`, so the assertion fails against the correct implementation.

Evidence: `compiler-literal-http-001/http.json`, `result.json`, and `collection/01_publish.yml`; two real public HTTP calls. This is a compiler-caused false positive, not an API defect.

Fix: Generate unique/set_equals assertion bodies from their structured input. Preserve all serialized user literals; do not use global replacement on a source string that already includes them. Other operators may continue using the unchanged historical helper.
