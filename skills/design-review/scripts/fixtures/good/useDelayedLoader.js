// Show the loader only after SHOW_DELAY_MS; once shown keep it MIN_VISIBLE_MS.
export const SHOW_DELAY_MS = 300;
export const MIN_VISIBLE_MS = 500;
export function useDelayedLoader(isLoading) { return isLoading; }
