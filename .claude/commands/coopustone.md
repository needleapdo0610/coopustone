---
description: Check and improve your UI/UX design with coopustone (e.g. /coopustone buttons hard to tap on mobile)
argument-hint: "[what you want to improve, or leave empty for a full audit]"
---
Use the coopustone skill (`.claude/skills/coopustone/SKILL.md`; if it is installed elsewhere, find `coopustone/SKILL.md`) and follow it exactly.

What the user wants to improve: $ARGUMENTS

If that is empty, run the full audit. Otherwise route it with the skill's step 0 table, scan only the matched modules (`design_check.py --only ...`), report focused findings with file:line, rule and fix, offer to auto-fix, and end with the human screenshot-review request.
