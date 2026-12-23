import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { QueryView } from "@/components/states";
import { Checkbox } from "@/components/ui/input";
import { Card, CardBody, CardHeader } from "@/components/ui/layout";
import { t, tv } from "@/i18n";
import { type ReportAccess, settingsApi, settingsKeys } from "./api";
import { onError } from "./common";

type Flag = "limited" | "technician" | "user";
const COLUMNS: { key: Flag; label: string }[] = [
	{ key: "limited", label: "Limited administrators with the Reports permission" },
	{ key: "technician", label: "Technicians" },
	{ key: "user", label: "Users" },
];

export function ReportsTab() {
	const qc = useQueryClient();
	const query = useQuery({ queryKey: settingsKeys.reports, queryFn: settingsApi.reports });
	const save = useMutation({
		mutationFn: (r: ReportAccess) => settingsApi.saveReport(r),
		onSuccess: (data) => {
			qc.setQueryData(settingsKeys.reports, data);
			qc.invalidateQueries({ queryKey: ["reports"] });
			toast.success(t("Report access saved"));
		},
		onError,
	});
	return (
		<QueryView query={query}>
			{(data) => (
				<Card>
					<CardHeader title={t("Report setup")} description={t("Choose who may run each report, or switch a report off. Administrators always can.")} />
					<CardBody className="overflow-x-auto">
						<table className="w-full min-w-[640px] text-sm">
							<thead>
								<tr className="border-b border-border text-start text-meta font-bold uppercase tracking-wide text-muted-foreground">
									<th className="py-2 pe-3 text-start">{t("Report")}</th>
									<th className="px-2 text-center">{t("Enabled")}</th>
									{COLUMNS.map((c) => (
										<th key={c.key} className="px-2 text-center normal-case">
											{t(c.label)}
										</th>
									))}
								</tr>
							</thead>
							<tbody className="divide-y divide-border/70">
								{data.reports.map((r) => (
									<tr key={r.name}>
										<td className="py-2.5 pe-3 font-semibold" dir="auto">
											{tv(r.name)}
										</td>
										<td className="px-2 text-center">
											<Checkbox aria-label={t("Enabled")} checked={!r.disabled} disabled={save.isPending} onChange={(e) => save.mutate({ ...r, disabled: !e.target.checked })} />
										</td>
										{COLUMNS.map((c) => (
											<td key={c.key} className="px-2 text-center">
												<Checkbox aria-label={t(c.label)} checked={r[c.key]} disabled={save.isPending} onChange={(e) => save.mutate({ ...r, [c.key]: e.target.checked })} />
											</td>
										))}
									</tr>
								))}
							</tbody>
						</table>
					</CardBody>
				</Card>
			)}
		</QueryView>
	);
}
