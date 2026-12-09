---
name: motion-principles
description: >-
  Check module for UI animation. Use when reviewing or writing transitions,
  keyframes, Framer Motion / Motion, Tailwind duration/ease classes, tooltips,
  popovers, hover effects or reduced-motion support. Enforces <=300ms, no
  linear easing, ease-out for enter/exit, and prefers-reduced-motion.
  Also covers velocity continuity and object permanence.
---
# Motion principles (MOT)

## Rules (numbers are the pass/fail line)
1. **Duration <= 300ms** for UI animation. Suggested scale: micro 100-150ms (press, toggle, slider), reveal 200-250ms (menus, panels), exit faster than enter (~160ms). A 180ms select feels faster than a 400ms one; ~180ms is a good dropdown/select value. Same duration, different curve: ease-out 300ms feels faster than ease-in 300ms. Exceptions: infinite loops (spinners) and one-off celebrations.
2. **Never linear** except progress bars and constant spinners. Enter/exit: ease-out (never ease-in for things entering). On-screen moves: ease-in-out. Prefer custom curves over CSS keywords, e.g. ease-out `cubic-bezier(0.2, 0.7, 0.3, 1)`, ease-in-out `cubic-bezier(0.45, 0, 0.25, 1)` or `cubic-bezier(0.645, 0.045, 0.355, 1)`. Bouncy/overshoot curves only for completion moments.
3. **Reduced motion is mandatory.** Under `prefers-reduced-motion: reduce` remove movement (translate/scale/parallax); keep at most a short opacity fade. A user-facing override (full / calm / off) is a plus; if it exists the media query must still apply when the user has not chosen.
4. **Frequency rule** (fewer animations on things used often): actions done hundreds of times a day or triggered by keyboard get only press feedback or nothing. No animation on anything the arrow keys move (`transition: none`; otherwise it feels delayed). Emphasis, stagger and celebration only for moments that happen < ~10 times a day.
5. **Entrances**: start at `scale(0.95)` + `opacity: 0`, never `scale(0)`. Buttons: `scale(0.97)` on `:active` (0.96 is also fine).
6. **Origin-aware**: popovers and menus grow from the control that opened them (`transform-origin`; Radix and Base UI expose a CSS variable for it).
7. **Tooltips**: the first one may animate; once one is open (or closed < ~600ms ago), the next shows with no delay and no animation.
8. **Stagger groups** instead of animating them as one block: ~20-70ms per item (Motion `stagger(0.07)`), and cap the total so everything lands within 300ms (e.g. 220ms + 4 x 20ms).
9. **Animate transform and opacity**, not width/height/top/left/margin. Layout animation is a documented exception only. Shaky animation (jumps by a pixel as the browser switches between CPU and GPU rendering): add `will-change: transform` to that element only, not page-wide.
10. **Hover** only on devices that hover: wrap in `@media (hover: hover) and (pointer: fine)`. To avoid hover flicker, move a child on hover, not the hovered element itself. Skip hover animation on controls used all day.
11. **Swaps and crossfades**: swap in place (Motion `AnimatePresence mode="popLayout"`); if a crossfade still feels off, add ~2px `filter: blur()` during it. Numbers can roll like an odometer instead of hard-swapping.
12. **Travel on arcs**, not straight lines; at the arc's peak scale up to 1.3 and grow the existing shadow (use your shadow tokens; the source gives no shadow values).
13. **One focus at a time** (staging): only one thing animates for attention per moment. Instant theme / tab content swaps are fine; animate the indicator, not the content.
14. Classic principles still apply as taste checks: squash and stretch, anticipation, follow-through, pose to pose, secondary action, exaggerated feedback, depth, overall appeal. Interruptible animation: a new input must be able to cancel or redirect a running one.
15. **Shared-element transition**: the card or item the user taps should grow into the next page, keeping the same picture the whole way.
16. **Direct manipulation**: a dragged item must stay under the finger and never trail behind.
17. **Drag elevation**: a picked-up item should lift off the page; shadow and tilt show it is being held. Use existing shadow tokens; the source gives no shadow or tilt values.
18. **Inertial scrolling**: a flick on a map or custom scroller should keep gliding and then slow to a stop, not end in a dead stop. The source gives no deceleration value.
19. **Change blindness**: if an important change happens quietly in a corner (for example a cart count), animate it so it is seen (for example, fly the added item to the cart). Do not leave it as a silent badge update.
20. **MOT-20 Continuous velocity.** When an animation is interrupted, or starts as a gesture ends, its starting velocity equals the current velocity. A jump in position or in speed at the handoff feels unnatural; the goal is continuous position and velocity (Apple WWDC23: the toggle knob that starts and ends with a jump in velocity "doesn't feel right"). Springs retarget from current state (tactile-motion TAC-01); for other animation libraries start the new animation from the current computed value and the measured velocity. Pass: sample the element every frame across an interruption (rAF probe); there is no step in position and no step in speed at the handoff beyond a tolerance you write down in the test (not from a source). Reduced motion: jump to the end state, as in rule 3.
21. **MOT-21 Symmetric paths (object permanence).** Things that leave and re-enter view do so along the same path: something that goes out one way comes back from where it went (Apple WWDC18, "spatial consistency", compared with object persistence in the physical world). This also holds for the shared-element transition (rule 15). Pass: a drawer or sheet that opened from the right closes to the right; a card dismissed downwards returns from below; an item removed from a list and restored by Undo returns to its old position (the Undo case is an application, not quoted).

## Scan
Automated (`design_check.py`): MOT-01 linear, MOT-02 > 300ms, MOT-03 no reduced-motion handling, MOT-04 `scale(0)`, MOT-05 hover without `(hover: hover)`, MOT-06 layout-property transitions.
Manual greps:
```bash
rg -n "transition|animation|@keyframes|duration-|ease-|cubic-bezier" --glob '!node_modules'
rg -n "duration:\s*[0-9.]+|stagger\(|AnimatePresence|whileHover|whileTap" --glob '*.{js,jsx,ts,tsx}'
rg -n "prefers-reduced-motion|motion-reduce:|useReducedMotion"
rg -n "transform-origin|onKeyDown|ArrowUp|ArrowDown" --glob '*.{js,jsx,ts,tsx,css}'
```
Note: Framer Motion `duration` is in **seconds** (0.3 = 300ms). Check JS motion configs by hand.

## Manual checks
- Keyboard-driven moves (list selection, carousels via arrows) are not animated.
- Popovers/menus set `transform-origin` toward their trigger.
- Tooltip groups skip the delay after the first.
- Nothing animates width/height without a documented reason.
- A tap on a card/image uses a shared-element transition (same picture grows into the next page).
- Dragged items stay under the finger, lift off with shadow and tilt, and do not trail.
- Flick scrolling glides to a stop; important corner changes (add-to-cart and similar) are animated so they are seen.
- Interrupt every spring and transition mid-flight; record positions per frame and look for a step in speed (MOT-20).
- Open and close each overlay; watch that exit retraces entry (MOT-21).

## Do / Don't
- Do: `transition: transform 200ms var(--ease-out), opacity 200ms var(--ease-out);`
- Don't: `transition: all 400ms linear;`
- Do: `@media (prefers-reduced-motion: reduce) { *, *::before, *::after { animation-duration: .01ms !important; transition-duration: .01ms !important; } }` and then re-allow short fades where needed.
- Don't: start a modal at `scale(0)` or ease-in a menu that is appearing.

## Fix recipe
1. Define motion tokens once: `--motion-micro: 120ms; --motion-reveal: 220ms; --motion-exit: 160ms; --ease-out: cubic-bezier(0.2,0.7,0.3,1); --ease-in: cubic-bezier(0.5,0,0.75,0); --ease-in-out: cubic-bezier(0.45,0,0.25,1);` (or the Tailwind equivalent in `theme.extend`).
2. Replace raw durations/easings with tokens; clamp anything > 300ms.
3. Add the reduced-motion block (CSS) or `useReducedMotion()` (Motion) at the root.
4. Re-run the checker.

## Paste-ready prompt
```
Audit and fix all UI motion in this project. Rules: every UI animation <= 300ms (loops and celebrations excepted); never linear except progress bars and spinners; ease-out for enter/exit, ease-in-out for on-screen moves, custom cubic-bezier tokens; entrances start at scale(0.95)+opacity 0, never scale(0); buttons scale(0.97) on :active; popovers grow from their trigger via transform-origin; no animation on keyboard-driven moves or controls used all day; hover only inside @media (hover: hover) and (pointer: fine); animate transform/opacity, not layout; stagger groups but land within 300ms; honour prefers-reduced-motion by removing movement. Shared-element transitions: the tapped card grows into the next page with the same picture the whole way. Dragged items stay under the finger, never trail, and lift off with shadow and tilt (existing shadow tokens only). Flick scrolling glides to a stop rather than a dead stop. Animate quiet corner changes so they are seen (for example, fly an item to the cart). Do not invent shadow, tilt or deceleration values. List each change as file:line, before -> after. Also check velocity continuity on interruption and object permanence.
```

## Sources
- Charles Liu (@charles.unemployed), "20 Principles of UX & Animation", https://www.instagram.com/reel/DfphRvFBx54/ (2026-11-12).
- Charles Liu (@charles.unemployed), "20 Practical Animation Tips (In under 40 seconds)", https://www.instagram.com/reel/DgQVS1SR235/ (posted 2026-11-27 UTC). Numbers above (0.97, 0.95, 180ms vs 400ms, stagger 0.07s, blur 2px, scale 1.3, 44px, cubic-bezier(0.645, 0.045, 0.355, 1)) come from that reel.
- Charles Liu, "20 Design Terms You Should Know" (origin-aware, interruptible, stagger, ease-out), https://www.instagram.com/reel/Dfh24cUh4KF/.
- Frequency-of-use rule as popularised by Emil Kowalski (animations.dev).
- bendoescareer (@bendoescareer), "19 Principles of UX & Animation (In under 21 seconds) pt.2" (shared-element transition, drag stays under the finger, drag elevation, inertial scrolling, animate changes so they are seen), https://www.instagram.com/reel/DgQPAH4xd39/ (2026-11-28).
- Apple, "Animate with springs", WWDC23 (continuous position and velocity; fetched), https://developer.apple.com/videos/play/wwdc2023/10158/.
- Apple, "Designing Fluid Interfaces", WWDC18 (redirection and interruption; spatial consistency, symmetric paths; fetched), https://developer.apple.com/videos/play/wwdc2018/803/.
