from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "mcnos-create-skill"
CREATE = SKILL / "scripts" / "create_mcnos_skill.py"
VALIDATE = SKILL / "scripts" / "validate_mcnos_skill.py"
PACKAGE = ROOT / "scripts" / "package_skill.py"


class SkillToolingTests(unittest.TestCase):
    def test_checked_in_skill_is_valid(self):
        result = subprocess.run([sys.executable, str(VALIDATE), str(SKILL)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_generated_skill_is_valid_and_publish_requires_approval(self):
        with tempfile.TemporaryDirectory() as temp:
            command = [
                sys.executable,
                str(CREATE),
                "mcnos-test-publish",
                "--path",
                temp,
                "--description",
                "Create a governed test publish package when validating MCNOS skill tooling.",
                "--handler",
                "test.publish",
                "--permission",
                "channel:publish",
                "--approval",
                "final_channel_content",
            ]
            created = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(created.returncode, 0, created.stdout + created.stderr)
            skill_dir = Path(temp) / "mcnos-test-publish"
            valid = subprocess.run([sys.executable, str(VALIDATE), str(skill_dir)], capture_output=True, text=True)
            self.assertEqual(valid.returncode, 0, valid.stdout + valid.stderr)
            manifest = skill_dir / "agents" / "mcnos.yaml"
            manifest.write_text(
                manifest.read_text().replace(
                    'approvals:\n  - "final_channel_content"\n',
                    "approvals: []\n",
                )
            )
            invalid = subprocess.run([sys.executable, str(VALIDATE), str(skill_dir)], capture_output=True, text=True)
            self.assertNotEqual(invalid.returncode, 0)
            self.assertIn("channel:publish requires final_channel_content approval", invalid.stdout)

    def test_package_is_reproducible(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp)
            first = subprocess.run([sys.executable, str(PACKAGE), str(SKILL), "--output", str(output)], capture_output=True, text=True)
            self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
            first_hash = (output / "mcnos-create-skill.zip.sha256").read_text()
            second = subprocess.run([sys.executable, str(PACKAGE), str(SKILL), "--output", str(output)], capture_output=True, text=True)
            self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
            self.assertEqual(first_hash, (output / "mcnos-create-skill.zip.sha256").read_text())


if __name__ == "__main__":
    unittest.main()
