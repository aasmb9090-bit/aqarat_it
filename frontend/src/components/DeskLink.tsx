import { ExternalLink } from "lucide-react";
import { Button } from "@/components/ui/button";
import { t } from "@/i18n";

/** Escape hatch to the standard ERPNext form of the same record (nothing is hidden from Desk users). */
export function DeskLink({ url }: { url: string }) {
	return (
		<Button asChild variant="outline" size="sm">
			<a href={url}>
				<ExternalLink />
				{t("Open in ERPNext")}
			</a>
		</Button>
	);
}
