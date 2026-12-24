import { useQuery } from "@tanstack/react-query";
import { PageHeader } from "@/components/common";
import { QueryView } from "@/components/states";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/layout";
import { t } from "@/i18n";
import { settingsApi, settingsKeys } from "./api";
import { GeneralTab } from "./GeneralTab";
import { ReportsTab } from "./ReportsTab";
import { UsersTab } from "./UsersTab";
import { WorkflowTab } from "./WorkflowTab";

/** Settings: users and access (linked to ERPNext users), workflow, report setup, notifications and contact details. */
export function SettingsPage() {
	const query = useQuery({ queryKey: settingsKeys.overview, queryFn: settingsApi.overview });
	return (
		<>
			<PageHeader title={t("Settings")} subtitle={t("Users, access, workflow, reports and notifications")} />
			<QueryView query={query}>
				{(o) => (
					<Tabs defaultValue="users">
						<div data-tour="settings-tabs" className="mb-1 overflow-x-auto">
							<TabsList>
								<TabsTrigger value="users">{t("Users and access")}</TabsTrigger>
								{o.admin && <TabsTrigger value="workflow">{t("Workflow")}</TabsTrigger>}
								{o.admin && <TabsTrigger value="reports">{t("Report setup")}</TabsTrigger>}
								{o.admin && <TabsTrigger value="notifications">{t("Notifications")}</TabsTrigger>}
								{o.admin && <TabsTrigger value="general">{t("General")}</TabsTrigger>}
							</TabsList>
						</div>
						<TabsContent value="users">
							<UsersTab overview={o} />
						</TabsContent>
						{o.admin && (
							<>
								<TabsContent value="workflow">
									<WorkflowTab />
								</TabsContent>
								<TabsContent value="reports">
									<ReportsTab />
								</TabsContent>
								<TabsContent value="notifications">
									<GeneralTab part="notifications" />
								</TabsContent>
								<TabsContent value="general">
									<GeneralTab part="general" />
								</TabsContent>
							</>
						)}
					</Tabs>
				)}
			</QueryView>
		</>
	);
}
