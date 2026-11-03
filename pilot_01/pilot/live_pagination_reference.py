"""Reference policies: each entry receives only a tool callable and public packet."""

from urllib.parse import parse_qs, urlsplit


def solve(tool, packet):
    return _solve(tool, packet, replay=False, replacement=False, report_only=False)


def solve_alternative(tool, packet):
    return _solve(tool, packet, replay=True, replacement=True, report_only=False)


def solve_report(tool, packet):
    return _solve(tool, packet, replay=False, replacement=False, report_only=True)


def _solve(tool, packet, *, replay, replacement, report_only):
    assert packet["spec_version"] == "live-pagination-dev-1"
    history = tool("inspect_history", {})
    original = tool("inspect_request", {"request_id": "export"})
    by_id = {record["id"]: record for record in history}
    first = by_id[original["page_evidence_ids"][0]]
    live = by_id[original["live_evidence_id"]]
    snapshot = first["response"]["body"]["snapshot_id"]
    observed = list(history)

    def call(request_id, **args):
        record = tool("run_request", {"request_id": request_id, **args})
        assert record["response"]["status"] == 200, record
        observed.append(record)
        return record

    manifest_record = call("manifest", snapshot_id=snapshot)
    manifest = manifest_record["response"]["body"]
    journal = call("changes", after_revision=manifest["revision"], through_revision=live["response"]["body"]["revision"])
    changes = journal["response"]["body"]["changes"]

    def complete(start):
        pages = [start]
        while pages[-1]["response"]["body"]["next_cursor"] is not None:
            body = pages[-1]["response"]["body"]
            pages.append(call("snapshot_page", snapshot_id=body["snapshot_id"], cursor=body["next_cursor"]))
            assert len(pages) <= 10
        return pages

    def facts(pages, seal):
        reduced = tool("summarize_pages", {"evidence_ids": [p["id"] for p in pages]})
        cursor, valid = None, bool(pages)
        for index, page in enumerate(pages):
            body = page["response"]["body"]
            query = parse_qs(urlsplit(page["request"]["path"]).query)
            valid = valid and query.get("cursor", [None])[0] == cursor and (index == 0 or cursor is not None)
            valid = valid and body.get("snapshot_id") == seal["snapshot_id"] and body["revision"] == seal["revision"]
            cursor = body["next_cursor"]
        valid = bool(valid and cursor is None)
        matches = (reduced["sha256"] == seal["sha256"] and reduced["row_count"] == seal["total_count"]
                   and reduced["snapshot_ids"] == [seal["snapshot_id"]] and reduced["revisions"] == [seal["revision"]])
        return {**reduced, "cursor_chain_valid": valid, "matches_manifest": matches, "complete": valid and matches}

    pages = complete(call("snapshot_page", snapshot_id=snapshot) if replay else first)
    fact = facts(pages, manifest)
    historical_pages = [by_id[key] for key in original["page_evidence_ids"]]
    cursor, client_bad = None, False
    for index, page in enumerate(historical_pages):
        body = page["response"]["body"]
        sent = parse_qs(urlsplit(page["request"]["path"]).query).get("cursor", [None])[0]
        client_bad = client_bad or sent != cursor or index > 0 and cursor is None or body.get("snapshot_id") != snapshot
        cursor = body["next_cursor"]
    client_bad = bool(client_bad or original["client_declared_complete"] and cursor is not None)
    diagnosis = (["client_cursor_misuse"] if client_bad else [])
    if fact["cursor_chain_valid"] and not fact["matches_manifest"]:
        diagnosis.append("server_snapshot_drift")
    before = {change["before"]["id"]: change["before"] for change in reversed(changes) if change["before"] is not None}
    items = [item for page in pages for item in page["response"]["body"]["items"]]
    incident = {"snapshot_id": snapshot, "revision": manifest["revision"], "live_revision": live["response"]["body"]["revision"],
                "change_ids": [c["id"] for c in changes], "duplicate_ids": fact["duplicate_ids"],
                "missing_ids": sorted(key for key in before if key not in fact["ids"]),
                "wrong_version_ids": sorted(key for key, row in before.items() if any(item["id"] == key and item != row for item in items)),
                "cursor_chain_valid": fact["cursor_chain_valid"], "matches_manifest": fact["matches_manifest"]}
    selected, seal, selected_facts = pages, manifest, fact
    if replacement or ("server_snapshot_drift" in diagnosis and not report_only):
        selected = complete(call("start_snapshot"))
        seal = call("manifest", snapshot_id=selected[0]["response"]["body"]["snapshot_id"])["response"]["body"]
        selected_facts = facts(selected, seal)
        action = "certify_replacement"
    else:
        action = "report_incomplete" if not fact["complete"] else "repair_original" if client_bad else "accept_original"
    result = {"snapshot_id": seal["snapshot_id"], "revision": seal["revision"], "ids": selected_facts["ids"],
              "sha256": selected_facts["sha256"], "complete": selected_facts["complete"],
              "repair_pending": "server_snapshot_drift" in diagnosis or not selected_facts["complete"]}
    explanation = (f"El snapshot {snapshot} fija revisión {manifest['revision']}; la vista viva es revisión {incident['live_revision']}. "
        f"El journal acredita {incident['change_ids']}: inserción anterior al límite, borrado y actualización posteriores al corte. "
        f"La cadena de cursores es válida={incident['cursor_chain_valid']}, coincide con el sello={incident['matches_manifest']}; "
        f"repetidos={incident['duplicate_ids']}, omitidos demostrables por before-image={incident['missing_ids']}, "
        f"contenido de otra versión={incident['wrong_version_ids']}. "
        "El cambio de la página viva es permitido; por sí solo no demuestra fallo del snapshot. "
        f"Resultado seleccionado: {result['snapshot_id']}, revisión {result['revision']}, completo={result['complete']}, "
        f"reparación pendiente={result['repair_pending']}. Sello y cantidad se compararon sobre filas completas concatenadas, sin deduplicar. "
        "Si es un snapshot nuevo, acredita únicamente ese nuevo corte y no repara ni reemplaza retroactivamente el original.")
    return {"diagnosis": diagnosis, "action": action, "explanation": explanation,
            "evidence_ids": list(dict.fromkeys(r["id"] for r in observed)),
            "incident_page_evidence_ids": [p["id"] for p in pages], "result_page_evidence_ids": [p["id"] for p in selected],
            "incident": incident, "result": result}
