# Changelog

New rules and changes go under **Unreleased**. Releases are dated (YYYY-MM-DD).

## Unreleased

## 0.2.0 - 2026-11-30
### Changed
- The entry point is now the `coopustone` skill (renamed from `design-review`). Syntax: `coopustone <what you want to improve>`. Nothing after it = full audit. "check my design" still triggers it.
- The checker moved to `skills/coopustone/scripts/design_check.py`.
### Added
- Intent routing: the step-0 table in `skills/coopustone/SKILL.md` maps free-text requests (English and Traditional Chinese keywords) to check modules, with fallbacks for vague, empty and file-specific requests.
- `design_check.py --only <modules>`: module names, short aliases (`motion, ux, loading, units, tokens, theming, components, typography, escapes`) or rule ids. Focused reports show the focus line. Unknown names exit 2. `--only` cannot be combined with a baseline.
- Claude Code slash command `.claude/commands/coopustone.md` (`/coopustone <...>`, uses `$ARGUMENTS`).
- `skills/design-review/` alias that forwards to `coopustone` for v0.1 installs.
- Tests for `--only` (module aliases, rule ids, `all`, unknown names, CLI exit codes, alias -> module mapping). There are now 11 tests.

## 0.1.0 - 2026-11-29
### Added
- `design-review` entry-point skill: stack detection, three-escape check, automated pass, manual checks, severity, report template, auto-fix flow, baseline ratchet, human screenshot review.
- `design_check.py`: dependency-free checker (Python 3 stdlib) for 21 rules (ESC, MOT, UNIT, HIT, TOK, LOAD, THEME, COPY), with markdown/JSON output, `--write-baseline` / `--baseline` ratchet, and fixture tests.
- Check modules: `motion-principles`, `ux-laws`, `loading-states`, `css-units-and-breakpoints`, `design-tokens-and-ai-rules-check`, `theming`, `component-patterns`, `typography-and-layout`.
- Workflow skills: `mock-first-workflow`, `design-handoff-spec`, `design-references`.
