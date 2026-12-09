---
name: state-continuity
description: >-
  Check module for what people see when state, timing or the network
  misbehaves: scroll position, restored state, resuming a task, focus,
  out-of-order responses, double submits, stale lists, impossible UI states,
  failed blocks and offline use. Use when the page jumps while reading, a back
  button loses the place, a search shows the wrong results, a double click
  creates two items, or the app is blank without a connection.
  Also covers URL as shareable state, single source of truth, stale-while-
  revalidate and conflict-free collaboration.
---
# State continuity (STA)

This module adds to `../loading-states/SKILL.md` (loaders, optimistic updates), `../theming/SKILL.md` (safe persistence) and `../component-patterns/SKILL.md` (dialogs own focus). It does not repeat them. It has no automated checker rules yet.

## Rules (numbers are the pass/fail line)
1. **STA-01 Scroll anchoring.** Content that arrives above the viewport must not move what the person is reading. Leave the browser's scroll anchoring on (do not set `overflow-anchor: none` globally; opt out of it only on a measured conflict). For prepended lists you render yourself, keep the anchor element at the same viewport offset. Cumulative Layout Shift stays at or below 0.1 at the 75th percentile. Pass: scrolled mid-list, prepend 10 items; the element being read keeps the same `getBoundingClientRect().top`; CLS <= 0.1. Note: MDN lists `overflow-anchor` as newly available in all major browsers only since September 2026, so older browsers may not anchor.
2. **STA-02 Scroll restoration.** Back, forward and reload return to the same place. Keep `history.scrollRestoration = 'auto'` unless you restore it yourself; if you set `'manual'`, save and restore the offset per history entry. For virtualised lists restore by item key, not by pixel (an inference: row heights can differ after reload). Pass: open an item from the middle of a long list, go back: the same item is in view.
3. **STA-03 Persist and restore what the person set.** View mode, sort, filters, open panel, last-viewed item and unsent draft survive a reload or relaunch, restored in fine detail (scroll position, selection). Storage access is wrapped in `try/catch` (theming rule 3) and an explicit URL parameter wins over saved state (theming rule 2). Do not ask again for information already entered in the same process; offer it pre-filled or selectable (WCAG 3.3.7). Pass: set a filter and view, reload: both are back; in a multi-step form go back one step: entries are still there.
4. **STA-04 Task resumption cue.** When someone returns to an interrupted task, show a cue that rebuilds context: the last item they worked on, an unsent draft with a "Continue" action, or a recent-activity list. Do not rely on them remembering. Evidence is from programmers (survey of 371; automated activity cues compared with notes), so applying it to other tasks is an inference. No time threshold was found; do not invent one. Pass: close the app mid-task and reopen after a pause: the unfinished item is shown with one action that resumes it.
5. **STA-05 Focus management.** (a) When a dialog opens, focus moves inside it, Tab stays inside, Esc closes (the Dialog primitive owns this, component-patterns rule 2). (b) Focus order follows meaning (WCAG 2.4.3). (c) The focused control has a visible indicator (WCAG 2.4.7). (d) A focused control is never entirely hidden by a sticky header, toast or cookie bar (WCAG 2.4.11); give scroll containers `scroll-padding` equal to the sticky bar height. Pass: tab through every page: the ring is always visible and never fully covered. Where focus should land after a close, a delete or a route change, no public source was found beyond the dialog pattern: write the chosen target per component in the handoff spec.
6. **STA-06 Latest input wins.** An asynchronous result is applied only if it belongs to the latest request. Cancel or ignore stale responses (cleanup flag, `AbortController`). Pass: type "hello" with the "hell" response delayed past the "hello" response: the list shows results for "hello" and the loader does not disappear early.
7. **STA-07 One tap, one effect.** While an action is pending, further taps are ignored (loading-states rule 7). The request also carries an idempotency key so a retry after a dropped connection, or a double click that slipped through, produces one record, one message, one charge. Pass: double-click Send and retry after cutting the connection: exactly one item exists.
8. **STA-08 See your own change.** After a person's write, their next view shows it even if the server's list is stale (read-your-writes). Keep the optimistic item until the server returns that item or a newer version. Where other people's data may lag, show a plain "syncing" or "updated 2 min ago" state. Pass: create an item, then force a refetch that returns the old list: the item stays visible, marked pending.
9. **STA-09 One state variable, no impossible combinations.** A component with more than two states (idle, loading, success, failure, disabled) is modelled as one state value with listed transitions, not as separate booleans that can disagree. The handoff spec lists the states and the allowed transitions. Pass: no code path can show loading and failure at once; each listed transition is exercised once in the prototype.
10. **STA-10 Degrade and enhance in layers.** The baseline content and the primary action work without the enhancement. Enhancements sit on top and fall away cleanly: glass with `@supports` and reduced-transparency (theming rule 7), hover behind `(hover: hover)`, motion behind reduced-motion. A block whose data fails shows its message and Retry in place and keeps its last data; the rest of the page stays usable (loading-states rules 5 and 11). Default to progressive enhancement (baseline first) over graceful degradation (modern first, fall back). Pass: block `backdrop-filter`, disable the animation library, fail one API call: the page still works and only the failed block says so.
11. **STA-11 Offline is a state, not a blank page.** Only for products that choose to work offline. Show the last known data at once, with no spinner, labelled with its age. Local edits succeed and queue. Say what state the app is in and what the person can still do ("You are offline. Changes will be sent when the connection returns"). Pass: switch DevTools to offline: lists render from cache, an edit is accepted, a banner names the state; going online syncs and clears the banner.
12. **STA-12 URL is the source of truth for shareable view state.** Filters, sort, tab, page, search text and the selected item id live in the URL, so reload, Back, Forward and a copied link reproduce the view (Next.js: bookmarkable and shareable URLs, server rendering, analytics). Use `pushState` for changes the person would want to go back through, `replaceState` for transient ones. Pass: copy the URL into a new tab and the same view appears; no secret or personal data in the URL.
13. **STA-13 Single source of truth.** Each fact is stored once; other places read it or derive it. Share state by lifting it to the nearest common owner instead of copying it (React; Redux). Pass: change a value in one place and every view of it updates; no `useState(props.x)` copies and no second store of the same data.
14. **STA-14 Stale while revalidate.** Show the cached copy at once, fetch in the background, then swap in the fresh data without a spinner or a jump (STA-01). HTTP form: `Cache-Control: max-age=1, stale-while-revalidate=59` means fresh for 1 s, then stale content is served for up to 59 s while a background request revalidates (web.dev, RFC 5861). Pass: the second visit paints content immediately; the refresh changes values in place without moving rows under the pointer; data older than the app's limit shows its age (STA-11).
15. **STA-15 Conflict-free collaboration (CRDT).** Only for products where several people edit the same thing at once, online or offline: use a data type that merges concurrent edits so all copies converge, instead of locks or "last save wins" (crdt.tech). Pass: two clients edit the same document offline and reconnect: both texts survive, both copies end identical, and no "resolve conflict" dialog appears for plain text; other people's cursors or presence are visible.

## Scan
```bash
rg -n "overflow-anchor|scrollRestoration|scrollTo\(|scrollTop\s*=|scroll-padding" --glob '*.{css,scss,js,ts,jsx,tsx,vue,svelte}'
rg -n "localStorage|sessionStorage|history\.(pushState|replaceState)|useSearchParams" --glob '*.{js,ts,jsx,tsx,vue,svelte}'
rg -n "AbortController|signal:|ignore\s*=|cancelled|useEffect\(.*fetch" --glob '*.{js,ts,jsx,tsx,vue,svelte}'
rg -n "idempotency|Idempotency-Key|disabled=\{(is)?(loading|pending|submitting)" --glob '*.{js,ts,jsx,tsx,vue,svelte}'
rg -n "isLoading.*isError|isError.*isLoading|useState\((true|false)\)" --glob '*.{jsx,tsx,vue,svelte}'   # separate booleans
rg -n "navigator\.onLine|serviceWorker|caches\.|indexedDB|addEventListener\(['\"](online|offline)" --glob '*.{js,ts,jsx,tsx,vue,svelte}'
```

## Manual checks
- Prepend items while scrolled mid-list; measure the anchor element before and after (STA-01).
- Open an item, go back, reload: scroll and filters (STA-02, STA-03).
- Close and reopen mid-task (STA-04).
- Tab through every screen with a sticky header and a toast showing (STA-05).
- Throttle the network, type fast, delay an earlier response (STA-06).
- Double-click every submit; cut the connection and retry (STA-07, STA-08).
- Block one API, one CSS feature and the animation library, one at a time (STA-10). Go offline (STA-11).
- Copy the URL of a filtered view into a new tab (STA-12); change a shared value and confirm every view updates (STA-13); load a page twice and confirm the second paint is instant and nothing jumps (STA-14); for collaborative products, edit the same document offline on two clients and reconnect (STA-15).

## Do / Don't
- Do: `useEffect(() => { let ignore = false; fetchResults(q).then(r => { if (!ignore) setResults(r); }); return () => { ignore = true; }; }, [q]);`
- Don't: `fetchResults(q).then(setResults)` with no cleanup.
- Do: `const [state, setState] = useState('idle'); // 'idle' | 'loading' | 'success' | 'failure'`
- Don't: `const [loading, setLoading] = useState(false); const [error, setError] = useState(false);` where both can be true.
- Do: send `Idempotency-Key: <uuid>` with a create request and reuse it on retry.

## Fix recipe
1. Add the pass checks above to the handoff spec's "States and interaction" table (loading, offline, stale).
2. Replace separate booleans with one state value; list transitions.
3. Add stale-response protection to every search-as-you-type and tab-switch fetch.
4. Add an idempotency key to every create or pay request.
5. Save and restore scroll and view state; run the manual checks in the second theme as well.

## Paste-ready prompt
```
Audit what users see when state or timing misbehaves. Content inserted above the viewport must not move the reading position (keep overflow-anchor on; CLS <= 0.1 at p75). Back, forward and reload restore the scroll position; view mode, sort, filters, open panel and drafts persist (storage in try/catch, URL parameter wins); never ask twice for the same information in one process. Returning to an interrupted task shows a resume cue. Dialogs move focus in and out correctly; every focused control stays visible and not fully covered by sticky bars (scroll-padding). Async results apply only if they belong to the latest request. Pending actions ignore repeat taps and carry an idempotency key. After a user's own write, the next view shows it until the server confirms. Multi-state components use one state value with listed transitions. Enhancements (glass, hover, motion) fall back to a working baseline, and a failed block shows its message and Retry in place. Offline products show cached data at once, queue edits and say what state they are in. Do not invent timings. List each change as file:line, before -> after. Also check: shareable view state lives in the URL (STA-12), each fact is stored once (STA-13), cached data shows at once and refreshes in place (STA-14), and concurrent edits converge without lost text (STA-15, collaborative products only).
```

## Sources
- MDN, `overflow-anchor` (scroll anchoring on by default, newly available since September 2026; fetched), https://developer.mozilla.org/en-US/docs/Web/CSS/overflow-anchor. web.dev, "Cumulative Layout Shift" (good = 0.1 or less at the 75th percentile; fetched), https://web.dev/articles/cls.
- MDN, `History.scrollRestoration` (auto / manual; fetched), https://developer.mozilla.org/en-US/docs/Web/API/History/scrollRestoration. Apple HIG, Launching ("restore the previous state ... scroll the view to people's most recent position"; fetched), https://developer.apple.com/design/human-interface-guidelines/launching.
- W3C, WCAG 2.2 SC 3.3.7 Redundant Entry, https://www.w3.org/WAI/WCAG22/Understanding/redundant-entry.html; SC 2.4.3 Focus Order, https://www.w3.org/WAI/WCAG22/Understanding/focus-order.html; SC 2.4.7 Focus Visible, https://www.w3.org/WAI/WCAG22/Understanding/focus-visible.html; SC 2.4.11 Focus Not Obscured (Minimum), https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html. W3C APG, Dialog (Modal) pattern (focus moves in, Tab contained, Esc closes; fetched; return-focus wording not found in the fetched text), https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/.
- Parnin and DeLine, "Evaluating Cues for Resuming Interrupted Programming Tasks", CHI 2010 (survey of 371 programmers; activity cues vs notes; abstract read, results not quoted), https://chrisparnin.me/pdf/cues-chi09.pdf and https://dl.acm.org/doi/10.1145/1753326.1753342.
- React, "You Might Not Need an Effect" (race condition: the "hell" response arriving after "hello"; ignore stale responses; fetched), https://react.dev/learn/you-might-not-need-an-effect.
- Stripe API reference, "Idempotent requests" (retry safely without performing the same operation twice; fetched), https://docs.stripe.com/api/idempotent_requests.
- Vogels, "Eventually Consistent - Revisited" (read-your-writes consistency; fetched), https://www.allthingsdistributed.com/2008/12/eventually_consistent.html.
- Stately docs, "What are state machines?" ("makes it easier to find impossible states"; fetched), https://stately.ai/docs/state-machines-and-statecharts.
- MDN Glossary, Graceful degradation, https://developer.mozilla.org/en-US/docs/Glossary/Graceful_degradation; Progressive enhancement, https://developer.mozilla.org/en-US/docs/Glossary/Progressive_Enhancement (both fetched).
- web.dev, "Offline UX design guidelines" ("Inform users of state": tell the user the application's state and the actions they can still take; fetched), https://web.dev/articles/offline-ux-design-guidelines. Kleppmann et al., "Local-first software: You own your data, in spite of the cloud", Onward! 2019 (ideals: no spinners, the network is optional; fetched), https://www.inkandswitch.com/essay/local-first/.
- Next.js Learn, "Adding Search and Pagination" (URL search params: bookmarkable, shareable, server-rendered, analytics; fetched), https://nextjs.org/learn/dashboard-app/adding-search-and-pagination.
- React, "Sharing State Between Components" (a single source of truth for each state; fetched), https://react.dev/learn/sharing-state-between-components; Redux, "Three Principles" (fetched), https://redux.js.org/understanding/thinking-in-redux/three-principles.
- web.dev, "Keeping things fresh with stale-while-revalidate" (fetched), https://web.dev/articles/stale-while-revalidate; IETF RFC 5861, HTTP Cache-Control Extensions for Stale Content (fetched), https://www.rfc-editor.org/rfc/rfc5861.
- crdt.tech, "About CRDTs" (convergent replicas for collaboration software and offline-capable apps; fetched), https://crdt.tech/.
