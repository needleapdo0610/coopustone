---
name: css-units-and-breakpoints
description: >-
  Check module for CSS units, font scaling and breakpoints. Use when reviewing
  font sizes, spacing, borders, media queries, Tailwind screens, button heights
  or panel widths, or when a layout breaks at larger browser font sizes.
  Enforces rem for text, % for layout, px for borders and breakpoints.
  Also covers container queries, mirrored (RTL) layout and text expansion.
---
# CSS units and breakpoints (UNIT)

## Rules
1. **rem for text** and for sizes that should follow text (hit areas, default panel widths, icon boxes next to text). px ignores the user's browser font size; rem grows with it.
2. **% (or flex/grid fractions) for layout** widths. `vw` only for true full-screen sections; never `100vw` for side panels or rails (it includes the scrollbar and ignores the container).
3. **px for borders, outlines, focus rings (2px), shadows, SVG strokes, motion offsets**, and for JS measurement / drag math.
4. **Avoid em for sizing nested elements**: em compounds. Three levels of 1.5em turn 16px into 54px; rem stays 24px at any depth.
5. **Breakpoints in px.** Inside a media query, rem/em are always computed from the browser default 16px and ignore `html { font-size }`, so a rem breakpoint does not move with font scaling anyway. Using px keeps CSS and JS on one number (e.g. `lg` = 1024px in both).
6. **Buttons grow**: `min-height` + padding, never a fixed `height`, so 200% text and longer translations do not clip.
7. **Font-scale acceptance**: test at 100%, 125% and 140% browser/app font size across your main window sizes. Pass = no horizontal overflow, no overlapping hit areas, borders still 1px.
8. Allowed px exceptions must be listed (e.g. a rail minimum width that must fit an icon at small font sizes, a content `max-width`, saved user-dragged widths).
9. **UNIT-09 Container queries for components.** A component that appears in slots of different widths (card in a sidebar and in the main column) changes with its container, not the viewport: `container-type: inline-size` on the parent and `@container` rules in the component. Media queries stay for page-level layout. Pass: the same component placed in a narrow and a wide slot lays itself out correctly with the viewport unchanged.
10. **UNIT-10 Mirrored layout (RTL) and text expansion.** Use logical properties (`margin-inline-start`, `padding-inline`, `inset-inline`, `text-align: start`) instead of left and right, and set `dir`. Flip sliders, progress bars, back and next buttons and icons that show forward motion or text direction; do not flip logos, universal marks such as the checkmark, or photographs (Apple HIG, Right to left). Translated text grows: from English, strings up to 10 characters can reach 200-300% of the width and strings over 70 characters about 130% (W3C, citing IBM), so no fixed-width labels. Pass: with `dir="rtl"` nothing overlaps or clips and the layout is the mirror image; a pseudo-localised string 3x longer still fits or wraps.

## Scan
Automated: UNIT-01 px font-size (`font-size: 14px`, Tailwind `text-[14px]`), UNIT-02 rem/em in `@media`, UNIT-03 rem/em borders, UNIT-04 fixed `height` on buttons.
Manual greps:
```bash
rg -n "font-size:\s*[0-9.]+px|text-\[[0-9.]+px\]" --glob '!node_modules'
rg -n "@media[^{]*[0-9.]+(rem|em)" --glob '*.{css,scss,less,vue,svelte}'
rg -n "screens\s*:" tailwind.config.*
rg -n "100vw" --glob '*.{css,scss,jsx,tsx}'
rg -n "matchMedia\(|innerWidth\s*[<>]" --glob '*.{js,ts,jsx,tsx}'
```
Check that JS breakpoints (`matchMedia`, `innerWidth`) use the same px numbers as CSS.
Added checks:
```bash
rg -n "(margin|padding)-(left|right)|\b(left|right)\s*:|text-align\s*:\s*(left|right)" --glob '*.{css,scss}'   # UNIT-10: physical properties
```

## Do / Don't
- Do: `font-size: 1.125rem; border: 1px solid var(--line); @media (min-width: 768px) {...}`
- Don't: `font-size: 18px; border: 0.0625rem solid; @media (min-width: 48rem) {...}`
- Do: `.btn { min-height: 2.75rem; padding: .5rem 1rem; }` Don't: `.btn { height: 40px; }`

## Fix recipe
- px font-size -> rem: value / 16 (14px -> 0.875rem, 18px -> 1.125rem).
- rem breakpoint -> px: value x 16 (48rem -> 768px). For Tailwind, set `theme.screens` in px.
- rem/em border -> px (0.0625rem -> 1px).
- `height` on buttons -> `min-height` + vertical padding.
- Then run the 100/125/140% font-scale matrix.

## Paste-ready prompt
```
Normalise CSS units in this project: rem for text and text-following sizes (px/16); % or flex/grid for layout widths; vw only for full-screen sections; px for borders, outlines, focus rings, shadows, strokes and motion offsets; breakpoints in px (media-query rem is always 16px-based, so px keeps CSS and JS on one number). Buttons use min-height + padding, never fixed height. Avoid nested em sizing. Then verify at 100%, 125% and 140% font size: no horizontal overflow, no overlapping hit areas. List each change as file:line before -> after. Also check container queries for reusable components, logical properties with dir=rtl, and 3x text expansion.
```

## Sources
- Bhavesh Bafana (@coding_gyaan.ai), "CSS has 5 units", https://www.instagram.com/reel/Dfw5FQovAdo/ (2026-11-15): rem for text, % for layouts, vw for full-screen sections, px for borders.
- Media-query rem behaviour: CSS Media Queries Level 4 (relative units in media queries are based on the initial value), verified in Chromium and WebKit.
- Uxy (@uxy.app) on button heights, https://www.instagram.com/p/Deg8lfjBz3b/ and https://www.instagram.com/p/DfqThAwI_lW/.
- MDN, CSS container queries (fetched), https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Containment/Container_queries.
- MDN, CSS logical properties and values (fetched), https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_logical_properties_and_values; Apple HIG, Right to left (fetched), https://developer.apple.com/design/human-interface-guidelines/right-to-left; W3C Internationalization, "Text size in translation" (expansion table citing IBM; fetched), https://www.w3.org/International/articles/article-text-size.
