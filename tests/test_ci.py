#!/usr/bin/env python3
"""GitHub Actions must run the same test commands the README documents."""
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORKFLOW = os.path.join(ROOT, ".github", "workflows", "test.yml")
README_COMMANDS = (
    "python3 skills/coopustone/scripts/test_design_check.py",
    "python3 -m unittest discover -s tests",
)


class CiTests(unittest.TestCase):
    def test_workflow_runs_readme_test_commands(self):
        self.assertTrue(os.path.isfile(WORKFLOW), "add .github/workflows/test.yml so GitHub runs the README tests")
        with open(WORKFLOW, encoding="utf-8") as fh:
            text = fh.read()
        for cmd in README_COMMANDS:
            self.assertIn(cmd, text, "workflow must run: " + cmd)
        with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as fh:
            readme = fh.read()
        for cmd in README_COMMANDS:
            self.assertIn(cmd, readme, "README must keep documenting: " + cmd)


if __name__ == "__main__":
    unittest.main()
