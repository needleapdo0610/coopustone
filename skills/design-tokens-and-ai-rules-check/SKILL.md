---
name: design-tokens-and-ai-rules-check
description: >-
  Check module for colour, type, spacing, radius and shadow tokens. Use when
  reviewing hard-coded colours, contrast, accent usage, radius or shadow
  values, or when asking an AI to build UI "like X". Enforces tokens over
  literals, 4.5:1 text contrast, one accent, and the five-value rules check.
  Also covers OKLCH ramps, continuous corners, colour in context and semantic
  tokens.
---
# Design tokens and the AI rules check (ESC-01, TOK)

## Rules
1. **One source of truth.** Colours, type sizes, spacing, radius, shadows and motion live in tokens (CSS custom properties, a theme file, Tailwind `theme`). Components use tokens, never literals. No token fits? List a token gap (value + proposed name) for approval; do not invent a near-match.
2. **Give the AI a rules file, not a vibe.** "Make it like Apple" is a feeling; colour and radius are numbers, and only numbers can be checked. Attach the token file or `DESIGN.md` to every UI request.
3. **Five-value check.** After any generated or redesigned UI, list five values from the output next to the rules file: **brand/accent colour, font family, spacing, radius, shadow**. Any mismatch = the rules were not followed; fix the exact value. To test a model or prompt, run the same request with and without the rules file and compare the five values.
4. **A rules file must be self-consistent.** Its Do/Don't list and its token table must say the same thing (e.g. "no shadows" but a shadow token that is actually a 1px outline: write the exception next to the rule, once).
5. **Third-party style files are reference only.** A downloaded "brand DESIGN.md" is not the brand's official spec; borrow its structure (numbers + do/don't), never its images, logos, fonts or code, and never build a replica.
6. **Contrast**: body text >= 4.5:1 against its background (e.g. #BDBDBD on white is 1.9:1, fail). Do not rely on colour alone for state: add an icon, sign or arrow.
7. **One accent, on the primary action only** (60/30/10: ~60% neutral surface, ~30% secondary, ~10% accent). Links may use a separate colour; everything else is neutral. Highlights fall back to ink/neutral, not accent.
8. **One radius family**: inner radius = outer radius - padding (outer 1.5rem with 1rem padding -> inner 0.5rem). Inside a bordered container subtract the border width too.
9. **Split shadow and stroke tokens.** Sharing one dark value for both makes edges look broken.
10. **Tinted neutrals**: greys and shadows with a hint of hue look chosen; avoid pure #000 shadows. In light mode, higher layers get lower, softer shadows (not darker). In dark mode, separate layers by surface lightness (e.g. #000000 -> #161618 -> #232326) since shadows disappear.
11. **Group with spacing, not borders**: 0.25-0.5rem inside a group, 1-1.5rem between groups; bordered cards ~0.75rem apart.
12. **8pt spacing grid**: spacing and component sizes are multiples of 8 (8/16/24/32/48/64); 4 and 12 only inside small components such as badges and chips.
13. **TOK-13 Perceptually even ramps.** Build tint and shade ramps, dark-mode layer steps and chart colours in OKLCH, where L is perceived lightness and equal L steps look like equal steps (the L in `oklch()` is perceived lightness, unlike `hsl()`; Ottosson designed Oklab for uniform-looking transitions and constant perceived lightness). Contrast compliance is separate: WCAG 2 contrast is computed from relative luminance, so equal OKLCH steps do not give equal contrast ratios (an inference from the two definitions). Keep rule 6 (4.5:1) as the pass line, computed on the final colours, and keep an opaque fallback for browsers without `oklch()` (theming rule 9). Pass: in each token ramp the L difference between neighbouring steps is equal within a tolerance written in the token file; every text pair computed with the WCAG formula is >= 4.5:1. The tolerance has no public source; write it as your own.
14. **TOK-14 Continuous corners.** For large radii on cards and sheets, `corner-shape: squircle` gives the smooth superellipse corner. It is not Baseline, so keep the plain `border-radius` as the fallback and wrap the enhancement in `@supports (corner-shape: squircle)`. Pass: with the property unsupported the component still shows the same radius; one `corner-shape` token is used, not per-component values (rule 8).
15. **TOK-15 Judge colour in context (simultaneous contrast).** A colour looks different against different surrounds, so a swatch checked on white can fail on the surface it really sits on (Albers, Interaction of Color). Pass: each text and accent token is checked against every surface it is placed on, including tinted and dark ones, at the pass lines of rule 6 and WCAG 1.4.11 (3:1 for UI components); review screenshots of the real screen, not isolated swatches.
16. **TOK-16 Semantic tokens.** Three tiers: reference tokens hold raw values (`--blue-600`), semantic tokens name a role (`--color-text-muted`, `--color-danger`), component tokens map a role to a part. Components use semantic or component tokens only. A token's name states its use, so changing its value keeps the name (Material Design 3). Pass: no reference-tier name appears in component code; a theme change edits values, not names.

## Scan
Automated: ESC-01 hex outside token files, TOK-02 contrast < 4.5:1 (literal or one-level `var()` colour + background in the same rule), TOK-03 pure-black shadows. The "Scale inventory" lists every distinct font-size and border-radius: compare with the token scale and flag off-scale values.
Manual greps:
```bash
rg -n "#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(|oklch\(" --glob '!**/*token*' --glob '!node_modules'
rg -n "(bg|text|border|from|to|fill|stroke)-\[#" --glob '*.{jsx,tsx,vue,svelte,html}'
rg -n "(padding|margin|gap)\s*:\s*[0-9.]+(px|rem)" --glob '*.{css,scss}'
rg -n "border-radius|rounded-\[" ; rg -n "box-shadow|shadow-\["
rg -n "var\(--accent|accent" --glob '!node_modules'   # count accent uses
```
Added checks:
```bash
rg -n "oklch\(|color-mix\(in oklch" --glob '*.{css,scss}'      # confirm ramps are defined this way
rg -n "var\(--(blue|red|green|gray|grey|slate|zinc)-[0-9]+\)" --glob '*.{css,scss,tsx,jsx,vue,svelte}'   # TOK-16: reference tokens in components
```

## Manual checks
- Count accent uses per screen: only the primary action (and links if they share it).
- Check text over images (needs a scrim, e.g. `linear-gradient(to top, rgba(0,0,0,.4), transparent 50%)`).
- Five-value check on the latest redesign or generated screen.

## Do / Don't
- Do: `color: var(--text-muted); border-radius: var(--radius-card);`
- Don't: `color: #999; border-radius: 13px;`
- Do: "Follow DESIGN.md exactly; list accent/font/spacing/radius/shadow you used." Don't: "make it look like Stripe".

## Fix recipe
1. Inventory literals (scan above); map each to an existing token with the same value.
2. Unmapped values -> "Token gaps" table for the user to approve.
3. Fix contrast by changing the token, not the component.
4. Run the five-value check and paste the table into the PR.

## Paste-ready prompt
```
Do not design from a vibe. Read the attached rules file (tokens / DESIGN.md) first and use its exact values for accent colour, font, spacing, radius and shadow. Replace every hard-coded colour or length with a token; if no token fits, list it as a token gap instead of inventing one. Body text must reach 4.5:1 contrast. Accent only on the primary action. Inner radius = outer radius - padding. After you finish, print a table of the five values (accent, font, spacing, radius, shadow) you used next to the rules-file values; fix any mismatch. Also check OKLCH ramps, a corner-shape fallback, colour checked on every real surface, and semantic tokens in components.
```

## Sources
- Philo (@cs2pm_ghost), "give the AI a rules file, then check five values", https://www.instagram.com/reel/DgByjuypCA-/ (2026-11-22); demo site Refero Styles (styles.refero.design), used as reference only per its terms.
- Uxy (@uxy.app): one accent https://www.instagram.com/p/Dem1Gk8Mdwf/, spacing over borders https://www.instagram.com/p/Deo0M24soRy/, radius family https://www.instagram.com/p/DenZIf9M_rs/, contrast https://www.instagram.com/p/Dfx1_PeoCsG/, dark-mode layers and shadows https://www.instagram.com/p/DfLBg6_o-hq/ and https://www.instagram.com/p/DfNKXJroxzc/.
- Charles Liu (@charles.unemployed), "20 Design Terms" (tinted neutral, OKLCH), https://www.instagram.com/reel/Dfh24cUh4KF/.
- spec.fm, "8-Point Grid", https://spec.fm/specifics/8-pt-grid.
- MDN, `oklch()` (L is perceived lightness; fetched), https://developer.mozilla.org/en-US/docs/Web/CSS/color_value/oklch. Björn Ottosson, "A perceptual color space for image processing" (fetched), https://bottosson.github.io/posts/oklab/. W3C, Understanding SC 1.4.3 Contrast (Minimum) (relative luminance; fetched), https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html.
- MDN, `corner-shape` (squircle; not Baseline; fetched), https://developer.mozilla.org/en-US/docs/Web/CSS/corner-shape.
- Josef Albers, Interaction of Color, Yale University Press, 1963 (simultaneous contrast; the Albers Foundation page was found by search, the book was not read), https://www.albersfoundation.org/alberses/teaching/interaction-of-color; W3C, WCAG 2.2 SC 1.4.11 Non-text Contrast, https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html.
- Material Design 3, Design tokens (reference, system and component tokens; names state use; found by search, JavaScript page not readable), https://m3.material.io/foundations/design-tokens.
