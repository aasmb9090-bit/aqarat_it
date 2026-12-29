// Types shared by several features. Feature-specific types live in features/<area>/api.ts.

export interface Page<T> {
	total: number;
	rows: T[];
	start: number;
	page_length: number;
	has_more: boolean;
}

export interface DocScope {
	key: string;
	label: string;
}

/** One kind of document the app shows (declared in the app's registry.py). */
export interface DocKind {
	kind: string;
	doctype: string;
	title: string;
	singular: string;
	icon: string;
	group?: string | null;
	scopes: DocScope[];
	has_amount: boolean;
	extra_label?: string | null;
	search_hint?: string | null;
	can_create: boolean;
	/** The record page shows a Documents card (the doctype can be linked to library documents). */
	documents?: boolean;
	new_url: string;
}

export interface NavGroup {
	key: string;
	label: string;
	icon: string;
}

export interface NavExtra {
	to: string;
	label: string;
	icon: string;
	after?: string;
}

export interface Bootstrap {
	today: string;
	user: { name: string; full_name: string; is_manager: boolean; is_staff: boolean; level: string; capabilities: string[]; can_settings: boolean; image?: string | null };
	lang: string;
	names_ar?: Record<string, string>;
	names_en?: Record<string, string>;
	defaults: { company?: string | null; currency?: string | null };
	groups: NavGroup[];
	kinds: DocKind[];
	nav_extra: NavExtra[];
}

export interface Option {
	value: string;
	label: string;
}

/** Doctypes accepted by meta.lookup: this app's own and the ones listed in registry.LOOKUPS. */
export type LookupDoctype = string;

/** A unit of a property (meta.unit_options) with the values a form can copy from it. */
export interface UnitOption extends Option {
	unit_type?: string | null;
	area_sqm?: number;
	expected_rent?: number;
}
