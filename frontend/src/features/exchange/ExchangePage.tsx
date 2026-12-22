import { useQuery } from "@tanstack/react-query";
import { PageHeader } from "@/components/common";
import { QueryView } from "@/components/states";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/layout";
import { t } from "@/i18n";
import { exchangeApi, exchangeKeys } from "./api";
import { BaseDataTab } from "./BaseDataTab";
import { ImportTab } from "./ImportTab";
import { ExportTab, TemplatesTab } from "./TemplatesTab";

/** Data exchange: import (one file or a migration pack), export, templates with a field guide, and the base data. */
export function ExchangePage() {
	const query = useQuery({ queryKey: exchangeKeys.catalog, queryFn: exchangeApi.catalog });
	return (
		<>
			<PageHeader title={t("Data exchange")} subtitle={t("Import and export the data of every document type, and migrate data in batches")} />
			<QueryView query={query}>
				{(catalog) => (
					<Tabs defaultValue="import">
						<TabsList>
							<TabsTrigger value="import">{t("Import")}</TabsTrigger>
							<TabsTrigger value="export">{t("Export")}</TabsTrigger>
							<TabsTrigger value="templates">{t("Templates")}</TabsTrigger>
							<TabsTrigger value="base">{t("Base data")}</TabsTrigger>
						</TabsList>
						<TabsContent value="import">
							<ImportTab catalog={catalog} />
						</TabsContent>
						<TabsContent value="export">
							<ExportTab catalog={catalog} />
						</TabsContent>
						<TabsContent value="templates">
							<TemplatesTab catalog={catalog} />
						</TabsContent>
						<TabsContent value="base">
							<BaseDataTab />
						</TabsContent>
					</Tabs>
				)}
			</QueryView>
		</>
	);
}
