import { DateText } from "@/components/DateText";
import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { Plus } from "lucide-react";
import { Link, useParams } from "react-router-dom";
import { useBoot } from "@/app/boot";
import { PageHeader, Pager, SearchInput } from "@/components/common";
import { ScopeChips, type Scope } from "@/components/ScopeChips";
import { EmptyState, ErrorState, LoadingRows } from "@/components/states";
import { StatusBadge } from "@/components/status";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/layout";
import { t, tv } from "@/i18n";
import type { DocKind } from "@/lib/api/types";
import { formatAmount } from "@/lib/format";
import { RowImage } from "@/components/RowImage";
import { useUrlState } from "@/lib/hooks";
import { docKeys, docsApi, type DocRow } from "./api";
import { DocBoard, DocCards, DocTableView, ViewSwitcher, useViewMode } from "./views";

const PAGE = 20;

/** One document in a list (also used on the dashboard and in "related" blocks). */
export function DocRowView({ kind, row, extraLabel }: { kind: string; row: DocRow; extraLabel?: string | null }) {
	return (
		<div className="flex flex-wrap items-center justify-between gap-3 py-3.5">
			<RowImage src={row.image} />
			<div className="min-w-0 flex-1 space-y-1">
				<div className="flex flex-wrap items-center gap-2">
					<Link to={`/${kind}/${encodeURIComponent(row.name)}`} className="font-bold leading-snug hover:text-primary" dir="auto">
						{tv(row.title)}
					</Link>
					<StatusBadge status={row.status} />
				</div>
				<div className="flex flex-wrap items-center gap-x-3 gap-y-0.5 text-xs text-muted-foreground">
					{row.name !== row.title && <span className="tabular font-medium text-foreground/70">{row.name}</span>}
					{row.date ? <DateText value={row.date} /> : null}
					{row.meta.map((m, i) => (
						<span key={i} dir="auto">
							{tv(m)}
						</span>
					))}
				</div>
			</div>
			{row.amount != null && (
				<div className="tabular text-end">
					<div className="text-sm font-bold">{formatAmount(row.amount, row.currency)}</div>
					{row.extra_amount ? (
						<div className="text-xs text-warning">
							{tv(extraLabel ?? "Outstanding")}: {formatAmount(row.extra_amount, row.currency)}
						</div>
					) : null}
				</div>
			)}
		</div>
	);
}

export function DocListPage() {
	const { kind = "" } = useParams();
	const { boot } = useBoot();
	const cfg = boot.kinds.find((k) => k.kind === kind);
	if (!cfg) return <EmptyState className="mt-16" title={t("Page not found")} hint={t("The page you are looking for does not exist or was moved.")} />;
	return <DocList key={kind} cfg={cfg} />;
}

function DocList({ cfg }: { cfg: DocKind }) {
	const first = cfg.scopes[0]?.key ?? "all";
	const [s, update] = useUrlState({ scope: first, search: "", page: "0", lf: "", lv: "", view: "" });
	const [view, setView] = useViewMode(cfg.kind, s.view);
	const page = Number(s.page) || 0;
	// lf / lv: show only the documents linked to one record (the "View all" of a related block).
	const linked = s.lf && s.lv ? { [s.lf]: s.lv } : undefined;
	const filters = { kind: cfg.kind, scope: s.scope, search: s.search, start: page * PAGE, page_length: PAGE, filters: linked };
	const query = useQuery({
		queryKey: docKeys.list(filters),
		queryFn: () => docsApi.list(filters),
		placeholderData: keepPreviousData,
	});
	const counts = useQuery({ queryKey: docKeys.counts(cfg.kind), queryFn: () => docsApi.counts(cfg.kind) });
	const scopes: Scope[] = cfg.scopes.map((sc) => ({ key: sc.key, label: tv(sc.label), count: counts.data?.[sc.key] }));
	return (
		<>
			<PageHeader
				title={tv(cfg.title)}
				actions={
					cfg.can_create ? (
						<Button asChild>
							<Link to={`/${cfg.kind}/new${linked ? `?prefill=${encodeURIComponent(JSON.stringify(linked))}` : ""}`}>
								<Plus />
								{t("New {0}", tv(cfg.singular))}
							</Link>
						</Button>
					) : undefined
				}
			/>
			{linked && (
				<div className="mb-3 flex items-center gap-2 text-sm">
					<span className="rounded-full bg-primary-soft px-3 py-1 font-semibold text-primary" dir="auto">
						{s.lv}
					</span>
					<Button variant="ghost" size="sm" onClick={() => update({ lf: "", lv: "" })}>
						{t("Clear filter")}
					</Button>
				</div>
			)}
			<div data-tour="scopes">
				<ScopeChips scopes={scopes} value={s.scope} onChange={(scope) => update({ scope })} />
			</div>
			<div className="mb-4 flex flex-wrap items-center gap-2" data-tour="list-tools">
				<SearchInput value={s.search} onChange={(search) => update({ search })} placeholder={tv(cfg.search_hint ?? "Search")} className="min-w-0 flex-1" />
				<ViewSwitcher value={view} onChange={(m) => { setView(m); update({ view: "" }, { resetPage: false }); }} />
			</div>
			<Card data-tour="list" className={view === "list" || view === "table" ? "px-4" : "border-0 bg-transparent p-0 shadow-none"}>
				{query.isLoading ? (
					<LoadingRows rows={5} className="py-4" />
				) : query.error ? (
					<ErrorState error={query.error} onRetry={() => void query.refetch()} />
				) : !query.data?.rows.length ? (
					<EmptyState title={t("Nothing here")} />
				) : view === "cards" ? (
					<DocCards kind={cfg.kind} rows={query.data.rows} extraLabel={cfg.extra_label} />
				) : view === "table" ? (
					<DocTableView kind={cfg.kind} rows={query.data.rows} extraLabel={cfg.extra_label} />
				) : view === "board" ? (
					<DocBoard kind={cfg.kind} rows={query.data.rows} extraLabel={cfg.extra_label} />
				) : (
					<div className="divide-y divide-border">
						{query.data.rows.map((r) => (
							<DocRowView key={r.name} kind={cfg.kind} row={r} extraLabel={cfg.extra_label} />
						))}
					</div>
				)}
			</Card>
			<Pager page={page} onPage={(p) => update({ page: String(p) }, { resetPage: false })} data={query.data} />
		</>
	);
}
