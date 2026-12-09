---
name: input-precision
description: >-
  Check module for pointer and touch precision: drag thresholds, gesture
  disambiguation, pointer capture and cancel, haptics, momentum scrolling,
  scroll snap, rubber-banding, hover intent and steering paths. Use when a drag
  starts by accident, a swipe fights the page scroll, a drag gets stuck outside
  the window, a submenu closes while the pointer travels to it, or a flick
  scroll feels dead.
  Also covers detents (magnetic snapping), the safe triangle for submenus and
  bimanual asymmetry.
---
# Input precision (INP)

This module adds to `../ux-laws/SKILL.md` (hit areas, Fitts) and `../tactile-motion/SKILL.md` (springs, commit on drop). It does not repeat them. It has no automated checker rules yet; run the greps and manual checks by hand.

## Rules (numbers are the pass/fail line)
1. **INP-01 Drag threshold (hysteresis).** A press becomes a drag or swipe only after the pointer has moved past a threshold; until then it is still a tap or click. Write the threshold as a token (`--drag-threshold`). Platform reference values: 10 points on iOS ("hysteresis ... usually 10 points", Apple WWDC18) and 8 dp on Android (touch slop in the platform source). The web has no standard value: pick one, write it down, and use the same number for every draggable. Pass: a press that wobbles within the threshold fires click and never starts a drag; a press that moves past it starts the drag.
2. **INP-02 Gesture disambiguation.** (a) Decide the gesture's direction at the moment the threshold is crossed and lock that axis for the rest of the gesture. (b) Set `touch-action` on every draggable or swipeable surface to the axes the app handles (for example `pan-y` on a horizontally swipeable row) so the browser's own panning does not compete. (c) Every action that needs a drag also has a non-drag route: a click, a menu item or a keyboard path. (d) Add a custom gesture only when no standard gesture covers the task, and never as the only way to do something important. Pass: no draggable has `touch-action: auto`; each drag action is reachable by single pointer without dragging and by keyboard; a diagonal start in a vertical list does not move the list and the swipe at once.
3. **INP-03 Pointer capture.** On `pointerdown` of a draggable or slider thumb, call `setPointerCapture(e.pointerId)` on it and release it on `pointerup` or `pointercancel`. Do not attach `mousemove` listeners to `window` for drags. Pass: dragging out of the element, out of the window or over an iframe still moves the item; no drag stays stuck after release.
4. **INP-04 Pointer cancel and pointer up.** Treat `pointercancel` as an abort: restore the pre-drag state, release capture, remove `will-change` (TAC-10), commit nothing (TAC-03 commits on release, not on cancel). Run the action on the up-event, not the down-event, and give people a way to abort before release (move off the target) or undo after. Pass: dispatch a synthetic `pointercancel` mid-drag and the item returns with no data change; buttons fire on `pointerup`/`click`, not `pointerdown`, unless the action is essential on down.
5. **INP-05 Haptics complement, never carry.** A haptic always comes with a visual change in the same frame, plays only for discrete events (a snap, a drop, a success), keeps one meaning per pattern (never the same pattern for success and failure), is short, and can be turned off. The app is fully usable with haptics off. Pass: every haptic call site sits next to a visible state change; a settings switch exists; no haptic fires on continuous or very frequent events (scrolling, hover). Apple gives no duration number in the guideline ("short"); do not invent one.
6. **INP-06 Momentum scrolling.** Prefer native scroll containers (`overflow: auto`), which bring the platform's momentum. A custom scroller must keep gliding after release and slow to a stop, never a dead stop. Write its deceleration as a token. Pass: a flick on every custom scroller keeps moving after pointer-up and eases out. No public deceleration value was found (Apple's talk describes "the familiar deceleration" but gives no number in the text read), so the token is yours to set; label it an estimate.
7. **INP-07 Scroll snap.** Use CSS scroll snap for carousels and pagers instead of JavaScript position maths. `proximity` lets the browser decide whether to snap (use for long or mixed-height content); `mandatory` forces a rest on a snap position (use for pagers where every item should rest aligned). Set `scroll-padding` to the height of any sticky bar so a snapped item is not covered by it. Pass: after a flick, the item rests aligned and is not under a sticky header; arrow keys still reach every item.
8. **INP-08 Rubber-banding at edges.** A drag past a boundary meets soft, growing resistance and springs back on release (TAC-01), not a hard clamp. Nested scrollers and panels set `overscroll-behavior: contain` so reaching the end does not scroll the page behind. Pass: dragging a sheet past its limit moves less than the pointer and returns; wheeling at the end of a modal body does not move the page (where `overscroll-behavior` is supported; MDN lists it as limited availability).
9. **INP-09 Hover intent.** Content that appears on hover or focus is dismissible without moving the pointer (Esc), hoverable (the pointer can travel onto it without it vanishing) and persistent until the trigger is left or it is dismissed (WCAG 1.4.13). A diagonal move from a menu item towards its submenu must not close or swap the submenu (see component-patterns, menu aim). No public delay or distance value was found for menu-aim; write yours down as a token. Pass: hover a trigger, move diagonally onto its panel: it stays; press Esc: it closes; the same content opens on keyboard focus.
10. **INP-10 Steering paths need width.** Time to steer through a path grows with its length and falls with its width (Accot and Zhai, steering law; for a straight tunnel T = a + b * A/W as commonly written). Apply it to submenu corridors, slider tracks and drag-along-a-line. Pass: the pointer-sensitive width of every slider track and submenu corridor is at least the project hit-area token (2.75rem, ux-laws rule 1). That threshold is the repo's existing number applied to paths, not a value from the paper.
11. **INP-11 Detents (magnetic snapping).** Controls with meaningful stops (sheets, steppers, discrete sliders, timelines) snap to the nearest stop on release, with a visual rest and one haptic tick for the snap (INP-05). Arrow keys move one stop at a time. Write the capture distance as a token; no public value was found. Pass: the stops are listed in the spec; release near a stop lands exactly on it; keyboard steps between stops; a free drag between stops still previews the value. Apple's sheet detents (medium is about half height, large is full) are the reference for sheets.
12. **INP-12 Safe triangle (menu aim).** While the pointer travels toward an open submenu, keep it open as long as the pointer stays inside the triangle between its last position and the submenu's near edge; leave the triangle and the sibling item under the pointer takes over at once. This replaces a fixed close delay (Kamens's Amazon dropdown; Floating UI `safePolygon`). Pass: move diagonally across two sibling items toward a submenu: it stays open; move straight down: the next submenu opens without waiting. Extends INP-10 and component-patterns rule 16.
13. **INP-13 Bimanual asymmetry (Guiard).** In two-handed work the non-preferred hand sets the frame of reference (holds, positions, pans) and the preferred hand does the fine action inside it (Guiard 1987, kinematic chain model). Pass: any gesture or shortcut that uses two hands gives the coarse, context-setting part to one hand (hold, pan, modifier key) and the fine part to the other; every such action has a one-hand alternative (UX-19).

## Scan
```bash
rg -n "touch-action|setPointerCapture|releasePointerCapture|pointercancel|onPointerCancel" --glob '*.{css,scss,js,ts,jsx,tsx,vue,svelte}'
rg -n "addEventListener\(['\"](mousemove|mouseup|touchmove)" --glob '*.{js,ts,jsx,tsx,vue,svelte}'   # window-level drag listeners
rg -n "pointerdown|onPointerDown|mousedown|onMouseDown" --glob '*.{js,ts,jsx,tsx,vue,svelte}'        # actions on the down-event
rg -n "scroll-snap-type|scroll-padding|overscroll-behavior" --glob '*.{css,scss}'
rg -n "vibrate\(|navigator\.vibrate|haptic" --glob '*.{js,ts,jsx,tsx,vue,svelte,swift,kt}'
```

## Manual checks
- Wobble a press by less than the threshold on every draggable: it clicks. Move past it: it drags (INP-01).
- On a touch device, start a diagonal swipe in a vertical list that holds a horizontal swipe row: one axis wins (INP-02).
- Drag a thumb out of the browser window and release: it stops tracking and nothing sticks (INP-03).
- Dispatch `pointercancel` mid-drag: state reverts (INP-04).
- Turn haptics off: every haptic moment still has a visual change (INP-05).
- Flick every custom scroller and watch the tail of the motion (INP-06).
- Check the snapped item against the sticky header (INP-07); wheel past the end of a modal (INP-08).
- Hover a trigger and move the pointer to its panel along a diagonal (INP-09).
- Release a slider, sheet or stepper near each stop and use the arrow keys (INP-11); move diagonally across a menu toward a submenu (INP-12); check each two-handed action for a one-hand alternative (INP-13).

## Do / Don't
- Do: `el.onpointerdown = e => { el.setPointerCapture(e.pointerId); ... }` and release in `pointerup` and `pointercancel`.
- Don't: `window.addEventListener('mousemove', drag)` for a drag, with no cancel path.
- Do: `.row { touch-action: pan-y; }` on a row that swipes sideways. Don't: leave `touch-action: auto` on a draggable.
- Do: `.modal-body { overscroll-behavior: contain; }`.

## Fix recipe
1. Add `--drag-threshold` next to the motion tokens and use it in one shared drag helper.
2. Move every drag to pointer events with capture; add the `pointercancel` handler beside `pointerup`.
3. Set `touch-action` per surface; add a click or keyboard route for each drag-only action.
4. Replace hand-rolled scroll physics with native scrolling or scroll snap; add `scroll-padding` for sticky bars.
5. Re-run the manual checks on a touch device.

## Paste-ready prompt
```
Audit pointer and touch handling. A press becomes a drag only after a threshold token (platform references: 10 points iOS, 8 dp Android); lock the axis when it is crossed. Every draggable sets touch-action for the axes it handles and has a click or keyboard alternative. Drags use setPointerCapture and release it on pointerup and pointercancel; pointercancel reverts with no data change; actions run on the up-event. Haptics only complement a visible change, one meaning per pattern, and can be turned off. Use native scrolling or CSS scroll snap (proximity for long content, mandatory for pagers) with scroll-padding for sticky bars; inner scrollers use overscroll-behavior: contain; dragging past an edge resists and springs back. Hover content is dismissible with Esc, hoverable and persistent (WCAG 1.4.13); a diagonal move to a submenu must not close it. Slider tracks and submenu corridors are at least 2.75rem wide. Do not invent delay, distance or deceleration values; write the ones you choose as tokens and label them estimates. List each change as file:line, before -> after. Also check: stops snap on release with one haptic tick and arrow-key steps (INP-11), submenus stay open inside the safe triangle with no close delay (INP-12), and two-handed actions give the coarse part to one hand and have a one-hand alternative (INP-13).
```

## Not included (Source not found)
- **INP-H1 Input buffering.** Idea: a tap or key pressed during a transition is queued and applied, not dropped. No UI or HCI source for web interfaces was found (the term lives in game design with frame counts that do not transfer). Existing rule loading-states:18 covers the opposite case (repeat taps on a pending submit are ignored). Not proposed as a rule. Source not found.

## Sources
- Apple WWDC18, "Designing Fluid Interfaces" (hysteresis about 10 points; decide swipe direction at the threshold; rubber-banding softly marks boundaries; momentum and deceleration; fetched), https://developer.apple.com/videos/play/wwdc2018/803/.
- Android platform source, `ViewConfiguration.TOUCH_SLOP = 8` dp ("distance a touch can wander before we think the user is scrolling"; found by search), https://android.googlesource.com/platform/frameworks/base/+/refs/heads/main/core/java/android/view/ViewConfiguration.java and API reference https://developer.android.com/reference/android/view/ViewConfiguration.
- MDN, `touch-action`, https://developer.mozilla.org/en-US/docs/Web/CSS/touch-action; `Element.setPointerCapture()`, https://developer.mozilla.org/en-US/docs/Web/API/Element/setPointerCapture; `pointercancel`, https://developer.mozilla.org/en-US/docs/Web/API/Element/pointercancel_event; `scroll-snap-type`, https://developer.mozilla.org/en-US/docs/Web/CSS/scroll-snap-type; `scroll-padding`, https://developer.mozilla.org/en-US/docs/Web/CSS/scroll-padding; `overscroll-behavior`, https://developer.mozilla.org/en-US/docs/Web/CSS/overscroll-behavior.
- Apple Human Interface Guidelines, Gestures (more than one way; custom gestures only when necessary and distinct), https://developer.apple.com/design/human-interface-guidelines/gestures; Playing haptics (complement, consistent, short, optional), https://developer.apple.com/design/human-interface-guidelines/playing-haptics.
- W3C, WCAG 2.2 SC 1.4.13 Content on Hover or Focus, https://www.w3.org/WAI/WCAG22/Understanding/content-on-hover-or-focus.html; SC 2.5.2 Pointer Cancellation, https://www.w3.org/WAI/WCAG22/Understanding/pointer-cancellation.html; SC 2.5.7 Dragging Movements, https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements.html.
- Accot and Zhai, "Beyond Fitts' Law: Models for Trajectory-Based HCI Tasks", CHI 1997 (steering law; page fetched, the equation is as stated on Wikipedia), https://chi1997.acm.org/proceedings/paper/ja.html and https://dl.acm.org/doi/10.1145/258549.258760; https://en.wikipedia.org/wiki/Steering_law.
- Apple Human Interface Guidelines, Sheets (detents: medium about half height, large full height; fetched), https://developer.apple.com/design/human-interface-guidelines/sheets. Material Design 3, Sliders (discrete sliders; found by search, page not readable), https://m3.material.io/components/sliders/guidelines.
- Costa Alexoglou, "Better Context Menus With Safe Triangles", Smashing Magazine, 2023-08-21 (fetched), https://www.smashingmagazine.com/2023/08/better-context-menus-safe-triangles/; Floating UI `safePolygon` source (fetched), https://github.com/floating-ui/floating-ui/blob/master/packages/react/src/safePolygon.ts. Ben Kamens, "Breaking down Amazon's mega dropdown", 2013 (named by search results; page not fetched).
- Yves Guiard, "Asymmetric division of labor in human skilled bimanual action: the kinematic chain as a model", Journal of Motor Behavior 19(4), 486-517, 1987 (right-to-left reference principle; fetched), https://www.lri.fr/~mbl/ENS/FONDIHM/2013/papers/Guiard-JMB87.pdf.
