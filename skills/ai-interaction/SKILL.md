---
name: ai-interaction
description: >-
  Check module for interfaces where software acts for the person: AI assistants,
  suggestions, autofill and agents. Use when an assistant acts without being
  asked, cannot be stopped, over-claims what it can do, or when deciding how
  much an AI may do alone and when it must ask.
  Also covers human-in-the-loop approval, ghost text, diff review of AI edits,
  visible context and generative UI inside the design system.
---
# AI interaction (AI)

This module adds to `../component-patterns/SKILL.md` (undo, explicit click for external sends) and `../loading-states/SKILL.md` (progress, errors). It does not repeat them. It is about behaviour the person can see, not model quality.

## Rules
1. **AI-01 Start and stop on demand.** Every automated action can be started directly by an explicit control, and stopped or dismissed with one control while it runs (Horvitz principle 6; Microsoft HAX G7 and G8). Pass: a Stop control is visible for the whole run; dismissing a suggestion has no side effect; Esc dismisses.
2. **AI-02 When unsure, ask or do less.** If the goal is ambiguous, ask one short question, or do the smaller correct thing and offer to continue (Horvitz principles 5 and 8; HAX G10). Pass: with an ambiguous request the assistant either asks one question or returns a clearly smaller result with a visible way to expand it; it does not guess silently.
3. **AI-03 Do not interrupt at the wrong moment.** Proactive suggestions wait for a pause: they do not take focus or cover the control during typing, dragging or a form edit (Horvitz principle 3; HAX G3). No delay value was found; write the chosen idle delay as a token and label it an estimate. Pass: during a typing or drag test no suggestion appears over the active control or steals focus.
4. **AI-04 Autonomy is adjustable and has a floor.** Offer a setting per class of action (for example suggest only, ask before acting, act and tell me), default to asking, and let people change it globally (HAX G17 Provide global controls; G16 Convey the consequences of user actions; G18 Notify users about changes). Whatever the setting, anything with an effect outside the product (sending, posting, paying, deleting) needs an explicit click (component-patterns rule 9). Corrections are one step (HAX G9). Pass: the setting exists for each action class; a send, post, payment or delete never runs without a click at any setting; every change of behaviour is announced. The term "adjustable autonomy" itself: no source read, the rule is built from Horvitz and HAX.
5. **AI-05 Calibrate trust.** Before first use, say what it can do and how well, in language and precision that match its real performance (HAX G1 and G2). Where an error costs something, show the source, confidence or limits next to the answer, and offer "why this" on request (HAX G11). Do not state accuracy figures unless measured. Appropriate reliance means trust that matches the system's actual capability: overtrust leads to misuse, distrust to disuse (Lee and See 2004). Pass: the first-run screen states one capability and one limit; each factual answer carries a source or a visible "unverified" state; no claim of accuracy without a measured number.
6. **AI-06 Human in the loop.** Before a consequential step the person sees what will happen (a preview, a plan or a diff) and approves, edits or rejects it. Pass: every step with an effect outside the product or that cannot be undone shows a preview and waits for an explicit approval (AI-04 floor); the person can edit the proposal before approving; rejecting changes nothing. Sources: HAX G9 and G10, PAIR Feedback + Control, VS Code approval before sensitive edits.
7. **AI-07 Ghost text completion.** An inline suggestion appears as dimmed text at the caret; Tab accepts it, Esc dismisses it, and any other key types normally and updates or removes it. It never takes focus, moves the caret or hides what is being typed (AI-03). Partial accept by word is offered (VS Code: Ctrl+Right). Pass: with a suggestion visible, Tab inserts it exactly as shown; Esc removes it with no side effect; typing a different character leaves the text as typed.
8. **AI-08 Review AI edits as a diff.** AI-written changes are shown as a diff against the current content and are accepted or rejected per change, or per file with one undo for all (VS Code: keep or undo individual changes, files or all pending edits). Pass: no AI edit is applied without a visible diff; Reject restores the previous content exactly; after Accept, one Undo returns the whole batch.
9. **AI-09 Show the context.** Before sending, show what the assistant will use (files, selection, memory, links) as removable items; after answering, show what it used (HAX G4 Show contextually relevant information; G11 Make clear why the system did what it did). Pass: the context list is visible before submit; removing an item excludes it; each answer lists the sources it used.
10. **AI-10 Generative UI stays inside the design system.** When a model chooses the interface, it selects from a fixed set of registered components with typed props (tool result renders a component) and never emits raw markup or styles. Pass: unknown or invalid output falls back to plain text; every generated block uses design tokens and passes the same accessibility rules as hand-built UI (CMP-26).

## Manual checks
- Start an automated task and stop it halfway: nothing half-applied is left unmarked (AI-01).
- Give an ambiguous instruction (AI-02). Type for 10 seconds with suggestions on (AI-03).
- At each autonomy setting, attempt a send, a post, a payment and a delete (AI-04).
- Read the first-run copy for claims that cannot be measured (AI-05).
- Try to approve nothing, then edit a proposal, then reject it: no side effects (AI-06). With a ghost-text suggestion visible, press Tab, Esc and another key (AI-07). Reject an AI diff and check the content is restored exactly (AI-08). Remove one context item and confirm the answer does not use it (AI-09). Feed an unknown component name to generative UI (AI-10).

## Do / Don't
- Do: a Stop button during the run, a "Why this?" link on a recommendation, a setting "Ask before sending" that cannot be set to "Never ask" for external sends.
- Don't: auto-send, auto-post or auto-pay because the model is "confident".

## Paste-ready prompt
```
Review every place where software acts for the person. Each automated action starts from an explicit control and can be stopped or dismissed with one control (visible Stop during runs, Esc dismisses, no side effects on dismiss). When the request is ambiguous, ask one short question or do the smaller correct thing and offer to continue. Proactive suggestions wait for a pause and never take focus. Provide an autonomy setting per action class (suggest, ask before acting, act and tell me), default to asking, announce behaviour changes, make corrections one step; sending, posting, paying and deleting always need an explicit click at any setting. First use states one capability and one limit; answers where errors cost something show a source or confidence and a "why this" option; never claim accuracy that was not measured. Output file:line and the fix. Also check: preview and approval before consequential steps (AI-06), ghost text with Tab, Esc and no focus theft (AI-07), AI edits as a diff with accept or reject (AI-08), visible and removable context (AI-09), and generative UI limited to registered components with a text fallback (AI-10).
```

## Sources
- Horvitz, "Principles of Mixed-Initiative User Interfaces", CHI 1999 (the twelve principles; fetched), https://www.erichorvitz.com/chi99horvitz.pdf and https://dl.acm.org/doi/10.1145/302979.303030.
- Amershi et al., "Guidelines for Human-AI Interaction", CHI 2019 (G1-G18; list fetched from the Microsoft Research summary), https://www.microsoft.com/en-us/research/articles/guidelines-for-human-ai-interaction-eighteen-best-practices-for-human-centered-ai-design/ and the HAX Toolkit page for G2, https://www.microsoft.com/en-us/haxtoolkit/guideline/make-clear-how-well-the-system-can-do-what-it-can-do/.
- Lee and See, "Trust in Automation: Designing for Appropriate Reliance", Human Factors 46(1), 50-80 (2004), https://journals.sagepub.com/doi/10.1518/hfes.46.1.50_30392 (found by search; publisher page blocked bots, so the over/under-trust wording comes from a search summary).
- Google PAIR, People + AI Guidebook, "Explainability + Trust", https://pair.withgoogle.com/chapter/explainability-trust/ (found by search; not read in full).
- Google PAIR, People + AI Guidebook, "Feedback + Control" (fetched, intro read), https://pair.withgoogle.com/guidebook-v2/chapter/feedback-controls/. Amershi et al., Guidelines for Human-AI Interaction (G4, G9, G10, G11; list fetched; see above).
- Visual Studio Code, "Inline suggestions from GitHub Copilot" (ghost text, Esc to dismiss, accept next word; fetched), https://code.visualstudio.com/docs/editing/ai-powered-suggestions; "Review and revert agent changes" (diffs; keep or undo individual changes, files or all; require approval before sensitive edits; fetched), https://code.visualstudio.com/docs/chat/review-code-edits.
- Vercel AI SDK, "Generative User Interfaces" (an LLM generates UI; tool results render as components; found by search), https://sdk.vercel.ai/docs/ai-sdk-ui/generative-user-interfaces.
