---
name: coopustone
description: >-
  Single entry point for coopustone design checks. Use when the user types
  "coopustone <what to improve>" or /coopustone, or says "check my design",
  "review my UI", "audit my UX", "design lint", or describes a design problem
  in English or Chinese ("animations feel stiff", "buttons hard to tap",
  "loading feels janky", "dark mode looks off", "make it look more premium",
  "動畫太生硬", "按鈕不好點", "深色模式怪怪的"). Routes the request to the
  relevant check modules (or a full audit when no focus is given), reports
  violations with file:line, rule and fix, then offers to auto-fix.
---
# coopustone (entry point)

Syntax: `coopustone <what you want to improve>` (or just "check my design"). Depending on the tool it may arrive as `/coopustone <...>` (Claude Code, Cursor, Kiro, Cline, Zed, Copilot, Devin/Windsurf), `/coopustone:coopustone <...>` (Claude Code plugin), `$coopustone <...>` (Codex) or the `/coopustone` custom command (Gemini CLI).
The improvement request is whatever text follows the trigger. Claude Code may append it as a final `ARGUMENTS: <text>` line; treat that line as the request. If there is no text, run the full audit.
One sentence from the user is enough. Do not ask setup questions; inspect the project and start.

## 0. Route the request
Take the text after "coopustone" (or the user's whole request). Match it against the table below, in English or Chinese, by meaning, not only exact words.
- **Empty, or "everything / full audit / 全部 / 整體檢查"** -> full audit: every module, no `--only`.
- **One or more rows match** -> run only those modules (plus the three escapes in step 2, which are always checked inside the matched area). Pass their aliases to `--only`.
- **Vague or aesthetic** ("looks off", "feels cheap", "不好看") -> pick the top 1-2 modules from the "Vague requests" rows, state in one line why you picked them, and run those. Offer the full audit at the end.
- **A specific screen or file** ("the settings page", "Header.tsx") -> also restrict the scan path to that file or folder.
- **Not a design request** -> say coopustone covers UI/UX design and stop.
Open the report with one line: `Focus: <modules> (from "<user text>")`.

| User says (EN) | User says (繁中) | Modules | `--only` |
|---|---|---|---|
| animation, motion, transition, stiff, janky animation, laggy, too slow, bouncy, hover, easing, tooltip, popover | 動畫、動效、轉場、生硬、卡卡、太慢、不順、hover、彈出、緩動 | motion-principles | `motion` |
| hard to tap/click, small buttons, mobile taps, too many options, cluttered choices, confusing nav, slow to respond | 不好點、按不到、按鈕太小、手機難按、選項太多、太雜、導覽亂、反應慢 | ux-laws (+ component-patterns if about buttons) | `ux` (`ux,components`) |
| loading, spinner, skeleton, flicker, flash, janky load, blank screen, empty state, error state, retry | 載入、讀取、轉圈、骨架、閃一下、白畫面、空狀態、錯誤畫面、重試 | loading-states | `loading` |
| breaks on resize, mobile layout, responsive, breakpoints, zoom, bigger font, text overflow, px vs rem | 跑版、縮放壞掉、手機版面、響應式、斷點、字放大、文字超出、單位 | css-units-and-breakpoints | `units` |
| colours, contrast, hard to read, inconsistent, off-brand, hard-coded, tokens, design system, spacing, radius, shadows | 顏色、對比、看不清楚、不一致、不像品牌、寫死、token、設計系統、間距、圓角、陰影 | design-tokens-and-ai-rules-check | `tokens` |
| dark mode, light mode, theme, theme switch, flash of wrong theme, glass, blur | 深色模式、淺色、主題、切換主題、閃一下、玻璃、毛玻璃 | theming (+ tokens for contrast) | `theming,tokens` |
| buttons, forms, validation, dialog, modal, confirm, delete, undo, list, table, truncation, settings, copy, labels, charts, graphs | 按鈕、表單、驗證、對話框、彈窗、確認、刪除、復原、列表、截斷、設定頁、文案、圖表 | component-patterns | `components` |
| drag and drop, drop jumps, drag lags, spring, physics, card stack, sortable grid, label covered, dropped frames, 60fps | 拖曳、放下會跳、拖起來卡、彈簧、手感、卡片堆疊、排序格子、名稱被蓋住、掉幀 | tactile-motion (manual) + motion-principles | `motion` |
| fonts, typography, headings, numbers jumping, line length, title, hero | 字體、字級、標題、數字跳動、行寬、主視覺標題 | typography-and-layout (manual) + units | `typography,units` |
| drag starts by accident, swipe fights scroll, drag stuck, submenu closes, flick feels dead, snap, overscroll, detents | 誤觸拖曳、滑動跟捲動打架、拖到一半卡住、子選單消失、慣性、吸附、橡皮筋 | input-precision (manual) | `ux` |
| page jumps while reading, back loses my place, wrong search results, double submit, duplicates, blank offline, focus lost, shareable link, stale data, collaboration | 閱讀時跳動、返回後位置不見、搜尋結果不對、重複送出、離線白畫面、焦點跑掉、分享連結、資料過期、協作 | state-continuity (manual) + loading-states | `loading` |
| can't find, unclear link, where am I, message missed, filters, keeps moving, too many notifications | 找不到、連結看不懂、我在哪、訊息沒人看到、篩選、一直在動、通知太多 | wayfinding-and-attention (manual) + ux-laws | `ux` |
| AI assistant, agent, suggestions, ghost text, autofill, auto-send, generative UI | AI 助理、代理、建議、自動補全、自動填、自動送出、生成式介面 | ai-interaction (manual) | (manual only) |
| **Vague:** premium, polished, modern, cleaner, looks cheap, "make it better" | 質感、高級、精緻、現代、乾淨、看起來很廉價、變好看 | design-tokens-and-ai-rules-check + typography-and-layout (then motion) | `tokens,typography` |
| **Vague:** feels off, something's wrong, not smooth | 怪怪的、哪裡不對、不順 | motion-principles + loading-states | `motion,loading` |
| **Vague:** accessibility, a11y, screen reader, keyboard | 無障礙、讀屏、鍵盤操作 | ux-laws + tokens (contrast) + motion (reduced motion) + component-patterns | `ux,tokens,motion,components` |
| (nothing), everything, full audit | （空白）、全部、整體檢查 | all modules | (no `--only`) |

Manual-only modules (`typography-and-layout`, `tactile-motion`, `input-precision`, `state-continuity`, `wayfinding-and-attention`, `ai-interaction`, workflow skills) have no automated rules; run their "Scan" greps and "Manual checks" by hand.
If a fix would visibly change the design (new colours, layout, "premium" requests), follow `../mock-first-workflow/SKILL.md`: propose 2-3 directions before editing code.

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
python3 <path-to-this-skill>/scripts/design_check.py <project-dir>                    # full audit, markdown table
python3 <path-to-this-skill>/scripts/design_check.py <project-dir> --only motion      # focused (aliases from step 0)
python3 <path-to-this-skill>/scripts/design_check.py <project-dir> --only ux,components --json
```
`--only` accepts module names (`motion-principles`), short aliases (`motion, ux, loading, units, tokens, theming, components, typography, escapes`) and rule ids or prefixes (`ESC`, `TOK-02`). `all` means no filter. It cannot be combined with a baseline.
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
Open each routed module (all of them for a full audit) and run its "Scan" and "Manual checks" against the real code. Prioritise the screens the user touches most.

| Module | Rule ids | What it enforces |
|---|---|---|
| `../motion-principles/SKILL.md` | MOT | <=300ms, never linear, ease-out in/out, reduced motion, frequency rule |
| `../ux-laws/SKILL.md` | HIT, UX | 44px / 2.75rem hit areas, Fitts, Hick, Miller, Doherty, Jakob, Postel, gulfs, modes, mental models, Tesler, signifiers, peak-end, visible focus, viscosity |
| `../loading-states/SKILL.md` | LOAD | 300ms show delay, 500ms minimum, skeleton vs spinner, empty/error states |
| `../css-units-and-breakpoints/SKILL.md` | UNIT | rem text, px borders, px breakpoints, growing buttons, font-scale test |
| `../design-tokens-and-ai-rules-check/SKILL.md` | TOK | tokens over hex, 4.5:1 contrast, one accent, radius/shadow rules, five-value check |
| `../theming/SKILL.md` | THEME | data-theme + CSS variables, no flash, fallbacks, colour meanings |
| `../component-patterns/SKILL.md` | COPY, CMP | buttons, forms, dialogs, focus trap and return, roving tabindex, friction, interruption levels, dark patterns, command palette, undo, lists, truncation, settings |
| `../typography-and-layout/SKILL.md` | TYPE | type scale, tabular numbers, line length, display-title rules |
| `../tactile-motion/SKILL.md` | TAC | springs, commit on drop, press dip, hover preview, paint order, frame budget (manual only) |
| `../input-precision/SKILL.md` | INP | drag threshold, gesture and axis lock, pointer capture, detents, scroll snap, overscroll, hover intent, safe triangle (manual only) |
| `../state-continuity/SKILL.md` | STA | scroll anchoring and restore, URL state, latest input wins, idempotency, stale-while-revalidate, offline (manual only) |
| `../wayfinding-and-attention/SKILL.md` | WAY | information scent, facets, attention budget, banner blindness, wayfinding, calm technology (manual only) |
| `../ai-interaction/SKILL.md` | AI | stop and dismiss, ask or do less, adjustable autonomy, human in the loop, ghost text, diff review, context (manual only) |

If a module folder is missing, skip it and say so in the report.

## 5. Severity
- **error**: users are blocked or excluded (contrast < 4.5:1, no reduced-motion handling, a target that cannot be hit, a dead-end empty/error state, a destructive action with no confirm or undo).
- **warn**: a stated rule with a number is broken (duration > 300ms, linear easing, px font sizes, rem breakpoints, hex outside tokens, loader rules).
- **info**: polish and consistency (copy, uppercase buttons, shadow tint, hover media query, scale drift).

## 6. Report (keep it short)
Use this template. Conclusion first. At most ~15 rows in the main table; group repeats ("TOK-01 x 37, top files: ...").

```markdown
# coopustone: <project>
Focus: <modules> (from "<user text>")   <- or "Full audit"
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
