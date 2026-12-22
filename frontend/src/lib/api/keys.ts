import type { QueryKey } from "@tanstack/react-query";

/**
 * Most actions touch several screens at once (submitting an order changes its page, the lists and the
 * dashboard). Invalidating the whole domain is cheap at this scale and avoids stale screens.
 */
export const DOMAIN: QueryKey[] = [["dashboard"], ["docs"], ["library"], ["maps"], ["reports"], ["search"]];
