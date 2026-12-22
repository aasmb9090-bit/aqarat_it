import { useQuery } from "@tanstack/react-query";
import { Database, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge, Card, CardBody, CardHeader } from "@/components/ui/layout";
import { t, tv } from "@/i18n";
import { useApiMutation } from "@/lib/api/hooks";
import { formatNumber } from "@/lib/format";
import { exchangeApi, exchangeKeys, exchangeUrls } from "./api";

/** The reference data a new site starts from. Loading adds what is missing and never changes existing records. */
export function BaseDataTab() {
	const query = useQuery({ queryKey: exchangeKeys.base, queryFn: exchangeApi.baseData });
	const load = useApiMutation(exchangeApi.loadBaseData, {
		invalidate: [exchangeKeys.base, exchangeKeys.catalog],
		success: (r) => t("Base data loaded: {0} records created", formatNumber(Object.values(r.created).reduce((a, b) => a + b, 0))),
	});
	const rows = query.data ?? [];
	const missing = rows.reduce((a, r) => a + Math.max(r.total - r.present, 0), 0);
	return (
		<Card>
			<CardHeader title={t("Base data")} />
			<CardBody className="space-y-4">
				<p className="text-sm text-muted-foreground">
					{t("Court types, the main courts of the Kingdom, issuing authorities and petition types. Loading adds only what is missing; nothing is changed or deleted. Export these types afterwards to get a ready-made import file to extend.")}
				</p>
				<ul className="divide-y divide-border/70 rounded-lg border border-border">
					{rows.map((r) => (
						<li key={r.doctype} className="flex items-center justify-between gap-3 px-3 py-2.5 text-sm">
							<span className="font-semibold">{tv(r.doctype)}</span>
							<span className="flex items-center gap-2">
								<span className="text-xs text-muted-foreground tabular">{t("{0} of {1} present", formatNumber(r.present), formatNumber(r.total))}</span>
								{r.present >= r.total ? <Badge tone="success">{t("Complete")}</Badge> : <Badge tone="warning">{t("Missing {0}", formatNumber(r.total - r.present))}</Badge>}
							</span>
						</li>
					))}
				</ul>
				<div className="flex flex-wrap gap-2">
					<Button onClick={() => load.mutate(undefined)} disabled={load.isPending || missing === 0}>
						{load.isPending ? <Loader2 className="animate-spin" /> : <Database />}
						{t("Load the base data")}
					</Button>
					<Button asChild variant="outline">
						<a href={exchangeUrls.data("Court Master")}>{t("Export the courts (import file)")}</a>
					</Button>
				</div>
			</CardBody>
		</Card>
	);
}
