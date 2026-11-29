# Changelog

New rules and changes go under **Unreleased**. Releases are dated (YYYY-MM-DD).

## Unreleased

## 0.1.0 - 2026-11-29
### Added
- `design-review` entry-point skill: stack detection, three-escape check, automated pass, manual checks, severity, report template, auto-fix flow, baseline ratchet, human screenshot review.
- `design_check.py`: dependency-free checker (Python 3 stdlib) for 21 rules (ESC, MOT, UNIT, HIT, TOK, LOAD, THEME, COPY), with markdown/JSON output, `--write-baseline` / `--baseline` ratchet, and fixture tests.
- Check modules: `motion-principles`, `ux-laws`, `loading-states`, `css-units-and-breakpoints`, `design-tokens-and-ai-rules-check`, `theming`, `component-patterns`, `typography-and-layout`.
- Workflow skills: `mock-first-workflow`, `design-handoff-spec`, `design-references`.
