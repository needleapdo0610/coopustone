#!/usr/bin/env python3
"""Run: python3 test_design_check.py  (stdlib unittest, no dependencies)."""
import os
import unittest

import design_check as dc

HERE = os.path.dirname(os.path.abspath(__file__))


def rules(path, only=None):
    return {f["rule"] for f in dc.Scanner(only=only).scan([os.path.join(HERE, "fixtures", path)]).findings}


class FixtureTests(unittest.TestCase):
    def test_bad_fixture_hits_every_rule(self):
        expected = {"MOT-01", "MOT-02", "MOT-03", "MOT-04", "MOT-05", "MOT-06", "UNIT-01", "UNIT-02",
                    "UNIT-03", "UNIT-04", "HIT-01", "ESC-01", "ESC-02", "ESC-03", "TOK-02", "TOK-03", "LOAD-01", "LOAD-02",
                    "THEME-01", "COPY-01", "COPY-02"}
        self.assertEqual(rules("bad"), expected)

    def test_good_fixture_is_clean(self):
        self.assertEqual(rules("good"), set())

    def test_every_rule_points_to_an_existing_module(self):
        skills = os.path.normpath(os.path.join(HERE, "..", ".."))
        for rid, (_, module, _, _) in dc.RULES.items():
            self.assertTrue(os.path.isfile(os.path.join(skills, module, "SKILL.md")), f"{rid} -> {module}")

    def test_baseline_ratchet(self):
        sc = dc.Scanner().scan([os.path.join(HERE, "fixtures", "bad")])
        root = os.path.join(HERE, "fixtures", "bad")
        current = dc.per_file_counts(sc, root)
        self.assertEqual(dc.compare_baseline(current, current), ({}, {}))
        lower = {f: n - 1 for f, n in current.items()}
        worse, _ = dc.compare_baseline(current, lower)
        self.assertEqual(set(worse), set(current))
        higher = {f: n + 1 for f, n in current.items()}
        worse, better = dc.compare_baseline(current, higher)
        self.assertEqual(worse, {})
        self.assertEqual(set(better), set(current))

    def test_cli_baseline_roundtrip(self):
        import subprocess, sys, tempfile
        bad = os.path.join(HERE, "fixtures", "bad")
        with tempfile.TemporaryDirectory() as d:
            b = os.path.join(d, "baseline.json")
            run = lambda *a: subprocess.run([sys.executable, os.path.join(HERE, "design_check.py"), bad, *a],
                                            capture_output=True, text=True)
            self.assertEqual(run("--write-baseline", b).returncode, 0)
            self.assertEqual(run("--baseline", b).returncode, 0)
            self.assertEqual(run().returncode, 1)  # bad fixture has error-level findings

    def test_only_filters_by_module_alias(self):
        self.assertEqual(rules("bad", dc.resolve_only("motion")),
                         {"MOT-01", "MOT-02", "MOT-03", "MOT-04", "MOT-05", "MOT-06"})
        self.assertEqual(rules("bad", dc.resolve_only("loading")), {"LOAD-01", "LOAD-02"})
        self.assertEqual(rules("bad", dc.resolve_only("ux-laws")), {"HIT-01"})

    def test_only_combines_modules_and_rule_ids(self):
        self.assertEqual(rules("bad", dc.resolve_only("theming, ESC, TOK-02")),
                         {"THEME-01", "ESC-01", "ESC-02", "ESC-03", "TOK-02"})
        self.assertEqual(rules("bad", dc.resolve_only("components")), {"ESC-02", "ESC-03", "COPY-01", "COPY-02"})

    def test_only_all_and_unknown(self):
        self.assertIsNone(dc.resolve_only("all"))
        self.assertIsNone(dc.resolve_only(""))
        self.assertEqual(dc.resolve_only("typography"), set())  # manual-only module
        with self.assertRaises(ValueError):
            dc.resolve_only("sparkles")

    def test_every_alias_points_to_a_module(self):
        skills = os.path.normpath(os.path.join(HERE, "..", ".."))
        for alias, module in dc.ALIASES.items():
            self.assertTrue(os.path.isfile(os.path.join(skills, module, "SKILL.md")), f"{alias} -> {module}")

    def test_only_accepts_every_skill_folder_name(self):
        # README and SKILL.md say --only takes full module names. Manual-only
        # modules have no RULES rows; they must still resolve, not exit 2.
        skills = os.path.normpath(os.path.join(HERE, "..", ".."))
        automated = {module for _, module, _, _ in dc.RULES.values()}
        for name in sorted(os.listdir(skills)):
            if not os.path.isfile(os.path.join(skills, name, "SKILL.md")):
                continue
            selected = dc.resolve_only(name)
            if name in automated:
                self.assertTrue(selected, name)
            else:
                self.assertEqual(selected, set(), name)

    def test_cli_only_exit_codes(self):
        import subprocess, sys
        bad = os.path.join(HERE, "fixtures", "bad")
        run = lambda *a: subprocess.run([sys.executable, os.path.join(HERE, "design_check.py"), bad, *a],
                                        capture_output=True, text=True)
        self.assertEqual(run("--only", "loading").returncode, 0)   # warnings only
        self.assertEqual(run("--only", "motion").returncode, 1)    # MOT-03 is an error
        self.assertEqual(run("--only", "nope").returncode, 2)
        self.assertEqual(run("--only", "tactile-motion").returncode, 0)
        self.assertIn("focus: loading", run("--only=loading").stdout)

    def test_contrast_math(self):
        self.assertAlmostEqual(dc.contrast("#000000", "#ffffff"), 21.0, places=1)
        self.assertAlmostEqual(dc.contrast("#bdbdbd", "#ffffff"), 1.88, places=2)


if __name__ == "__main__":
    unittest.main()
