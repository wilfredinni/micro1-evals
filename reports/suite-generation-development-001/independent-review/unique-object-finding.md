# Additional independent finding — unique object arrays

The public collection language says `unique` requires an array and does not restrict its elements to scalars. The implementation reuses `new Set(a).size === a.length`; separate JavaScript object instances count as distinct even when their JSON is identical.

Real HTTP reproduction: set page quota 1, create a main import, run until paused, restore quota, resume, assert only `unique(body.requests)`. Both correct datasets pass with four distinct telemetry objects. Both `resume_restart` datasets also pass, but return five telemetry objects and only four distinct JSON objects; the successful first-page request is repeated exactly.

Evidence: `unique-object-http-001/evaluation.json`, each case's `http.json` and `noodle.raw.json`. Forty public replay HTTP calls, zero infrastructure cases. This is a failure of the assertion itself, independent of attribution's field whitelist.

Smallest resolution: state that unique/set_equals only accept scalar arrays and reject object/array elements; or define JSON structural uniqueness in the suite-specific compiler without changing historical regression behavior. Do not silently leave a general-array contract backed by object identity semantics.
