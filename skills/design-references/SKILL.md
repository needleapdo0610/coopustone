---
name: design-references
description: >-
  Use when you need a real-product reference before designing or fixing UI
  (how do good apps do X?), when citing a pattern, or when the user shares a
  design reel/post/article to turn into rules. Lists vetted sources and the
  format for turning a reference into actionable rules.
---
# Design references

## Where to look (in this order)
1. **Kombai Gallery** - https://kombai.com/gallery/web/ - free, 20k+ web and mobile UIs with live previews; high quality. First stop for "how do real products lay this out?".
2. **Mobbin** - https://mobbin.com - large library of real app screens and flows (paid).
3. **Platform guidelines** - Apple Human Interface Guidelines, Material Design, WCAG 2.2 - for numbers (targets, contrast, motion).
4. **Real products and open-source repos** - inspect the actual CSS/DOM of products users already know (Jakob's law).
5. **Short-form design educators** used in this repo (credited in each skill):
   - Charles Liu (@charles.unemployed) - motion and UX laws, design terms.
   - Uxy (@uxy.app) - one real-screen fix per post: spacing, contrast, forms, loading.
   - Philo (@cs2pm_ghost) - rules files, five-value check, design systems as automatic checks.
   - Bhavesh Bafana (@coding_gyaan.ai) - CSS units.
   - A Designer (@a_designer_my) - display-title typography.
6. **Style files** (e.g. Refero Styles, styles.refero.design) - reference for structure only; not official brand specs, do not copy assets or build replicas.
7. **Lint tooling** - outtrue (https://github.com/jakubkrehel/outtrue) for React + Tailwind design-system enforcement.

## Rules
- Never invent a rule or number and attribute it to a source. Numbers you estimated are labelled as estimates.
- Cite the exact URL of the reference you used.
- References inform; the project's own tokens win. When a reference conflicts with an existing rule (e.g. a reel writes 44px but the project writes 2.75rem), note the conflict and keep the project rule unless the owner decides otherwise.

## Turning a reference into rules (one entry per pattern)
~~~markdown
## <Pattern name>
- Problem: <one sentence>
- Fix: <concrete rules with numbers>
- Source: <author, URL, date>
```
<paste-ready prompt in a code block>
~~~
Keep it short; end with "Relation to existing rules": new / already adopted / conflicts.

## Paste-ready prompt
```
Find 3 real-product references for <pattern> (start with Kombai Gallery, then Mobbin, platform guidelines, and products users already know). For each: URL, what they do with concrete numbers, and whether it fits our tokens. Then write one rule entry: problem, fix with numbers, source, paste-ready prompt. Mark estimates as estimates; do not attribute invented numbers to a source.
```
