// aqarat_it.app_api.documents
import { compact } from "@/lib/utils";
import { call } from "@/lib/api/client";
import type { Page } from "@/lib/api/types";

export interface DocRow {
	name: string;
	title: string;
	status: string;
	docstatus: number;
	date?: string | null;
	amount?: number | null;
	extra_amount?: number | null;
	currency?: string | null;
	meta: string[];
	image?: string | null;
}

export interface DocFilters {
	kind: string;
	scope?: string;
	search?: string;
	start?: number;
	page_length?: number;
	/** Exact-match filters, e.g. the link field of a "related" list. */
	filters?: Record<string, string>;
}

export interface DocField {
	label: string;
	type: string;
	value: unknown;
	to?: string | null;
}

export interface DocColumn {
	fieldname: string;
	label: string;
	fieldtype: string;
}

export interface DocTable {
	title: string;
	columns: DocColumn[];
	rows: Record<string, unknown>[];
}

export interface ActionParam {
	name: string;
	label: string;
	type: "Data" | "Small Text" | "Date" | "Int" | "Float" | "Currency" | "Percent" | "Select" | "Link" | "Check";
	options?: string[] | string;
	default?: unknown;
	reqd?: number;
}

export interface DocAction {
	key: string;
	label: string;
	primary: boolean;
	tone: "default" | "danger";
	confirm?: string | null;
	params: ActionParam[];
}

export interface DocShortcut {
	label: string;
	kind: string;
	prefill: Record<string, unknown>;
}

export interface RelatedBlock {
	title: string;
	kind: string;
	link_field: string;
	total: number;
	rows: DocRow[];
}

export interface DocDetail {
	kind: string;
	doctype: string;
	name: string;
	title: string;
	singular: string;
	status: string;
	docstatus: number;
	date?: string | null;
	currency?: string | null;
	fields: DocField[];
	tables: DocTable[];
	totals: { label: string; value: number }[];
	computed: { label: string; type: string; value: number }[];
	related: RelatedBlock[];
	actions: DocAction[];
	shortcuts: DocShortcut[];
	permissions: { can_edit: boolean; can_delete: boolean; can_submit: boolean; can_cancel: boolean };
	desk_url: string;
	print_url?: string;
}

export interface ActionResult {
	name: string;
	status?: string;
	message?: string | null;
	values?: Record<string, unknown>;
	result?: { kind?: string | null; doctype: string; name: string; desk_url: string };
}

/** Description of one form field as served by documents.get_form. */
export interface FormField {
	fieldname: string;
	label: string;
	fieldtype: string;
	reqd: number;
	read_only: number | boolean;
	description?: string | null;
	options?: string[] | string;
	link_kind?: string | null;
}

export interface FormWidget {
	type: "unit";
	asset: string;
	vacant_only?: boolean;
	fill?: Record<string, string>;
}

export interface FormDef {
	kind: string;
	doctype: string;
	singular: string;
	name?: string | null;
	sections: { title: string; fields: FormField[]; table?: string }[];
	tables: { fieldname: string; title: string; columns: FormField[] }[];
	values: Record<string, unknown>;
	widgets: Record<string, FormWidget>;
	fill_from: Record<string, Record<string, string>>;
	/** Link field -> { lookup filter -> form field supplying its value }, e.g. circuits of the chosen court. */
	link_filters: Record<string, Record<string, string>>;
	/** End-time field -> the start-time and duration (minutes) fields it is computed from. */
	time_ends?: Record<string, { start: string; minutes: string }>;
	totals_from_items?: {
		table: string;
		amount: string;
		qty: string;
		rate: string;
		total: string;
		vat: string;
		grand: string;
		vat_rate: number;
	} | null;
}

export const docKeys = {
	all: ["docs"] as const,
	list: (f: DocFilters) => ["docs", "list", f] as const,
	counts: (kind: string) => ["docs", "counts", kind] as const,
	detail: (kind: string, name: string) => ["docs", "detail", kind, name] as const,
	form: (kind: string, name: string | null, prefill: string) => ["docs", "form", kind, name, prefill] as const,
};

export const docsApi = {
	list: (f: DocFilters) => call<Page<DocRow>>("documents.list_docs", compact({ ...f })),
	counts: (kind: string) => call<Record<string, number>>("documents.scope_counts", { kind }),
	get: (kind: string, name: string) => call<DocDetail>("documents.get_document", { kind, name }),
	submit: (kind: string, name: string) => call<{ name: string; status: string }>("documents.submit_document", { kind, name }),
	cancel: (kind: string, name: string) => call<{ name: string; status: string }>("documents.cancel_document", { kind, name }),
	action: (kind: string, name: string, action: string, params: Record<string, unknown>) =>
		call<ActionResult>("documents.run_action", { kind, name, action, params }),
	form: (kind: string, name: string | null, prefill: Record<string, unknown>) =>
		call<FormDef>("documents.get_form", compact({ kind, name, prefill: Object.keys(prefill).length ? prefill : undefined })),
	save: (kind: string, values: Record<string, unknown>, name: string | null) =>
		call<{ name: string; status: string }>("documents.save_document", compact({ kind, values, name })),
	remove: (kind: string, name: string) => call<{ name: string }>("documents.delete_document", { kind, name }),
};
