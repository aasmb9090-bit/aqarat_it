// aqarat_it.app_api.dashboard
import { call } from "@/lib/api/client";
import type { DocRow } from "@/features/docs/api";

export interface Tile {
	key: string;
	label: string;
	value: number | null;
	money: boolean;
	tone: "default" | "danger" | "warning" | "success";
	icon?: string | null;
	to?: string | null;
}

export interface ChartDef {
	key: string;
	title: string;
	type: "donut" | "bars";
	data?: { label: string; value: number }[];
	series?: { label: string; values: number[] }[];
	categories?: string[];
	money?: boolean;
}

export interface Dashboard {
	tiles: Tile[];
	charts: ChartDef[];
	recent: { kind: string; title: string; rows: DocRow[] }[];
}

export const dashboardKeys = { main: ["dashboard", "main"] as const };
export const dashboardApi = { get: () => call<Dashboard>("dashboard.get_dashboard") };
