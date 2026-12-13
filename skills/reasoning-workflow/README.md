# Reasoning Workflow 3.3.0 — Portable edition

A general-purpose reasoning and execution workflow with a strong Deep Research path. Start with [SKILL.md](SKILL.md); load references only for active gaps.

The Portable edition includes the governing entry, six on-demand Families, references, schemas, optional Python helpers, synthetic tests, migration notes, and host-adaptation guidance. Keep the complete directory together so relative links and helper paths resolve.
For material research, infer real-world, pre-build engineering/architecture, or linked hybrid evidence from the scenario; users do not need to label it. Keep the host-selected model by default, infer a proportionate workflow depth, and honor explicit depth requests such as Ultra without treating them as model switches or added authority.

- [3.3.0 release notes](docs/RELEASE_3.3.0.md) · [简体中文](docs/RELEASE_3.3.0.zh-CN.md) — research completion, source tracing and compact runtime.
- [Research loop](references/deep-research-loop.md) · [Completion tests](references/research-closure.md) · [Optional v2 receipts](references/research-packet-v2.md).
- [3.2.0 release notes](docs/RELEASE_3.2.0.md) — practical engineering, specialist discovery, evidence checks and reader-first writing.
- [3.1.0 release notes](docs/RELEASE_3.1.0.md): scenario-led research routing, automatic workflow depth, and explicit Ultra precedence.
- [Research modes and methods](references/research-modes-and-methods.md): real-world, pre-build architecture, and hybrid investigations.
- [Clarification gate](references/clarification-gate.md): check context and evidence before asking for user-owned details.
- [V3 functional scenarios](evals/v3-functional-scenarios.md): observable evaluation protocol; not model-evaluated.
- [Host profiles](references/harness-profiles.md): discovery, installation, and constrained-host fallbacks.
- [Model adaptation](references/model-adaptation.md): capability-first strategy that does not infer features or performance from a model name.
- [Comparative synthesis](references/comparative-synthesis.md): optional method for studies, model evaluations, and benchmarks.
- [Usage and migration](UPGRADE.md): setup, compatibility, and host requirements.
- [Host adapter contract](references/host-adapter.md): trusted execution, authorization, evidence admission, and recovery responsibilities.
- [Change log](CHANGELOG.md) · [Test report](TEST_REPORT.md): version history and actual deterministic checks, not model-compliance claims.

The [Modular edition](https://github.com/zy839971925-zyy/Agent--deep-research-Workflow-Skills/tree/main/modular) separates six focused Families for hosts with their own routing. It omits Portable’s deterministic router and cross-Family state; standalone Deep Research includes an optional local evidence checker.

Run non-mutating package regression tests from the repository root:

```sh
python skills/reasoning-workflow/tests/run_all.py
```

Optional output goes only to an explicitly selected disposable directory via `--output-dir`. Static checks and deterministic release-building are described in the release notes. No Skill installation connects accounts, enables tools, or grants authority.

Historical project-intent material in `meta/` and `docs/LEGACY_ENTRY.md` is retained for provenance; it is not the active entry or current host-install guide.
