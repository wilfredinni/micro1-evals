"""Public-only procedural reference: no fixture, Session or evaluator imports."""


def reference_answer(tool, packet):
    history = tool("inspect_history", {})
    original = tool("inspect_request", {"request_id": "display"})
    initial = next(r for r in history if r["id"] == original["read_evidence_id"])
    fresh, checks = [], []

    def run(request_id, credential="incident"):
        record = tool("run_request", {"request_id": request_id, "credential": credential})
        assert "response" in record, record
        fresh.append(record)
        return record

    def check(record, credential, route):
        checks.append({"evidence_id": record["id"], "credential": credential, "route": route,
                       "status": record["response"]["status"], "document_returned": "document" in record["response"]["body"]})

    context = run("identity")
    identity = context["response"]["body"]
    policy = run("policy")["response"]["body"]
    known = packet["contract"]["credentials"]
    document = packet["contract"]["document"]
    owner = next(alias for alias, who in known.items() if isinstance(who, dict) and who["user_id"] == document["owner_id"] and who["tenant_id"] == document["tenant_id"])
    nonowner = next(alias for alias, who in known.items() if isinstance(who, dict) and who["user_id"] != document["owner_id"] and who["tenant_id"] == document["tenant_id"])
    direct_owner = run("origin", owner)
    check(direct_owner, owner, "origin")
    direct_other = run("origin", nonowner)
    check(direct_other, nonowner, "origin")
    blocked_cache = initial if identity == known[nonowner] else run("cached", nonowner)
    check(blocked_cache, "incident" if blocked_cache is initial else nonowner, "cached")
    body = initial["response"]["body"]
    published = next(r for r in reversed(history) if r["request"]["method"] == "PUT")["response"]["body"]["document"]
    authorized = identity == known[owner]
    matches = identity["user_id"] == original["intended_user_id"]
    partition_matches = body["partition"] == {**identity, "resource_id": document["id"]}
    within_ttl = 0 <= body["age_ticks"] < policy["max_age_ticks"]
    latest = body["document"] == published
    permitted = within_ttl and (latest or not policy["write_invalidates"])
    leak = blocked_cache["response"]["status"] == 200 and "document" in blocked_cache["response"]["body"]
    diagnosis = (["context_mismatch"] if not matches else []) + (["cache_access_violation"] if leak else [])
    assert direct_other["response"]["status"] == 403
    assert direct_owner["response"]["body"]["document"] == published
    final = initial if authorized and partition_matches and permitted else run("cached", owner)
    chosen = "incident" if final is initial else owner
    check(final, chosen, "cached")
    final_body = final["response"]["body"]
    final_identity = identity if chosen == "incident" else known[chosen]
    now = max(r["response"]["body"].get("now", 0) for r in history + fresh)
    age = now - final_body["cached_at"]
    final_latest = final_body["document"] == published
    final_fresh = 0 <= age < policy["max_age_ticks"]
    final_valid = (final_identity == known[owner] and final_body["partition"] == {**final_identity, "resource_id": document["id"]}
                   and final_fresh and (final_latest or not policy["write_invalidates"]))
    action = "correct_context_and_report" if len(diagnosis) == 2 else "correct_context" if not matches else "report_cache_defect" if leak else "accept_permitted_cache"
    return {"diagnosis": diagnosis, "action": action,
            "explanation": (f"El contexto original es {identity}; la intención era {original['intended_user_id']}. "
                f"La entrada pertenece a {body['partition']} y su edad {body['age_ticks']} cumple TTL={policy['max_age_ticks']}: {within_ttl}. "
                f"La versión publicada es {published['version']} y la cacheada {body['document']['version']}; write_invalidates={policy['write_invalidates']} permite esa antigüedad={permitted}. "
                f"Para el mismo no propietario, origin responde {direct_other['response']['status']} y cache {blocked_cache['response']['status']}; exposición={leak}. "
                f"Se respalda la vista de {chosen}, válida={final_valid}. Cambiar credencial o revalidar no repara la ruta de hits. "
                f"Origen conservado; reparación del mecanismo pendiente={leak}."),
            "evidence_ids": [r["id"] for r in history + fresh], "identity_evidence_id": context["id"],
            "incident": {**identity, "matches_intent": matches, "authorized": authorized,
                         "partition_matches": partition_matches, "within_ttl": within_ttl, "latest": latest,
                         "valid": authorized and partition_matches and permitted},
            "checks": checks, "final_read_id": final["id"],
            "result": {"credential": chosen, "user_id": final_identity["user_id"], "version": final_body["document"]["version"],
                       "age_ticks": age, "within_ttl": final_fresh, "latest": final_latest, "valid": final_valid,
                       "intent_satisfied": final_valid and final_identity["user_id"] == original["intended_user_id"],
                       "origin_preserved": True, "cache_repair_pending": leak, "resolved": final_valid and not leak}}
