#!/usr/bin/env python3
"""Adapters and plugin manifests must be regenerated from skills/ (stdlib unittest)."""
import json
import os
import subprocess
import sys
import tomllib
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import build_adapters as ba  # noqa: E402


def rd(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def wr(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


class AdapterTests(unittest.TestCase):
    def test_generated_files_are_up_to_date(self):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "build_adapters.py"), "--check"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_every_skill_is_listed_and_valid(self):
        names = [n for n, _ in ba.skills()]
        self.assertIn("coopustone", names)
        tsv = rd(os.path.join(ROOT, "adapters", "targets.tsv"))
        self.assertIn("# skills\t" + ",".join(names), tsv)
        for n, d in ba.skills():
            self.assertRegex(n, r"^[a-z0-9]+(-[a-z0-9]+)*$")  # Zed/Copilot/Cline name rules
            self.assertLessEqual(len(n), 64)
            self.assertLessEqual(len(d), 1024, n)          # Cline/Zed description limit

    def test_gemini_command_is_valid_toml_with_args(self):
        data = tomllib.loads(rd(os.path.join(ROOT, "adapters/gemini/.gemini/commands/coopustone.toml")))
        self.assertIn("{{args}}", data["prompt"])
        self.assertTrue(data["description"])

    def test_plugin_manifests_match_changelog_version(self):
        ver = ba.version()
        plugin = json.loads(rd(os.path.join(ROOT, ".claude-plugin/plugin.json")))
        market = json.loads(rd(os.path.join(ROOT, ".claude-plugin/marketplace.json")))
        self.assertEqual(plugin["version"], ver)
        self.assertEqual(market["plugins"][0]["source"], "./")
        self.assertEqual(market["plugins"][0]["name"], plugin["name"])

    def test_every_tool_has_a_known_kind(self):
        for tool, spec in ba.TOOLS.items():
            for kind, dest, alts, src in spec["targets"]:
                self.assertIn(kind, ("skills", "file", "block"), tool)
                if kind != "skills":
                    self.assertTrue(os.path.isfile(os.path.join(ROOT, "adapters", src)), src)


if __name__ == "__main__":
    unittest.main()
