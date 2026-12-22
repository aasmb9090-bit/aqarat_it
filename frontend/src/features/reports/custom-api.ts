// aqarat_it.app_api.custom_reports - any ERPNext report (standard or custom) the user may run.
import { call } from "@/lib/api/client";
import type { ReportColumn } from "./api";

export interface ReportFilterDef {
	fieldname: string;
	label: string;
	type: string;
	options?: string[] | string;
	default?: string;
}

export interface CustomReportInfo {
	name: string;
	ref_doctype?: string | null;
	report_type: string;
	module?: string | null;
	custom: boolean;
	featured: boolean;
	/** Filters this app describes for its own script reports (empty for other reports). */
	filters: ReportFilterDef[];
}

export interface CustomReportResult {
	key: string;
	name: string;
	report_type: string;
	columns: ReportColumn[];
	rows: Record<string, unknown>[];
	truncated: boolean;
	message?: string | null;
	summary: { label?: string | null; value?: unknown }[];
	desk_url: string;
}

export const customReportKeys = {
	list: (search: string) => ["reports", "custom", "list", search] as const,
	run: (name: string, filters: Record<string, string>) => ["reports", "custom", "run", name, filters] as const,
};

export const customReportsApi = {
	list: (search: string) =>
		call<{ reports: CustomReportInfo[]; defaults: Record<string, string> }>("custom_reports.list_reports", { search }),
	run: (report: string, filters: Record<string, string>) => call<CustomReportResult>("custom_reports.run", { report, filters }),
};
