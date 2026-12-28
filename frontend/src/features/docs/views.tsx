import { RowImage } from "@/components/RowImage";
import { DateText } from "@/components/DateText";
import { useQuery } from "@tanstack/react-query";
import { ChevronDown, Columns3, LayoutGrid, List, Table2 } from "lucide-react";
import * as React from "react";
import { Link } from "react-router-dom";
import { DataTable, type Column } from "@/components/DataTable";
import { LoadingRows } from "@/components/states";
import { StatusBadge } from "@/components/status";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/layout";
import { t, tv } from "@/i18n";
import { formatAmount } from "@/lib/format";
import { cn } from "@/lib/utils";
import { docKeys, docsApi, type DocRow } from "./api";

export type ViewMode = "list" | "cards" | "table" | "board";
const MODES: { key: ViewMode; label: string; icon: React.ReactNode }[] = [
	{ key: "list", label: "List", icon: <List /> },
	{ key: "cards", label: "Cards", icon: <LayoutGrid /> },
	{ key: "table", label: "Table", icon: <Table2 /> },
	{ key: "board", label: "Board", icon: <Columns3 /> },
];

function storageKey(kind: string) {
	return `pm.view.${kind}`;
}

/** The chosen view per kind: the URL wins, then what this browser last used, then the list. */
export function useViewMode(kind: string, fromUrl: string): [ViewMode, (m: ViewMode) => void] {
	const valid = (v: string | null | undefined): v is ViewMode => v === "list" || v === "cards" || v === "table" || v === "board";
	const [stored, setStored] = React.useState<ViewMode>(() => {
		try {
			const v = localStorage.getItem(storageKey(kind));
			return valid(v) ? v : "list";
		} catch {
			return "list";
		}
	});
	const mode = valid(fromUrl) ? fromUrl : stored;
	const set = (m: ViewMode) => {
		setStored(m);
		try {
			localStorage.setItem(storageKey(kind), m);
		} catch {
			/* private mode: the choice just is not remembered */
		}
	};
	return [mode, set];
}

export function ViewSwitcher({ value, onChange }: { value: ViewMode; onChange: (m: ViewMode) => void }) {
	return (
		<div role="group" aria-label={t("View")} className="inline-flex rounded-[10px] border border-border bg-surface p-0.5">
			{MODES.map((m) => (
				<Button
					key={m.key}
					variant={value === m.key ? "secondary" : "ghost"}
					size="sm"
					className="h-8 gap-1.5 px-2.5"
					aria-pressed={value === m.key}
					title={tv(m.label)}
					onClick={() => onChange(m.key)}
				>
					{m.icon}
					<span className="hidden sm:inline">{tv(m.label)}</span>
				</Button>
			))}
		</div>
	);
}

/** Key fields and the linked records of one document, fetched when opened (the same data as its page). */
export function RelatedPanel({ kind, name }: { kind: string; name: string }) {
	const query = useQuery({ queryKey: docKeys.detail(kind, name), queryFn: () => docsApi.get(kind, name), staleTime: 30_000 });
	if (query.isLoading) return <LoadingRows rows={2} className="py-2" />;
	const d = query.data;
	if (!d) return <p className="py-2 text-sm text-muted-foreground">{t("Could not load the details.")}</p>;
	const fields = d.fields.filter((f) => f.value != null && f.value !== "" && f.type !== "Table").slice(0, 8);
	return (
		<div className="space-y-3 py-3 text-sm">
			{fields.length > 0 && (
				<dl className="grid gap-x-6 gap-y-1.5 sm:grid-cols-2">
					{fields.map((f, i) => (
						<div key={i} className="flex justify-between gap-3">
							<dt className="text-muted-foreground">{tv(f.label)}</dt>
							<dd className="min-w-0 truncate font-medium" dir="auto">
								{f.to ? (
									<Link to={f.to} className="hover:text-primary">
										{String(f.value)}
									</Link>
								) : typeof f.value === "number" && /Currency|Float|Percent/.test(f.type) ? (
									formatAmount(f.value, d.currency)
								) : (
									String(f.value)
								)}
							</dd>
						</div>
					))}
				</dl>
			)}
			{d.related.length === 0 ? (
				<p className="text-muted-foreground">{t("No linked records.")}</p>
			) : (
				d.related.map((rel) => (
					<div key={rel.kind + rel.link_field}>
						<div className="mb-1 flex items-center justify-between">
							<span className="text-label font-bold">
								{tv(rel.title)} <span className="tabular text-meta font-normal text-muted-foreground">({rel.total})</span>
							</span>
							{rel.total > rel.rows.length && (
								<Link className="text-meta font-semibold text-primary" to={`/${rel.kind}?scope=all&lf=${encodeURIComponent(rel.link_field)}&lv=${encodeURIComponent(name)}`}>
									{t("View all")}
								</Link>
							)}
						</div>
						<ul className="space-y-0.5">
							{rel.rows.slice(0, 4).map((r) => (
								<li key={r.name} className="flex items-center justify-between gap-3 rounded-md px-2 py-1 hover:bg-muted">
									<Link to={`/${rel.kind}/${encodeURIComponent(r.name)}`} className="min-w-0 truncate hover:text-primary" dir="auto">
										{tv(r.title)}
									</Link>
									<span className="flex shrink-0 items-center gap-2">
										{r.amount != null && <span className="tabular text-xs">{formatAmount(r.amount, r.currency)}</span>}
										<StatusBadge status={r.status} />
									</span>
								</li>
							))}
						</ul>
					</div>
				))
			)}
		</div>
	);
}

function ExpandButton({ open, onClick }: { open: boolean; onClick: () => void }) {
	return (
		<Button variant="ghost" size="sm" className="h-7 px-2 text-meta" aria-expanded={open} onClick={onClick}>
			{t("Related")}
			<ChevronDown className={cn("transition-transform", open && "rotate-180")} />
		</Button>
	);
}

function CardItem({ kind, row, extraLabel }: { kind: string; row: DocRow; extraLabel?: string | null }) {
	const [open, setOpen] = React.useState(false);
	return (
		<Card className={cn("flex flex-col p-4", open && "sm:col-span-2")}>
			<div className="flex items-start justify-between gap-2">
				<RowImage src={row.image} />
				<Link to={`/${kind}/${encodeURIComponent(row.name)}`} className="min-w-0 flex-1 font-bold leading-snug hover:text-primary" dir="auto">
					{tv(row.title)}
				</Link>
				<StatusBadge status={row.status} />
			</div>
			<div className="tabular mt-1 text-meta text-muted-foreground">
				{row.name !== row.title && row.name}
				{row.date ? <>{row.name !== row.title && " · "}<DateText value={row.date} /></> : null}
			</div>
			{row.meta.length > 0 && (
				<ul className="mt-2 space-y-0.5 text-xs text-muted-foreground">
					{row.meta.slice(0, 4).map((m, i) => (
						<li key={i} className="truncate" dir="auto">
							{tv(m)}
						</li>
					))}
				</ul>
			)}
			<div className="mt-auto flex items-end justify-between gap-2 pt-3">
				{row.amount != null ? (
					<div className="tabular">
						<div className="text-base font-bold">{formatAmount(row.amount, row.currency)}</div>
						{row.extra_amount ? (
							<div className="text-meta text-warning">
								{tv(extraLabel ?? "Outstanding")}: {formatAmount(row.extra_amount, row.currency)}
							</div>
						) : null}
					</div>
				) : (
					<span />
				)}
				<ExpandButton open={open} onClick={() => setOpen((v) => !v)} />
			</div>
			{open && (
				<div className="mt-2 border-t border-border/70">
					<RelatedPanel kind={kind} name={row.name} />
				</div>
			)}
		</Card>
	);
}

export function DocCards({ kind, rows, extraLabel }: { kind: string; rows: DocRow[]; extraLabel?: string | null }) {
	return (
		<div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
			{rows.map((r) => (
				<CardItem key={r.name} kind={kind} row={r} extraLabel={extraLabel} />
			))}
		</div>
	);
}

export function DocTableView({ kind, rows, extraLabel }: { kind: string; rows: DocRow[]; extraLabel?: string | null }) {
	const [open, setOpen] = React.useState<string | null>(null);
	const columns: Column<DocRow>[] = [
		{
			key: "title",
			header: t("Title"),
			render: (r) => (
				<span className="inline-flex items-center gap-2">
					<RowImage src={r.image} />
					<Link to={`/${kind}/${encodeURIComponent(r.name)}`} className="font-semibold hover:text-primary" dir="auto">
						{tv(r.title)}
					</Link>
				</span>
			),
		},
		{ key: "name", header: t("ID"), render: (r) => <span className="tabular text-muted-foreground">{r.name}</span> },
		{ key: "status", header: t("Status"), render: (r) => <StatusBadge status={r.status} /> },
		{ key: "date", header: t("Date"), render: (r) => <DateText value={r.date} /> },
		{
			key: "meta",
			header: t("Details"),
			className: "max-w-[22rem] truncate",
			render: (r) => (
				<span className="text-muted-foreground" dir="auto">
					{r.meta.map((m) => tv(m)).join(" · ") || "—"}
				</span>
			),
		},
		{ key: "amount", header: t("Amount"), numeric: true, render: (r) => (r.amount != null ? formatAmount(r.amount, r.currency) : "—") },
		{
			key: "extra",
			header: tv(extraLabel ?? "Outstanding"),
			numeric: true,
			render: (r) => (r.extra_amount ? <span className="text-warning">{formatAmount(r.extra_amount, r.currency)}</span> : "—"),
		},
		{ key: "rel", header: "", render: (r) => <ExpandButton open={open === r.name} onClick={() => setOpen(open === r.name ? null : r.name)} /> },
	];
	const openRow = rows.find((r) => r.name === open);
	return (
		<>
			<DataTable columns={columns} rows={rows} rowKey={(r) => r.name} />
			{openRow && (
				<div className="border-t border-border bg-surface-2 px-4">
					<div className="pt-2 text-label font-bold" dir="auto">
						{openRow.title}
					</div>
					<RelatedPanel kind={kind} name={openRow.name} />
				</div>
			)}
		</>
	);
}

/** Documents grouped in columns by status. */
export function DocBoard({ kind, rows, extraLabel }: { kind: string; rows: DocRow[]; extraLabel?: string | null }) {
	const groups = React.useMemo(() => {
		const map = new Map<string, DocRow[]>();
		for (const r of rows) {
			const key = r.status || "—";
			map.set(key, [...(map.get(key) ?? []), r]);
		}
		return [...map.entries()];
	}, [rows]);
	return (
		<div className="flex gap-3 overflow-x-auto pb-2">
			{groups.map(([status, list]) => (
				<section key={status} className="w-72 shrink-0 rounded-xl bg-muted/60 p-2" aria-label={tv(status)}>
					<h3 className="mb-2 flex items-center justify-between px-1 text-label font-bold">
						<StatusBadge status={status} />
						<span className="tabular text-meta text-muted-foreground">{list.length}</span>
					</h3>
					<div className="space-y-2">
						{list.map((r) => (
							<CardItem key={r.name} kind={kind} row={r} extraLabel={extraLabel} />
						))}
					</div>
				</section>
			))}
		</div>
	);
}
