"""Offline regression tests for persist-skill.sh (no Cloudflare credentials)."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "persist-skill.sh"


class PersistSkillTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.project = self.root / "project"
        self.project.mkdir()
        self.bundle = self.root / "source" / "turnstile-spin"
        scripts = self.bundle / "scripts"
        scripts.mkdir(parents=True)
        (self.bundle / "SKILL.md").write_text("fixture skill\n")
        (self.bundle.parent / "LICENSE").write_text("fixture license\n")
        (scripts / "helper.sh").write_text("#!/usr/bin/env bash\n")
        self.script = scripts / SCRIPT.name
        shutil.copy2(SCRIPT, self.script)

    def run_script(self, target, project=None):
        result = subprocess.run(
            ["bash", str(self.script), "--path", str(target / "SKILL.md")],
            cwd=project or self.project,
            capture_output=True,
            text=True,
        )
        return result, json.loads(result.stdout)

    def test_copy_failure_is_reported(self):
        # A file where the parent directory should be prevents installation.
        parent = self.project / ".opencode"
        parent.write_text("keep this file\n")
        result, output = self.run_script(parent / "skills" / "turnstile-spin")
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(output, {"status": "error", "reason": "copy_failed"})
        self.assertEqual(parent.read_text(), "keep this file\n")

    def test_copy_to_new_or_empty_directory(self):
        for existing in (False, True):
            with self.subTest(existing=existing):
                target = self.project / str(existing) / "turnstile-spin"
                if existing:
                    target.mkdir(parents=True)
                result, output = self.run_script(target)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(output["status"], "ok")
                self.assertEqual((target / "SKILL.md").read_text(), "fixture skill\n")
                self.assertEqual((target / "LICENSE").read_text(), "fixture license\n")
                self.assertTrue(os.access(target / "scripts" / "helper.sh", os.X_OK))

    def test_nonempty_destination_is_preserved(self):
        target = self.project / "turnstile-spin"
        target.mkdir()
        existing = target / "SKILL.md"
        existing.write_text("existing skill\n")
        result, output = self.run_script(target)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(output["reason"], "target_not_empty")
        self.assertEqual(existing.read_text(), "existing skill\n")

    def test_destination_inside_source_is_rejected(self):
        target = self.bundle / "nested"
        result, output = self.run_script(target, project=self.bundle)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(output["reason"], "target_inside_bundle")
        self.assertFalse(target.exists())


if __name__ == "__main__":
    unittest.main()
