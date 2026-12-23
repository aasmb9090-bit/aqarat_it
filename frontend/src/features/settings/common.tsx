import * as React from "react";
import { toast } from "sonner";
import { Checkbox } from "@/components/ui/input";
import { t } from "@/i18n";
import { ApiError } from "@/lib/api/client";
import type { Level } from "./api";

export const LEVEL_LABEL: Record<Level, string> = {
	administrator: "Administrator",
	limited: "Limited Administrator",
	technician: "Technician",
	user: "User",
	none: "No access",
};

export const LEVEL_HINT: Record<Level, string> = {
	administrator: "Everything, including Settings",
	limited: "Only the areas you tick below",
	technician: "Works tickets, devices, handovers and technical reports",
	user: "Submits requests and sees their own tickets, devices and receipts",
	none: "Cannot open the help desk",
};

export const CAP_LABEL: Record<string, string> = {
	tickets: "Tickets, requests and FAQ",
	assets: "Assets, handovers and technical reports",
	contracts: "Contracts and vendors",
	reports: "Reports",
	users: "Users and access (Technician and User levels)",
};

export const capLabel = (key: string) => CAP_LABEL[key] ?? key;

export const LEVEL_TONE: Record<Level, "primary" | "warning" | "success" | "neutral"> = {
	administrator: "primary",
	limited: "warning",
	technician: "success",
	user: "neutral",
	none: "neutral",
};

export function errorMessage(e: unknown): string {
	return e instanceof ApiError || e instanceof Error ? e.message : t("Something went wrong");
}

export const onError = (e: unknown) => toast.error(errorMessage(e));

export function CheckRow({ label, hint, checked, onChange, disabled }: { label: string; hint?: string; checked: boolean; onChange: (v: boolean) => void; disabled?: boolean }) {
	const id = React.useId();
	return (
		<label htmlFor={id} className="flex cursor-pointer items-start gap-2.5 py-1.5 text-sm">
			<Checkbox id={id} className="mt-0.5" checked={checked} disabled={disabled} onChange={(e) => onChange(e.target.checked)} />
			<span>
				<span className="font-semibold">{label}</span>
				{hint && <span className="block text-meta text-muted-foreground">{hint}</span>}
			</span>
		</label>
	);
}
