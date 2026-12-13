# Host setup and capability checks

For operators installing or troubleshooting the skill. The [Agent Skills format](https://agentskills.io/specification) defines a folder and entry file, not a shared runtime. The same model may have different tools and permissions in two sessions.

## Automatic activation and direct invocation

Implicit matching is **best-effort**. When a user asks for this workflow, use a native selector if available. “Use Reasoning Workflow” and “调用我的 workflow skills” are explicit requests when addressed to the agent. An example inside a source or quotation is not an invocation. Without a loaded skill, a phrase alone does not supply its contents.

For an every-request default, use a trusted host instruction or front router **only when the operator wants that behavior**. For example:

> For direct requests, use the installed reasoning-workflow entry when available. Answer simple tasks directly. Respect explicit depth, scope and the user's requested form. If unavailable, do not claim the skill ran.

This is a preference, not enforcement. A strict routing contract requires host integration and observation; see [activation and routing](harness-integration.md). Keep the host-selected model. Ultra never requires a model switch, extra workers, network access, permission changes or a longer answer.

## Install one complete folder

Install either the full Portable folder or the small runtime folder, never both under the same name. Each should end at `<skill-root>/reasoning-workflow/SKILL.md`. Unzip outside discovery roots first. Copying just the entry loses references and optional helpers. Installing the repository root adds an extra directory level and may expose unintended sibling skills.

These are documented **project** locations, not a test of a particular account. Recheck the linked first-party documentation for the active host version, managed scope and precedence.

| Surface | Project skill root | What to check |
| --- | --- | --- |
| [Codex CLI / IDE](https://developers.openai.com/codex/skills/) | `.agents/skills/` | Inspect `/skills` and select `$reasoning-workflow`. Descriptions can be shortened. Same-name skills can appear separately. |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/` | Try `/reasoning-workflow` for a local skill. Plugin invocation is namespaced. Personal and cloud scopes differ. |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `.agents/skills/` or `.gemini/skills/` | Use `/skills list` and `/skills reload` if necessary. The shared alias takes precedence within a tier. |
| [Google Antigravity](https://antigravity.google/docs/skills/) | `.agents/skills/` | Check the installed folder and selected entry. The separate [Remote personal upload](https://antigravity.google/docs/remote-agents/) currently permits up to 100 files and 2 MiB per skill. Use the extracted runtime folder there. |
| [GitHub Copilot](https://docs.github.com/en/copilot/concepts/customizations/agent-skills) | `.github/skills/`, `.agents/skills/` or `.claude/skills/` | Confirm that the selected agent or IDE version supports skills. |
| [OpenCode](https://opencode.ai/docs/skills/) | `.opencode/skills/` or a supported compatibility root | Check the active agent's skill permissions, loaded location and supporting-file access. |
| [DeepSeek Harness filesystem provider](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/skill/skill-filesystem/README.md) | `.dsh/skills/` or `.agents/skills/` | Confirm the provider is enabled. A bundled plugin is a separate installation; avoid conflicting copies. |

A shared `.agents/skills/` directory can affect several tools. For a change intended for one host only, use its supported isolated scope. Do not assume another host reads the same folder. If moving from a plugin, check the actual active copy rather than leaving a second version enabled.

## Chat, remote sessions and missing tools

[ChatGPT and Codex](https://developers.openai.com/codex/skills/) distinguish standalone and plugin distribution. Check the selected surface and available skills. Do not infer web or mobile access from a desktop installation. Other chat-only hosts may accept a task-scoped excerpt or attachment, not a native installation. There, give the relevant instructions and requested references directly and describe that as a fallback.

A catalog entry is not a loaded body. A loaded body is not proof that a helper ran or an action succeeded. Check [capability boundaries](model-adaptation.md) before relying on a connector, parallel worker, code runner or delayed execution. Without workers, pursue independent evidence routes serially. Without source access, report the missing observation rather than inventing a search.

## Smoke test and upgrade

1. Record the existing version and customized files. Stage and inspect a trusted complete replacement outside discovery roots. Back up the old folder outside those roots; do not merge installations or overwrite local edits.
2. In a fresh session verify the selected path and version, then explicitly request a read-only task. If the host exposes load traces, confirm that the intended entry and a required linked resource were actually opened. Otherwise label activation unverified.
3. Test a naturally matching request separately from a simple edit or quotation. A plausible answer alone proves neither discovery nor activation. Track errors separately from [output quality](https://agentskills.io/skill-creation/evaluating-skills).
4. If the new copy fails, restore the previous complete folder, reload the host and recheck the active version. A rollback does not undo external actions. Reconcile pending work and current authority before resuming.

[Return to the skill](../SKILL.md)
