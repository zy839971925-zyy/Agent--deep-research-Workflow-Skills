# What the checks show

Snapshot `aa09a720a1d712547d9e02d71e32c29405fab0509c710f0333cdb73826f9e4e3` (expanded fixtures, keys and runner). Recompute with `python3 -B transfer.py list`.

**Deterministic validation only.** With CPython 3.12.16, `python3 -B -m unittest discover -s . -v` ran 14 tests successfully. The answers were written by the test author. No model or human judge was run by these tests.

- 19 cases (10 Chinese, 9 English) × 2 access modes: all 38 authored controls passed the surface check. Thirteen cases have a nonzero lookup budget.
- The checker rejected 19 altered decisions or exact edits, 27 one-at-a-time required citation deletions, 19 invented source IDs and 13 archive submissions citing records without reads. Eight paired interventions changed one field and invalidated the previous decision.
- The suite checks that a missing body cannot be used as evidence, that a title is not a read, and that “blocked,” “not found in an incomplete source,” and “absent from a complete list” are distinct outcomes.
- One intentionally invalid universal-effect claim **passes** the surface check with the correct narrow decision and real IDs. This is a known limitation, retained as a regression. It must fail semantic review.
- A separate command-line dry run prepared 57 trial slots, inserted scripted controls, blinded them and exercised both report paths (no forms and two synthetic forms). It verifies plumbing, not model quality, judge reliability or profile isolation.

**Not established:** actual behavior of the three conditions, current web retrieval, model activation, human agreement, effect size or transfer beyond these tasks. A real comparison requires separately sampled sessions, independent judgments and fresh holdouts under the [protocol](PROTOCOL.md).
