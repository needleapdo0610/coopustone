# coopustone

UI/UX design rules as Agent Skills, behind one entry point. Install it, then type **`coopustone <what you want to improve>`**. Your agent works out which design areas you mean, scans only those parts of your project, and reports each violation with its `file:line`, the rule and the fix. Then it offers to fix them.

Every rule here has a concrete number and a credited source. We add new rules as we learn them (see [CHANGELOG](CHANGELOG.md)).

## Quickstart

Install it once from your project root (bash, no Node needed):

```bash
curl -fsSL https://raw.githubusercontent.com/needleapdo0610/coopustone/main/install.sh | bash
```

The installer detects which agent tools your project uses (`.claude/`, `.cursor/`, `.gemini/`, `.kiro/`, ...) and installs the skills where each one looks. If it finds none, it installs for Claude Code and the shared `.agents/skills/` folder. Options:

```bash
curl -fsSL https://raw.githubusercontent.com/needleapdo0610/coopustone/main/install.sh | bash -s -- --tool cursor,gemini   # pick tools
curl -fsSL https://raw.githubusercontent.com/needleapdo0610/coopustone/main/install.sh | bash -s -- --update              # latest version, same tools
curl -fsSL https://raw.githubusercontent.com/needleapdo0610/coopustone/main/install.sh | bash -s -- --uninstall           # remove, restore backups
curl -fsSL https://raw.githubusercontent.com/needleapdo0610/coopustone/main/install.sh | bash -s -- --list                # dry run
```

Tools: `claude, cursor, codex, copilot, gemini, windsurf, cline, roo, zed, kiro, continue, generic` (or `all`). Re-running is safe. If a file it wants to write already exists and isn't from coopustone, it is moved to `<name>.coopustone-backup-<timestamp>` first, and `--uninstall` puts it back. State lives in `.coopustone/`.

Claude Code can also install it as a plugin:

```text
/plugin marketplace add needleapdo0610/coopustone
/plugin install coopustone@coopustone
```

Plugin skills are namespaced, so the command becomes `/coopustone:coopustone <...>`.

Then tell your agent what bothers you:

```text
coopustone the animations feel stiff
coopustone buttons are hard to tap on mobile
coopustone 載入的時候畫面會閃
coopustone dark mode looks off
coopustone make it look more premium
coopustone                      <- nothing after it = full audit
```

Most tools also take it as a slash command, `/coopustone <...>` (see the table below). Plain requests like "check my design" or "review my UI" work too.

### What you say -> what gets checked

| You say (examples) | 中文例子 | Modules checked |
|---|---|---|
| stiff / janky / slow animation, hover, easing | 動畫太生硬、轉場卡卡 | motion-principles |
| hard to tap, small buttons, too many options | 按鈕不好點、選項太多 | ux-laws (+ component-patterns) |
| loading flicker, spinner, blank or empty screen | 載入會閃、白畫面、空狀態 | loading-states |
| breaks on resize or zoom, mobile layout, bigger font | 跑版、字放大就壞 | css-units-and-breakpoints |
| colours, contrast, inconsistent, off-brand | 顏色不一致、看不清楚 | design-tokens-and-ai-rules-check |
| dark mode, theme switch, glass | 深色模式怪怪的 | theming + tokens |
| forms, dialogs, delete / undo, lists, copy, charts | 表單、彈窗、刪除、文案、圖表 | component-patterns |
| fonts, headings, jumping numbers | 字體、數字跳動 | typography-and-layout + units |
| drag and drop jumps, springs, card stacks, dropped frames | 拖曳放下會跳、彈簧手感、掉幀 | tactile-motion + motion-principles |
| drag starts by accident, swipe fights scroll, snapping, overscroll | 誤觸拖曳、滑動跟捲動打架、吸附 | input-precision |
| page jumps, back loses my place, wrong results, double submit, offline | 頁面跳動、返回位置不見、重複送出、離線 | state-continuity + loading-states |
| can't find it, unclear link, missed message, too many notifications | 找不到、連結看不懂、通知太多 | wayfinding-and-attention + ux-laws |
| AI assistant, suggestions, ghost text, auto-send | AI 助理、建議、自動補全、自動送出 | ai-interaction |
| premium, polished, looks cheap | 質感、高級、看起來廉價 | tokens + typography (then motion) |
| feels off, not smooth | 怪怪的、不順 | motion + loading |
| accessibility, keyboard, screen reader | 無障礙 | ux-laws + tokens + motion + components |
| (nothing) / everything | （空白）、全部 | all modules |

For a vague request, the agent picks the top 1-2 areas, says why, and offers a full audit afterwards. The full keyword list lives in [`skills/coopustone/SKILL.md`](skills/coopustone/SKILL.md), step 0.

### Supported tools

"Docs" means the official docs say the tool loads skills from that folder and supports that trigger. We tested the installer for every tool, and the Claude Code plugin with the real CLI, but we have not opened each IDE to watch it load the skills. Links and details: [docs/INTEGRATIONS.md](docs/INTEGRATIONS.md).

| Tool | What gets installed where | Trigger | Status |
|---|---|---|---|
| Claude Code | skills -> `.claude/skills/` (or the plugin above) | `/coopustone <...>`, plugin `/coopustone:coopustone <...>` | Docs; plugin tested |
| Cursor | skills -> `.agents/skills/` (`.claude/skills/` if Claude is also selected) | `/coopustone <...>` | Docs |
| Codex CLI / IDE | skills -> `.agents/skills/` | `$coopustone <...>` | Docs |
| GitHub Copilot | skills -> `.agents/skills/` (`.claude/skills/` if Claude is also selected) | `/coopustone <...>` in VS Code chat | Docs (CLI slash 未驗證) |
| Gemini CLI | skills -> `.agents/skills/`; command -> `.gemini/commands/coopustone.toml` | `/coopustone <...>` | Docs |
| Windsurf (Devin Local) | skills -> `.agents/skills/` | `/coopustone <...>` | Docs |
| Cline | skills -> `.agents/skills/` (`.claude/skills/` if Claude is also selected) | `/coopustone <...>` | Docs |
| Roo Code | skills -> `.agents/skills/` | plain request | Docs (slash 未驗證) |
| Zed | skills -> `.agents/skills/` | `/coopustone <...>` | Docs |
| Kiro | skills -> `.kiro/skills/` | `/coopustone <...>` | Docs |
| Continue | skills -> `.agents/skills/`; rule -> `.continue/rules/coopustone.md` | plain request | Rule: Docs; skills 未驗證 |
| Anything else (`generic`) | skills -> `.agents/skills/`; a marked block in `AGENTS.md` | plain request | 未驗證 |

Every tool also triggers on a plain request ("coopustone dark mode looks off", "check my design"). There is no `install.ps1` yet; on Windows use Git Bash or WSL.

If you install for several tools, some tools may see the skills twice (for example Cursor reads both `.claude/skills/` and `.agents/skills/`). The installer avoids this where it can.

Keep the skill folders side by side. `coopustone` links to the check modules by relative path (`../motion-principles/SKILL.md`).

### Run the checker without an agent

```bash
python3 .claude/skills/coopustone/scripts/design_check.py .                      # full audit, exit 1 on errors
python3 .claude/skills/coopustone/scripts/design_check.py . --only motion,ux     # focused
python3 .claude/skills/coopustone/scripts/design_check.py . --json               # machine-readable
```

`--only` takes these aliases: `motion, ux, loading, units, tokens, theming, components, typography, escapes`. It also takes full module names and rule ids (`ESC`, `TOK-02`).

The checker needs only the Python 3 standard library. On a legacy codebase, use a ratchet: per-file violation counts may only go down.

```bash
python3 .claude/skills/coopustone/scripts/design_check.py . --write-baseline .coopustone-baseline.json   # once, commit it
python3 .claude/skills/coopustone/scripts/design_check.py . --baseline .coopustone-baseline.json         # in CI / pre-commit
```

## Skills

| Skill | Type | What it enforces | 中文 |
|---|---|---|---|
| [coopustone](skills/coopustone/SKILL.md) | **Entry point** | Routes `coopustone <what to improve>` to the right modules, or runs a full audit when nothing follows. Detects the stack and checks the three escapes first (hard-coded colours, rebuilt primitives, hand-built overlays). Writes a focused report, offers auto-fix, keeps the baseline ratchet, and asks for a human screenshot review | 打「coopustone + 想改善的地方」就只查相關項目；空白就全案稽核 |
| [design-review](skills/design-review/SKILL.md) | Alias | The v0.1 name, which now points to `coopustone` | 舊名稱，轉到 coopustone |
| [motion-principles](skills/motion-principles/SKILL.md) | Check (MOT) | UI animation <= 300ms, never linear, ease-out for enter/exit, `scale(0.95)` entrances, `0.97` press, reduced motion, frequency rule | 動效 300ms 內、不用 linear、尊重減少動態 |
| [ux-laws](skills/ux-laws/SKILL.md) | Check (HIT, UX) | Hit areas >= 2.75rem / 44px, plus Fitts, Hick, Miller, Doherty, Postel and Jakob, gulfs, modes, mental models, Tesler, signifiers, peak-end, poka-yoke, visible focus and low viscosity | 點擊區至少 2.75rem，與常用 UX 法則 |
| [loading-states](skills/loading-states/SKILL.md) | Check (LOAD) | No loader under 300ms, keep it >= 500ms once shown, skeleton vs spinner, per-block empty and error states, optimistic updates | 300ms 內不出 loader、出現至少 500ms |
| [css-units-and-breakpoints](skills/css-units-and-breakpoints/SKILL.md) | Check (UNIT) | rem for text, % for layout, px for borders, px breakpoints, buttons that grow, font-scale test at 100/125/140% | 字用 rem、框線用 px、斷點用 px |
| [design-tokens-and-ai-rules-check](skills/design-tokens-and-ai-rules-check/SKILL.md) | Check (ESC-01, TOK) | Tokens instead of literals, 4.5:1 contrast, one accent, radius and shadow rules, and the five-value check for AI output | 用 token、對比 4.5:1、五個值驗收 AI |
| [theming](skills/theming/SKILL.md) | Check (THEME) | `data-theme` with CSS variables, no flash on load, safe persistence, accessible switcher, glass fallbacks, one meaning per colour | 主題切換不閃爍、玻璃有後備 |
| [component-patterns](skills/component-patterns/SKILL.md) | Check (ESC-02/03, COPY) | Use existing primitives. Covers button copy, forms, controls, dialogs, undo, lists, truncation, settings and charts | 用現成元件，按鈕、表單、對話框、圖表規則 |
| [typography-and-layout](skills/typography-and-layout/SKILL.md) | Check (TYPE) | At most 3 type sizes, tabular numbers, 65ch line length, geometric display titles | 字級、等寬數字、幾何透視標題 |
| [tactile-motion](skills/tactile-motion/SKILL.md) | Check (TAC, manual) | Damped springs with starting constants, commit on drop with FLIP, press and drop dip, hover preview, fixed paint order for layered cards, frame budget, time-based springs, `will-change` only while dragging | 彈簧手感、放手就定案、圖層順序、60fps |
| [input-precision](skills/input-precision/SKILL.md) | Check (INP, manual) | Drag threshold, gesture and axis lock, pointer capture and cancel, haptics, momentum, scroll snap and detents, rubber-banding and overscroll, hover intent, steering and the safe triangle, bimanual asymmetry | 拖曳門檻、手勢判斷、吸附、橡皮筋、安全三角 |
| [state-continuity](skills/state-continuity/SKILL.md) | Check (STA, manual) | Scroll anchoring and restore, URL as view state, latest input wins, idempotency, single source of truth, stale-while-revalidate, CRDT collaboration, offline | 捲動錨定、URL 狀態、冪等、離線 |
| [wayfinding-and-attention](skills/wayfinding-and-attention/SKILL.md) | Check (WAY, manual) | Information scent, facets, motion budget, banner blindness, figure and ground, wayfinding, calm technology | 資訊氣味、注意力、導引、靜態科技 |
| [ai-interaction](skills/ai-interaction/SKILL.md) | Check (AI, manual) | Start and stop, ask or do less, adjustable autonomy with an explicit-click floor, trust calibration, human in the loop, ghost text, diff review, visible context, generative UI | 啟停、先問再做、自動化程度、AI 建議與審查 |
| [mock-first-workflow](skills/mock-first-workflow/SKILL.md) | Workflow | 2-3 tryable mocks on fake data before any decision. Unverified premises get labelled, and reports use the problem / fix / prompt format | 先出可試的稿再決定 |
| [design-handoff-spec](skills/design-handoff-spec/SKILL.md) | Workflow | Turns an approved mock into an engineering spec with tokens, states, sizes, a motion table and a11y | 核准稿轉工程規格 |
| [design-references](skills/design-references/SKILL.md) | Workflow | Vetted reference sources and how to turn a reference into rules | 參考來源與整理格式 |

Every check module has the same parts: **Rules** (numbers are the pass/fail line), **Scan** (checker rule ids + `rg` patterns), **Manual checks**, **Do / Don't**, **Fix recipe**, a **paste-ready prompt**, and **Sources**.

## What the checker catches automatically

| Id | Rule |
|---|---|
| ESC-01 / 02 / 03 | Hard-coded colours outside token files; raw `<button>`/`<input>` when a primitive exists; hand-built `fixed inset-0` overlays |
| MOT-01..06 | Linear easing; > 300ms; no reduced-motion handling; `scale(0)` entrances; hover without `(hover: hover)`; layout-property transitions |
| UNIT-01..04 | px font sizes; rem/em in media queries; rem borders; fixed button heights |
| HIT-01 | Interactive targets < 44px / 2.75rem (CSS and Tailwind) |
| TOK-02 / 03 | Text contrast < 4.5:1; pure-black shadows |
| LOAD-01 / 02 | Loaders with no 300ms delay or no 500ms minimum |
| THEME-01 | `backdrop-filter` with no opaque fallback |
| COPY-01 / 02 | "OK / Submit" labels; uppercase buttons |

Every result is a heuristic, and the agent confirms each one in the file before reporting it. Lint is not visual QA. Rules can't judge whether a layout looks good, so every report ends by asking a person to review screenshots.

Tests: `python3 skills/coopustone/scripts/test_design_check.py` (checker, fixtures in `skills/coopustone/scripts/fixtures/`) and `python3 -m unittest discover -s tests` (adapters are up to date; installer for every tool). GitHub Actions runs those two commands on every push to `main` and on every pull request.

## Adding or updating a rule

1. Put the rule in the right check module: the number, a Do / Don't, the fix, and the source URL. Never add a rule without a source, and label estimates as estimates.
2. If the rule can be grepped, add it to `RULES` in `design_check.py` (its module decides which `--only` alias picks it up), add a failing line to `fixtures/bad/` and a passing one to `fixtures/good/`, then run the tests.
3. If people describe the problem with new words, add them to the routing table in `skills/coopustone/SKILL.md` (EN + 繁中).
4. Add a line under `Unreleased` in [CHANGELOG.md](CHANGELOG.md).
5. Run `python3 scripts/build_adapters.py` to regenerate `adapters/` and `.claude-plugin/` from `skills/` (never edit those by hand), then run the tests.
6. If a new rule conflicts with an existing one, say so in the module and keep the existing rule until it is explicitly changed.

## Credits

The rules come from these public sources, credited per skill:
- Charles Liu ([@charles.unemployed](https://www.instagram.com/charles.unemployed/)): UX and animation principles, design terms, practical animation tips.
- Uxy ([@uxy.app](https://www.instagram.com/uxy.app/)): real-screen UI fixes.
- Philo ([@cs2pm_ghost](https://www.instagram.com/cs2pm_ghost/)): rules files with a five-value check; design systems as automatic checks.
- Jakub Krehel: [outtrue](https://github.com/jakubkrehel/outtrue) (MIT), Oxlint rules for design systems.
- Bhavesh Bafana ([@coding_gyaan.ai](https://www.instagram.com/coding_gyaan.ai/)): CSS units.
- A Designer ([@a_designer_my](https://www.instagram.com/a_designer_my/)): geometric title typography.
- Anthropic [knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins): the design-handoff format.
- VaneAILab ([@VaneAILab](https://x.com/VaneAILab)): the 130-term UI/UX vocabulary list used to find gaps; every rule it led to cites its own published source.
- Kombai Gallery, Mobbin, Apple HIG, Material Design, WCAG 2.2.

These skills paraphrase and summarise their sources. They don't reproduce any source's media.

## License

[MIT](LICENSE)
