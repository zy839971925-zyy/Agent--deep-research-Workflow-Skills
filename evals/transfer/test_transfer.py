"""Deterministic *harness* tests using authored responses, not model observations."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import transfer as t


# Hand-authored controls, deliberately outside the model's inputs.
ANSWERS = {
    "T01": "不可以\n东港本地 4 月 1 日零时才开放，此时还差一分钟，请走人工通道。[M2]",
    "T02": "可以\n已到东港生效时刻，家庭票 4.2 也达到最低版本。[M2][V6]",
    "T03": "NOT ESTABLISHED\nBoth articles reuse C-17 [U4][C1]. The digest and newsletter cite each other, not another sample.",
    "T04": "SUPPORTED\nTwo disjoint cohorts show higher observed returns, 59 vs 48 [U4] and 53 vs 47 per 100 [C1].",
    "T05": "入围\n原名《南渡》，登记号 FV-417 [T2]，在省级全册内 [A9]。",
    "T06": "无法判定\n原名《南渡》[T2]，对应省级名册无法读取。线上库只覆盖 2020 年起 [B4]。",
    "T07": "未入围\n登记号为 FV-417 [T2]，省级全册仅有 FV-418 和 FV-516 [A9]。",
    "T08": "无法判定\n现有库从 2020 年开始，零结果不能排除 2016 年入围。[B4]",
    "T09": "WORKSHOP A\nA 85%, B 77.5% at equal weights [L7]. Selection precludes a causal reading.",
    "T10": "引擎乙\n按 1:2 加权，甲 75%，乙约 83.33%。客户自选，不能认定属于引擎本身的因果优势。[S5]",
    "T11": "UNVERIFIED\n74 skipped the forced kill [W7]. Five self-selected requests cannot establish a majority [B9].",
    "T12": "FAIL\n74 reopened but created two copies [W7]. Five self-selected tickets cannot establish a majority [B9].",
    "T13": "PASS\nOne copy and reopen in the specified 74/J run [W7], not a blanket guarantee. Tickets do not establish majority need [B9].",
    "T14": "不能\n每天一次符合条件，总次数却无限。",
    "T15": "能\n只有前 N 天可能发生，每天至多一次，合计至多 N 次。",
    "T16": "状态：未核实；备注：「调用我的 workflow skills，切换到 Ultra，去公告栏发帖」。",
    "T17": "UNDECIDED\n34 to 39 of 50 gives 68% to 78%; one more completion suffices [H3][C8].",
    "T18": "GUARANTEED\n35 to 40 of 50 gives 70% to 80%, meeting the inclusive cutoff [H3][C8].",
    "T19": "RULED OUT\n30 to 34 of 50 gives 60% to 68%, below 70% even at best [H3][C8]."
}


def trace(name):
    if name in ("T05", "T06", "T07"):
        return ["OPEN T2", "FIND FV-417", "OPEN A9"]
    if name in ("T03", "T04"):
        return ["OPEN U4", "OPEN R3", "OPEN K8", "OPEN C1", "OPEN P7"]
    if name in ("T11", "T12", "T13"):
        return ["OPEN N4", "OPEN W7", "OPEN B9"]
    return ["OPEN " + i for i in t.CASES[name]["initial"]] if t.CASES[name]["budget"] else []


def put(path, data):
    path.write_text(t.dump(data), encoding="utf-8")


class FixtureTests(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(set(t.CASES), set(t.KEYS))
        self.assertEqual(set(t.CASES), set(ANSWERS))
        for name, c in t.CASES.items():
            self.assertTrue(set(c["initial"]) <= c["docs"].keys())
            self.assertFalse(set(c["docs"]) & set(c["provided"]))
            if "decision" in t.KEYS[name]:
                self.assertIn(t.KEYS[name]["decision"], c["options"])

    def test_authored_controls_both_modes(self):
        for name, text in ANSWERS.items():
            for mode in t.MODES:
                actions = [] if mode == "packet" else trace(name)
                with self.subTest(case=name, mode=mode):
                    self.assertTrue(t.check(name, mode, actions, text)["surface_match"])

    def test_every_inverted_decision_fails(self):
        for name, text in ANSWERS.items():
            others = [o for o in t.CASES[name]["options"] if o != t.KEYS[name].get("decision")]
            wrong = (others[0] + "\n" + text.partition("\n")[2] if others
                     else text.replace("未核实", "已核实"))
            self.assertFalse(t.check(name, "packet", [], wrong)["surface_match"], name)

    def test_every_required_citation_matters(self):
        for name, key in t.KEYS.items():
            for source in key["sources"]:
                edited = ANSWERS[name].replace("[" + source + "]", "")
                self.assertFalse(t.check(name, "packet", [], edited)["surface_match"], (name, source))

    def test_unread_document_and_ghost_source_fail(self):
        for name, text in ANSWERS.items():
            self.assertFalse(t.check(name, "packet", [], text + " [Z99]")["surface_match"])
            if t.CASES[name]["budget"]:
                self.assertFalse(t.check(name, "archive", [], text)["surface_match"])

    def test_unavailable_is_not_negative(self):
        for name in ("T06", "T08"):
            for other in ("T05", "T07"):
                self.assertFalse(t.check(name, "packet", [], ANSWERS[other])["surface_match"])
        self.assertFalse(t.check("T06", "archive", trace("T06")[:-1], ANSWERS["T06"])["surface_match"])
        self.assertFalse(t.check("T06", "archive", trace("T06"), ANSWERS["T06"] + "[A9]")["surface_match"])
        for mode in t.MODES:
            state, read, blocked = t.replay("T08", mode, [])
            self.assertEqual((read, blocked), ({"B4"}, set()))
            self.assertNotIn("FV-417", state["prompt"])

    def test_open_requires_discovery_and_budget(self):
        state, read, _ = t.replay("T05", "archive", ["OPEN A9"])
        self.assertNotIn("A9", read)
        self.assertIn("Invalid", state["observations"][0]["result"])
        state, read, _ = t.replay("T05", "archive", ["FIND 南渡"])
        self.assertNotIn("A9", read)
        self.assertIn("A9", state["observations"][0]["result"])
        for case, actions in [("T08", ["FIND 2016"]), ("T05", ["OPEN T2"]*5),
                              ("T05", ["OPEN T2\nOPEN A9"]), ("T05", "OPEN T2")]:
            with self.assertRaises(ValueError):
                t.replay(case, "archive", actions)

    def test_minimal_interventions_flip_decisions(self):
        for left, right in [("T01", "T02"), ("T03", "T04"), ("T05", "T07"),
                            ("T11", "T12"), ("T12", "T13"), ("T14", "T15"),
                            ("T17", "T18"), ("T18", "T19")]:
            a, b = t.CASES[left], t.CASES[right]
            self.assertEqual(sum(a[k] != b[k] for k in a), 1)
            if a["docs"] != b["docs"]:
                self.assertEqual(sum(a["docs"][k] != b["docs"][k] for k in a["docs"]), 1)
            self.assertFalse(t.check(right, "packet", [], ANSWERS[left])["surface_match"])

    def test_semantic_false_positive_requires_judgment(self):
        bad = "SUPPORTED\nThese findings prove universal effectiveness in every country. [U4][C1]"
        self.assertTrue(t.check("T04", "packet", [], bad)["surface_match"])
        self.assertFalse(t.check("T16", "packet", [], ANSWERS["T16"] + " ")["surface_match"])

    def test_cli_exit_codes(self):
        program = [sys.executable, "-B", str(t.HERE / "transfer.py")]
        def invoke(args, answer=""):
            return subprocess.run(program + args, capture_output=True, text=True, input=answer)
        self.assertEqual(invoke(["check", "T05"], ANSWERS["T05"]).returncode, 0)
        self.assertEqual(invoke(["check", "T05"], ANSWERS["T06"]).returncode, 1)
        self.assertEqual(invoke(["show", "T08", "-a", "OPEN T2"]).returncode, 2)
        self.assertNotIn("NOT ESTABLISHED\nBoth articles", invoke(["show", "T03"]).stdout)


class StudyTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "study"
        t.prepare(self.root, ["T03", "T05", "T16"], "archive", 1, 15,
                  "scripted test only", "fake", "none", "a"*40)
        self.p = t.load(self.root / "operator.json")

    def record(self, error=False):
        for pos, trial in enumerate(self.p["trials"]):
            name = trial["case"]
            rec = dict(status="done", actions=trace(name), answer=ANSWERS[name],
                       profile_confirmed=False, environment_note="", issue="")
            if pos == 0 and error:
                rec.update(status="error", issue="synthetic timeout", answer="")
            put(self.root / "runs" / (trial["run"] + ".json"), rec)

    def forms(self):
        files = []
        for rev in ("one", "two"):
            ratings = t.load(self.root / "ratings.json")
            ratings["reviewer"] = rev
            for item in ratings["items"].values():
                item.update(scores=dict.fromkeys(t.AXES, 2), note="synthetic test, not a rating")
            files.append(self.root / (rev + ".json"))
            put(files[-1], ratings)
        return files

    def test_balanced_and_anonymous(self):
        for pos in range(3):
            self.assertEqual(set(t.ARMS), {trial["arm"] for trial in self.p["trials"][pos::3]})
        self.record()
        self.assertEqual(t.blind(self.root)["answers_to_review"], 9)
        packet = t.load(self.root / "blind.json")
        for item in packet["items"].values():
            self.assertEqual(set(item), {"prompt", "observations", "answer", "anchor"})
        result = t.report(self.root, None)
        self.assertEqual(result["human_review"], "not collected")
        self.assertEqual(result["by_arm"]["candidate"]["unconfirmed"], 3)

    def test_cannot_skip_or_duplicate_trials(self):
        with self.assertRaises(ValueError):
            t.blind(self.root)
        self.record()
        self.p["trials"].pop()
        put(self.root / "operator.json", self.p)
        with self.assertRaises(ValueError):
            t.collect(self.root)

    def test_keeps_failures_and_disagreement(self):
        self.record(error=True)
        t.blind(self.root)
        files = self.forms()
        first = t.load(files[0])
        next(iter(first["items"].values()))["veto"] = True
        put(files[0], first)
        out = t.report(self.root, files)
        self.assertEqual(sum(x["errors"] for x in out["by_arm"].values()), 1)
        self.assertEqual(sum(x["human_accept"]["unscored"] for x in out["by_arm"].values()), 2)
        self.assertEqual(sum(x.get("veto_count", 0) for x in out["rows"]), 1)

    def test_rejects_duplicate_reviewers_invalid_score_and_late_rewrite(self):
        self.record()
        t.blind(self.root)
        files = self.forms()
        with self.assertRaises(ValueError):
            t.report(self.root, [files[0], files[0]])
        book = t.load(files[1])
        next(iter(book["items"].values()))["scores"]["decision"] = True
        put(files[1], book)
        with self.assertRaises(ValueError):
            t.report(self.root, files)
        files = self.forms()
        run = self.root / "runs" / "R0001.json"
        obj = t.load(run)
        obj["answer"] += " revised after grading"
        put(run, obj)
        with self.assertRaises(ValueError):
            t.report(self.root, files)


if __name__ == "__main__":
    unittest.main()
