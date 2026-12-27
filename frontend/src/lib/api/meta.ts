// aqarat_it.app_api.meta - app-wide lookups used by many features.
import { call } from "./client";
import type { Bootstrap, LookupDoctype, Option, UnitOption } from "./types";

export interface SearchGroup {
	kind: string;
	title: string;
	rows: { name: string; title: string; status: string; meta: string[] }[];
}

export const metaApi = {
	bootstrap: () => call<Bootstrap>("meta.bootstrap"),
	setLanguage: (lang: string) => call<{ lang: string }>("meta.set_language", { lang }),
	search: (query: string) => call<{ groups: SearchGroup[] }>("meta.search", { query }),
	lookup: (doctype: LookupDoctype, txt?: string, filters?: Record<string, string>) =>
		call<Option[]>("meta.lookup", { doctype, txt, filters }),
	labelFor: (doctype: LookupDoctype, name: string) => call<string | null>("meta.label_for", { doctype, name }),
	unitOptions: (asset: string, vacantOnly: boolean) => call<UnitOption[]>("meta.unit_options", { asset, vacant_only: vacantOnly ? 1 : 0 }),
	linkValues: (kind: string, field: string, value: string) =>
		call<Record<string, unknown>>("meta.link_values", { kind, field, value }),
};

export const metaKeys = {
	boot: ["boot"] as const,
	lookup: (doctype: string, txt: string, filters?: Record<string, string>) =>
		["lookup", doctype, txt, filters] as const,
	label: (doctype: string, name: string) => ["label", doctype, name] as const,
	units: (asset: string, vacantOnly: boolean) => ["units", asset, vacantOnly] as const,
	search: (q: string) => ["search", q] as const,
};
