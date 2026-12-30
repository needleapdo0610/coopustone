#!/usr/bin/env python3
"""install.sh in temp projects, one per tool (stdlib unittest; needs bash)."""
import os
import re
import subprocess
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INSTALL = os.path.join(ROOT, "install.sh")
# Prefer /bin/bash so macOS tests run under 3.2.57, not a later Homebrew bash.
# `bash -n` only uses the bash that is running it; the Linux box is bash 5 and
# cannot prove 3.2 compatibility — that check is the macOS test run.
BASH = "/bin/bash" if os.path.isfile("/bin/bash") else "bash"
SK = "coopustone/SKILL.md"

EXPECT = {
    "claude":   [".claude/skills/" + SK],
    "cursor":   [".agents/skills/" + SK],
    "codex":    [".agents/skills/" + SK],
    "copilot":  [".agents/skills/" + SK],
    "gemini":   [".agents/skills/" + SK, ".gemini/commands/coopustone.toml"],
    "windsurf": [".agents/skills/" + SK],
    "cline":    [".agents/skills/" + SK],
    "roo":      [".agents/skills/" + SK],
    "zed":      [".agents/skills/" + SK],
    "kiro":     [".kiro/skills/" + SK],
    "continue": [".agents/skills/" + SK, ".continue/rules/coopustone.md"],
    "generic":  [".agents/skills/" + SK, "AGENTS.md"],
}
MARKER = {"claude": ".claude", "cursor": ".cursor", "codex": ".codex", "copilot": ".github/prompts",
          "gemini": ".gemini", "windsurf": ".windsurf", "cline": ".clinerules", "roo": ".roo",
          "zed": ".zed", "kiro": ".kiro", "continue": ".continue"}


def run(d, *args, stdin=None):
    cmd = [BASH, "-s", "--"] if stdin else [BASH, INSTALL]
    return subprocess.run(cmd + ["--source", ROOT, "--dir", d, *args], capture_output=True, text=True, input=stdin)


def tree(d):
    out = set()
    for root, dirs, files in os.walk(d):
        for f in files:
            out.add(os.path.relpath(os.path.join(root, f), d))
    return out


def rd(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def wr(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def case_inside_command_substitution(text):
    """Line numbers of `case` inside `$(...)`. macOS bash 3.2 cannot parse that."""
    hits = []
    i = 0
    while True:
        start = text.find("$(", i)
        if start < 0:
            return hits
        depth = 1
        j = start + 2
        while j < len(text) and depth:
            if text.startswith("$(", j):
                depth += 1
                j += 2
                continue
            if text[j] == ")":
                depth -= 1
            j += 1
        body = text[start + 2:j - 1]
        if re.search(r"\bcase\b", body):
            hits.append(text.count("\n", 0, start) + 1)
        i = start + 2


class InstallTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def ok(self, *args, **kw):
        r = run(self.d, *args, **kw)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r

    def test_script_parses_under_bash_n(self):
        r = subprocess.run([BASH, "-n", INSTALL], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_no_case_inside_command_substitution(self):
        # bash -n on Linux bash 5 accepts `case` inside `$(...)`; macOS bash 3.2 does not.
        hits = case_inside_command_substitution(rd(INSTALL))
        self.assertEqual(hits, [], "install.sh:%s: move `case` out of `$(...)` for macOS bash 3.2" % hits)

    def test_each_tool_install_and_uninstall(self):
        for tool, paths in EXPECT.items():
            with self.subTest(tool=tool), tempfile.TemporaryDirectory() as d:
                before = tree(d)
                r = run(d, "--tool", tool)
                self.assertEqual(r.returncode, 0, r.stderr)
                for p in paths:
                    self.assertTrue(os.path.isfile(os.path.join(d, p)), f"{tool}: {p}")
                r = run(d, "--uninstall")
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertEqual(tree(d), before, tool)
                self.assertFalse(os.path.exists(os.path.join(d, ".coopustone")))

    def test_detection_per_tool(self):
        for tool, marker in MARKER.items():
            with self.subTest(tool=tool), tempfile.TemporaryDirectory() as d:
                os.makedirs(os.path.join(d, marker))
                r = run(d, "--list")
                self.assertIn(f"detected: {tool}", r.stdout)

    def test_default_when_nothing_detected(self):
        r = self.ok()
        self.assertIn("using default: claude,codex", r.stdout)
        self.assertTrue(os.path.isfile(os.path.join(self.d, ".claude/skills", SK)))
        self.assertTrue(os.path.isfile(os.path.join(self.d, ".agents/skills", SK)))

    def test_no_duplicate_for_tools_that_read_claude_dir(self):
        self.ok("--tool", "claude,cursor,copilot,cline")
        self.assertTrue(os.path.isfile(os.path.join(self.d, ".claude/skills", SK)))
        self.assertFalse(os.path.exists(os.path.join(self.d, ".agents")))

    def test_idempotent(self):
        self.ok("--tool", "claude,gemini")
        first = rd(os.path.join(self.d, ".coopustone/manifest.tsv"))
        files = tree(self.d)
        self.ok("--tool", "claude,gemini")
        self.assertEqual(rd(os.path.join(self.d, ".coopustone/manifest.tsv")), first)
        self.assertEqual(tree(self.d), files)
        self.assertNotIn("backup", " ".join(files))

    def test_user_files_are_backed_up_and_restored(self):
        user = os.path.join(self.d, ".claude/skills/coopustone")
        os.makedirs(user)
        wr(os.path.join(user, "SKILL.md"), "my own skill\n")
        r = self.ok("--tool", "claude")
        self.assertIn("backed up existing .claude/skills/coopustone", r.stdout)
        self.assertNotEqual(rd(os.path.join(user, "SKILL.md")), "my own skill\n")
        self.ok("--uninstall")
        self.assertEqual(rd(os.path.join(user, "SKILL.md")), "my own skill\n")
        self.assertEqual(os.listdir(os.path.join(self.d, ".claude/skills")), ["coopustone"])

    def test_agents_md_block_keeps_user_text(self):
        p = os.path.join(self.d, "AGENTS.md")
        wr(p, "# Mine\n\n- rule\n")
        self.ok("--tool", "generic")
        self.ok("--tool", "generic")
        text = rd(p)
        self.assertEqual(text.count("coopustone:start"), 1)
        self.assertTrue(text.startswith("# Mine\n\n- rule\n"))
        self.ok("--uninstall")
        self.assertEqual(rd(p), "# Mine\n\n- rule\n")

    def test_update_reuses_tools_and_tool_change_cleans_up(self):
        self.ok("--tool", "kiro")
        r = self.ok("--update")
        self.assertIn("installed v", r.stdout)
        self.assertIn("for: kiro", r.stdout)
        self.ok("--tool", "claude")
        self.assertFalse(os.path.exists(os.path.join(self.d, ".kiro")))
        self.assertTrue(os.path.isfile(os.path.join(self.d, ".claude/skills", SK)))

    def test_piped_install_like_curl_bash(self):
        script = rd(INSTALL)
        r = run(self.d, "--tool", "codex", stdin=script)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(os.path.isfile(os.path.join(self.d, ".agents/skills", SK)))

    def test_all_tools_once_without_duplicates(self):
        before = tree(self.d)
        self.ok("--tool", "all")
        for p in (".claude/skills/" + SK, ".agents/skills/" + SK, ".kiro/skills/" + SK,
                  ".gemini/commands/coopustone.toml", ".continue/rules/coopustone.md", "AGENTS.md"):
            self.assertTrue(os.path.isfile(os.path.join(self.d, p)), p)
        self.ok("--uninstall")
        self.assertEqual(tree(self.d), before)

    def test_unknown_tool_fails(self):
        r = run(self.d, "--tool", "notatool")
        self.assertEqual(r.returncode, 2)

    def test_installed_checker_runs(self):
        self.ok("--tool", "claude")
        checker = os.path.join(self.d, ".claude/skills/coopustone/scripts/design_check.py")
        bad = os.path.join(self.d, ".claude/skills/coopustone/scripts/fixtures/bad")
        r = subprocess.run(["python3", checker, bad, "--only", "loading"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("focus: loading", r.stdout)


if __name__ == "__main__":
    unittest.main()
