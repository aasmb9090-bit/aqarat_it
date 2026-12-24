import { Compass, Keyboard, Play } from "lucide-react";
import { Link } from "react-router-dom";
import { PageHeader } from "@/components/common";
import { StatusBadge } from "@/components/status";
import { Button } from "@/components/ui/button";
import { Card, CardBody, CardHeader } from "@/components/ui/layout";
import { t } from "@/i18n";
import { useGuide } from "./GuideProvider";

const LEGEND: { title: string; statuses: string[] }[] = [
	{ title: "Tickets", statuses: ["Open", "In Progress", "Waiting for User", "Resolved", "Closed"] },
	{ title: "Requests", statuses: ["Pending", "Approved", "Rejected", "Fulfilled"] },
	{ title: "Devices", statuses: ["In Stock", "Assigned", "In Repair", "Retired"] },
	{ title: "Health and warranty", statuses: ["Good", "Needs Attention", "Faulty", "Expiring Soon", "Expired"] },
];

/** Interactive lessons: every card starts a tour that opens the real screens and highlights what to use. */
export function GuidePage() {
	const { tours, start } = useGuide();
	return (
		<>
			<PageHeader title={t("Guide")} subtitle={t("Learn the help desk step by step, on the real screens")} />
			<section className="mb-6 flex flex-wrap items-center justify-between gap-5 overflow-hidden rounded-[var(--radius)] border border-border bg-gradient-to-br from-primary-soft via-surface to-accent-soft p-6">
				<div className="flex min-w-0 items-center gap-4">
					<span className="guide-float grid size-14 shrink-0 place-items-center rounded-2xl bg-primary text-primary-foreground shadow-raised">
						<Compass className="size-8" />
					</span>
					<div>
						<h2 className="text-xl font-extrabold">{t("New here? Take the tour")}</h2>
						<p className="text-sm text-muted-foreground">{t("A minute to see where everything is. It highlights the screen as it explains.")}</p>
					</div>
				</div>
				<Button size="lg" onClick={() => start("welcome")}>
					<Play />
					{t("Start the tour")}
				</Button>
			</section>
			<h2 className="mb-3 text-xl font-extrabold">{t("Lessons for you")}</h2>
			<div className="mb-8 grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
				{tours
					.filter((x) => x.id !== "welcome")
					.map((tour, i) => (
						<Card key={tour.id} className="guide-rise transition hover:-translate-y-0.5 hover:shadow-raised" style={{ animationDelay: `${i * 60}ms` }}>
							<CardBody className="flex h-full flex-col gap-3">
								<span className="grid size-11 place-items-center rounded-xl bg-primary-soft text-primary">
									<tour.icon className="size-6" />
								</span>
								<div className="flex-1">
									<h3 className="font-extrabold">{t(tour.title)}</h3>
									<p className="mt-1 text-sm text-muted-foreground">{t(tour.description)}</p>
								</div>
								<div className="flex items-center justify-between">
									<span className="text-meta font-semibold text-muted-foreground">{t("{0} steps", tour.steps.length)}</span>
									<Button size="sm" variant="outline" onClick={() => start(tour.id)}>
										<Play />
										{t("Start")}
									</Button>
								</div>
							</CardBody>
						</Card>
					))}
			</div>
			<div className="grid gap-6 lg:grid-cols-2">
				<Card>
					<CardHeader title={t("What the colours mean")} />
					<CardBody className="space-y-3">
						{LEGEND.map((g) => (
							<div key={g.title}>
								<div className="mb-1.5 text-meta font-bold uppercase tracking-wide text-muted-foreground">{t(g.title)}</div>
								<div className="flex flex-wrap gap-2">
									{g.statuses.map((s) => (
										<StatusBadge key={s} status={s} />
									))}
								</div>
							</div>
						))}
					</CardBody>
				</Card>
				<Card>
					<CardHeader title={t("Tips")} icon={<Keyboard />} />
					<CardBody className="space-y-2 text-sm">
						<p>{t("During a tour use the arrow keys to move and Esc to leave.")}</p>
						<p>{t("Press the language button at the top to switch between Arabic and English.")}</p>
						<p>{t("Search at the top finds tickets, devices, vendors and contracts from any screen.")}</p>
						<p>
							{t("Still stuck?")}{" "}
							<Link to="/contact" className="font-bold text-primary hover:underline">
								{t("Contact IT")}
							</Link>
						</p>
					</CardBody>
				</Card>
			</div>
		</>
	);
}
