# Changelog

New rules and changes go under **Unreleased**. Releases are dated (YYYY-MM-DD).

## Unreleased
### Fixed
- `design_check.py --only` accepts every skill folder name. Manual-only modules (`tactile-motion`, `input-precision`, `state-continuity`, `wayfinding-and-attention`, `ai-interaction`, and the workflow skills) used to exit 2 as unknown; they now select no automated findings, the same as `typography-and-layout`.
### Added
- GitHub Actions workflow `.github/workflows/test.yml` runs the checker tests and `python3 -m unittest discover -s tests` on pushes to `main` and on pull requests.

- Added `input-precision` (INP-01..13), `state-continuity` (STA-01..15), `wayfinding-and-attention` (WAY-01..08) and `ai-interaction` (AI-01..10) modules, docs only, no `design_check.py` rules. Each rule has a pass line and a cited source; terms without a source are listed as "Source not found" and have no rule (input buffering, visual weight).
- `ux-laws`: UX-13..29 (gulfs, modes, natural mapping, recognition over recall, premature commitment, situational limits, mental model, Tesler, grouping, signifiers, peak-end, poka-yoke, edge targets, thumb zone, visible keyboard focus, low viscosity). Viscosity is Green's "resistance to change: the cost of making small changes", with a pass line.
- `component-patterns`: CMP-19..26 (focus trap, focus return, roving tabindex, deliberate friction, interruption ladder, dark patterns, command palette, headless primitives). `motion-principles`: MOT-20..21. `loading-states`: LOAD-14..17 and a 10-second estimate on rule 13 (NN/G's 1 s no-loader limit differs from rule 1's 300 ms; rule 1 stays). `design-tokens-and-ai-rules-check`: TOK-13..16 (OKLCH ramps, continuous corners, colour in context, semantic tokens). `typography-and-layout`: TYPE-08..13. `css-units-and-breakpoints`: UNIT-09..10 (container queries, RTL and text expansion).
- Routing: four new rows (EN and 繁中) for the new manual-only modules. The colour ratio stays 60/30/10 (TOK rule 7).
- `tactile-motion` check module (TAC-01..10, docs only, no `design_check.py` rules): damped springs with starting constants for hover, drag, drop-target and press/drop dip; softer springs towards the back of a card stack; commit on drop with FLIP for neighbours instead of a post-animation re-render; drag and drop-target feedback; hover previews only on hover-capable pointers; fixed paint order (content, glass, labels); frame budget, read-before-write, time-based springs with a capped dt, and `will-change` only while dragging. Manual checks include `elementFromPoint` on every label at three widths and before/after longest-frame measurements. Sources: Quiet.md (s1dashu/quiet-md), Apple WWDC23 "Animate with springs", Paul Lewis (FLIP), web.dev, Glenn Fiedler, MDN. Estimated values (4% hover scale, 32ms dt cap) are labelled as estimates or prototype values.
- Routing: drag/drop, spring and dropped-frame requests (EN + 繁中) now route to `tactile-motion` + `motion-principles`.
- `component-patterns`: chart rules. Bars for categories, lines for continuous time (Uxy, https://www.instagram.com/p/DfjaUZxIEVL/); series never rely on colour alone (WCAG 2.2 SC 1.4.1). "charts / 圖表" now routes to `component-patterns`.
- `typography-and-layout`: reading lines never exceed 80 characters, or 40 for CJK (WCAG 2.2 SC 1.4.8).
- `design-tokens-and-ai-rules-check`: 8pt spacing grid, 4/12 only inside small components (spec.fm).

## 0.4.0 - 2026-11-30
### Added
- Docs-only UX and motion rules from bendoescareer's "19 Principles of UX & Animation (In under 21 seconds) pt.2" (https://www.instagram.com/reel/DgQPAH4xd39/, 2026-11-28): reserve space before late-loading content so controls do not jump; show progress on long waits, not just a spinner; morph a submit button into the spinner then the check; shared-element transitions (the tapped card grows into the next page with the same picture); a dragged item stays under the finger and lifts off with shadow and tilt; inertial scrolling that glides to a stop; animate quiet corner changes so they are seen; dim everything behind a popup; stack toasts with the newest on top; give the cursor slack when aiming at a submenu; display card numbers in groups of four; items that belong together move together.
- Password and similar rule checklists tick each rule off as the person types. Error messages still appear on blur.
### Unchanged
- No new `design_check.py` rules. Spinner remains allowed when the layout is unknown. Reversible Undo, odometer digits, skeleton-vs-spinner, last-item cut-off in horizontal scrollers, and progressive disclosure were already covered and were not duplicated. Shadow, tilt, scrim opacity, menu slack and deceleration values were not given in the source and were not invented.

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
