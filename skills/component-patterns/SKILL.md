---
name: component-patterns
description: >-
  Check module for component behaviour and UI copy. Use when reviewing
  buttons, forms and validation, controls (toggle/checkbox/radio/select/
  slider), dialogs, delete/undo, lists, pagination, truncation, settings pages,
  charts,
  or raw elements and overlays that bypass the design system's primitives.
---
# Component patterns and copy (ESC-02, ESC-03, COPY, CMP)

## Rules
**Use the primitives**
1. ESC-02: if the project has `Button` / `Input` / `Dialog` components, raw `<button>`, `<input>` or hand-built overlays outside those components are escapes. Use the primitive.
2. ESC-03: never hand-build a full-screen overlay (`fixed inset-0` div). The Dialog/Sheet primitive owns focus trap, Esc to close, scroll lock, `aria-modal`, and return focus.

**Buttons and copy**
3. Labels say what happens ("Cancel trip", "Save draft"), never "OK", "Yes", "Confirm", "Submit"; sentence case, not ALL CAPS. Fixed short pairs (OK/Cancel in system dialogs) may sit side by side; labels that can grow stack or wrap.
4. One primary button per view; it is the only accent-coloured element.
5. No redundant helper labels: let the layout explain itself. Internal code names never appear as UI copy.

**Forms**
6. Rules go in helper text under the field, not in the placeholder. Mark only optional fields. Keep submit enabled; on submit, show the error under the first missing field. Validate on blur, hide the error as soon as it is valid. Errors are red + icon, no bold, caps or bigger size. Messages say what went wrong and how to fix it. If the field has a rule checklist (for example password requirements), tick each rule off as the person types; do not wait until Submit. Error messages still appear on blur.

**Choosing controls**
7. Toggle = applies immediately; checkbox = consent that waits for submit. Known dates (birthday) are typed; a calendar only when choosing. <= 4 options -> radio buttons; >= 5 -> select. Slider to explore, text field for exact values (offer both when both matter).

**Dialogs, delete, undo**
8. Dialog title asks the real question ("Cancel trip?"), body states the one consequence in one line ("You'll be charged $5"), buttons name both outcomes ("Keep trip" / "Cancel trip"), primary is dark, equal padding (1.5rem).
9. Reversible actions run immediately with an Undo snackbar (delay sends a few seconds so Undo works). Confirmation dialogs only for irreversible actions (delete account). Sending or posting something externally needs an explicit click, never a typed "y" or Enter.

**Lists, truncation, settings**
10. Row titles use what users remember (a place, a name), not IDs. Status is plain grey text, not a coloured badge. One action button per row; the row itself opens details. Pagination where users re-find or bulk-select; infinite scroll only for feeds. In horizontal scrollers let the last chip be cut by the edge.
11. Never truncate amounts; truncate names. Middle-truncate when endings differ (file names), end-truncate otherwise. Abbreviate approximate counts (1.2B). Show a tooltip with the full text.
12. Settings: titled sections, current value shown on the row, chevron only on rows that open a screen, destructive action last, red, no chevron.
13. Checkout/price lists: right-align prices, `tabular-nums`, bold only the total, honest fee names; the button never clips the price at 200% text.
14. **Scrim**: dim everything behind a popup so there is only one place to look. Do not invent a scrim opacity; use the project's overlay token if it has one.
15. **Toast stacking**: do not pile toasts so they cover the work. Stack them, with the newest on top.
16. **Menu aim**: moving the pointer diagonally toward a submenu must not close the menu; give the cursor some slack. The source gives no pixel value for that slack.

**Charts**
17. **Bars for categories, lines for time.** Use bars for separate categories or a few totals; use a line only for many points over continuous time. A line across categories reads like a trend that is not there.
18. **Never colour alone.** Each series also differs by line style (solid / dashed / dotted) or marker shape, and every series is labelled. Up/down values carry an arrow or sign, not just green/red.

## Scan
Automated: ESC-02 raw `<button>`/`<input>` when a `Button`/`Input` primitive file exists, ESC-03 `fixed inset-0` divs or `position: fixed; inset: 0` outside Dialog/Modal/Sheet files, COPY-01 generic labels, COPY-02 uppercase buttons.
Manual greps:
```bash
rg -n "<button|<input|<select|<dialog|role=\"dialog\"|fixed inset-0" --glob '*.{jsx,tsx,vue,svelte,html}'
rg -n "placeholder=" --glob '*.{jsx,tsx,vue,svelte,html}'
rg -n "confirm\(|window\.confirm|Are you sure" --glob '*.{js,jsx,ts,tsx,vue,svelte}'
rg -n "text-overflow|truncate|line-clamp" ; rg -n "disabled=\{" --glob '*.{jsx,tsx}'
```

## Do / Don't
- Do: `<Dialog title="Cancel trip?">You'll be charged $5. [Keep trip] [Cancel trip]</Dialog>`
- Don't: `<div className="fixed inset-0">Are you sure? [OK] [Cancel]</div>`
- Do: delete -> row disappears -> "Deleted. Undo". Don't: "Are you sure?" on every reversible delete.
- Do: a modal with a dimmed scrim behind it; toasts stacked, newest on top. Don't: a popup on an undimmed page, or toasts piled over the work.
- Do: a password checklist that ticks as the person types, with error text still appearing on blur.
- Don't: close a submenu when the pointer moves diagonally toward it.
- Do: a bar chart for five product categories; a line chart for 30 days of revenue, each line with its own dash pattern and label.
- Don't: a line connecting unrelated categories, or two series told apart only by red and green.

## Paste-ready prompt
```
Review components and copy. Replace raw <button>/<input> and hand-built fixed inset-0 overlays with the project's Button/Input/Dialog primitives. Button labels state the action in sentence case (never OK/Yes/Submit, never ALL CAPS); one primary per view. Forms: rules as helper text, mark optional only, submit stays enabled, validate on blur, error under the field. Controls: toggle = immediate, checkbox = on submit, <=4 options radio, >=5 select. If a field has a rule checklist, tick each rule off as the person types; error messages still appear on blur. Dialogs ask the real question and name both outcomes, and dim everything behind the popup. Reversible actions get Undo instead of a confirm. Stack toasts with the newest on top; do not pile them over the work. Moving the pointer diagonally toward a submenu must not close the menu (give the cursor some slack; do not invent a pixel value). Never truncate amounts; middle-truncate file names. Settings rows show current values; chevrons only on rows that navigate. Charts: bars for categories, lines for continuous time; series also differ by line style or marker shape and carry labels, never colour alone. Output file:line and the fix.
```

## Sources
- Uxy (@uxy.app), https://www.instagram.com/uxy.app/: buttons https://www.instagram.com/p/DfvX42tovIV/, forms https://www.instagram.com/p/DerLFVuB339/ https://www.instagram.com/p/DfaudXHIA9K/, controls https://www.instagram.com/p/DfTHXNfoJKC/ https://www.instagram.com/p/DfYNyUiI1JB/, undo https://www.instagram.com/p/DfDJqHvoKIy/, lists https://www.instagram.com/p/DfAuLfvIvG_/, truncation https://www.instagram.com/p/Dfx4Nj8o_Vi/, settings https://www.instagram.com/p/DfrIXMEISlV/, checkout https://www.instagram.com/p/DfFGIpYoZ97/, bars vs lines https://www.instagram.com/p/DfjaUZxIEVL/.
- W3C, WCAG 2.2 Success Criterion 1.4.1 Use of Color, https://www.w3.org/WAI/WCAG22/Understanding/use-of-color (series and states must not rely on colour alone).
- Philo (@cs2pm_ghost), https://www.instagram.com/reel/DgW31LnpnTN/, and outtrue by Jakub Krehel, https://github.com/jakubkrehel/outtrue (no-rebuilt-primitives, hand-built overlays).
- bendoescareer (@bendoescareer), "19 Principles of UX & Animation (In under 21 seconds) pt.2" (rule checklists tick as you type, scrim behind popups, toast stacking with newest on top, menu aim / diagonal slack), https://www.instagram.com/reel/DgQPAH4xd39/ (2026-11-28).
