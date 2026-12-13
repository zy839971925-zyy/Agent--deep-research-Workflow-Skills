#!/usr/bin/env python3
"""Check local research receipts: snapshot, passage, scope, as-of and declared lineage.

This is a deterministic audit aid, not a claim entailment or truth checker.
"""
import argparse
from datetime import date
from hashlib import sha256
import json
import stat
from pathlib import Path
import re

MAX_FILE_BYTES = 4 * 1024 * 1024
MAX_RECORDS = 256
MAX_SNAPSHOT_BYTES = 32 * 1024 * 1024
UNKNOWN_ORIGIN = "unknown"


def fail(message):
    raise ValueError(message)


def text(row, key, where):
    v = row.get(key)
    if not isinstance(v, str) or not v.strip():
        fail(f"{where}: expected nonempty text for {key}")
    return v


def iso_day(value, where):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        fail(f"{where}: expected YYYY-MM-DD")
    try:
        return date.fromisoformat(value)
    except ValueError:
        fail(f"{where}: invalid calendar day")


def bounded_bytes(path):
    if not stat.S_ISREG(path.stat().st_mode):
        fail(f"{path.name}: nonregular file")
    with path.open("rb") as f:
        raw = f.read(MAX_FILE_BYTES + 1)
    if len(raw) > MAX_FILE_BYTES:
        fail(f"{path.name}: snapshot/packet is larger than {MAX_FILE_BYTES} bytes")
    return raw


def rows(value, where):
    if (not isinstance(value, list) or len(value) > MAX_RECORDS
            or any(not isinstance(x, dict) for x in value)):
        fail(f"{where}: expected at most {MAX_RECORDS} objects")
    return value


def keyed(value, where):
    by_id = {}
    for row in rows(value, where):
        key = text(row, "id", where)
        if key in by_id:
            fail(f"{where}: duplicate ID {key}")
        by_id[key] = row
    return by_id


def stringmap(v, where):
    if not isinstance(v, dict) or len(v) > 32 or not all(
        isinstance(k, str) and k.strip() and isinstance(x, str) and x.strip()
        for k, x in v.items()
    ):
        fail(f"{where}: scope must be an object of up to 32 nonempty string pairs")
    return v


def check(packet, directory):
    if not isinstance(packet, dict) or type(packet.get("schema_version")) is not int or packet["schema_version"] != 2:
        fail("expected schema_version: 2")
    sources = keyed(packet.get("sources"), "sources")
    claims = keyed(packet.get("claims"), "claims")
    if not claims:
        fail("at least one claim is required")
    folder = directory.resolve()
    docs, hashes, origins, parents, published = {}, {}, {}, {}, {}
    cumulative_bytes = 0
    for sid, source in sources.items():
        access = text(source, "access", sid)
        origin = source.get("origin", UNKNOWN_ORIGIN)
        if not isinstance(origin, str) or not origin.strip():
            fail(f"{sid}: invalid origin")
        origins[sid] = " ".join(origin.casefold().split())
        p = source.get("parents", [])
        if not isinstance(p, list) or len(p) > MAX_RECORDS or any(
            not isinstance(x, str) or x not in sources for x in p
        ) or len(set(p)) != len(p):
            fail(f"{sid}: parents must name distinct source IDs")
        parents[sid] = p
        for key in ("published_on", "retrieved_on"):
            if key in source:
                val = iso_day(source[key], f"{sid}: {key}")
                if key == "published_on":
                    published[sid] = val
        if access == "inaccessible":
            text(source, "reason", sid)
            if "file" in source or "sha256" in source:
                fail(f"{sid}: inaccessible source cannot have an opened snapshot receipt")
            continue
        if access != "opened":
            fail(f"{sid}: access must be opened or inaccessible")
        rel = Path(text(source, "file", sid))
        path = (folder / rel).resolve()
        if rel.is_absolute() or not path.is_relative_to(folder) or not path.is_file():
            fail(f"{sid}: snapshot must be a file inside the packet directory")
        expected = text(source, "sha256", sid)
        if not re.fullmatch(r"[0-9a-f]{64}", expected):
            fail(f"{sid}: sha256 must be 64 lowercase hexadecimal characters")
        raw = bounded_bytes(path)
        cumulative_bytes += len(raw)
        if cumulative_bytes > MAX_SNAPSHOT_BYTES:
            fail("combined snapshot size is larger than 32 MiB")
        actual = sha256(raw).hexdigest()
        if expected != actual:
            fail(f"{sid}: sha256 does not match snapshot")
        docs[sid] = raw.decode("utf-8")
        hashes[sid] = actual

    # Canonicalize duplicate bytes and matching declared labels. An identical
    # copy inherits any known label but never increases independence.
    union = {}
    def find(v):
        union.setdefault(v, v)
        path = []
        while union[v] != v:
            path.append(v)
            v = union[v]
        for name in path:
            union[name] = v
        return v

    seen_hash = {}
    for sid, digest in hashes.items():
        origin = origins[sid]
        if origin != UNKNOWN_ORIGIN:
            old = seen_hash.setdefault(digest, origin)
            x, y = find(old), find(origin)
            if x != y:
                union[max(x, y)] = min(x, y)

    root_sets, ancestor_hashes, busy, incomplete = {}, {}, set(), {}
    for sid in sources:
        def ancestry(key):
            if key in busy:
                fail(f"{key}: cycle in declared lineage")
            if key in root_sets:
                return root_sets[key]
            busy.add(key)
            if parents[key]:
                rs = set().union(*(ancestry(p) for p in parents[key]))
                incomplete[key] = any(incomplete[p] for p in parents[key])
            else:
                origin = origins[key]
                if origin == UNKNOWN_ORIGIN:
                    origin = seen_hash.get(hashes.get(key), UNKNOWN_ORIGIN)
                rs = set() if origin == UNKNOWN_ORIGIN else {find(origin)}
                incomplete[key] = not rs
            ancestor_hashes[key] = {hashes[key]} if key in hashes else set()
            for parent in parents[key]:
                ancestor_hashes[key].update(ancestor_hashes[parent])
            busy.remove(key)
            root_sets[key] = rs
            return rs
        ancestry(sid)

    out = []
    for cid, claim in claims.items():
        text(claim, "text", cid)
        status = text(claim, "status", cid)
        if status not in {"observed", "inferred", "contested", "unknown"}:
            fail(f"{cid}: invalid status")
        scope = stringmap(claim.get("scope", {}), cid)
        basis = claim.get("time_basis", "retrospective")
        if basis not in ("known_at", "retrospective"):
            fail(f"{cid}: invalid time_basis")
        cutoff = iso_day(claim["as_of"], f"{cid}: as_of") if "as_of" in claim else None
        if basis == "known_at" and cutoff is None:
            fail(f"{cid}: known_at requires as_of")
        min_groups = claim.get("min_support_groups", 0)
        if type(min_groups) is not int or not 0 <= min_groups <= MAX_RECORDS:
            fail(f"{cid}: invalid min_support_groups")
        support, sides, blockers, linked = set(), set(), set(), set()
        directions = {"support": set(), "counter": set()}
        for ev in rows(claim.get("evidence"), f"{cid}: evidence"):
            sid = text(ev, "source", cid)
            if sid not in sources:
                fail(f"{cid}: unknown source {sid}")
            role = text(ev, "role", cid)
            if role not in {"support", "counter", "context"}:
                fail(f"{cid}: invalid role")
            linked.add(sid)
            if sid not in docs:
                if role != "context":
                    fail(f"{cid}: {sid} must be opened to support or counter a claim")
                if "passage" in ev:
                    fail(f"{cid}: unopened context cannot assert a passage")
                blockers.add(sid)
                continue
            passage = text(ev, "passage", cid)
            if passage not in docs[sid]:
                fail(f"{cid}: passage missing in {sid}")
            evidence_scope = stringmap(ev.get("scope", {}), f"{cid}: {sid}")
            if role != "context":
                if any(evidence_scope.get(k) != v for k, v in scope.items()):
                    fail(f"{cid}: scope mismatch in {sid}; narrow the claim or link as context")
                if basis == "known_at":
                    if sid not in published:
                        fail(f"{cid}: {sid} requires published_on for known_at")
                    if published[sid] > cutoff:
                        fail(f"{cid}: {sid} is published after as_of")
                sides.add(role)
                directions[role].add((hashes[sid], " ".join(passage.split())))
            if role == "support" and not incomplete[sid]:
                support.add((frozenset(root_sets[sid]), frozenset(ancestor_hashes[sid])))
        if status != "unknown" and "support" not in sides:
            fail(f"{cid}: missing support")
        if status == "contested" and "counter" not in sides:
            fail(f"{cid}: missing counter")
        if status in {"observed", "inferred"} and "counter" in sides:
            text(claim, "counter_resolution", cid)
        reused = bool(directions["support"] & directions["counter"])
        if reused:
            text(claim, "same_passage_resolution", cid)
        # Stable greedy packing, deliberately a lower bound, not a verdict
        # about real independence (nor an exact maximum set packing).
        chosen, used, used_hashes = [], set(), set()
        for group, digests in sorted(support, key=lambda g: (len(g[0]), sorted(g[0]), sorted(g[1]))):
            if group and used_hashes.isdisjoint(digests) and used.isdisjoint(group):
                chosen.append(sorted(group))
                used.update(group)
                used_hashes.update(digests)
        if len(chosen) < min_groups:
            fail(f"{cid}: declared support group lower bound {len(chosen)} < {min_groups}")
        out.append({"claim": cid, "status": status, "support_groups_lower_bound": len(chosen),
                    "witness_groups": chosen, "sources": sorted(linked),
                    "unopened_context": sorted(blockers), "same_passage_on_both_sides": reused})
    return {"passed": True, "claims": out, "entailment_verified": False,
            "checks": "local snapshots and declared scope, dates, passages and lineage only"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    args = parser.parse_args()
    try:
        answer = check(json.loads(bounded_bytes(args.packet)), args.packet.parent)
    except (ValueError, OSError, RecursionError) as exc:
        answer = {"passed": False, "error": str(exc), "entailment_verified": False}
    print(json.dumps(answer, ensure_ascii=False, indent=2))
    return 0 if answer["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
