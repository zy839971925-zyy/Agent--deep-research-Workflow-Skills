# Reasoning Workflow 3.3.0 — Modular edition

[English](README.md) · [简体中文](README.zh-CN.md)

The Modular edition splits the six workflow Families into independently installable Agent Skills. The Deep Research module also carries a dependency-free, optional local receipt checker. Use it when the host already handles skill discovery/routing well, or when a task needs only a focused subset. The shared research method is versioned with Portable 3.3.0; Modular is not six complete replacements for the governing Portable Skill.
For material investigations, infer from the scenario whether evidence should concern real-world outcomes, pre-build engineering/architecture, or both; users do not need to label the lane. The host-selected model remains the default. Automatically infer workflow depth from the task, while preserving explicit user depth requests; Ultra is a workflow-effort choice, not a model switch.

- `reasoning-core` — framing, representation, decomposition, relationships, hypotheses, interpretation
- `deep-research` — problem-driven research, retrieval, evidence/provenance, freshness, comparative synthesis, Ultra research
- `decision-analysis` — option completeness, trade-offs, preferences, robustness, recommendation
- `execution-control` — authorized execution, durable state, delegation, checkpoint/recovery
- `audit-verification` — verification, independent review, evaluator validity, effectiveness
- `workflow-learning` — maintenance-plane CAPA and evidence-gated learning

Each Skill contains its Family instructions and only the references it owns. The standalone Deep Research Skill includes the research loop, scoped completion tests, information-target navigation, research modes and optional research receipts; Reasoning Core includes the clarification gate. Shared methods are mirrored where needed; the Python router, schemas, runtime helpers, and cross-Family state remain in Portable.

## Host installation

Install only one skill named `deep-research`. [DemoLab uses the same name](https://github.com/google-gemini/demolab/blob/482f4ef68d6faf4daca4443aca7a63d073f8f21d/skills/deep-research/SKILL.md). To keep DemoLab, use our `reasoning-workflow` Portable or Runtime instead of this same-named module, or verify the active path after choosing one.

| Host | Suggested installation |
| --- | --- |
| Codex CLI / IDE | Place each selected full Skill folder under the recognized `.agents/skills/<skill-name>/` path. |
| Claude Code | Place each selected full Skill folder under `.claude/skills/<skill-name>/`; follow current activation rules. |
| ChatGPT, Claude app, Grok chat | Use native Skills if the actual product surface exposes them; otherwise use project/custom instructions and supply only needed references. |

See the canonical [host profiles](../skills/reasoning-workflow/references/harness-profiles.md) for account/configuration limits, serial Ultra behavior, and UI fallbacks. Load only currently exposed tools; serial research remains possible in ordinary chat. The [research-mode guide](../skills/reasoning-workflow/references/research-modes-and-methods.md) and [clarification gate](../skills/reasoning-workflow/references/clarification-gate.md) are available as references in their respective Skills. Do not assume a product exposes the canonical Python helpers, agents, search, MCP, Research mode, connectors, or interactive UI.

For the full Light-to-Ultra gate, deterministic routing, cross-Family state, and execution contracts, install the [Portable edition](../skills/reasoning-workflow/).

Install one focused Skill with the open `skills` CLI, for example:

```bash
npx skills add zy839971925-zyy/Agent--deep-research-Workflow-Skills --skill deep-research
```
