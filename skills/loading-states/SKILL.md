---
name: loading-states
description: >-
  Check module for loading, empty, error and optimistic states. Use when
  reviewing spinners, skeletons, isLoading flags, Suspense fallbacks, fetch
  handling, empty screens or retry flows. Enforces: no loader under 300ms,
  once shown keep it >= 500ms, per-block states, no layout shift.
---
# Loading, empty and error states (LOAD)

## Rules
1. **No loader if the wait is under 300ms.** Keep the old content (or nothing) until the data swaps in.
2. **Once a loader is visible, keep it at least 500ms**, so it never flashes for a single frame.
3. Write both numbers into the spec/handoff and into code as named constants (e.g. `SHOW_DELAY_MS = 300`, `MIN_VISIBLE_MS = 500`).
4. **Skeleton when the final layout is known, spinner when it is not.** A skeleton must match the final layout; no jump to a different layout when data lands (no layout shift).
5. **Per-block states, not a full-page spinner.** Navigation switches instantly; each block owns its loading, empty and error state and fills in place.
6. **Loading copy says what is happening** ("Syncing your calendar..."), not just "Loading...".
7. **Buttons that submit** have states: default, pressed (visible change), loading (spinner, repeated taps ignored), success (move on), failure (button restored + inline message).
8. **Optimistic update** for sends: show the item immediately with a pending indicator, switch to a check on confirm; on failure keep the content, mark it, offer retry.
9. **Empty state**: text >= 4.5:1 contrast, a larger title, one line about what will appear here, and one specific next-step button. Never a dead end.
10. **Zero results from filters**: show active filters as chips with "Clear all". "Try again" only when loading actually failed.
11. **Every action has error handling**: a human-readable message plus a way out (retry, fix, undo).

## Scan
Automated: LOAD-01 (loaders present, no 300ms delay constant), LOAD-02 (no 500ms minimum constant). These are project-level hints; confirm in the component.
Manual greps:
```bash
rg -n "isLoading|loading\s*[?&]|<Spinner|<Skeleton|Suspense|fallback=|aria-busy" --glob '*.{js,jsx,ts,tsx,vue,svelte}'
rg -n "catch\s*\(|\.catch\(|onError|isError|error\s*&&" --glob '*.{js,jsx,ts,tsx,vue,svelte}'
rg -n "No (items|results|data)|Nothing here|empty" --glob '*.{jsx,tsx,vue,svelte,html}'
```

## Manual checks
- Is the loader rendered the same tick `isLoading` turns true? Then rule 1 fails.
- Can the loader disappear after < 500ms once shown? Then rule 2 fails.
- Does any page show one big spinner while static parts could render?
- Does the skeleton match the loaded layout (compare screenshots)?
- Does every empty state offer a next step? Does every error offer a way out?

## Do / Don't
- Do: a `useDelayedLoader(isLoading, 300, 500)` hook used by every loader.
- Don't: `{isLoading && <Spinner/>}` straight from the fetch flag.
- Do: "No orders yet. Your orders will appear here. [Start an order]". Don't: a pale grey "No data".

## Fix recipe (React example; port the logic to any stack)
```js
export function useDelayedLoader(loading, showDelay = 300, minVisible = 500) {
  const [visible, setVisible] = React.useState(false);
  const shownAt = React.useRef(0);
  React.useEffect(() => {
    let t;
    if (loading) t = setTimeout(() => { shownAt.current = Date.now(); setVisible(true); }, showDelay);
    else if (visible) t = setTimeout(() => setVisible(false), Math.max(0, minVisible - (Date.now() - shownAt.current)));
    return () => clearTimeout(t);
  }, [loading]);
  return visible;
}
```
Then replace raw loader conditions with `useDelayedLoader(isLoading)`.

## Paste-ready prompt
```
Audit loading, empty and error states. Rules: show no loader if the wait is under 300ms and keep old content until the swap; once shown, keep a loader at least 500ms (named constants). Use a skeleton only when the final layout is known, else a spinner; no layout shift. Per-block states, never a full-page spinner; navigation is instant. Loading copy says what is loading. Submit buttons have pressed/loading/success/failure states and ignore repeat taps. Sends are optimistic with pending and retry. Every empty state has a title, one explanatory line, and one next-step button; filter zero-results show filter chips with Clear all. Output file:line and the fix.
```

## Sources
- Uxy (@uxy.app) loading thresholds, https://www.instagram.com/p/DfCaEa9IFmG/ and https://www.instagram.com/p/DfNgLppo3IY/; payment button states, https://www.instagram.com/p/DfJ8ofuI_MV/; optimistic UI, https://www.instagram.com/p/DepmqsPPFNg/; empty state, https://www.instagram.com/p/Dfx1_PeoCsG/; zero results, https://www.instagram.com/p/Dfnm4hUor3H/.
- Charles Liu (@charles.unemployed), "20 Design Terms" (skeleton screen, empty state, optimistic update, layout shift), https://www.instagram.com/reel/Dfh24cUh4KF/.
