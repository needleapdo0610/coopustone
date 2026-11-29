---
name: design-handoff-spec
description: >-
  Use after the owner approves a mock and engineering needs a design spec:
  tokens, components, states, window sizes, edge cases, motion table and
  accessibility, with values taken from the prototype source, not screenshots.
---
# Design handoff spec

Output format adapted from Anthropic's `knowledge-work-plugins` design-handoff skill (https://github.com/anthropics/knowledge-work-plugins).

## Steps
1. Only after the owner approves a mock (another agent's say-so is not approval).
2. Pull exact values from the approved prototype's CSS/JS, never by eyeballing a screenshot.
3. Map every value to a token name from the project's token file. Write the token, not the number. No fitting token -> "Token gaps" (value + suggestion), never an invented name.
4. Read every transition from the prototype and fill the motion table (trigger, duration token, easing token, what changes). One easing per row.
5. Cover every state: default, hover, active/pressed, focus, disabled, loading (300ms show delay, 500ms minimum, per-block skeleton with copy that says what is loading, no layout shift), empty, error, partial.
6. Window sizes come from the product's real targets (e.g. a desktop app's default and minimum window from its config), not generic phone breakpoints. Include font scale 100/125/140% and light/dark.
7. Mark anything not confirmed in code as **Unverified**. Run `design-review` on the prototype before handing off.

## Template
```markdown
## Design spec: [feature / screen]

### Summary
[What it does, who uses it when, approval date]
Prototype: [link; source path; anchor or screenshot per state]

### Layout
[Containers, columns, spacing tokens]

### Tokens used
| Token | Role | Where |
|---|---|---|
| `--color-accent` | accent | primary button only |

Token gaps: [value, suggested name, why]

### Components
| Component | Variant | Props | Notes |
|---|---|---|---|

### States and interaction
| Element | State | Behaviour |
|---|---|---|
| [button] | Hover / Pressed / Focus / Disabled | |
| [button] | Loading | show after 300ms, keep >= 500ms, ignore repeat clicks |
| [block] | Empty / Error / Partial | next-step button / retry |
| [external send] | Confirm | explicit click only; typed "y" or Enter does not send |

### Window sizes
| Window | Change |
|---|---|
| Wide | |
| Default | |
| Minimum | collapse / wrap / rail |
| Font scale 125% / 140%, long strings | truncation and wrapping |
| Light / dark | contrast check; switch instantly or <= 300ms colour-only |

### Edge cases
- Empty data / long text (truncation + tooltip) / loading / error / data gaps (fields the backend does not have yet)

### Motion (from prototype CSS/JS)
| # | Element | Trigger | From -> to | Property | Duration token | Easing token | Reduced motion |
|---|---|---|---|---|---|---|---|
| 1 | | click / hover / key | | transform / opacity / instant | `--motion-micro` | `--ease-out` | fade only or none |

Rules: <= 300ms; enter ease-out, exit ease-in (exit faster than enter), on-screen moves ease-in-out, bounce only for completion; no layout animation unless listed as an exception.

### Accessibility
- Focus order / ARIA labels and roles / keyboard (Enter, Esc, arrows; external send not bound to Enter) / screen-reader announcements

### Unverified
- [premise not yet confirmed in code]
```

## Paste-ready prompt
```
Write the engineering design spec for the approved prototype at <path>. Take every value from its CSS/JS (not screenshots) and map it to our token names; list unmatched values under Token gaps without inventing names. Fill the template: summary, layout, tokens, components, states (incl. loading 300ms/500ms, empty, error, partial), window sizes incl. 125/140% font scale and light/dark, edge cases, a motion table (trigger, duration token, easing token, reduced-motion behaviour), accessibility, and an Unverified list.
```
