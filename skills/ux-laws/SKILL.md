---
name: ux-laws
description: >-
  Check module for interaction ergonomics. Use when reviewing buttons, icon
  buttons, tabs, nav, menus, toolbars, choice lists or response times. Enforces
  hit areas >= 44px / 2.75rem and Fitts, Hick, Miller, Doherty, Postel and
  Jakob's laws.
---
# UX laws (HIT, UX)

## Rules
1. **Hit area >= 2.75rem (44 CSS px at 100% font size).** 2.25rem (36px) is allowed only in dense toolbars (e.g. a row of icons in a card corner). The icon can be small; the clickable area cannot. References: Apple HIG 44pt, WCAG 2.5.5 (AAA) 44 CSS px, WCAG 2.5.8 (AA) minimum 24px, Material 48dp.
2. **Bigger than it looks**: extend with `::before { content:""; position:absolute; inset:-0.5rem; }`. Growth is capped at half the gap to the neighbour; adjacent hit areas must never overlap.
3. **Write hit areas in rem** so they grow with the user's font size.
4. **Fitts's law**: frequent and primary targets are bigger and closer. Put the most-used primary action where the thumb or pointer already is (bottom centre on mobile); rarely used actions go up and out of the way.
5. **Hick's law**: fewer choices, faster decisions. Show ~4 quick actions and put the rest under "More". One primary button per view.
6. **Miller's law**: chunk information; about 7 items held in mind. Long lists show ~5 first, then "Show all (N)".
7. **Doherty threshold**: the UI responds within 400ms. Press feedback within ~100ms; use optimistic updates for sends (see `loading-states`).
8. **Postel's law**: accept messy input (spaces in card numbers, different date formats), output clean values.
9. **Jakob's law**: behave like the apps users already know (standard icons, standard positions, standard shortcuts).
10. **Progressive disclosure**: layer 1 is what everyone needs on arrival, layer 2 is what you check when something is wrong, layer 3 is collapsed by default. Lead with the conclusion; not every block is equally important.
11. **Affordance**: things that act must look actionable; a chevron only on rows that open another screen.
12. **Common fate**: items that belong together should move together; dragging one item moves the whole group. The source demo used three thumbnails; three is not a required count.

## Scan
Automated: HIT-01 (CSS rules on button/link/input/`.btn`/`.icon`/`.chip`/`.tab` with width/height < 44px or < 2.75rem; Tailwind `h-*`/`w-*`/`size-*` below `h-11` on `<button>`/`<a>`).
Manual greps:
```bash
rg -n "<button|<a |role=\"button\"|IconButton|onClick" --glob '*.{jsx,tsx,vue,svelte,html}'
rg -n "(height|width|min-height|min-width)\s*:\s*(1|2|3)[0-9]px" --glob '*.{css,scss}'
rg -n "\b(h|w|size)-(4|5|6|7|8|9|10)\b" --glob '*.{jsx,tsx,vue,svelte,html}'
```

## Manual checks
- Measure real hit areas in the browser for icon buttons, close buttons, chips, tab bars (each tab >= 44x44), checkboxes and inline links in dense UI.
- Count primary buttons per view (target: 1) and top-level choices (Hick).
- Check that the most frequent action is the easiest to reach.
- Check response feedback on every click: visible within ~100ms, result or progress within 400ms.
- Grouped items move together (dragging one moves the group).

## Do / Don't
- Do: `.icon-btn { position: relative; min-width: 2.75rem; min-height: 2.75rem; display: grid; place-items: center; }`
- Don't: `.icon-btn { width: 24px; height: 24px; }` with no hit-area extension.
- Do: 4 actions + "More". Don't: 9 equally loud buttons.

## Fix recipe
1. Add tokens `--hit: 2.75rem; --hit-dense: 2.25rem;` (Tailwind: `min-h-11 min-w-11`).
2. Apply `min-width/min-height: var(--hit)` or the `::before` extension; check neighbours do not overlap.
3. Re-check at 125% and 140% browser font size.

## Paste-ready prompt
```
Check every interactive element in this project: buttons, icon buttons, links in toolbars, tabs, chips, checkboxes. Each hit area must be at least 2.75rem (44px at 100% font size); 2.25rem only in dense toolbars. Keep small icons small but extend the hit area with ::before, never overlapping neighbours. Also flag: more than one primary button per view, more than ~4 visible quick actions, long lists without "Show all (N)", and any click with no visible feedback within 100ms. Items that belong together should move together: dragging one item moves the whole group. Output file:line, current size, fix.
```

## Sources
- Charles Liu (@charles.unemployed), "20 Principles of UX & Animation" (Fitts, bigger hit areas, Hick, Miller, Doherty, Postel, Jakob, frequency of use), https://www.instagram.com/reel/DfphRvFBx54/.
- Uxy (@uxy.app) on tap targets, https://www.instagram.com/p/DeeNDx-uWF_/ and primary-action placement, https://www.instagram.com/p/DfszUITILo_/.
- Apple Human Interface Guidelines; WCAG 2.2 SC 2.5.5 and 2.5.8; Material Design touch targets.
- bendoescareer (@bendoescareer), "19 Principles of UX & Animation (In under 21 seconds) pt.2" (common fate: things that move together belong together), https://www.instagram.com/reel/DgQPAH4xd39/ (2026-11-28).
