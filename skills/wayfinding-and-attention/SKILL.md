---
name: wayfinding-and-attention
description: >-
  Check module for how people find their way and where their attention goes:
  link and label scent, vocabulary, faceted filters, moving content, missed
  messages and layer separation. Use when users cannot tell where a link leads,
  a message goes unnoticed, filters are confusing, something keeps moving, or a
  popup does not separate from the page.
  Also covers wayfinding (where am I, where can I go, how do I get back)
  and calm technology.
---
# Wayfinding and attention (WAY)

This module adds to `../ux-laws/SKILL.md` (progressive disclosure, Miller), `../motion-principles/SKILL.md` (one focus at a time, change blindness) and `../component-patterns/SKILL.md` (scrim, empty and zero-result states). It does not repeat them.

## Rules
1. **WAY-01 Information scent.** Every link, tab, button label and search result tells people what they will find in the words they are looking for. Scent is relative to a need: "Food" is strong for cheese and weak for a facial cleanser (NN/G). People choose the path with the strongest scent and leave when it fades, so each page also offers a next step that follows from the content (information-foraging theory, Pirolli and Card). Pass: each navigation label contains the key noun of its destination; no link text is only "More", "Click here" or "Learn more" without a noun (an application of the definition, not a quoted rule); every empty, error and result page has at least one labelled next step (loading-states rule 9).
2. **WAY-02 Short semantic distance.** Interface objects and actions use the person's task words, and results show task-level concepts directly instead of system internals (Hutchins, Hollan and Norman 1985: semantic distance is the relation between what an expression means in the interface and what the user wants to say). Pass: every label and term appears in the product's user-facing glossary or in user research quotes; no IDs or internal names (component-patterns rules 5 and 10).
3. **WAY-03 Facets are not filters.** Use faceted navigation (several independent attributes that can be combined) when a large set must be narrowed in more than one way; use plain filters for a single narrowing. Both help people narrow large sets of content; facets are more flexible and harder to build and maintain (NN/G). Active choices show as removable chips with "Clear all" (loading-states rule 10). Pass: each facet group shows its current selection; removing a chip updates the results at once. No count or limit value was found; do not invent one.
4. **WAY-04 Motion pulls attention, so budget it.** Moving elements are a strong way to attract attention (NN/G), so use motion for one purpose at a time (motion-principles rule 13). Anything that starts automatically, lasts more than five seconds and sits next to other content has a way to pause, stop or hide it (WCAG 2.2.2). Pass: grep finds no infinite or auto-looping animation on content without a pause control or a reduced-motion path; at most one attention animation per screen moment.
5. **WAY-05 Put critical feedback where the eyes are.** People miss unexpected things outside their current focus (inattentional blindness; in Simons and Chabris's counting task, 46% missed a gorilla, a figure reported by the search result, not read in the paper) and ignore content that looks like an ad or sits where ads usually sit (NN/G, banner blindness). So errors and confirmations appear at the point of action (beside the field or control, or in the region that changed), and critical messages do not use ad-like styling or ad-like locations. A toast or banner may repeat the message, never be the only copy of a critical one. Pass: each error and success state has an inline element within the viewport area of the action that caused it. This is an application of the findings.
6. **WAY-06 Separate figure from ground.** A layer that asks for attention reads as the figure: popups and sheets sit on a scrim with the background inert (component-patterns rule 14). The boundary or fill that identifies a control, and any graphic needed to understand it, reaches at least 3:1 against adjacent colours (WCAG 1.4.11). Pass: measured contrast of each control's boundary or fill against its surroundings is >= 3:1; behind an open dialog nothing is clickable.
7. **WAY-07 Wayfinding.** On every screen the person can tell where they are, where they can go, and how to get back (Lynch's term from The Image of the City, 1960; NN/G: breadcrumbs support wayfinding by showing the current location in the hierarchy). Pass: the current location is marked in the navigation (`aria-current`) and the page title matches the link that led there; deep hierarchies have breadcrumbs of the current page and its ancestors; Back returns to the same place (STA-02).
8. **WAY-08 Calm technology.** Technology should need the smallest possible amount of attention, inform without overburdening, and move between the periphery and the centre of attention (Weiser and Brown; Case's principles). Pass: list every notification and sound; each has a reason the person cares about; non-urgent status uses a peripheral cue (badge, dot, quiet text) and not a sound or modal (CMP-23); the product still works when the notification channel fails.

## Scan
```bash
rg -n "animation(-iteration-count)?:[^;]*infinite|@keyframes" --glob '*.{css,scss}'
rg -n "<a [^>]*>\s*(More|Learn more|Click here|Here)\s*</a>|>(Click here|Learn more)<" --glob '*.{jsx,tsx,vue,svelte,html}'
rg -n "role=\"alert\"|aria-live|toast|snackbar" --glob '*.{jsx,tsx,vue,svelte,html,js,ts}'
```

## Manual checks
- Read each nav label alone: can you guess the destination (WAY-01)?
- Trigger every error and success; is there a message next to the thing you just touched (WAY-05)?
- Measure control boundary contrast in both themes (WAY-06). Look for anything that moves for more than five seconds (WAY-04).
- On three random screens, cover the logo and URL: can you say where you are, where you can go and how to go back (WAY-07)? List every notification and sound with its reason (WAY-08).

## Paste-ready prompt
```
Review wayfinding and attention. Link, tab and button labels contain the destination's key noun (no bare "More" or "Learn more"); every empty, error and result page offers a labelled next step; UI words are the user's task words, never internal names. Several independent attributes to narrow a big set = faceted navigation with removable chips and "Clear all". Auto-starting motion longer than 5 seconds next to other content has pause/stop/hide; one attention animation at a time. Errors and confirmations appear beside the thing that caused them; a toast may repeat but never be the only copy of a critical message; no ad-like styling for critical messages. Popups sit on a scrim with the background inert; control boundaries and fills reach 3:1 against their surroundings. Output file:line and the fix. Also check: every screen shows where you are, where you can go and how to go back (WAY-07); every notification has a reason and non-urgent status is peripheral (WAY-08).
```

## Not included (Source not found)
- **WAY-H1 Visual weight.** The ideas "key number large, label small and grey" already live in typography-and-layout rule 1. No public source with checkable numbers was found for visual weight as a concept (the closest hits were product guides on emphasis levels). Not proposed. Source not found.

## Sources
- Nielsen Norman Group, "Information Scent: How Users Decide Where to Go Next" (definition; Food/cheese example; fetched), https://www.nngroup.com/articles/information-scent/. Pirolli and Card, "Information foraging", Psychological Review 106(4), 643-675 (1999), https://doi.org/10.1037/0033-295X.106.4.643 (found by search).
- Hutchins, Hollan and Norman, "Direct Manipulation Interfaces", Human-Computer Interaction 1(4), 1985 (semantic and articulatory distance; fetched), https://hci.ucsd.edu/hollan/direct-manip.pdf.
- Nielsen Norman Group, "Filters vs. Facets: Definitions" (fetched), https://www.nngroup.com/articles/filters-vs-facets/.
- Nielsen Norman Group, "Animation for Attention and Comprehension" (moving elements attract attention; goal, frequency, mechanics; fetched), https://www.nngroup.com/articles/animation-usability/. W3C, WCAG 2.2 SC 2.2.2 Pause, Stop, Hide (more than five seconds; fetched), https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html.
- Simons and Chabris, "Gorillas in our midst: Sustained inattentional blindness for dynamic events", Perception 28(9), 1059-1074 (1999), https://pubmed.ncbi.nlm.nih.gov/10694957/ (found by search; publisher page blocked bots). Nielsen Norman Group, "Banner Blindness Revisited: Users Dodge Ads on Mobile and Desktop" (fetched), https://www.nngroup.com/articles/banner-blindness-old-and-new-findings/.
- Interaction Design Foundation, "What is the Law of Figure-Ground?" (fetched, body read only through search summary), https://assets.interaction-design.org/literature/topics/law-of-figure. W3C, WCAG 2.2 SC 1.4.11 Non-text Contrast (3:1; fetched), https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html.
- Nielsen Norman Group, "Breadcrumbs: 11 Design Guidelines for Desktop and Mobile" (breadcrumbs support wayfinding; fetched), https://www.nngroup.com/articles/breadcrumbs/; "Navigation: You Are Here" (found by search), https://www.nngroup.com/articles/navigation-you-are-here/; Kevin Lynch, The Image of the City, 1960 (term "wayfinding", as quoted in Web Style Guide, found by search), https://webstyleguide.com/7-interface-design.html.
- Mark Weiser and John Seely Brown, "Designing Calm Technology", Xerox PARC, 1995 (found by search), https://calmtech.com/papers/designing-calm-technology; Calm Tech principles by Amber Case (fetched), https://calmtech.com/.
