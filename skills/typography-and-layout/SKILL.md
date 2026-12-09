---
name: typography-and-layout
description: >-
  Check module for type scale, numbers, line length and display titles. Use
  when reviewing font sizes, headings, numeric tables, long-form text, hero or
  cover titles, or geometric/perspective title treatments.
  Also covers optical alignment, optical sizing, overshoot, baseline, kerning
  and hanging punctuation.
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
8. **TYPE-08 Optical alignment.** Shapes are aligned by how they look, not by their boxes. One icon set uses one keyline grid in which round shapes are drawn larger than square ones so they look equal: Material's 24 dp grid uses a square of 18 x 18, a circle of 20 diameter and rectangles of 16 x 20 or 20 x 16, with icons placed on whole pixels. Asymmetric icons are nudged towards their visual centre (rule 5). Where supported, `hanging-punctuation` lets quotes and bullets hang outside the text edge (MDN: limited availability, so it is an enhancement only). Pass: the circle keyline is 20/18 (about 11%) larger than the square keyline in the icon template; icon coordinates are integers; centring of play, arrow and chevron icons is checked by overlay.
9. **TYPE-09 Optical sizing.** Fonts that ship an optical-size axis adapt their design to the size they are set at. Keep `font-optical-sizing: auto` (the default); do not switch it to `none` or pin `font-variation-settings: "opsz"` without a stated reason. Apple's system fonts merge the discrete Text and Display designs into one continuous design. With static cuts, small text uses the Text cut and large titles the Display cut. No size threshold was found; use the font maker's guidance. Pass: no `font-optical-sizing: none` in the project; titles and body text use the cuts the family documents.
10. **TYPE-10 Overshoot.** Round letters and shapes extend slightly beyond flat ones at the baseline and at cap or x-height, to look the same height (Google Fonts glossary; Monotype). Applies to custom lettering, numerals in badges and logos, not to text set in a font that already has it. No UI value was found (the figures seen are type-design rules of thumb, not read from a source), so judge visually. Pass: overlay test: a custom "O" or "0" looks as tall as an "H" or "1" beside it. 
11. **TYPE-11 Baseline alignment.** Text of different sizes on one line shares a baseline: a big number with a small unit, a price with a currency, a label with a value. Use `align-items: baseline` (or `first baseline` and `last baseline` where needed), not `center` or `flex-start`. Pass: the baselines of mixed-size items on a row lie on one line in a screenshot overlay.
12. **TYPE-12 Keep kerning.** Never disable kerning on text: no `font-kerning: none`. Tracking (letter-spacing) is a separate, deliberate choice (rule 6's -0.02em is tracking). Apple's system font adjusts tracking by size automatically; adjust tracking by hand only in mock-ups that do not use the system font. Wordmarks and display titles stay as live text so kerning applies. Pass: grep finds no `font-kerning: none`; custom headings are text, not images, unless they are logos.
13. **TYPE-13 Hanging punctuation.** Opening quotation marks and list bullets sit outside the text edge so the first letters of every line stay aligned. `hanging-punctuation: first` does this in browsers that support it (not Baseline); elsewhere use a negative `text-indent` equal to the glyph's width. Pass: in a block quote, the first letter of line 1 aligns with the first letter of line 2; no value is written until it is measured.

## Scan
```bash
rg -n "font-size" --glob '*.{css,scss}'            # compare with the checker's Scale inventory
rg -n "tabular-nums|font-variant-numeric" ; rg -n "max-width:\s*[0-9]+ch|max-w-prose"
rg -n "clip-path|rotateX|rotateY|perspective\(" --glob '*.{css,scss,jsx,tsx}'
```
Added checks:
```bash
rg -n "font-kerning:\s*none|font-optical-sizing:\s*none|font-variation-settings[^;]*opsz" --glob '*.{css,scss}'
rg -n "align-items:\s*(center|flex-start)" --glob '*.{css,scss}'   # then check rows that mix font sizes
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
Tighten typography: at most 3 type sizes per screen, rem units, key numbers large, labels small and grey; tabular-nums and right alignment for changing numbers; chunk long numbers and display card numbers in groups of four; reading text max 65ch with balanced headings; small text line-height >= 1.3. If a hero title needs energy, set ONE title in one geometric shape (trapezoid, perspective rectangle, butterfly or funnel) with a heavy condensed font and a flat 0.75rem subtitle; keep real text in the DOM, 4.5:1 contrast, one accent, never on body text or buttons. Also check optical alignment, kerning, overshoot and hanging punctuation.
```

## Sources
- A Designer (@a_designer_my), geometric perspective title layouts (examples credited to sinmo), https://www.instagram.com/reel/DgAgE8IT4ix/ (2026-11-21).
- Uxy (@uxy.app): type sizes https://www.instagram.com/p/DfW8B7oIFoJ/, tabular numbers https://www.instagram.com/p/DfAIessIV3z/, optical centre https://www.instagram.com/p/Deoi7f0toc5/.
- Charles Liu (@charles.unemployed), "20 Design Terms" (kerning, tracking, leading, x-height, line length, widow, orphan, optical centre, tabular numbers), https://www.instagram.com/reel/Dfh24cUh4KF/.
- bendoescareer (@bendoescareer), "19 Principles of UX & Animation (In under 21 seconds) pt.2" (chunk long numbers; card numbers in groups of four), https://www.instagram.com/reel/DgQPAH4xd39/ (2026-11-28).
- W3C, WCAG 2.2 Success Criterion 1.4.8 Visual Presentation (no more than 80 characters, 40 for CJK), https://www.w3.org/WAI/WCAG22/Understanding/visual-presentation.
- Material Design 2, System icons (keyline shapes square 18 x 18, circle 20, rectangles 16 x 20, icons on pixel; fetched with WebFetch), https://m2.material.io/design/iconography/system-icons.html. MDN, `hanging-punctuation`, https://developer.mozilla.org/en-US/docs/Web/CSS/hanging-punctuation.
- MDN, `font-optical-sizing`, https://developer.mozilla.org/en-US/docs/Web/CSS/font-optical-sizing; Apple HIG, Typography (variable fonts, dynamic optical sizes, tracking; fetched), https://developer.apple.com/design/human-interface-guidelines/typography.
- Google Fonts Knowledge, "Overshoot", https://fonts.google.com/knowledge/glossary/overshoot (found by search; the page needs JavaScript); Wikipedia, "Overshoot (typography)", https://en.wikipedia.org/wiki/Overshoot_(typography).
- MDN, `align-items` (baseline values; fetched), https://developer.mozilla.org/en-US/docs/Web/CSS/align-items; `font-kerning` (sets the use of kerning information stored in a font; fetched), https://developer.mozilla.org/en-US/docs/Web/CSS/font-kerning.
- MDN, `hanging-punctuation` (a punctuation mark may hang outside the line box; not Baseline; fetched), https://developer.mozilla.org/en-US/docs/Web/CSS/hanging-punctuation.
