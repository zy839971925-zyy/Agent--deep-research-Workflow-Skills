"""Static and executable checks for the runtime ZIP, not model compliance."""
import hashlib
import importlib.util
import io
import json
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/build_runtime_bundle.py"
BUILD = runpy.run_path(str(SCRIPT))
SOURCE = BUILD["PACKAGE"]


class RuntimeBundleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.version, cls.files = BUILD["collect"](SOURCE)
        cls.data = BUILD["archive"](cls.files)

    def test_reproducible_and_within_upload_limits(self):
        self.assertEqual(BUILD["archive"](dict(reversed(list(self.files.items())))), self.data)
        with zipfile.ZipFile(io.BytesIO(self.data)) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(z.namelist(), ["reasoning-workflow/" + n for n in sorted(self.files)])
            self.assertLessEqual(len(z.namelist()), 100)
            self.assertLessEqual(sum(i.file_size for i in z.infolist()), 2 * 1024 * 1024)
            self.assertLessEqual(len(self.data), 2 * 1024 * 1024)
            for n in self.files:
                self.assertEqual(z.read("reasoning-workflow/" + n), self.files[n])

    def test_content_identity_license_and_minimality(self):
        generated = {"SHA256SUMS", "RUNTIME.md", "RELEASE.json"}
        for n in set(self.files) - generated:
            self.assertEqual(self.files[n], (SOURCE / n).read_bytes(), n)
        self.assertEqual(self.files["LICENSE.txt"], (ROOT / "LICENSE").read_bytes())
        self.assertFalse(any(n.startswith(("tests/", "docs/", "meta/", "evals/")) for n in self.files))
        self.assertNotIn("scripts/build_distribution.py", self.files)
        meta = json.loads(self.files["RELEASE.json"])
        self.assertEqual(meta["distribution_variant"], "runtime")
        self.assertNotIn("test_entry", meta)
        self.assertIn(meta["integration_notes"], self.files)
        sums = self.files["SHA256SUMS"].decode().splitlines()
        expected = [f"{hashlib.sha256(self.files[n]).hexdigest()}  {n}"
                    for n in sorted(set(self.files) - {"SHA256SUMS"})]
        self.assertEqual(sums, expected)

    def test_missing_routes_and_broken_local_links_fail(self):
        files = dict(self.files)
        del files[json.loads(files["routing-index.json"])["references"][0]["path"]]
        with self.assertRaisesRegex(ValueError, "missing routed resource"):
            BUILD["check_paths"](files)
        for target in ("../private.md", "%2e%2e/outside.md", "docs/absent.md", "/absolute.md"):
            files = dict(self.files)
            files["SKILL.md"] += f"\n[bad]({target})\n".encode()
            with self.assertRaisesRegex(ValueError, "missing runtime link"):
                BUILD["check_paths"](files)

    def test_extracted_skill_and_resource_loading(self):
        with tempfile.TemporaryDirectory() as temp:
            with zipfile.ZipFile(io.BytesIO(self.data)) as z:
                z.extractall(temp)
            root = Path(temp) / "reasoning-workflow"
            # The full release CI installs Markdown and checks rendered anchors too.
            if importlib.util.find_spec("markdown"):
                checker = runpy.run_path(str(SOURCE / "tests/check_package.py"))["check"]
                report = checker(root)
                self.assertTrue(report["passed"], report["failures"])
                self.assertGreater(report["local_markdown_links_checked"], 0)
            for name in ("standard_profile.json", "ultra_delegated_profile.json"):
                result = subprocess.run(
                    [sys.executable, "-B", str(root / "scripts/prepare_task.py"),
                     str(SOURCE / "tests/fixtures" / name)], cwd=temp,
                    capture_output=True, text=True, check=True)
                receipt = json.loads(result.stdout)
                self.assertTrue(receipt["passed"])
                self.assertFalse(receipt["task_executed"] or receipt["authority_granted"])
                ids = {r["reference_id"] for r in receipt["selected_references"]}
                if name.startswith("ultra"):
                    self.assertIn("ultra-research", ids)

    def test_cli_rejects_drift_oversize_and_unsafe_files(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            script = root / "scripts" / SCRIPT.name
            script.parent.mkdir()
            shutil.copyfile(SCRIPT, script)
            package = root / "skills" / SOURCE.name
            shutil.copytree(SOURCE, package)
            cmd = [sys.executable, "-B", str(script)]
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            target = root / json.loads(result.stdout)["archive"]
            check = cmd + ["--check"]
            self.assertEqual(subprocess.run(check, capture_output=True).returncode, 0)
            target.write_bytes(b"wrong")
            self.assertNotEqual(subprocess.run(check, capture_output=True).returncode, 0)
            self.assertEqual(target.read_bytes(), b"wrong")
            bad = package / "references/.unintended.md"
            bad.write_text("private", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "nonportable"):
                BUILD["collect"](package)
            bad.rename(package / "references/extra.md")
            (package / "references/extra.md").write_bytes(b"X" * BUILD["MAX_BYTES"])
            with self.assertRaisesRegex(ValueError, "limit"):
                BUILD["collect"](package)
