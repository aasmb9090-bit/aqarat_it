import { DateText } from "@/components/DateText";
import { DataTable } from "@/components/DataTable";
import { tv } from "@/i18n";
import { formatAmount, formatDate, formatQty } from "@/lib/format";
import type { ReportColumn } from "./api";

export interface TabularResult {
	key: string;
	columns: ReportColumn[];
	rows: Record<string, unknown>[];
}

export function cell(col: ReportColumn, value: unknown): string {
	if (value === null || value === undefined || value === "") return "—";
	switch (col.fieldtype) {
		case "Date":
			return formatDate(String(value));
		case "Currency":
			return formatAmount(Number(value));
		case "Float":
		case "Int":
		case "Percent":
			return formatQty(Number(value));
		case "Check":
			return value ? "✓" : "";
		default:
			return String(value);
	}
}

function toCsv(result: TabularResult): string {
	const esc = (v: string) => `"${v.replace(/"/g, '""')}"`;
	const head = result.columns.map((c) => esc(tv(c.label))).join(",");
	const body = result.rows.map((r) => result.columns.map((c) => esc(cell(c, r[c.fieldname]))).join(","));
	return "﻿" + [head, ...body].join("\r\n");
}

export function downloadCsv(result: TabularResult) {
	const url = URL.createObjectURL(new Blob([toCsv(result)], { type: "text/csv;charset=utf-8" }));
	const a = document.createElement("a");
	a.href = url;
	a.download = `${result.key}.csv`;
	a.click();
	URL.revokeObjectURL(url);
}

export function ReportTable({ result }: { result: TabularResult }) {
	return (
		<DataTable
			rows={result.rows}
			rowKey={(_, i) => String(i)}
			columns={result.columns.map((c) => ({
				key: c.fieldname,
				header: tv(c.label),
				numeric: ["Float", "Int", "Currency", "Percent"].includes(c.fieldtype),
				render: (r: Record<string, unknown>) =>
					c.fieldtype === "Date" && r[c.fieldname] ? (
						<DateText value={String(r[c.fieldname])} />
					) : (
						<span dir="auto">{cell(c, r[c.fieldname])}</span>
					),
			}))}
		/>
	);
}
