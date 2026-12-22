// aqarat_it.app_api.exchange - data import / export (data migration).
import { call, upload } from "@/lib/api/client";

const M = "exchange.";

export interface CatalogItem {
	doctype: string;
	label: string;
	order: number;
	kind: string | null;
	group: string | null;
	submittable: boolean;
	tables: { fieldname: string; label: string; doctype: string }[];
	required: number;
	records: number;
	can_import: boolean;
	can_export: boolean;
}

export interface GuideField {
	table: string;
	fieldname: string;
	label: string;
	fieldtype: string;
	required: number;
	read_only: number;
	options: string;
	description: string;
}

export interface ImportPreview {
	import: string;
	doctype: string;
	mode: string;
	header: string[];
	rows: string[][];
	row_count: number;
	warnings: { row: number | null; field: string | null; message: string | null }[];
}

export interface ImportStatus {
	import: string;
	doctype: string;
	status: string;
	total: number;
	done: number | null;
	failed: number | null;
	desk_url: string;
	errors: { rows: number[]; message: string }[];
}

export interface PackItem {
	file: string;
	doctype: string;
	import: string;
	state: "waiting" | "running" | "done" | "partial" | "failed";
	total?: number;
	done?: number | null;
	failed?: number | null;
}

export interface PackStatus {
	pack: string | null;
	state: "waiting" | "running" | "done" | "expired";
	items: PackItem[];
	skipped: { file: string; reason: string }[];
}

export type UploadResult =
	| { kind: "single"; import: string; doctype: string; file: string }
	| { kind: "pack"; pack: string | null; items: PackItem[]; skipped: { file: string; reason: string }[] };

export interface BaseDataRow {
	doctype: string;
	label: string;
	total: number;
	present: number;
}

export const exchangeKeys = {
	catalog: ["exchange", "catalog"] as const,
	guide: (doctype: string) => ["exchange", "guide", doctype] as const,
	status: (name: string) => ["exchange", "status", name] as const,
	pack: (name: string) => ["exchange", "pack", name] as const,
	base: ["exchange", "base"] as const,
};

const BASE = "/api/method/aqarat_it.app_api.exchange.";

/** URLs the browser opens to download a file (the server answers with the file). */
export const exchangeUrls = {
	template: (doctype: string, opts: { scope?: "blank" | "five" | "all"; fileType?: "Excel" | "CSV"; mode?: "insert" | "update"; mandatoryOnly?: boolean } = {}) =>
		`${BASE}template?doctype=${encodeURIComponent(doctype)}&scope=${opts.scope ?? "blank"}&file_type=${opts.fileType ?? "Excel"}&mode=${opts.mode ?? "insert"}&mandatory_only=${opts.mandatoryOnly ? 1 : 0}`,
	data: (doctype: string, fileType: "Excel" | "CSV" = "Excel") => `${BASE}export_data?doctype=${encodeURIComponent(doctype)}&file_type=${fileType}`,
	guide: (doctype?: string) => `${BASE}guide_file${doctype ? `?doctype=${encodeURIComponent(doctype)}` : ""}`,
	templatesZip: (fileType: "Excel" | "CSV" = "Excel") => `${BASE}templates_zip?file_type=${fileType}`,
	errors: (name: string) => `${BASE}errors_file?import_name=${encodeURIComponent(name)}`,
	log: (name: string) => `${BASE}log_file?import_name=${encodeURIComponent(name)}`,
};

export const exchangeApi = {
	catalog: () => call<CatalogItem[]>(M + "catalog"),
	guide: (doctype: string) => call<{ doctype: string; label: string; fields: GuideField[] }>(M + "guide", { doctype }),
	upload: (file: File, opts: { doctype?: string; mode: "insert" | "update"; submit: boolean }) => {
		const form = new FormData();
		form.append("file", file);
		if (opts.doctype) form.append("doctype", opts.doctype);
		form.append("mode", opts.mode);
		form.append("submit", opts.submit ? "1" : "0");
		return upload<UploadResult>(M + "upload", form);
	},
	preview: (importName: string) => call<ImportPreview>(M + "preview", { import_name: importName }),
	start: (importName: string) => call<ImportStatus>(M + "start", { import_name: importName }),
	status: (importName: string) => call<ImportStatus>(M + "status", { import_name: importName }),
	startPack: (pack: string) => call<PackStatus>(M + "start_pack", { pack }),
	packStatus: (pack: string) => call<PackStatus>(M + "pack_status", { pack }),
	baseData: () => call<BaseDataRow[]>(M + "base_data_status"),
	loadBaseData: () => call<{ created: Record<string, number>; status: BaseDataRow[] }>(M + "load_base_data"),
};
