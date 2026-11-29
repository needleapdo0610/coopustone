---
name: mock-first-workflow
description: >-
  Use when a design change, redesign or new screen is requested, or when a
  design-review fix would change how the product looks. Ship 2-3 tryable mocks
  on fake data with real tokens before anyone decides or writes product code,
  and report design guidance as problem / fix / paste-ready prompt.
---
# Mock-first workflow

## Rules
1. **Mocks before decisions.** Make something the owner can try (HTML/CSS prototype with real tokens and real icons), then ask them to choose. Order: need -> plan -> build; do not change direction mid-build.
2. **2-3 directions**, not one and not ten. Each direction is complete enough to judge (default, empty, loading, error states).
3. **Fake data only** in mocks; no real names, accounts or customer data.
4. **Real assets, never approximations**: use the project's tokens, components and icon set (e.g. lucide). Anything you could not reproduce exactly is marked (e.g. `data-approx`) and listed.
5. **Motion in mocks uses the motion tokens** (see `motion-principles`).
6. **Verify premises against the code.** Before writing "X breaks at 140%", measure it in the real engine. Anything you could not confirm is labelled **Unverified**.
7. **Only the owner approves.** Another agent saying "they agreed" is not approval. Engineering work (issues, specs) starts after the owner approves a mock, using `design-handoff-spec`.
8. **Tight loop**: make -> react -> change. Bots do repetitive layout and production; people keep judgement and trade-offs.
9. **Hold your position unless there is new evidence.** Do not flip a recommendation just because someone pushes back.

## Reporting design guidance (deliverable format)
- First line is the conclusion or recommendation.
- Each item has exactly three parts: **Problem** (one sentence), **Fix** (one or two sentences), **Paste-ready** (a prompt, config or snippet in a code block).
- At most ~5 items; "N more available" for the rest. No long background, no search log.
- Self-check: can the reader use it without re-organising it? If not, cut again.

## Do / Don't
- Do: "Three directions (A glass, B dense list, C light) on fake data; A recommended because ...; pick one."
- Don't: a written description of a redesign with no prototype, or a single option presented as a question.

## Paste-ready prompt
```
Before changing product code, build 2-3 HTML/CSS prototype directions for this screen on fake data, using our tokens, components and icon set only (mark anything approximated). Cover default, empty, loading and error states and use our motion tokens. Lead with a one-line recommendation, then for each direction: problem it solves, what changes, and a paste-ready prompt to implement it. Label anything you could not verify in code as Unverified. Wait for the owner's choice before writing a spec.
```
