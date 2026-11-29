---
name: design-review
description: >-
  Entry point for coopustone. Use when the user says "check my design",
  "review my UI", "audit my UX", "is my UI right?", "design lint", or asks to
  fix or enforce design quality in a project. Detects the stack, finds tokens
  and components, runs every coopustone check module, reports violations with
  file:line, rule and fix sorted by severity, then offers to auto-fix.
---
# Design review (orchestrator)

One sentence from the user is enough. Do not ask setup questions; inspect the project and start.

## 1. Detect the stack (read-only, ~1 minute)
- Package/config: `package.json`, `tailwind.config.*`, `postcss.config.*`, `vite.config.*`, `next.config.*`, `svelte.config.*`, `nuxt.config.*`, `astro.config.*`, `components.json` (shadcn), `index.html`.
- Styling: plain CSS / SCSS / CSS Modules / Tailwind / CSS-in-JS (`styled-components`, `@emotion`, `vanilla-extract`) / inline styles.
- Motion libraries: `framer-motion` / `motion`, `react-spring`, GSAP, CSS only.
- Tokens: files named `tokens.*`, `theme.*`, `variables.*`, `colors.*`, `design-system/`, `:root { --... }` blocks, Tailwind `theme.extend`, a `DESIGN.md` or `docs/design/`.
- Components: `components/ui/`, `Button.*`, `IconButton.*`, `Spinner.*`, `Skeleton.*`, `Dialog.*`, `Tooltip.*`, theme toggles.
Write down: stack, token source of truth (or "none"), component folder. Skip `node_modules`, build output, vendored and minified files.

## 2. Check the three escapes first
Most design drift comes from code that steps around the design system. Check these before anything else, on every review:
1. **ESC-01 hard-coded colours** (hex/rgb literals, Tailwind `bg-[#...]`) outside token files -> use a colour token, or add one to the theme.
2. **ESC-02 re-implemented primitives**: a raw `<button>` / `<input>` styled by hand where the project already has `Button` / `Input` -> use the existing component.
3. **ESC-03 hand-built overlays**: `fixed inset-0` divs or `position: fixed; inset: 0` used as a modal/sheet -> use the existing Dialog/Modal/Sheet primitive (it brings focus trap, Esc, scroll lock, `aria-modal`).
If the project has no tokens or primitives yet, say so in the report and recommend creating them; do not invent token names.

## 3. Run the automated pass
```bash
python3 <path-to-this-skill>/scripts/design_check.py <project-dir>          # markdown table
python3 <path-to-this-skill>/scripts/design_check.py <project-dir> --json   # for your own processing
```
Python 3 standard library only. Exit 1 means at least one error-level finding. Every finding is a heuristic: open the file and confirm before reporting it. Drop false positives silently (for example linear easing on a progress bar).
If Python is unavailable, run the same patterns with `rg` from each module's "Scan" section.
Every finding the script prints already carries its fix; keep that fix in your report so the user (or another agent) can correct it in the same run.

**Legacy projects (ratchet):** when a project has many existing violations, do not demand a big-bang cleanup. Record a baseline of per-file error+warn counts and make it only go down:
```bash
python3 <skill>/scripts/design_check.py . --write-baseline .coopustone-baseline.json   # once, commit it
python3 <skill>/scripts/design_check.py . --baseline .coopustone-baseline.json         # every review / CI
```
A file with more violations than its baseline fails (new violations must be fixed). A file with fewer passes; re-write the baseline to lock the lower number in. Offer to add the `--baseline` command to CI or a pre-commit hook.

## 4. Run the manual checks
Open each module and run its "Scan" and "Manual checks" against the real code. Prioritise the screens the user touches most.

| Module | Rule ids | What it enforces |
|---|---|---|
| `../motion-principles/SKILL.md` | MOT | <=300ms, never linear, ease-out in/out, reduced motion, frequency rule |
| `../ux-laws/SKILL.md` | HIT, UX | 44px / 2.75rem hit areas, Fitts, Hick, Miller, Doherty, Jakob, Postel |
| `../loading-states/SKILL.md` | LOAD | 300ms show delay, 500ms minimum, skeleton vs spinner, empty/error states |
| `../css-units-and-breakpoints/SKILL.md` | UNIT | rem text, px borders, px breakpoints, growing buttons, font-scale test |
| `../design-tokens-and-ai-rules-check/SKILL.md` | TOK | tokens over hex, 4.5:1 contrast, one accent, radius/shadow rules, five-value check |
| `../theming/SKILL.md` | THEME | data-theme + CSS variables, no flash, fallbacks, colour meanings |
| `../component-patterns/SKILL.md` | COPY, CMP | buttons, forms, dialogs, undo, lists, truncation, settings |
| `../typography-and-layout/SKILL.md` | TYPE | type scale, tabular numbers, line length, display-title rules |

If a module folder is missing, skip it and say so in the report.

## 5. Severity
- **error**: users are blocked or excluded (contrast < 4.5:1, no reduced-motion handling, a target that cannot be hit, a dead-end empty/error state, a destructive action with no confirm or undo).
- **warn**: a stated rule with a number is broken (duration > 300ms, linear easing, px font sizes, rem breakpoints, hex outside tokens, loader rules).
- **info**: polish and consistency (copy, uppercase buttons, shadow tint, hover media query, scale drift).

## 6. Report (keep it short)
Use this template. Conclusion first. At most ~15 rows in the main table; group repeats ("TOK-01 x 37, top files: ...").

```markdown
# Design review: <project>
**Verdict:** <one line, e.g. "3 errors, 12 warnings. Biggest risk: no reduced-motion handling and 1.9:1 body text.">
Stack: <stack>. Tokens: <source or "none found">. Scanned <N> files.

| # | Sev | Rule | Where | Problem | Fix |
|---|---|---|---|---|---|
| 1 | warn | ESC-01 | `src/Hero.tsx:8` | `bg-[#00b2ff]` hard-coded | Use `bg-accent`, or add the colour to the theme |
| 2 | error | TOK-02 | `src/Card.css:12` | #BDBDBD on #FFF = 1.9:1 | Use `--text-muted` (#6B6358, 5.9:1) |

**Human screenshot review needed:** the checks cannot judge whether the layout looks good. Please look at screenshots of <main screens> in default / empty / loading / error, light and dark, at 100% and 140% font size. <If you can take screenshots, attach them; otherwise list the screens.>
**Unverified:** <anything you could not confirm from code, e.g. "runtime loader timing", "contrast of text over images">
**Auto-fix available for:** rows 1, 3-9 (mechanical). **Needs a decision:** rows 2, 10 (visual change).
Reply "fix all", "fix errors", or list row numbers.
```

Rules for the report:
- Escapes (ESC-01/02/03) are listed first, then by severity.
- Every row has a real `file:line` you opened. No row without evidence; mark guesses "Unverified".
- Fix column names the exact token or value, never "improve" or "consider".
- Do not pad with praise or a long background section.
- Always end with the human screenshot-review request: a clean lint run is not visual QA.

## 7. Auto-fix (only after the user says yes)
- Mechanical, safe: px font-size -> rem (px/16), rem breakpoints -> px (rem x 16), `linear` -> ease token, durations > 300ms -> nearest token <= 300ms, add a reduced-motion block, add a hover media query, hex -> existing token with the same value, `height` -> `min-height` on buttons, add loader delay/minimum helper.
- Needs a decision (show a before/after or a mock first, see `../mock-first-workflow/SKILL.md`): colour/contrast changes that alter the look, new tokens, hit-area changes that move layout, copy changes.
- After fixing a legacy project, re-write the baseline so the lower counts are locked in.
- Make one commit or patch per module so each can be reverted. Re-run `design_check.py` and show the new counts.
- Never invent a token. If nothing fits, list a "Token gap" with the value and a suggested name for the user to approve.

## 8. Related, non-check skills
- `../mock-first-workflow/SKILL.md`: when a fix changes how the product looks, mock 2-3 directions on fake data before changing code.
- `../design-handoff-spec/SKILL.md`: turn an approved mock into an engineering spec.
- `../design-references/SKILL.md`: where to look when you need a real-product reference.

## Sources
- Philo (@cs2pm_ghost), "turn your design spec into automatic checks", https://www.instagram.com/reel/DgW31LnpnTN/ (2026-11-29): error messages that name the fix, the three escapes, per-file baseline that only goes down, and "lint is not visual QA".
- outtrue by Jakub Krehel (@jakubkrehel), MIT, Oxlint rules for React + Tailwind design systems, https://github.com/jakubkrehel/outtrue. If the project is React + Tailwind on Oxlint >= 1.92, recommend it for CI alongside this skill; `design_check.py` is a stack-agnostic, dependency-free approximation, not a port.
