import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { Download, Plus, X } from "lucide-react";
import * as React from "react";
import { useParams } from "react-router-dom";
import { DeskLink } from "@/components/DeskLink";
import { Field } from "@/components/fields";
import { PageHeader } from "@/components/common";
import { EmptyState, ErrorState, LoadingRows } from "@/components/states";
import { Button } from "@/components/ui/button";
import { Card, CardBody } from "@/components/ui/layout";
import { t, tv } from "@/i18n";
import { FieldInput } from "@/features/docs/FormInputs";
import { customReportKeys, customReportsApi } from "./custom-api";
import { downloadCsv, ReportTable } from "./table";

interface FilterRow {
	id: number;
	key: string;
	value: string;
}

const inputClass = "h-10 rounded-lg border border-border bg-surface px-3 text-sm";

/** Runs a report with ERPNext's own engine; filters are free key/value pairs (company and dates are pre-filled). */
export function CustomReportView() {
	const { name = "" } = useParams();
	const defaults = useQuery({ queryKey: customReportKeys.list(""), queryFn: () => customReportsApi.list("") });
	const [rows, setRows] = React.useState<FilterRow[] | null>(null);
	const [applied, setApplied] = React.useState<Record<string, string> | null>(null);
	const nextId = React.useRef(1);

	const defs = defaults.data?.reports.find((r) => r.name === name)?.filters ?? [];
	const [typed, setTyped] = React.useState<Record<string, string>>({});

	React.useEffect(() => {
		if (!defaults.data || rows) return;
		if (defs.length > 0) {
			// A report this app describes: typed filters with their defaults.
			const initial = Object.fromEntries(defs.map((d) => [d.fieldname, d.default ?? ""]));
			setTyped(initial);
			setRows([]);
			setApplied(Object.fromEntries(Object.entries(initial).filter(([, v]) => v !== "")));
			return;
		}
		const initial = Object.entries(defaults.data.defaults).map(([key, value]) => ({
			id: nextId.current++,
			key,
			value,
		}));
		setRows(initial);
		setApplied(Object.fromEntries(initial.map((r) => [r.key, r.value])));
	}, [defaults.data, rows, defs]);

	const query = useQuery({
		queryKey: customReportKeys.run(name, applied ?? {}),
		queryFn: () => customReportsApi.run(name, applied ?? {}),
		enabled: applied !== null,
		placeholderData: keepPreviousData,
		retry: false,
	});
	const data = query.data;

	const patch = (id: number, change: Partial<FilterRow>) =>
		setRows((list) => (list ?? []).map((r) => (r.id === id ? { ...r, ...change } : r)));
	const run = () =>
		setApplied(
			defs.length > 0
				? Object.fromEntries(Object.entries(typed).filter(([, v]) => v !== ""))
				: Object.fromEntries(
						(rows ?? [])
							.filter((r) => r.key.trim() && r.value.trim())
							.map((r) => [r.key.trim(), r.value.trim()]),
					),
		);

	return (
		<>
			<PageHeader
				back={{ to: "/reports", label: t("Reports") }}
				title={<span dir="auto">{tv(name)}</span>}
				actions={
					<>
						{data && data.rows.length > 0 && (
							<Button variant="outline" onClick={() => downloadCsv(data)}>
								<Download />
								{t("Export CSV")}
							</Button>
						)}
						{data && <DeskLink url={data.desk_url} />}
					</>
				}
			/>
			<Card className="mb-4">
				{defs.length > 0 ? (
					<CardBody className="space-y-3">
						<div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4 [&>*]:min-w-0">
							{defs.map((d) => (
								<Field key={d.fieldname} label={tv(d.label)} htmlFor={`rf-${d.fieldname}`}>
									<FieldInput
										id={`rf-${d.fieldname}`}
										field={{
											fieldname: d.fieldname,
											label: d.label,
											fieldtype: d.type,
											reqd: 0,
											read_only: 0,
											options: d.options,
										}}
										value={typed[d.fieldname]}
										onChange={(v) =>
											setTyped((cur) => ({
												...cur,
												[d.fieldname]: v === null || v === undefined ? "" : String(v),
											}))
										}
									/>
								</Field>
							))}
						</div>
						<Button size="sm" onClick={run}>
							{t("Run report")}
						</Button>
					</CardBody>
				) : (
					<CardBody className="space-y-2">
						{(rows ?? []).map((r) => (
							<div key={r.id} className="flex gap-2">
								<input
									className={`${inputClass} w-40 shrink-0`}
									aria-label={t("Filter")}
									placeholder={t("Filter")}
									value={r.key}
									onChange={(e) => patch(r.id, { key: e.target.value })}
									dir="ltr"
								/>
								<input
									className={`${inputClass} min-w-0 flex-1`}
									aria-label={t("Value")}
									placeholder={t("Value")}
									value={r.value}
									onChange={(e) => patch(r.id, { value: e.target.value })}
									dir="auto"
								/>
								<Button
									variant="ghost"
									size="icon"
									aria-label={t("Clear")}
									onClick={() => setRows((list) => (list ?? []).filter((x) => x.id !== r.id))}
								>
									<X />
								</Button>
							</div>
						))}
						<div className="flex flex-wrap gap-2 pt-1">
							<Button
								variant="outline"
								size="sm"
								onClick={() =>
									setRows((list) => [...(list ?? []), { id: nextId.current++, key: "", value: "" }])
								}
							>
								<Plus />
								{t("Add filter")}
							</Button>
							<Button size="sm" onClick={run}>
								{t("Run report")}
							</Button>
						</div>
						<p className="text-xs text-muted-foreground">
							{t("Use the same filter names as in ERPNext, for example company, from_date, to_date.")}
						</p>
					</CardBody>
				)}
			</Card>
			{data?.summary && data.summary.length > 0 && (
				<div className="mb-4 flex flex-wrap gap-3">
					{data.summary.map((s, i) => (
						<Card key={i}>
							<CardBody className="py-3">
								<div className="text-xs text-muted-foreground" dir="auto">
									{s.label}
								</div>
								<div className="tabular text-lg font-extrabold" dir="auto">
									{String(s.value ?? "—")}
								</div>
							</CardBody>
						</Card>
					))}
				</div>
			)}
			<Card>
				{query.isLoading || applied === null ? (
					<LoadingRows rows={6} className="p-4" />
				) : query.error ? (
					<ErrorState error={query.error} onRetry={() => void query.refetch()} />
				) : !data || data.rows.length === 0 ? (
					<EmptyState title={t("No data for these filters")} hint={data?.message ?? undefined} />
				) : (
					<>
						<ReportTable result={data} />
						{data.truncated && (
							<p className="px-4 py-3 text-xs text-muted-foreground">
								{t("Showing the first 2,000 rows. Export or narrow the filters.")}
							</p>
						)}
					</>
				)}
			</Card>
		</>
	);
}
