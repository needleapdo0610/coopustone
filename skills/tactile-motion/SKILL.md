---
name: tactile-motion
description: >-
  Check module for physical, hands-on interaction: damped springs, drag and
  drop, press and drop feedback, hover previews of stacked cards, translucent
  layered cards, and frame-budget rules. Use when reviewing or building
  spring animations, sortable grids, drag-into-folder, card stacks, or when
  a drop "jumps", a drag "lags", a label gets covered, or motion "isn't
  smooth" even though durations look fine.
---
# Tactile motion (TAC)

This module adds to `../motion-principles/SKILL.md` (durations, easing, reduced motion) and `../theming/SKILL.md` (glass fallbacks). It does not repeat them. It has no automated checker rules yet; run the greps and manual checks by hand.

## Rules (numbers are the pass/fail line)
1. **TAC-01 Springs for interactive motion.** Anything a pointer is driving (hover, drag, press, drop, reflow) uses a damped spring (stiffness k, damping c), not a fixed-duration tween, so a new input can retarget it from its current position and velocity. Starting values from an open-source reference implementation: hover k260 c21; drag follow and reflow k420 c31; drop-target open k300 c23; press/drop dip k520 c15. Tune them per product, but write them down as motion tokens.
2. **TAC-02 Stacks trail.** In a stack of cards, the front card is stiffest and each card behind it is softer, so the back cards arrive a little later (reference: 320/21, 230/18, 170/15.5).
3. **TAC-03 Commit on drop.** The data change and the final layout happen in the frame the pointer is released. The dropped item glides from the release point to its destination; neighbours spring (FLIP) from where they currently are. Update only the values that changed (for example a count). Never wait for the fly-in to finish and then re-render the region: the neighbours jump away and spring back.
4. **TAC-04 Drag feedback.** The dragged item stays under the pointer. A valid drop target shows it can accept the item (it highlights and opens) before release. Dragging a whole group uses a small proxy and leaves a gap in the grid.
5. **TAC-05 Press and drop dip.** A press gives a small spring dip and a drop a larger one (reference: velocity +2.2 on press, +5.5 on drop, spring k520 c15), visible within 100ms.
6. **TAC-06 Hover preview** only under `@media (hover: hover) and (pointer: fine)`: a small scale-up of the group, a deeper shadow, stacked previews fan out, and secondary actions appear. The reference scale-up is about 4% (estimate from a screen recording; the source code only lifts 5px).
7. **TAC-07 Fixed paint order for layered cards.** Content at the bottom, translucent glass in the middle, labels and counts on top, at every width and in every state. Narrow layouts make cards shorter; that is where content ends up over a label if the order is wrong.
8. **TAC-08 Frame budget.** 16.7ms per frame at 60Hz, 8.3ms at 120Hz. Animate only `transform` and `opacity`; fade a pre-rendered shadow layer instead of animating `box-shadow`. Inside `requestAnimationFrame`, read all layout (`getBoundingClientRect`) first, then write all styles.
9. **TAC-09 Time-based springs.** Step springs by real elapsed time `dt`, capped (the reference prototype uses 32ms with 4 sub-steps per frame) so a dropped frame skips ahead slightly instead of slowing down, and returning to a background tab does not explode.
10. **TAC-10 `will-change` only while moving.** Add `will-change: transform` when a drag starts and remove it when the item settles. Never leave it in a stylesheet for the whole grid.

## Scan
Manual greps:
```bash
rg -n "requestAnimationFrame|getBoundingClientRect|offsetTop|offsetLeft|offsetWidth|offsetHeight" --glob '*.{js,ts,jsx,tsx,vue,svelte}'
rg -n "stiffness|damping|useSpring|spring\(|type:\s*['\"]spring" --glob '*.{js,ts,jsx,tsx,vue,svelte}'
rg -n "dragend|onDrop|drop\b|onDragEnd|pointerup" --glob '*.{js,ts,jsx,tsx,vue,svelte}'
rg -n "will-change" --glob '*.{css,scss,js,ts,jsx,tsx}'
rg -n "transition:[^;]*box-shadow|animation:[^;]*box-shadow" --glob '*.{css,scss}'
rg -n "z-index" --glob '*.{css,scss}'
```
Look for: a re-render or `setState` inside a `setTimeout` or `transitionend` after a drop (TAC-03); layout reads after style writes in the same frame (TAC-08); a fixed `1/60` step instead of measured `dt` (TAC-09); `will-change` in static CSS on many items (TAC-10).

## Manual checks
- Record a drop in DevTools Performance: no element other than the dropped one moves more than a few px in the release frame or after the fly-in.
- Report the longest frame and the number of dropped frames before and after the change; no long task over 50ms.
- Test three widths (for example 1280 / 900 / 700) and every state: idle, hover, dragging, after drop with 1 to the maximum number of items, open, back.
- At the centre of every label and count, `document.elementFromPoint(x, y)` returns the label itself (TAC-07). Review screenshots in light and dark mode.
- Interrupt a running animation (hover out mid-fan, grab during a reflow): it continues from where it is, with no snap.
- Under `prefers-reduced-motion: reduce`, springs jump to their end state.

## Do / Don't
- Do: on `pointerup`, move the item in the data model, measure new positions, apply inverse transforms, then let springs settle them to 0 (FLIP).
- Don't: `setTimeout(() => renderGrid(), 460)` after a drop animation.
- Do: `el.style.willChange = 'transform'` on drag start, `''` when settled.
- Don't: `.card { will-change: transform; }` on every card.
- Do: `.papers { z-index: 1 } .glass { z-index: 2 } .label { z-index: 3 }`.

## Fix recipe
1. Add spring tokens next to the motion tokens (`--spring-hover: 260 21; --spring-drag: 420 31; --spring-dip: 520 15;` or a JS constants file).
2. Replace post-animation re-renders with commit-on-drop plus FLIP for neighbours.
3. Batch reads before writes in the animation loop; switch fixed steps to capped `dt`.
4. Fix the paint order of layered cards and run the `elementFromPoint` check at three widths.
5. Measure the longest frame again and report before and after.

## Paste-ready prompt
```
Audit and fix tactile interaction in this project. Use damped springs for pointer-driven motion (hover k260 c21, drag and reflow k420 c31, drop-target open k300 c23, press/drop dip k520 c15; stacked cards get softer towards the back: 320/21, 230/18, 170/15.5) and let new input retarget a spring from its current state. On drop, commit the data and final layout in the release frame: the dropped item glides from where it was released, neighbours spring in from where they are (FLIP), and only changed values update; never re-render the region after the animation. Keep the dragged item under the pointer and show the drop target opening. Hover previews only under (hover: hover) and (pointer: fine). Layered cards keep a fixed order: content, glass, labels on top. Animate only transform and opacity, read layout before writing styles in each frame, step springs by elapsed time with dt capped at 32ms, and set will-change only while dragging. Verify at three widths and every state with document.elementFromPoint on every label, and report the longest frame before and after. Do not change durations or easing rules from motion-principles.
```

## Sources
- Quiet.md (open source, Rust + GPUI), `src/folder_card.rs` and `src/sidebar_drag.rs`, https://github.com/s1dashu/quiet-md (main, read 2026-12-01): spring constants, stack trail values, dip impulses, commit-on-drop and paint order. The 4% hover scale is an estimate from a screen recording, not from the code.
- Apple, "Animate with springs", WWDC23, https://developer.apple.com/videos/play/wwdc2023/10158/: springs as the default for interactive, interruptible motion.
- Paul Lewis, "FLIP Your Animations", https://aerotwist.com/blog/flip-your-animations/.
- web.dev, "Stick to compositor-only properties and manage layer count", https://web.dev/articles/stick-to-compositor-only-properties-and-manage-layer-count; "Avoid large, complex layouts and layout thrashing", https://web.dev/articles/avoid-large-complex-layouts-and-layout-thrashing; long tasks over 50ms, https://web.dev/articles/long-tasks-devtools.
- Glenn Fiedler, "Fix Your Timestep!", https://gafferongames.com/post/fix_your_timestep/: time-based integration. The 32ms cap and 4 sub-steps are values from a prototype, not from this source.
- MDN, `will-change` ("a last resort", switch it on and off with script), https://developer.mozilla.org/en-US/docs/Web/CSS/will-change; `@media (hover)`, https://developer.mozilla.org/en-US/docs/Web/CSS/@media/hover; `Document.elementFromPoint()`, https://developer.mozilla.org/en-US/docs/Web/API/Document/elementFromPoint.
- Apple Human Interface Guidelines, Materials (glass is a functional layer above content), https://developer.apple.com/design/human-interface-guidelines/materials.
- bendoescareer (@bendoescareer), "19 Principles of UX & Animation pt.2" (a dragged item stays under the finger), https://www.instagram.com/reel/DgQPAH4xd39/ (2026-11-28).
