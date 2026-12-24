import type * as React from "react";
import { Link, useRouteError, type RouteObject } from "react-router-dom";
import { EmptyState, ErrorState } from "@/components/states";
import { Button } from "@/components/ui/button";
import { t } from "@/i18n";
import { AppShell } from "./AppShell";

/** Base path of the SPA as served by Frappe (aqarat_it/www/it-helpdesk.html). */
export const BASENAME = "/it-helpdesk";

export const ROUTER_FUTURE = {
	v7_relativeSplatPath: true,
	v7_fetcherPersist: true,
	v7_normalizeFormMethod: true,
	v7_partialHydration: true,
	v7_skipActionErrorRevalidation: true,
};

function NotFound() {
	return (
		<EmptyState
			className="mt-16"
			title={t("Page not found")}
			hint={t("The page you are looking for does not exist or was moved.")}
			action={
				<Button asChild variant="outline">
					<Link to="/">{t("Go to Home")}</Link>
				</Button>
			}
		/>
	);
}

function RouteError() {
	const error = useRouteError();
	return <ErrorState error={error} onRetry={() => window.location.reload()} className="mt-16" />;
}

/** Each screen is its own chunk so phones download only what they open. */
function page<M extends Record<string, unknown>>(load: () => Promise<M>, name: keyof M & string) {
	return () => load().then((m) => ({ Component: m[name] as React.ComponentType }));
}

export const routes: RouteObject[] = [
	{
		element: <AppShell />,
		errorElement: <RouteError />,
		children: [
			{ index: true, lazy: page(() => import("@/features/dashboard/DashboardPage"), "DashboardPage") },
			{ path: "reports", lazy: page(() => import("@/features/reports/ReportsPage"), "ReportsPage") },
			{ path: "reports/custom/:name", lazy: page(() => import("@/features/reports/CustomReportView"), "CustomReportView") },
			{ path: "exchange", lazy: page(() => import("@/features/exchange/ExchangePage"), "ExchangePage") },
			{ path: "settings", lazy: page(() => import("@/features/settings/SettingsPage"), "SettingsPage") },
			{ path: "guide", lazy: page(() => import("@/features/guide/GuidePage"), "GuidePage") },
			{ path: "help", lazy: page(() => import("@/features/portal/FaqPage"), "FaqPage") },
			{ path: "contact", lazy: page(() => import("@/features/portal/ContactPage"), "ContactPage") },
			{ path: ":kind", lazy: page(() => import("@/features/docs/DocListPage"), "DocListPage") },
			{ path: ":kind/new", lazy: page(() => import("@/features/docs/DocFormPage"), "DocFormPage") },
			{ path: ":kind/:name/edit", lazy: page(() => import("@/features/docs/DocFormPage"), "DocFormPage") },
			{ path: ":kind/:name", lazy: page(() => import("@/features/docs/DocPage"), "DocPage") },
			{ path: "*", element: <NotFound /> },
		],
	},
];
