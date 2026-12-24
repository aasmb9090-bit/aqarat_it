import { ArrowLeftRight, BarChart3, CircleHelp, Compass, Headset, LayoutDashboard, type LucideIcon, Settings } from "lucide-react";
import type { Bootstrap } from "@/lib/api/types";
import { iconFor } from "@/lib/icons";

export interface NavItem {
	to: string;
	/** English source string, translated at render time. */
	label: string;
	icon: LucideIcon;
	end?: boolean;
}

export interface NavSection {
	key: string;
	/** English source string of the section heading; empty for the top-level links. */
	label: string;
	items: NavItem[];
}

/**
 * Navigation built from the app's registry (served in the boot data), so adding a document type needs no UI change.
 * Document types are grouped by the registry's `group`; Home, Help and Reports stand alone.
 */
export function buildNav(boot: Bootstrap): NavSection[] {
	const sections: NavSection[] = [
		{ key: "home", label: "", items: [{ to: "/", label: "Home", icon: LayoutDashboard, end: true }] },
	];
	const grouped = new Map<string, NavItem[]>();
	for (const k of boot.kinds) {
		const key = k.group ?? "other";
		const items = grouped.get(key) ?? [];
		items.push({ to: `/${k.kind}`, label: k.title, icon: iconFor(k.icon) });
		grouped.set(key, items);
	}
	for (const g of boot.groups) {
		const items = grouped.get(g.key);
		if (items?.length) sections.push({ key: g.key, label: g.label, items });
	}
	const other = grouped.get("other");
	if (other?.length) sections.push({ key: "other", label: "Other", items: other });
	sections.push({
		key: "help",
		label: "",
		items: [
			{ to: "/help", label: "FAQ", icon: CircleHelp },
			{ to: "/contact", label: "Contact IT", icon: Headset },
			{ to: "/guide", label: "Guide", icon: Compass },
		],
	});
	if (boot.user.is_staff) {
		sections.push({
			key: "reports",
			label: "",
			items: [
				{ to: "/reports", label: "Reports", icon: BarChart3 },
				...(boot.user.is_manager ? [{ to: "/exchange", label: "Data exchange", icon: ArrowLeftRight }] : []),
			],
		});
	}
	if (boot.user.can_settings) {
		sections.push({ key: "settings", label: "", items: [{ to: "/settings", label: "Settings", icon: Settings }] });
	}
	return sections;
}
