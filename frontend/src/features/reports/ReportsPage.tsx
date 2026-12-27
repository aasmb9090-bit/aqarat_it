import { useQuery } from "@tanstack/react-query";
import * as React from "react";
import { Link } from "react-router-dom";
import { PageHeader, SearchInput } from "@/components/common";
import { StatusBadge } from "@/components/status";
import { Card, CardBody, CardHeader } from "@/components/ui/layout";
import { t, tv } from "@/i18n";
import { useDebounced } from "@/lib/hooks";
import { customReportKeys, customReportsApi } from "./custom-api";

export function ReportsPage() {
	const [text, setText] = React.useState("");
	const search = useDebounced(text.trim(), 250);
	const query = useQuery({ queryKey: customReportKeys.list(search), queryFn: () => customReportsApi.list(search) });
	const list = [...(query.data?.reports ?? [])].sort(
		(a, b) => Number(b.featured) - Number(a.featured) || Number(b.custom) - Number(a.custom),
	);
	return (
		<>
			<PageHeader title={t("Reports")} subtitle={t("Standard ERPNext reports and your custom reports")} />
			<Card>
				<CardHeader title={t("All ERPNext and custom reports")} count={list.length} />
				<CardBody className="space-y-2">
					<SearchInput value={text} onChange={setText} placeholder={t("Search reports")} />
					{query.isLoading ? null : list.length === 0 ? (
						<p className="py-4 text-center text-sm text-muted-foreground">{t("No reports found")}</p>
					) : (
						<ul className="divide-y divide-border/70">
							{list.map((r) => (
								<li key={r.name}>
									<Link
										to={`/reports/custom/${encodeURIComponent(r.name)}`}
										className="flex items-center justify-between gap-3 py-2.5 text-sm hover:text-primary"
									>
										<span className="min-w-0">
											<span className="block truncate font-semibold" dir="auto">
												{tv(r.name)}
											</span>
											<span className="block truncate text-xs text-muted-foreground" dir="auto">
												{[r.module, r.ref_doctype, r.report_type].filter(Boolean).join(" · ")}
											</span>
										</span>
										{r.custom && <StatusBadge status="Custom" />}
									</Link>
								</li>
							))}
						</ul>
					)}
				</CardBody>
			</Card>
		</>
	);
}
