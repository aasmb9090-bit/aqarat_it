import { useQuery } from "@tanstack/react-query";
import { ArrowRight, CircleHelp, Compass, FilePlus2, Headset, Laptop, Lock, ListChecks } from "lucide-react";
import { Link } from "react-router-dom";
import logo from "@/assets/brand/aqarat/mark.png";
import { useBoot } from "@/app/boot";
import { BarsChart, DonutChart } from "@/components/charts";
import { StatTile } from "@/components/common";
import { EmptyState, QueryView } from "@/components/states";
import { Button } from "@/components/ui/button";
import { Card, CardBody, CardHeader, Skeleton } from "@/components/ui/layout";
import { DemoDataCard } from "@/features/demo/DemoDataCard";
import { DocRowView } from "@/features/docs/DocListPage";
import { t, tv } from "@/i18n";
import { iconFor } from "@/lib/icons";
import { useGuide } from "@/features/guide/GuideProvider";
import { portalApi, portalKeys } from "@/features/portal/api";
import { dashboardApi, dashboardKeys, type Dashboard } from "./api";

function longDate(iso: string) {
	const [y, m, d] = iso.split("-").map(Number) as [number, number, number];
	return new Intl.DateTimeFormat(document.documentElement.lang === "ar" ? "ar-u-ca-gregory-nu-latn" : "en-GB", {
		weekday: "long",
		day: "numeric",
		month: "long",
		year: "numeric",
	}).format(new Date(y, m - 1, d));
}

const QUICK_LINKS = [
	{ to: "/tickets/new", label: "Submit a Ticket", icon: FilePlus2 },
	{ to: "/tickets?scope=mine", label: "My Tickets", icon: ListChecks },
	{ to: "/hardware-requests/new", label: "Hardware Request", icon: Laptop },
	{ to: "/access-requests/new", label: "Access Request", icon: Lock },
	{ to: "/help", label: "FAQ", icon: CircleHelp },
	{ to: "/contact", label: "Contact IT", icon: Headset },
];

export function DashboardPage() {
	const { boot } = useBoot();
	const guide = useGuide();
	const query = useQuery({ queryKey: dashboardKeys.main, queryFn: dashboardApi.get });
	const notice = useQuery({ queryKey: portalKeys.contact, queryFn: portalApi.contact });
	const firstName = boot.user.full_name.split(" ")[0];
	const ar = document.documentElement.lang === "ar";
	const noticeText =
		(ar ? notice.data?.notice.ar : notice.data?.notice.en) ||
		t("Describe the issue and attach a screenshot if it helps. Never include your password.");
	return (
		<>
			<section
				data-tour="home-hero"
				className="mb-6 overflow-hidden rounded-[var(--radius)] border border-border bg-gradient-to-br from-primary-soft via-surface to-accent-soft p-6 sm:p-8"
			>
				<div className="flex items-center justify-between gap-6">
					<div className="min-w-0 space-y-3">
						<p className="text-label font-semibold text-muted-foreground">
							{t("Welcome, {0}", firstName)} · {longDate(boot.today)}
						</p>
						<h1 className="text-3xl font-extrabold tracking-tight text-primary sm:text-4xl">
							{t("IT Help Desk")}
						</h1>
						<p className="max-w-xl text-base text-foreground/80">
							{t("Submit a support request, track your tickets, or find answers to common IT questions.")}
						</p>
						<div className="flex flex-wrap gap-2">
							<Button asChild size="lg" data-tour="home-submit">
								<Link to="/tickets/new">
									{t("Submit a Ticket")}
									<ArrowRight className="rtl:rotate-180" />
								</Link>
							</Button>
							<Button size="lg" variant="outline" onClick={() => guide.start("welcome")}>
								<Compass />
								{t("Take the tour")}
							</Button>
						</div>
					</div>
					<img src={logo} alt="" className="hidden size-36 shrink-0 select-none sm:block" draggable={false} />
				</div>
			</section>
			<h2 className="mb-3 text-xl font-extrabold">{t("Quick Links")}</h2>
			<section
				data-tour="quick-links"
				className="mb-6 grid grid-cols-2 gap-3 lg:grid-cols-3"
				aria-label={t("Quick Links")}
			>
				{QUICK_LINKS.map((q) => (
					<Link
						key={q.to}
						to={q.to}
						className="group flex flex-col items-center gap-3 rounded-[var(--radius)] border border-border bg-surface px-4 py-6 text-center shadow-card transition hover:-translate-y-0.5 hover:border-primary/40 hover:shadow-raised focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
					>
						<q.icon className="size-9 text-accent" strokeWidth={1.5} />
						<span className="font-bold text-accent-foreground">{t(q.label)}</span>
					</Link>
				))}
			</section>
			<section
				data-tour="home-notice"
				className="mb-8 flex items-start gap-3 rounded-[var(--radius)] border border-border bg-accent-soft/70 p-4"
			>
				<span className="grid size-9 shrink-0 place-items-center rounded-full bg-accent/15 font-serif text-lg font-bold italic text-accent">
					i
				</span>
				<div>
					<div className="font-bold">{t("Before You Submit")}</div>
					<p className="text-label text-foreground/80" dir="auto">
						{noticeText}
					</p>
				</div>
			</section>
			<DemoDataCard />
			<QueryView query={query} loading={<DashboardSkeleton />}>
				{(data) => <DashboardBody data={data} />}
			</QueryView>
		</>
	);
}

function DashboardSkeleton() {
	return (
		<div className="space-y-6">
			<div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
				{Array.from({ length: 8 }, (_, i) => (
					<Skeleton key={i} className="h-28" />
				))}
			</div>
			<Skeleton className="h-80" />
		</div>
	);
}

function DashboardBody({ data }: { data: Dashboard }) {
	const { boot } = useBoot();
	const kindTitle = (kind: string) => boot.kinds.find((k) => k.kind === kind)?.title;
	return (
		<div className="space-y-6">
			<section className="grid grid-cols-2 gap-2.5 sm:gap-4 lg:grid-cols-4" aria-label={t("Summary")}>
				{data.tiles.map((tile) => {
					const Icon = iconFor(tile.icon);
					return (
						<StatTile
							key={tile.key}
							icon={<Icon />}
							label={tv(tile.label)}
							value={tile.value ?? 0}
							display={tile.value == null ? "—" : undefined}
							money={tile.money ? (boot.defaults.currency ?? "") : undefined}
							tone={tile.tone}
							to={tile.to ?? undefined}
						/>
					);
				})}
			</section>
			{data.charts.length > 0 && (
				<div className="grid gap-6 lg:grid-cols-3 [&>*]:min-w-0">
					{data.charts.map((chart) => (
						<Card key={chart.key} className={chart.type === "bars" ? "lg:col-span-2" : undefined}>
							<CardHeader title={tv(chart.title)} />
							<CardBody>
								{chart.type === "bars" ? (
									<BarsChart
										categories={chart.categories ?? []}
										series={chart.series ?? []}
										currency={chart.money ? (boot.defaults.currency ?? undefined) : undefined}
									/>
								) : (
									<DonutChart data={chart.data ?? []} />
								)}
							</CardBody>
						</Card>
					))}
				</div>
			)}
			<div className="grid gap-6 lg:grid-cols-2 [&>*]:min-w-0">
				{data.recent.map((block) => (
					<Card key={block.kind}>
						<CardHeader
							title={tv(block.title)}
							action={
								<Button asChild variant="ghost" size="sm" className="text-primary hover:text-primary">
									<Link to={`/${block.kind}`}>{t("View all")}</Link>
								</Button>
							}
						/>
						<CardBody className="py-0">
							{block.rows.length === 0 ? (
								<EmptyState
									title={t("Nothing here")}
									hint={kindTitle(block.kind) ? tv(kindTitle(block.kind) as string) : undefined}
								/>
							) : (
								<div className="divide-y divide-border/70">
									{block.rows.map((r) => (
										<DocRowView key={r.name} kind={block.kind} row={r} />
									))}
								</div>
							)}
						</CardBody>
					</Card>
				))}
			</div>
		</div>
	);
}
