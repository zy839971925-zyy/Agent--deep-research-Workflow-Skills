"""Behavioral contracts for the v2 packet checker, not model evaluation."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/reasoning-workflow/scripts/check_research_packet.py"

class ResearchReceipts(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.packet = {"schema_version": 2, "sources": [], "claims": []}
        self.src("register", b"The rule started on March 1.", "official")
        self.src("field-test", b"We observed enforcement on March 4.", "observer")
        self.packet["claims"] = [{
            "id": "c1", "text": "Starts and enforcement differ.",
            "status": "inferred", "scope": {"jurisdiction": "North"},
            "min_support_groups": 2, "evidence": [
                self.ev("register", "started on March 1"),
                self.ev("field-test", "enforcement on March 4"),
            ],
        }]

    def src(self, sid, data, origin, **kwargs):
        path = self.root / f"{sid}.txt"
        path.write_bytes(data)
        s = {"id": sid, "access": "opened", "file": path.name,
             "sha256": sha256(data).hexdigest(), "origin": origin}
        s.update(kwargs)
        self.packet["sources"].append(s)
        return s

    def ev(self, source, passage, role="support", scope="North"):
        return {"source": source, "passage": passage, "role": role,
                "scope": {"jurisdiction": scope}}

    def run_check(self, good):
        p = self.root / "packet.json"
        p.write_text(json.dumps(self.packet), encoding="utf-8")
        proc = subprocess.run([sys.executable, SCRIPT, p], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0 if good else 1, proc.stderr + proc.stdout)
        result = json.loads(proc.stdout)
        self.assertEqual(result["passed"], good)
        return result

    def test_distinct_declared_roots_pass_and_audit_is_bounded(self):
        result = self.run_check(True)
        self.assertEqual(result["claims"][0]["support_groups_lower_bound"], 2)
        self.assertFalse(result["entailment_verified"])

    def test_copies_not_counted_even_with_differing_origin_labels(self):
        self.src("mirror", b"The rule started on March 1.", "different-brand")
        self.packet["claims"][0]["evidence"][1] = self.ev("mirror", "started on March 1")
        self.assertIn("support group", self.run_check(False)["error"])

    def test_transitive_parent_not_independent(self):
        self.src("syndication", b"Report paraphrases date March 1.", "different-brand", parents=["register"])
        self.packet["claims"][0]["evidence"][1] = self.ev("syndication", "date March 1")
        self.assertIn("support group", self.run_check(False)["error"])

    def test_scope_slippage_requires_context_only(self):
        self.packet["claims"][0]["evidence"][1]["scope"]["jurisdiction"] = "South"
        self.assertIn("scope", self.run_check(False)["error"])
        self.packet["claims"][0]["evidence"][1]["role"] = "context"
        self.packet["claims"][0]["min_support_groups"] = 1
        self.assertEqual(self.run_check(True)["claims"][0]["support_groups_lower_bound"], 1)

    def test_unopened_source_cannot_be_leading_evidence(self):
        self.packet["sources"].append({"id": "blocked", "access": "inaccessible", "reason": "sign-in"})
        self.packet["claims"][0]["evidence"][1] = self.ev("blocked", "some quote")
        self.assertIn("opened", self.run_check(False)["error"])

    def test_hash_drift_rejected_even_if_passage_survives(self):
        (self.root / "register.txt").write_bytes(b"ERRATUM. The rule started on March 1.")
        self.assertIn("sha256", self.run_check(False)["error"])

    def test_known_at_cannot_use_later_publication_but_retroactive_can(self):
        self.packet["claims"][0].update(time_basis="known_at", as_of="2025-03-01")
        self.packet["sources"][0]["published_on"] = "2025-02-26"
        self.packet["sources"][1]["published_on"] = "2025-03-06"
        self.assertIn("as_of", self.run_check(False)["error"])
        self.packet["claims"][0]["time_basis"] = "retrospective"
        self.run_check(True)

    def test_cycles_rejected(self):
        self.packet["sources"][0]["parents"] = ["field-test"]
        self.packet["sources"][1]["parents"] = ["register"]
        self.assertIn("cycle", self.run_check(False)["error"])

    def test_later_access_does_not_establish_past_availability(self):
        self.packet["claims"][0].update(time_basis="known_at", as_of="2025-03-01")
        self.packet["sources"][0]["retrieved_on"] = "2025-12-01"
        self.assertIn("published_on", self.run_check(False)["error"])


    def test_mirror_with_conflicting_parent_labels_does_not_double_count(self):
        self.src("copy-a", b"Observed the same event.", "copy-a", parents=["register"])
        self.src("copy-b", b"Observed the same event.", "copy-b", parents=["field-test"])
        self.packet["claims"][0]["evidence"] = [
            self.ev("copy-a", "the same event"),
            self.ev("copy-b", "the same event"),
        ]
        self.assertIn("support group", self.run_check(False)["error"])

    def test_same_passage_conflict_must_be_explained(self):
        claim = self.packet["claims"][0]
        claim["status"] = "contested"
        claim["evidence"].append(self.ev("register", "started on March 1", "counter"))
        self.assertIn("same_passage_resolution", self.run_check(False)["error"])
        claim["same_passage_resolution"] = "Explicit two-way interpretation under conflicting definitions."
        self.assertTrue(self.run_check(True)["claims"][0]["same_passage_on_both_sides"])

    def test_wrong_type_is_a_structured_rejection(self):
        self.packet["claims"][0]["time_basis"] = ["known_at"]
        self.assertIn("time_basis", self.run_check(False)["error"])

    def test_distinct_reports_with_identical_ancestor_bytes_are_not_independent(self):
        self.src("intermediate-a", b"Same intermediate observation.", "i1", parents=["register"])
        self.src("intermediate-b", b"Same intermediate observation.", "i2", parents=["field-test"])
        self.src("report-a", b"Article A cites the intermediate observation.", "r1", parents=["intermediate-a"])
        self.src("report-b", b"Article B cites the intermediate observation.", "r2", parents=["intermediate-b"])
        self.packet["claims"][0]["evidence"] = [
            self.ev("report-a", "Article A"),
            self.ev("report-b", "Article B"),
        ]
        self.assertIn("support group", self.run_check(False)["error"])
