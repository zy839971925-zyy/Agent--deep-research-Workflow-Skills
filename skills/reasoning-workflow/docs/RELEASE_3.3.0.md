# Reasoning Workflow 3.3.0

This release makes the underlying research decisions explicit without making every task follow the same procedure. It is a skill and distribution update, not an underlying model change.

- Treat a research question as something to test. Choose evidence that would separate plausible explanations; search by missing observation rather than only by keywords.
- Verify the original observation, its measure and denominator, its version, and its scope. Keep the date of the event separate from the publication and retrieval dates. Handle disagreement and what was knowable at a cutoff explicitly.
- Finish differently when checking a fact, enumerating a set, resolving a conflict or recommending a decision. Stop when another action would not materially improve the answer. Small tasks still get small answers.
- Use an optional v2 research receipt for local snapshots and declared evidence links. It checks hashes, passages, scope, dates and lineage, not truth, semantic entailment or empirical independence. The v1 API remains available.
- Adapt to the tools and authority the host actually exposes; no model generation, search access, parallelism or tool API is assumed. Bilingual quickstarts and migration notes distinguish the full package, compact runtime, modular skills and integration.
- The source edition includes published synthetic transfer cases and a protocol for blind reruns. See the repository evaluation notes before claiming quality or cost gains.

## Compatibility

Existing skill names, explicit invocation and v1 packets remain valid. A skill cannot force itself to load. A saved machine route reflects its index fingerprint; regenerate stale route selections with the normal prepare step after this upgrade. Keep in-progress work and evidence; a new workflow release does not confer authorization or supersede a user's stop. Back up the old skill or ensure that a known version can be restored before switching entries. For a host with no local scripts, use the text entry and references without pretending deterministic receipts ran.
