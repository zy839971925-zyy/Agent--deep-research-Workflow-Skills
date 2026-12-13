# Reasoning Workflow

[简体中文](README.zh-CN.md) · [Runtime ZIP](dist/reasoning-workflow-runtime-3.3.0.zip) · [Full Portable ZIP](dist/reasoning-workflow-3.3.0.zip) · [Checksums](dist/SHA256SUMS) · [3.3.0 changes](skills/reasoning-workflow/docs/RELEASE_3.3.0.md)

**What evidence would change the answer?** This [Agent Skill](https://agentskills.io/specification) helps an agent investigate a claim, make a decision or verify a deliverable. It gives the agent a way to choose its next move. A straightforward question can still get a one-line answer.

<a id="deep-research"></a>

## Try it

> Use Reasoning Workflow. Before a checkout redesign, 60 of 1,000 customers reaching checkout had at least one failed payment. Afterwards, 30 of 400 did. Did the redesign help? Give me three lines.

A good response to this fictional example:

> The number affected halved, but their share of checkout visitors rose from 6% to 7.5%, up 1.5 percentage points.
>
> These figures alone cannot establish what the redesign caused.
>
> Check whether tracking and customer mix changed. If available, compare concurrent groups randomly assigned to the old and new designs.

This tests more than arithmetic. A raw count answers a different question from a rate. A rate change still leaves the causal question open. If the user only wanted the two rates, stop there.

<a id="edition"></a>

## Choose an edition

| Need | What to use |
| --- | --- |
| One skill to use day to day | **[Runtime](dist/reasoning-workflow-runtime-3.3.0.zip)**. Entry, guides, schemas, optional helpers, license and checksums. No development fixtures. |
| Source inspection, testing or a complete handoff | **[Portable](dist/reasoning-workflow-3.3.0.zip)**. Same working instructions plus release history, tests and evaluation material. The [source folder](skills/reasoning-workflow/) is canonical. |
| A host that selects individual specialties | **[Modular](modular/README.md)**. Choose among six focused skills. These do not include the full Portable routing and shared state machinery. |
| Native DeepSeek Harness plugin | **[Plugin guide](docs/DEEPSEEK_HARNESS.md)**. A separate integration for that host, not required by the other editions. |

Runtime and Portable share the name `reasoning-workflow`. Enable just one. The Modular `deep-research` skill shares a name with [Gemini DemoLab’s skill](https://github.com/google-gemini/demolab/blob/482f4ef68d6faf4daca4443aca7a63d073f8f21d/skills/deep-research/SKILL.md). If you use both projects, choose one provider for that name or use our `reasoning-workflow` entry. Check which path actually loaded.

<a id="install-portable"></a>

## Install Runtime or Portable

1. Download one ZIP from a trusted revision. Compare its SHA-256 with [the distribution list](dist/SHA256SUMS) from that revision. Unpack outside the folders your agent scans. Inspect the instructions and optional scripts before enabling them.
2. Copy the **whole** extracted `reasoning-workflow/` folder into a supported skill directory. For example, a project copy can live at `.agents/skills/reasoning-workflow/SKILL.md`. Avoid an extra nested folder. A shared directory can affect more than one application.
3. If a copy already exists, stop before overwriting it. Back up customizations outside discovery paths, replace the folder as a unit, then reload the host. To roll back, restore the previous complete folder. Existing v1 evidence packets remain supported. Regenerate saved resource selections when the routing index changes. [Migration notes](skills/reasoning-workflow/UPGRADE.md)
4. Open a fresh session. Check the selected path and version, then use an explicit selector and the example above. Separately try a naturally matching request and a simple edit. A good answer alone does not show which skill ran.

| Host | Project skill directory | Check |
| --- | --- | --- |
| [Codex CLI or IDE](https://developers.openai.com/codex/skills/) | `.agents/skills/` | `/skills`, then `$reasoning-workflow` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/` | `/reasoning-workflow` for a local skill |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `.agents/skills/` or `.gemini/skills/` | `/skills list` |
| [Google Antigravity](https://antigravity.google/docs/skills/) | `.agents/skills/` | For [Remote personal uploads](https://antigravity.google/docs/remote-agents/), use the extracted Runtime folder within the documented 100-file and 2 MiB limits. |

See [host setup](skills/reasoning-workflow/references/harness-profiles.md) for other agents, shared paths, chat-only fallbacks and troubleshooting. A desktop install does not automatically reach a remote chat. Discovery depends on the host. No package here provisions an account, enables a tool, changes the model or grants permission.

## How the method works

- **Protect intent.** Identify what success means and what must not change. Resolve available facts before asking about a choice only the user can make.
- **Find the decisive unknown.** For a real-world claim, seek an observation that separates plausible explanations. For engineering work, inspect the actual project and test a constraint. When both matter, turn the observed need into an acceptance test.
- **Check the connection.** Read the underlying evidence. Compare definitions, versions, dates and denominators. Several copies of one report remain one evidence source. A missing record differs from a verified zero.
- **Know when to stop.** Ask whether another feasible observation could change the answer or its scope. A threshold may be settled before every case is known; an exhaustive list still requires coverage. Revisit dependent conclusions after corrections.
- **Deliver in the requested form.** Verify the relevant behavior or artifact, not just the plan. Distinguish what was observed from what remains uncertain.

The agent can choose **Light, Standard, Deep, Max or Ultra**. An explicit depth takes priority. *Ultra* challenges the framing as well as the evidence. It does not impose a search count, a team size or a long report. Without parallel workers, useful alternatives can be checked serially. Without source access, the answer must retain that limit.

[Skill entry](skills/reasoning-workflow/SKILL.md) · [Deep research](skills/reasoning-workflow/references/deep-research-loop.md) · [When is the evidence enough?](skills/reasoning-workflow/references/research-closure.md) · [Model and host adaptation](skills/reasoning-workflow/references/model-adaptation.md)

[Worked examples](docs/RESEARCH_CASES.md) · [Primary sources and design choices](docs/RESEARCH_SOURCES.md) · [Transfer evaluation kit](evals/transfer/README.md) · [Small paired pilot](evals/pilot-3.3.0/README.md)

## For maintainers

The instructions work without Python. The optional [v2 research receipt](skills/reasoning-workflow/references/research-packet-v2.md) checks local source snapshots, quoted passages and declared relationships. It cannot establish whether a passage supports the conclusion, a source is authentic, or two observations are independent.

From a source checkout with the [test dependencies](skills/reasoning-workflow/scripts/requirements.txt) available:

```sh
python -m unittest discover -s tests -v
python -B -m unittest discover -s evals/transfer -v
python skills/reasoning-workflow/tests/run_all.py
python scripts/build_runtime_bundle.py --check
python skills/reasoning-workflow/tests/check_package.py --archive dist/reasoning-workflow-3.3.0.zip
```

When rebuilding, generate Runtime first, then Portable so its distribution checksum list covers both. Packaging checks do not measure research quality. Compare matched tasks with and without the skill, record actual activation separately and review the answer against the source material. [Evaluation guide](https://agentskills.io/skill-creation/evaluating-skills)

[Contributing](CONTRIBUTING.md) · [Privacy](PRIVACY.md) · [Terms](TERMS.md) · [MIT license](LICENSE)
