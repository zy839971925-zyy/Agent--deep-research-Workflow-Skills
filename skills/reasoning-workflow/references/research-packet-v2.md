# Optional local research receipt (v2)

Use for material claims where a handoff needs reproducible excerpts, exact scope, temporal boundaries, or provenance. It complements, not replaces, the narrative audit. On a host with Python 3.10+ use `python scripts/check_research_packet.py path/to/packet.json`. On hosts without code execution, use the same checks manually. Never persist private, restricted or licensed source text without permission. You can give a redacted record with unresolved or non-replayable evidence instead.

## Format

Top level: `schema_version: 2`, `sources`, `claims`. Each source and claim has a unique `id` within its list. The checker can be run offline, does not execute packet contents, and reads only UTF‑8 snapshots inside the packet directory. Packet and individual snapshot reads are capped at 4 MiB (32 MiB of combined snapshots), and lists at 256 entries.

- Source: `access` is `opened` or `inaccessible`. Opened sources have a packet-relative `file` and lowercase SHA‑256 `sha256`; inaccessible sources have a `reason`. Keep optional source locator and precise version metadata for a human reviewer. Use `origin` for the underlying observation or producer, not the site host when copied. Derived sources declare `parents` by ID; unknown lineage is not independent. Optional ISO dates: `published_on` and `retrieved_on`. Record actual event/effective dates and archive/version separately for human inspection.
- Claim: `text`, `status` (`observed`, `inferred`, `contested`, `unknown`), `scope` (named dimensions), and `evidence`. Each link has source ID in `source`, `role` of `support`, `counter`, or `context`, an exact `passage` for opened evidence, and its own `scope`. Support and counter evidence must match every declared scope field; use context for evidence outside scope, or split the claim. Non-unknown claims need support; contested claims also need counterevidence. If asserting an observed or inferred claim despite admitted counterevidence, document `counter_resolution`. If the same passage in byte-identical snapshots is labeled both ways, separately explain the two readings in `same_passage_resolution`; the checker reports that flag even when accepted.
- Optional `time_basis: "known_at"` and `as_of` require each support or counter source's declared publication date not to exceed the cutoff. `retrospective` permits later evidence about an earlier event. An archive/unit history is still needed to demonstrate the precise version was accessible on the date.
- Optional `min_support_groups` defaults to 0; choose a nonzero threshold only when the task warrants independently sourced observations. The reported number is a conservative greedy lower bound over *declared*, non-overlapping origin sets; identical snapshot bytes anywhere in the declared ancestries cannot add a group, including when their listed parents differ. It does not discover unknown dependencies. Different fingerprints alone prove nothing about independence.

## Example (schematic)

```json
{
  "schema_version": 2,
  "sources": [{"id":"s1", "access":"opened", "file":"snapshots/registry.txt",
    "sha256":"REPLACE_WITH_THE_ACTUAL_SHA256", "origin":"licensing register revision 7",
    "published_on":"2025-04-09", "retrieved_on":"2025-04-10"}],
  "claims": [{"id":"c1", "text":"Applications opened on April 9 in Region A.",
    "status":"observed", "time_basis":"known_at", "as_of":"2025-04-10",
    "scope":{"region":"A"}, "evidence":[{"source":"s1", "role":"support",
      "passage":"Region A: applications opened 9 April.", "scope":{"region":"A"}}]}]
}
```

A passing receipt verifies bytes and the consistency of what was declared. It can neither establish that a passage entails the claim nor prove the labels, source authenticity, event, completeness, independence, or availability date. The JSON output deliberately reports `entailment_verified: false`. A human or an independent substantive audit must read the underlying evidence. The v1 `check_report_evidence.py` remains supported; existing packets need not migrate.
