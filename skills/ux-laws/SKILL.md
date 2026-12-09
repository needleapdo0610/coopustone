---
name: ux-laws
description: >-
  Check module for interaction ergonomics. Use when reviewing buttons, icon
  buttons, tabs, nav, menus, toolbars, choice lists or response times. Enforces
  hit areas >= 44px / 2.75rem and Fitts, Hick, Miller, Doherty, Postel and
  Jakob's laws.
  Also covers gulfs, modes, natural mapping, recognition over recall, mental
  models, Tesler, grouping, signifiers, peak-end, poka-yoke, edge targets, thumb
  zone, visible keyboard focus and low viscosity.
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
13. **UX-13 Gulf of execution.** For each main task, the next action is visible at the point where the person needs it. Nothing important is reachable only through a hidden gesture, hover or long press without a visible alternative. (Execution: taking action to accomplish a goal; the gap is the distance between what people want to do and what the interface lets them do.) Pass: list the five main tasks; each has a visible, labelled control on the screen where the task starts.
14. **UX-14 Gulf of evaluation.** The current state is readable from the control itself, in words and not only position or colour. A label must say either what the control will do or what state it is in, and the design must make clear which one it is: a switch labelled only "Off" next to a toggle was misread as an action in NN/G's example. Write "Bluetooth is off" or make the action explicit ("Turn on"). Result feedback follows the existing timing (visible within 100 ms, result within 400 ms, rule 7). Pass: someone who has never seen the screen can say whether the setting is on or off from the text alone.
15. **UX-15 Modes are shown where input happens.** The same input must not do different things silently. If a mode exists (a drawing tool, an edit mode), a persistent indicator sits where the input happens and names the active mode. Mode slips occur when the system does not clearly show its status (NN/G). Pass: each mode has an always-visible indicator at the point of input; screenshot with the pointer in each mode shows which one is active.
16. **UX-16 Natural mapping.** Controls correspond to what they control: spatial order, grouping and direction match the thing affected (a left control acts on the left item; list order equals on-screen order). When a control carries a number or value, it matches the result shown (NN/G's ticket-machine example: pressing "1" produced a 6). Pass: for each control group, point at a control and name its target without reading a label.
17. **UX-17 Recognition over recall.** Show options, recent values and defaults instead of asking people to remember them. Never require information that is visible only on an earlier screen, and do not ask for the same input twice in one process (WCAG 3.3.7). Pass: no required field depends on a value shown only on a previous step; free text is not used where a short list of known values exists.
18. **UX-18 No premature commitment.** Do not force a choice before the information needed to make it is available. Let people skip, defer or go back without losing entries, and make the choice reversible (Undo, component-patterns rule 9). Pass: in each multi-step flow, every choice that changes later steps can be edited without restarting; going back keeps the entries.
19. **UX-19 Situational limits.** Permanent, temporary and situational limitations share the same fixes. For each main task, check three situations: one hand (primary actions within thumb reach, targets 2.75rem), bright light (text 4.5:1, existing token rules), sound off (nothing important only by sound or haptic). Pass: the three checks are written in the handoff spec per main task. No new numbers.
20. **UX-20 Match the mental model.** A mental model is what the person believes about the system, and it lets them predict how it works (NN/G). Use the objects, words and order people already expect; when behaviour differs from the expectation, errors follow. Pass: show a control or screen and ask five people what it will do before they touch it; each wrong prediction is fixed in the design or the label.
21. **UX-21 Conservation of complexity (Tesler).** Every system has complexity that cannot be removed; either the system or the person carries it, so the system carries as much as it can. Pass: list the inputs a task asks for; anything the system can derive or remember (locale, last choice, saved address, sensible default) is not asked; what remains with the person is named in the handoff spec.
22. **UX-22 Grouping by proximity and similarity.** Items that are close together read as one group; items that look alike read as doing the same job (Gestalt, via Laws of UX). Pass: the gap inside a group is smaller than the gap between groups, using spacing tokens (TOK-12); remove the labels and the groups are still visible; one visual style is used for one function only.
23. **UX-23 Signifiers.** An affordance may exist without being seen; a signifier is the perceivable cue that shows where and how to act (Norman, revised 2013). Pass: every interactive element has at least one cue that is visible without hover (shape, underline, label, icon with label, chevron per rule 11); nothing relies on hover or an unlabelled gesture alone (UX-13); colour is never the only cue (WCAG 1.4.1).
24. **UX-24 Peak and end.** People judge an experience mostly by its peak (best or worst moment) and its end, not the average of every moment (Kahneman et al. 1993, via Laws of UX). Pass: for each main flow name the peak moment and the last screen; the last screen states the result in plain words, offers the next step and shows no error, ad or upsell; the worst step has an owner and a fix.
25. **UX-25 Poka-yoke (mistake-proofing).** Make the wrong action impossible or hard, before relying on an error message (Shingo; Nielsen heuristic 5: remove error-prone conditions or ask for confirmation before commit). Use constrained inputs (pickers, steppers, input types), safe defaults and Undo. Pass: every destructive, costly or irreversible action is impossible in the wrong state, undoable, or confirmed (CMP-22). Conflict to keep in mind: component-patterns rule 6 keeps Submit enabled so the person can read the reasons; mistake-proof with constrained inputs and inline messages, not a disabled Submit.
26. **UX-26 Edges are infinite targets (Fitts).** With a mouse the screen edge stops the pointer, so a target flush against the edge has effectively unlimited depth and is fast to hit (NN/G). Pass: edge-docked bars, menus and side rails have a clickable area that reaches the viewport edge (no dead margin or padding between the pointer wall and the control). Does not apply to touch.
27. **UX-27 Thumb zone.** Most phone use is one-handed: Hoober observed 49% one-handed, 36% cradled and 15% two-handed (n over 1,300, 2013). Frequent primary actions sit where the thumb rests, at the bottom or middle of the screen; rare or destructive actions go to the far top corners. Pass: for each main task the primary action is not in a top corner; test each of the three grips; targets stay at 2.75rem (rule 1). Extends UX-19.
28. **UX-28 Visible keyboard focus.** Every focusable element shows where focus is (WCAG 2.4.7). Use `:focus-visible` so keyboard users get the ring and mouse clicks do not. Pass: tab through each screen; every stop shows an indicator at least as large as a 2 CSS px perimeter of the control with 3:1 contrast between focused and unfocused states (WCAG 2.4.13, AAA; use as the target); `outline: none` appears only with a replacement; sticky headers and banners never cover the focused item (WCAG 2.4.11).
29. **UX-29 Low viscosity (cognitive viscosity).** Viscosity is resistance to change: the cost of making small changes (Green and Blackwell, Cognitive Dimensions). Repetition viscosity: one goal needs many repeated actions. Knock-on viscosity: one change forces other changes. This is not the habit that makes people prefer an old design (that is Jakob's law, rule 9). Pass: for each main object, try four changes (rename, reorder, change an earlier choice, change ten items at once); each takes one operation (in-place edit, bulk action or back-step), never forces re-entering later steps (UX-18), and is undoable.

## Scan
Automated: HIT-01 (CSS rules on button/link/input/`.btn`/`.icon`/`.chip`/`.tab` with width/height < 44px or < 2.75rem; Tailwind `h-*`/`w-*`/`size-*` below `h-11` on `<button>`/`<a>`).
Manual greps:
```bash
rg -n "<button|<a |role=\"button\"|IconButton|onClick" --glob '*.{jsx,tsx,vue,svelte,html}'
rg -n "(height|width|min-height|min-width)\s*:\s*(1|2|3)[0-9]px" --glob '*.{css,scss}'
rg -n "\b(h|w|size)-(4|5|6|7|8|9|10)\b" --glob '*.{jsx,tsx,vue,svelte,html}'
```
Added checks:
```bash
rg -n "outline\s*:\s*(none|0)" --glob '*.{css,scss}'       # UX-28: needs a :focus-visible replacement
```

## Manual checks
- Measure real hit areas in the browser for icon buttons, close buttons, chips, tab bars (each tab >= 44x44), checkboxes and inline links in dense UI.
- Count primary buttons per view (target: 1) and top-level choices (Hick).
- Check that the most frequent action is the easiest to reach.
- Check response feedback on every click: visible within ~100ms, result or progress within 400ms.
- Grouped items move together (dragging one moves the group).
- First-time-reader test of the on/off wording (UX-14) and of mode indicators (UX-15).
- Each multi-step flow: go back and forward, change an early choice (UX-18).
- One-hand, bright-light and sound-off walk-through of the top five tasks (UX-19).
- Five-person prediction test for mental model and signifiers (UX-20, UX-23); the three-grip walk-through for the thumb zone (UX-27).
- Keyboard-only pass over each screen for focus visibility, focus not obscured and no unreplaced `outline: none` (UX-28).
- Viscosity test: rename, reorder, change an early choice and bulk-change ten items on each main object (UX-29).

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
Check every interactive element in this project: buttons, icon buttons, links in toolbars, tabs, chips, checkboxes. Each hit area must be at least 2.75rem (44px at 100% font size); 2.25rem only in dense toolbars. Keep small icons small but extend the hit area with ::before, never overlapping neighbours. Also flag: more than one primary button per view, more than ~4 visible quick actions, long lists without "Show all (N)", and any click with no visible feedback within 100ms. Items that belong together should move together: dragging one item moves the whole group. Output file:line, current size, fix. Also check: mental-model match, Tesler (system carries the complexity), grouping by gap, signifiers visible without hover, peak and end, poka-yoke, edge-docked controls, thumb-zone placement, visible keyboard focus, and low viscosity (rename, reorder, change an early choice, bulk-change).
```

## Sources
- Charles Liu (@charles.unemployed), "20 Principles of UX & Animation" (Fitts, bigger hit areas, Hick, Miller, Doherty, Postel, Jakob, frequency of use), https://www.instagram.com/reel/DfphRvFBx54/.
- Uxy (@uxy.app) on tap targets, https://www.instagram.com/p/DeeNDx-uWF_/ and primary-action placement, https://www.instagram.com/p/DfszUITILo_/.
- Apple Human Interface Guidelines; WCAG 2.2 SC 2.5.5 and 2.5.8; Material Design touch targets.
- bendoescareer (@bendoescareer), "19 Principles of UX & Animation (In under 21 seconds) pt.2" (common fate: things that move together belong together), https://www.instagram.com/reel/DgQPAH4xd39/ (2026-11-28).
- Nielsen Norman Group, "The Two UX Gulfs: Evaluation and Execution" (terms from Hutchins, Hollan and Norman, 1986; Bluetooth switch example; fetched), https://www.nngroup.com/articles/two-ux-gulfs-evaluation-execution/.
- Nielsen Norman Group, "Modes in User Interfaces: When They Help and When They Hurt Users" (mode slips; fetched), https://www.nngroup.com/articles/modes/.
- Nielsen Norman Group, "Natural Mappings and Stimulus-Response Compatibility in User Interface Design" (definition and ticket-machine example; fetched), https://www.nngroup.com/articles/natural-mappings/.
- Nielsen Norman Group, "Memory Recognition and Recall in User Interfaces" (recognition is easier than recall; fetched), https://www.nngroup.com/articles/recognition-and-recall/. W3C, WCAG 2.2 SC 3.3.7 Redundant Entry, https://www.w3.org/WAI/WCAG22/Understanding/redundant-entry.html.
- Blackwell and Green, "Cognitive Dimensions of Notations" tutorial (premature commitment: "constraints on the order of doing things force the user to make a decision before the proper information is available"; fetched), https://www.cl.cam.ac.uk/~afb21/CognitiveDimensions/CDtutorial.pdf. The framework comes from software notations, so applying it to UI flows is an inference.
- Microsoft Inclusive Design, Persona Spectrum and toolkit (permanent, temporary, situational; found by search, PDF not read in full), https://download.microsoft.com/download/b/0/d/b0d4bf87-09ce-4417-8f28-d60703d672ed/inclusive_toolkit_manual_final.pdf.
- Nielsen Norman Group, "Mental Models and User Experience Design" (mental model = what the user believes about the system; fetched), https://www.nngroup.com/articles/mental-models/.
- Laws of UX: Tesler's Law (https://lawsofux.com/teslers-law/), Law of Proximity (https://lawsofux.com/law-of-proximity/), Law of Similarity (https://lawsofux.com/law-of-similarity/), Peak-End Rule (https://lawsofux.com/peak-end-rule/); all fetched.
- Kahneman, Fredrickson, Schreiber and Redelmeier, "When More Pain Is Preferred to Less: Adding a Better End", Psychological Science 4(6), 1993, https://journals.sagepub.com/doi/10.1111/j.1467-9280.1993.tb00589.x (found by search; the publisher page blocks bots).
- Don Norman, The Design of Everyday Things, revised edition (2013), signifiers; summary at https://ixdf.org/literature/topics/signifiers (found by search) and https://jnd.org/signifiers-not-affordances/ (found by search).
- Nielsen Norman Group, "10 Usability Heuristics", heuristic 5 Error Prevention (fetched), https://www.nngroup.com/articles/ten-usability-heuristics/. Shigeo Shingo, Zero Quality Control: Source Inspection and the Poka-Yoke System, Productivity Press, 1986 (origin of the term; found by search, not read).
- Nielsen Norman Group, "Fitts's Law and Its Applications in UX" (infinite targets along screen edges; fetched), https://www.nngroup.com/articles/fitts-law/.
- Steven Hoober, "How Do Users Really Hold Mobile Devices?", UXmatters, 2013-02-18 (49 / 36 / 15%; found by search), http://bit.ly/131uvEp; and "Design for Fingers, Touch, and People", UXmatters, 2017 (found by search).
- W3C, WCAG 2.2 Understanding SC 2.4.13 Focus Appearance (2 CSS px perimeter, 3:1; fetched), https://www.w3.org/WAI/WCAG22/Understanding/focus-appearance.html; SC 2.4.11 Focus Not Obscured (Minimum), https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html; SC 1.4.1 Use of Color (fetched), https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html; MDN `:focus-visible` (fetched), https://developer.mozilla.org/en-US/docs/Web/CSS/:focus-visible.
- Green and Blackwell, "Cognitive Dimensions of Information Artefacts: a tutorial", v1.2, 1998 (viscosity: "Resistance to change: the cost of making small changes"; repetition and knock-on viscosity; fetched), https://www.cl.cam.ac.uk/~afb21/CognitiveDimensions/CDtutorial.pdf. Original framework: Green, "Cognitive dimensions of notations", in People and Computers V, CUP, 1989 (cited by the later papers; not read); Green and Petre, "Usability Analysis of Visual Programming Environments: A 'Cognitive Dimensions' Framework", Journal of Visual Languages and Computing 7(2), 131-174, 1996, DOI 10.1006/jvlc.1996.0009 (found by search, not read). The framework comes from software notations, so applying it to UI flows is an inference.
