---
name: typography-and-layout
description: >-
  Check module for type scale, numbers, line length and display titles. Use
  when reviewing font sizes, headings, numeric tables, long-form text, hero or
  cover titles, or geometric/perspective title treatments.
---
# Typography and layout (TYPE)

## Rules
1. **At most three type sizes per screen**; body around 1.0625rem (17px) on mobile-style UIs. Hierarchy: the key number is large; labels are small and grey.
2. **Changing numbers use `font-variant-numeric: tabular-nums`** (prices, timers, P&L, tables) so digits do not jitter. Right-align numeric columns.
3. **Line length ~65 characters** for reading text (`max-width: 65ch`); never more than 80 characters, or 40 for CJK text (WCAG 1.4.8). Avoid widows and orphans in headings and short paragraphs (`text-wrap: balance` for headings, `text-wrap: pretty` for paragraphs where supported).
4. **Leading**: small UI text line-height >= 1.3.
5. **Optical centre**: nudge asymmetric icons (play triangles) toward their visual centre.
6. **Display titles (geometric perspective)**: only for one hero / cover / brand / large empty-state title per screen, never for body text, buttons or labels. Pick one shape:
   - Trapezoid: top edge ~70% of the bottom edge ("looking down"); `clip-path: polygon(15% 0, 85% 0, 100% 100%, 0 100%)` or `perspective(40rem) rotateX(25deg)`.
   - Perspective rectangle: near side ~1.4x taller than the far side; `perspective(40rem) rotateY(-25deg)`. Suits tech/speed brands.
   - Butterfly: two mirrored perspective rectangles, tall outside, short in the middle, a small connector word (~30% size) between.
   - Funnel: two trapezoids tip to tip, waist ~60% of the top/bottom width; strokes may break the edges.
   Heavy condensed display face, letter-spacing about -0.02em, filling the shape; one flat subtitle below (0.75rem, letter-spacing 0.1em). Keep the real text in the DOM / `aria-label`, contrast >= 4.5:1, decorative lines `aria-hidden`, one accent colour, any entrance <= 300ms. The angles and ratios are implementation estimates, not quoted values.
7. **Chunk long numbers** for display. Show card numbers in groups of four.

## Scan
```bash
rg -n "font-size" --glob '*.{css,scss}'            # compare with the checker's Scale inventory
rg -n "tabular-nums|font-variant-numeric" ; rg -n "max-width:\s*[0-9]+ch|max-w-prose"
rg -n "clip-path|rotateX|rotateY|perspective\(" --glob '*.{css,scss,jsx,tsx}'
```

## Manual checks
- Count distinct type sizes on each main screen (target <= 3).
- Every live-updating number has tabular figures.
- Distorted/clipped display text still has readable real text for screen readers and is not used for anything interactive.
- Long numbers (especially card numbers) are grouped; card numbers display in fours.

## Do / Don't
- Do: `.price { font-variant-numeric: tabular-nums; text-align: right; }`
- Don't: five font sizes on one card; a perspective-skewed button label.

## Paste-ready prompt
```
Tighten typography: at most 3 type sizes per screen, rem units, key numbers large, labels small and grey; tabular-nums and right alignment for changing numbers; chunk long numbers and display card numbers in groups of four; reading text max 65ch with balanced headings; small text line-height >= 1.3. If a hero title needs energy, set ONE title in one geometric shape (trapezoid, perspective rectangle, butterfly or funnel) with a heavy condensed font and a flat 0.75rem subtitle; keep real text in the DOM, 4.5:1 contrast, one accent, never on body text or buttons.
```

## Sources
- A Designer (@a_designer_my), geometric perspective title layouts (examples credited to sinmo), https://www.instagram.com/reel/DgAgE8IT4ix/ (2026-11-21).
- Uxy (@uxy.app): type sizes https://www.instagram.com/p/DfW8B7oIFoJ/, tabular numbers https://www.instagram.com/p/DfAIessIV3z/, optical centre https://www.instagram.com/p/Deoi7f0toc5/.
- Charles Liu (@charles.unemployed), "20 Design Terms" (kerning, tracking, leading, x-height, line length, widow, orphan, optical centre, tabular numbers), https://www.instagram.com/reel/Dfh24cUh4KF/.
- bendoescareer (@bendoescareer), "19 Principles of UX & Animation (In under 21 seconds) pt.2" (chunk long numbers; card numbers in groups of four), https://www.instagram.com/reel/DgQPAH4xd39/ (2026-11-28).
- W3C, WCAG 2.2 Success Criterion 1.4.8 Visual Presentation (no more than 80 characters, 40 for CJK), https://www.w3.org/WAI/WCAG22/Understanding/visual-presentation.
