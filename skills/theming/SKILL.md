---
name: theming
description: >-
  Check module for themes and light/dark mode. Use when reviewing or building a
  theme switcher, dark mode, data-theme / class-based theming, glass
  (backdrop-filter) surfaces, or charts that must recolour with the theme.
---
# Theming (THEME)

## Rules
1. **Themes are token swaps**: `html[data-theme="dark"] { --surface: ...; --text: ...; }` and components only read variables. No component-level `if (dark)` colour literals.
2. **No flash**: decide the theme in a small synchronous script in `<head>` before first paint. Priority: URL `?theme=` (for screenshots/sharing, not persisted) > saved choice > system `prefers-color-scheme` or the product default.
3. **Persist safely**: wrap `localStorage` reads/writes in `try/catch`; when storage is blocked the switch still works for the session. Pages that should share the choice use the same key.
4. **Switcher a11y**: `role="radiogroup"` with `role="radio"` + `aria-checked` (or a native radio group), arrow keys move the selection, only the checked item has `tabindex="0"`, visible focus ring, hit area >= 2.75rem.
5. **Switch motion**: either instant, or a colour-only transition <= 300ms (background, colour, border, fill, stroke) that is removed right after; disabled under reduced motion.
6. **Things drawn with JS read tokens at draw time** (canvas, SVG, chart libraries) and re-render on theme change (e.g. a chart's `applyOptions` / series colour update).
7. **Glass needs fallbacks**: `@supports not (backdrop-filter: blur(1px))` -> opaque surface; `prefers-reduced-transparency: reduce` -> no blur, opaque; `prefers-contrast: more` -> stronger borders and text. Glass belongs on navigation and controls, not on dense content cards. Measure performance where content updates many times per second.
8. **One colour, one meaning, in every theme.** If red means "down/loss", do not reuse it for "alert"; pick a separate hue (e.g. amber) and add an icon + word. Up/down colours follow the audience's convention and always carry ▲/▼ or +/- signs.
9. **Contrast per theme**: re-check 4.5:1 for each theme; derived colours (e.g. `color-mix()`) need an opaque fallback for older browsers.
10. **CSP**: if the page's `style-src` allows only inline styles, an external shared theme stylesheet is blocked; inline the shared CSS at build time (one source file) or update the CSP deliberately.

## Scan
Automated: THEME-01 backdrop-filter with no `@supports not` / reduced-transparency fallback.
Manual greps:
```bash
rg -n "data-theme|prefers-color-scheme|classList\.(add|toggle)\(['\"]dark|darkMode" --glob '!node_modules'
rg -n "localStorage\.(get|set)Item" --glob '*.{js,ts,jsx,tsx,html}'
rg -n "backdrop-filter|backdrop-blur|color-mix\(" ; rg -n "Content-Security-Policy|style-src"
rg -n "dark:(bg|text|border)-\[#" --glob '*.{jsx,tsx,vue,svelte,html}'
```

## Manual checks
- Hard-reload in each theme: no flash of the wrong theme.
- Toggle theme with a chart visible: chart colours update without reload.
- Block storage (private mode) and switch: no error.

## Do / Don't
- Do: `<script>try{document.documentElement.dataset.theme=localStorage.getItem('theme')||'light'}catch(e){document.documentElement.dataset.theme='light'}</script>` in `<head>`.
- Don't: set the theme in a React effect after mount (flash) or hard-code `#fff` in a dark-mode component.

## Paste-ready prompt
```
Implement theming as token swaps on html[data-theme]. Decide the theme in a synchronous <head> script before first paint: ?theme= (not persisted) > saved choice (localStorage in try/catch) > system preference. Switcher is an accessible radiogroup with arrow keys and >= 2.75rem targets. Theme changes are instant or a <= 300ms colour-only transition, disabled under reduced motion. Canvas/SVG/charts read tokens at draw time and redraw on change. Glass surfaces get @supports-not and prefers-reduced-transparency fallbacks. One colour means one thing in every theme; re-check 4.5:1 contrast per theme.
```

## Sources
- Lessons from building a three-theme (glass / dark list / light) prototype with `data-theme` + CSS variables, verified with browser automation; Apple Human Interface Guidelines (Materials, Color).
