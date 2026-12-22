import { useQuery } from "@tanstack/react-query";
import { FlaskConical, Loader2, Trash2 } from "lucide-react";
import * as React from "react";
import { ConfirmDialog } from "@/components/ConfirmDialog";
import { Button } from "@/components/ui/button";
import { Card, CardBody } from "@/components/ui/layout";
import { t } from "@/i18n";
import { call } from "@/lib/api/client";
import { useApiMutation } from "@/lib/api/hooks";
import { formatNumber } from "@/lib/format";

interface DemoStatus {
	can_manage: boolean;
	loaded: boolean;
	state: "idle" | "loading" | "removing";
	message?: string;
	total: number;
	counts: Record<string, number>;
}

const KEY = ["demo", "status"] as const;

/** Managers: load sample data (cases, hearings, lands, disputes, documents ...) or remove everything the sample added. */
export function DemoDataCard() {
	const query = useQuery({
		queryKey: KEY,
		queryFn: () => call<DemoStatus>("demo.status"),
		// Poll while a background job runs.
		refetchInterval: (q) => (q.state.data && q.state.data.state !== "idle" ? 3000 : false),
	});
	const [confirm, setConfirm] = React.useState(false);
	const data = query.data;
	const wasBusy = React.useRef(false);
	const busy = data?.state !== undefined && data.state !== "idle";
	const load = useApiMutation(() => call("demo.load"), { invalidate: [KEY] });
	const remove = useApiMutation(() => call("demo.remove"), { invalidate: [KEY], onSuccess: () => setConfirm(false) });
	// When a job finishes, every screen's numbers changed.
	const { refetch } = query;
	React.useEffect(() => {
		if (wasBusy.current && !busy) {
			void refetch();
			window.location.reload();
		}
		wasBusy.current = busy;
	}, [busy, refetch]);

	if (!data?.can_manage) return null;
	const counts = Object.entries(data.counts).filter(([dt]) => !dt.includes("Version") && !dt.includes("Link") && !dt.includes("Folder"));
	return (
		<Card className="mb-6 border-dashed">
			<CardBody className="flex flex-wrap items-center gap-4">
				<span className="flex size-10 shrink-0 items-center justify-center rounded-xl bg-accent-soft text-accent" aria-hidden>
					<FlaskConical className="size-5" />
				</span>
				<div className="min-w-0 flex-1">
					<h2 className="text-title font-bold">{t("Demo data")}</h2>
					<p className="text-xs text-muted-foreground">
						{busy
							? data.state === "loading"
								? t("Loading the demo data... this takes a few minutes. {0}", data.message ?? "")
								: t("Removing the demo data... {0}", data.message ?? "")
							: data.loaded
								? t("Sample data is loaded ({0} records). Remove it before entering real data.", formatNumber(data.total))
								: t("Load sample cases, hearings, lands, land disputes with map locations and documents to explore every feature.")}
					</p>
					{data.loaded && !busy && counts.length > 0 && (
						<p className="mt-1 flex flex-wrap gap-x-3 text-meta text-muted-foreground">
							{counts.map(([dt, n]) => (
								<span key={dt}>
									{t(dt)}: <span className="tabular font-semibold">{formatNumber(n)}</span>
								</span>
							))}
						</p>
					)}
				</div>
				{busy ? (
					<Loader2 className="size-5 animate-spin text-primary" aria-label={t("Loading...")} />
				) : data.loaded ? (
					<Button variant="outline" className="text-danger" onClick={() => setConfirm(true)}>
						<Trash2 />
						{t("Remove demo data")}
					</Button>
				) : (
					<Button onClick={() => load.mutate(undefined)} disabled={load.isPending}>
						<FlaskConical />
						{t("Load demo data")}
					</Button>
				)}
			</CardBody>
			<ConfirmDialog
				open={confirm}
				onOpenChange={setConfirm}
				title={t("Remove demo data?")}
				message={t("Only the records created by the demo data are deleted (with their files). Your own records are not touched.")}
				confirmLabel={t("Remove")}
				destructive
				pending={remove.isPending}
				onConfirm={() => remove.mutate(undefined)}
			/>
		</Card>
	);
}

