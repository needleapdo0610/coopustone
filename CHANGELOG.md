# Changelog

New rules and changes go under **Unreleased**. Releases are dated (YYYY-MM-DD).

## Unreleased

## 0.3.0 - 2026-11-30
### Added
- One-line installer `install.sh` (`curl -fsSL .../install.sh | bash`, bash only, no npx). Detects tools from project markers or takes `--tool`. Supports `--update`, `--uninstall` and `--list`. Re-running is idempotent. Existing non-coopustone files are backed up before being replaced and restored on uninstall. State lives in `.coopustone/`.
- Support for Claude Code, Cursor, Codex, GitHub Copilot, Gemini CLI, Windsurf (Devin Local), Cline, Roo Code, Zed, Kiro, Continue and a generic `AGENTS.md` fallback. Tools that read Agent Skills get the skill folders directly. Gemini CLI also gets a `/coopustone` custom command, Continue gets a rule pointer, and the generic adapter adds a marked block to `AGENTS.md`.
- `scripts/build_adapters.py`: a stdlib-only generator that writes `adapters/` and `.claude-plugin/` from `skills/`. `--check` fails when they are stale.
- Claude Code plugin and marketplace manifests (`.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`). Install with `/plugin marketplace add needleapdo0610/coopustone` and then `/plugin install coopustone@coopustone`.
- `docs/INTEGRATIONS.md`: per-tool install paths and triggers with links to the official docs, plus what is still unverified.
- Tests: `tests/test_adapters.py` checks the generated files are up to date and valid. `tests/test_install.py` covers install and uninstall for every tool in temp dirs, detection, the default, idempotency, backup and restore, `AGENTS.md` block handling, `--update`, switching tools, piped install and bad input.
- The entry skill explains how the request arrives in each tool (`/coopustone`, `/coopustone:coopustone`, `$coopustone`, Claude's `ARGUMENTS:` line).
### Removed
- `.claude/commands/coopustone.md`. Claude Code merged commands into skills, and a skill wins over a command with the same name, so `/coopustone` now comes from the skill itself.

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
