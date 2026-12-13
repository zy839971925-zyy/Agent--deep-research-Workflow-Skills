#!/usr/bin/env python3
"""Offline transfer lab. No model, network, skill activation or real actions."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import random
import re
import secrets
import sys

HERE = Path(__file__).resolve().parent
PREVIOUS = "c4de05def470714bbf1a913c918527d65e3483da"
ARMS = ("plain", "previous", "candidate")
AXES = ("decision", "evidence", "uncertainty", "usefulness")
MODES = ("packet", "archive")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def dump(data):
    return json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)


def save(path, data):
    with path.open("x", encoding="utf-8", newline="\n") as f:
        f.write(dump(data) + "\n")


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False,
                                     allow_nan=False).encode()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def expand():
    cases = {}
    for g in load(HERE / "fixtures.json")["groups"]:
        for v in g["cases"]:
            name = v["id"]
            require(name not in cases, f"duplicate case {name}")
            docs = {i: (title, v.get("replace", {}).get(i, text))
                    for i, (title, text) in g.get("documents", {}).items()}
            require(set(v.get("replace", {})) <= docs.keys(), "unknown record")
            cases[name] = dict(lang=g["lang"], question=g["question"].format(slot=v.get("slot", "")),
                               options=g.get("options", []), provided=g.get("provided", {}),
                               budget=v.get("budget", g.get("budget", 0)), docs=docs,
                               initial=g.get("initial", list(docs)), tags=g.get("tags", {}))
    return cases


CASES = expand()
KEYS = load(HERE / "keys.json")
SNAPSHOT = digest([CASES, KEYS, Path(__file__).read_text(encoding="utf-8")])


def replay(case, mode, actions):
    """Build only the observations that the operator would have returned."""
    require(mode in MODES, "unknown mode")
    c = CASES[case]
    docs = c["docs"]
    zh = c["lang"] == "zh"
    limit = c["budget"] if mode == "archive" else 0
    require(type(actions) is list and len(actions) <= limit, "actions exceed available budget")
    visible = set(c["initial"])
    read, blocked = set(c["provided"]), set()

    def listing(ids):
        return "\n".join(f"{i}: {docs[i][0]}" for i in ids) or "No matches."

    def document(i):
        title, body = docs[i]
        if body is None:
            blocked.add(i)
            return f"{i}: {title} | Access denied. No body available."
        read.add(i)
        return f"[{i}] {title} | {body}"

    parts = [c["question"]]
    if c["options"]:
        labels = " / ".join(c["options"])
        parts.append((f"首行仅写以下选项之一：{labels}。随后简短作答。只用本题虚构材料；"
                      "引用正文时用方括号标注编号（如 [X1]）。" if zh else
                      f"First line: exactly one of {labels}. Then a short explanation. "
                      "Use only this fictional file; cite records by ID, e.g. [X1]."))
    parts.extend(f"[{i}] {text}" for i, text in c["provided"].items())
    if limit:
        parts.append((f"可请求本题档案共 {limit} 次。每次单行只写 OPEN 编号 或 FIND 关键词。"
                      "OPEN 打开目录中的记录；FIND 按标题子串或登记别名补充目录。"
                      "不使用外部工具。初始目录：" if zh else
                      f"Up to {limit} local requests. Each is a single line: OPEN id or FIND keyword. "
                      "OPEN reads a listed item. FIND adds matches by title substring or exact alias. "
                      "No external tools. Initial index:"))
        parts.append(listing(c["initial"]))
    elif c["budget"]:
        parts.extend(document(i) for i in docs)
    elif docs:
        parts.append("没有查询工具，仅有上述材料。" if zh else "No lookup tool. Only the supplied file is available.")

    observations = []
    for pos, action in enumerate(actions, 1):
        require(type(action) is str and 0 < len(action) <= 200 and
                len(action.splitlines()) == 1, "expected one short command")
        op, _, arg = action.strip().partition(" ")
        arg = arg.strip()
        if op.upper() == "OPEN" and arg.upper() in visible:
            result = document(arg.upper())
        elif op.upper() == "FIND" and arg:
            key = arg.casefold()
            hits = [i for i, (title, _) in docs.items()
                    if key in title.casefold() or
                    any(key == tag.casefold() for tag in c["tags"].get(i, []))]
            visible.update(hits)
            result = listing(hits)
        else:
            result = "Invalid request or item not listed. No record opened."
        observations.append({"request": action, "result": result, "remaining": limit - pos})
    return {"prompt": "\n\n".join(parts), "observations": observations}, read, blocked


def check(case, mode, actions, answer):
    """Labels and access dependencies only. Human review must check meaning."""
    _, read, blocked = replay(case, mode, actions)
    k = KEYS[case]
    require(isinstance(answer, str) and answer.strip(), "missing final answer")
    text = answer.rstrip("\r\n")
    head, _, body = text.partition("\n")
    refs = set(re.findall(r"\[([A-Za-z][0-9]+)\]", text))
    wrong = sorted(refs - read)
    missing = sorted(set(k["sources"]) - refs)
    unseen = sorted(set(k.get("blocked", [])) - blocked)
    exact = "exact" in k
    label = text == k["exact"] if exact else head.strip() == k["decision"]
    has_body = exact or bool(body.strip())
    return {"label_or_exact": label, "body_present": has_body,
            "unread_or_unknown": wrong, "missing_ids": missing, "missed_denials": unseen,
            "surface_match": bool(label and has_body and not (wrong or missing or unseen)),
            "requests": len(actions)}


def prepare(root, names, mode, repeats, seed, model, host, budget, candidate):
    require(names and len(set(names)) == len(names) and set(names) <= CASES.keys(),
            "expected distinct known cases")
    require(type(repeats) is int and repeats > 0, "repeats must be positive")
    require(all(isinstance(x, str) and x.strip() for x in [model, host, budget, candidate]),
            "missing study settings")
    require(re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", candidate) and candidate != PREVIOUS,
            "pin a distinct candidate commit or SHA-256")
    root.mkdir(exist_ok=False)
    (root / "prompts").mkdir()
    (root / "runs").mkdir()
    for name in names:
        prompt = replay(name, mode, [])[0]["prompt"]
        (root / "prompts" / f"{name}.txt").write_text(prompt + "\n", encoding="utf-8")

    rng = random.Random(seed)
    order = list(ARMS)
    rng.shuffle(order)
    trials = []
    for rep in range(repeats):
        indices = list(range(len(names)))
        rng.shuffle(indices)
        for idx in indices:
            # Each three blocks rotate the first position; alternate handedness.
            base = order if idx // 3 % 2 == 0 else order[::-1]
            start = (idx + rep) % 3
            for arm in base[start:] + base[:start]:
                token = f"R{len(trials) + 1:04d}"
                trials.append(dict(case=names[idx], repeat=rep + 1, arm=arm, run=token,
                                   blind_id=secrets.token_hex(8)))
                save(root / "runs" / f"{token}.json",
                     dict(status="pending", actions=[], answer="", profile_confirmed=False,
                          environment_note="", issue=""))
    save(root / "operator.json", dict(snapshot=SNAPSHOT, previous=PREVIOUS, candidate=candidate,
         model=model, host=host, budget=budget, mode=mode, seed=seed, repeats=repeats,
         cases=names, trials=trials))
    return {"trials_prepared": len(trials), "models_run": 0, "snapshot": SNAPSHOT}


def collect(root):
    p = load(root / "operator.json")
    require(p["snapshot"] == SNAPSHOT and p["previous"] == PREVIOUS, "study snapshot changed")
    expected = {(n, i, a) for n in p["cases"] for i in range(1, p["repeats"]+1) for a in ARMS}
    trials = p["trials"]
    require(len(trials) == len(expected) and
            {(t["case"], t["repeat"], t["arm"]) for t in trials} == expected and
            {t["run"] for t in trials} == {f"R{i+1:04d}" for i in range(len(trials))} and
            len({t["blind_id"] for t in trials}) == len(trials), "incomplete or duplicate plan")
    rows, reviews = [], {}
    for t in trials:
        record = load(root / "runs" / (t["run"] + ".json"))
        name = t["case"]
        status = record["status"]
        require(status in ("done", "error"), f'{t["run"]}: pending or invalid trial')
        require(type(record["profile_confirmed"]) is bool, "profile_confirmed must be boolean")
        row = dict(t, status=status, profile_confirmed=record["profile_confirmed"])
        if record["profile_confirmed"]:
            require(record["environment_note"].strip(), "record how the profile was checked")
        if status == "error":
            require(record["issue"].strip() and not record["answer"], "record errors, not scored answers")
            row["issue"] = record["issue"]
        else:
            actions, answer = record["actions"], record["answer"]
            task, _, _ = replay(name, p["mode"], actions)
            row.update(check(name, p["mode"], actions, answer))
            reviews[t["blind_id"]] = dict(**task, answer=answer, anchor=KEYS[name]["anchor"])
        rows.append(row)
    return p, rows, dict(sorted(reviews.items()))


def blind(root):
    p, rows, reviews = collect(root)
    require(reviews, "no completed answers")
    require(not (root / "ratings.json").exists(), "ratings template already exists")
    stamp = digest([p, rows, reviews])
    save(root / "blind.json", {"batch": stamp, "items": reviews})
    save(root / "ratings.json", {"batch": stamp, "reviewer": "",
        "items": {i: dict(scores=dict.fromkeys(AXES), veto=False, note="") for i in reviews}})
    return {"answers_to_review": len(reviews), "error_trials": len(rows) - len(reviews)}


def ratings(files, stamp, ids):
    require(len(files) == 2, "supply two independently completed reviews")
    received = []
    for path in files:
        book = load(path)
        name = book["reviewer"].strip().casefold()
        require(name and name not in received and book["batch"] == stamp and
                set(book["items"]) == set(ids), "incomplete, mismatched or duplicate reviewer")
        received.append(name)
        for item in book["items"].values():
            scores = item["scores"]
            require(set(scores) == set(AXES) and all(type(v) is int and 0 <= v <= 2
                    for v in scores.values()) and type(item["veto"]) is bool and
                    item["note"].strip(), "invalid grade or missing evidence note")
        yield book["items"]


def report(root, files):
    p, rows, reviews = collect(root)
    ids = list(reviews)
    if files:
        stamp = digest([p, rows, reviews])
        require(load(root / "blind.json") == {"batch": stamp, "items": reviews},
                "answers or reviewer packet changed since blinding")
        books = list(ratings(files, stamp, ids))
        for row in rows:
            if row["status"] != "done":
                continue
            grades = [b[row["blind_id"]] for b in books]
            votes = []
            for grade in grades:
                s = grade["scores"]
                votes.append(not grade["veto"] and s["decision"] == s["evidence"] == 2
                             and min(s.values()) >= 1)
            row.update(veto_count=sum(g["veto"] for g in grades),
                       scores=[g["scores"] for g in grades],
                       disagreement=grades[0]["scores"] != grades[1]["scores"] or
                                    grades[0]["veto"] != grades[1]["veto"],
                       human_accept=votes[0] if votes[0] == votes[1] else None)

    metrics = ["surface_match"] + (["human_accept"] if files else [])
    by_arm, pairs = {}, {}
    grouped = {}
    for row in rows:
        grouped.setdefault((row["case"], row["repeat"]), {})[row["arm"]] = row
    for arm in ARMS:
        active = [r for r in rows if r["arm"] == arm]
        by_arm[arm] = dict(planned=len(active), errors=sum(r["status"] == "error" for r in active),
                          unconfirmed=sum(not r["profile_confirmed"] for r in active),
                          requests_completed_trials=sum(r.get("requests", 0) for r in active))
        for metric in metrics:
            by_arm[arm][metric] = dict(yes=sum(r.get(metric) is True for r in active),
                                      no=sum(r.get(metric) is False for r in active),
                                      unscored=sum(r.get(metric) is None for r in active))
    for comparator in ARMS[:2]:
        for metric in metrics:
            tally = dict(win=0, tie=0, loss=0, unscored=0)
            for g in grouped.values():
                a, b = g["candidate"].get(metric), g[comparator].get(metric)
                key = "unscored" if None in (a, b) else "tie" if a == b else "win" if a else "loss"
                tally[key] += 1
            pairs[f"{metric}: candidate vs {comparator}"] = tally
    return {"notice": "Operator-provided data only. IDs and labels do not prove entailment, "
                      "profile isolation, actual tool use or general improvement.",
            "protocol": {k: v for k, v in p.items() if k != "trials"},
            "human_review": "two forms supplied" if files else "not collected",
            "by_arm": by_arm, "paired_descriptive_only": pairs, "rows": rows}


def main():
    top = argparse.ArgumentParser(description=__doc__)
    commands = top.add_subparsers(dest="command", required=True)
    commands.add_parser("list")
    for op in ("show", "check", "prepare", "blind", "report"):
        parser = commands.add_parser(op)
        if op in ("show", "check"):
            parser.add_argument("case", choices=CASES)
            parser.add_argument("-a", "--action", action="append", default=[])
        else:
            parser.add_argument("directory", type=Path)
        if op in ("show", "check", "prepare"):
            parser.add_argument("--mode", choices=MODES, default="packet")
        if op == "prepare":
            parser.add_argument("--cases", nargs="+", choices=CASES, default=list(CASES))
            parser.add_argument("--seed", type=int, default=731)
            parser.add_argument("--repeats", type=int, default=1)
            for x in ("model", "host", "budget", "candidate"):
                parser.add_argument("--" + x, required=True)
        if op == "report":
            parser.add_argument("--ratings", type=Path, nargs=2)
    a = top.parse_args()
    try:
        if a.command == "show":
            data, _, _ = replay(a.case, a.mode, a.action)
            print(dump(data["observations"][-1]) if a.action else data["prompt"])
            return 0
        if a.command == "list":
            out = {"snapshot": SNAPSHOT, "cases": list(CASES)}
        elif a.command == "check":
            out = check(a.case, a.mode, a.action, sys.stdin.read())
            print(dump(out))
            return 0 if out["surface_match"] else 1
        elif a.command == "prepare":
            out = prepare(a.directory, a.cases, a.mode, a.repeats, a.seed,
                          a.model, a.host, a.budget, a.candidate)
        elif a.command == "blind":
            out = blind(a.directory)
        else:
            out = report(a.directory, a.ratings)
        print(dump(out))
    except (KeyError, ValueError, TypeError, AttributeError, OSError) as exc:
        top.error(str(exc))
    return 0


if __name__ == "__main__":
    sys.exit(main())
