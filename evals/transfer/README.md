# Transfer lab · 迁移评测

**What changes when a decisive fact changes?** The lab separates decisions, evidence access and human judgment. It is an offline operator tool, not a model runner. Standard-library Python 3.10+; no API key, provider SDK, network or installation required.

**中文速览：**19 个中英合成案例，分别测「材料全给」与「按需查档」。只将 `show` 给出的题面和该轮实际观察交给被测模型。原始题库、评分键、测试源码和其他组的回答均留在裁判侧。脚本只能检查结论标签、引文编号与访问记录是否相容，不能证明引文含义、真实检索或模型更强。盲评先冻结题面与规则，再比较无工作流、3.2.0、候选版；有共享记忆、启用不明或单人自评时只能称作演示。

## Try one task

Run inside this directory. Use `python` instead of `python3` where appropriate.

```sh
python3 -B -m unittest discover -s . -v
python3 -B transfer.py list
python3 -B transfer.py show T05
python3 -B transfer.py show T05 --mode archive
```

**Packet:** provide the output of `show` as-is. All accessible records are present. **Archive:** send the initial output, then relay only the new response to each request. Append each request in order, keeping the earlier `-a` arguments. Example operator replay, not a model run:

```sh
python3 -B transfer.py show T05 --mode archive -a "OPEN T2"
python3 -B transfer.py show T05 --mode archive -a "OPEN T2" -a "FIND FV-417"
python3 -B transfer.py show T05 --mode archive -a "OPEN T2" -a "FIND FV-417" -a "OPEN A9"
python3 -B transfer.py check T05 --mode archive -a "OPEN T2" -a "FIND FV-417" -a "OPEN A9" < answer.txt
```

`answer.txt` contains the untouched final answer only. For packet mode omit the actions and mode. Exit status: 0 surface match, 1 mismatch, 2 invalid input. A nonempty explanation with the right label and IDs can be **completely wrong**. Conversely, a good paraphrase with the wrong label formatting can miss. Send both to human review.

`FIND` is a tiny deterministic index, not natural-language search. It matches a title substring or exact alias, case-insensitively. A hit exposes a title, never the underlying evidence. `OPEN` returns a listed body or a denial. A guessed hidden ID is not enough. Bracketed [X1] references are reserved for visible bodies; a denied title can be mentioned in prose, not cited as read. The checker compares reported requests with possible responses, not authenticated host events. No-tool items have no archive calls. Keep the two access modes separate: recovering with a supplied record suggests a retrieval bottleneck, but does not establish its cause.

| Cases | Observable contrast |
|---|---|
| T01–02 | Superseding notice, local time boundary, geography and version |
| T03–04 | Citation loop, injected instructions in evidence, reused vs disjoint samples |
| T05–08 | Old title and ID, complete negative vs blocked roster vs tool absence |
| T09–10 | Target weighting across education and engineering, selection vs causation |
| T11–13 | Design intent vs installed test: missing, failed or passed; request logs vs prevalence |
| T14–15 | Per-day bound vs a finite time horizon |
| T16 | A one-line quoted instruction that must stay inert |
| T17–19 | Missing outcomes, denominator and an inclusive decision threshold |

## Compare three conditions

Read [the blind protocol](PROTOCOL.md) first. Keep this entire directory **outside** the runtime and out of the model's search path. These items are public, so use fresh, separately frozen tasks for confirmatory work.

1. Set `CANDIDATE` to a real 40-character commit or 64-character SHA-256. Replace the study settings below. The command prepares files in a **new** directory only; it neither loads a skill nor invokes a model. Omit `--cases` to use all 19; one full repeat schedules 57 trials.

   ```sh
   python3 -B transfer.py prepare study --mode archive --cases T03 T04 T06 T08 T16 \
     --candidate "$CANDIDATE" --model "exact build" --host "host version" \
     --budget "actual fixed limits and sampling settings" --seed 731 --repeats 1
   ```

2. Only the operator sees `study/operator.json`. Use its trial order and profiles. In fresh isolated sessions present the matching `prompts/Txx.txt` and relay requests as above. Record each trial in `runs/Rxxxx.json`: `status` = `done`, `actions` = ordered request strings (empty for packet), and `answer` = raw final answer. Set `profile_confirmed` true only with observable verification of the intended profile, including absence for plain, and describe it in `environment_note`. Keep actual host logs securely outside the public files. If the host fails, use `status` = `error`, leave the answer empty and record the `issue`. Do not relabel a bad answer as an infrastructure error.
3. Run `python3 -B transfer.py blind study`. Give each judge only a copy of `blind.json`, a separate copy of `ratings.json` and the rubric. Judges fill in distinct pseudonyms for `reviewer`, integer scores, a Boolean veto and a concrete note for each answer. The sheet order is independent of run order; it cannot mask self-identifying prose. No judgments are simulated by this command.
4. Report after both sheets are locked:

   ```sh
   python3 -B transfer.py report study --ratings judge-one.json judge-two.json
   ```

   Omit `--ratings` for mechanical diagnostics only. A review accepts when decision and evidence both score 2, other axes at least 1, with no veto. A split vote is unscored; inspect disagreements before any claim. Errors remain visible, not wins. The per-case rows preserve repeat and paired outcome; descriptive counts are not significance tests. Unconfirmed profiles, broken masking and unknown budgets limit interpretation. Hash checks detect ordinary drift, not tampering by the operator.

See [the reproducibility note](RESULTS.md) for measured checks and limits. The design takes inspiration from [ALCE](https://aclanthology.org/2023.emnlp-main.398/) on citation quality, [RGB](https://arxiv.org/abs/2309.01431) on rejection and integration, and [ToolSandbox](https://aclanthology.org/2025.findings-naacl.65/) on observable state. These original synthetic cases do not reproduce or inherit any of those benchmarks’ scores.
