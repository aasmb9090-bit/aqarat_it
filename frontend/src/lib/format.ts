import { currentLang } from "@/i18n";

function locale(): string {
	// Gregorian calendar and Latin digits, matching dates and references used in correspondence.
	return currentLang() === "ar" ? "ar-u-ca-gregory-nu-latn" : "en-GB";
}

function toDate(value: string): Date {
	// "YYYY-MM-DD" must be read as a local calendar date, not UTC midnight.
	const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(value);
	if (m) return new Date(Number(m[1]), Number(m[2]) - 1, Number(m[3]));
	return new Date(value.replace(" ", "T"));
}

export function formatDate(value?: string | null): string {
	if (!value) return "—";
	const d = toDate(value);
	if (Number.isNaN(d.getTime())) return value;
	return new Intl.DateTimeFormat(locale(), { day: "numeric", month: "short", year: "numeric" }).format(d);
}

export function formatDateTime(value?: string | null): string {
	if (!value) return "—";
	const d = toDate(value);
	if (Number.isNaN(d.getTime())) return value;
	return new Intl.DateTimeFormat(locale(), { dateStyle: "medium", timeStyle: "short" }).format(d);
}

/** Whole days from `today` to `value` (negative = in the past). Both are YYYY-MM-DD. */
export function daysBetween(today: string, value: string): number {
	const a = toDate(today);
	const b = toDate(value.slice(0, 10));
	return Math.round((b.getTime() - a.getTime()) / 86_400_000);
}

/** YYYY-MM-DD plus `days` calendar days. */
export function addDays(iso: string, days: number): string {
	const [y, m, d] = iso.split("-").map(Number) as [number, number, number];
	const date = new Date(y, m - 1, d + days);
	return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}-${String(date.getDate()).padStart(2, "0")}`;
}

export function relativeDays(today: string, value?: string | null): string {
	if (!value) return "";
	const rtf = new Intl.RelativeTimeFormat(locale(), { numeric: "auto" });
	return rtf.format(daysBetween(today, value), "day");
}

export function formatNumber(value: number): string {
	return new Intl.NumberFormat(locale()).format(value);
}

/** Quantities: up to 3 decimals, no trailing zeros. */
export function formatQty(value?: number | null): string {
	if (value === null || value === undefined) return "—";
	return new Intl.NumberFormat(locale(), { maximumFractionDigits: 3 }).format(value);
}

/** Money in the document's currency (falls back to a plain number). */
export function formatAmount(value?: number | null, currency?: string | null): string {
	if (value === null || value === undefined) return "—";
	const opts: Intl.NumberFormatOptions = { minimumFractionDigits: 2, maximumFractionDigits: 2 };
	if (currency) {
		try {
			return new Intl.NumberFormat(locale(), { style: "currency", currency, ...opts }).format(value);
		} catch {
			/* unknown currency code */
		}
	}
	return new Intl.NumberFormat(locale(), opts).format(value);
}

/** Minutes as "2 h 05 m" (numbers localised by Intl). */
export function formatMinutes(minutes?: number | null): string {
	if (!minutes) return "—";
	const h = Math.floor(minutes / 60);
	const m = Math.round(minutes % 60);
	return h ? `${formatNumber(h)}:${String(m).padStart(2, "0")}` : `${formatNumber(m)}'`;
}

/** 0-100 progress as a localised percentage ("45%"). */
export function progressPercent(value: number): string {
	return new Intl.NumberFormat(locale(), { style: "percent", maximumFractionDigits: 0 }).format(Math.max(0, value) / 100);
}

export function formatFileSize(bytes?: number | null): string {
	if (!bytes) return "—";
	const units = ["B", "KB", "MB", "GB"];
	let i = 0;
	let n = bytes;
	while (n >= 1024 && i < units.length - 1) {
		n /= 1024;
		i++;
	}
	return `${formatNumber(Math.round(n * 10) / 10)} ${units[i]}`;
}

export function initials(name?: string | null): string {
	return (name || "?")
		.split(/\s+/)
		.filter(Boolean)
		.slice(0, 2)
		.map((p) => p[0])
		.join("")
		.toUpperCase();
}
