import { tv } from "@/i18n";
import { formatAmount, formatDate, formatQty } from "@/lib/format";

/** Display text of a registry field / column value by its ERPNext fieldtype. */
export function displayValue(type: string, value: unknown, currency?: string | null): string {
	if (value === null || value === undefined || value === "") return "—";
	switch (type) {
		case "Date":
			return formatDate(String(value));
		case "Currency":
			return formatAmount(Number(value), currency);
		case "Float":
		case "Int":
			return formatQty(Number(value));
		case "Percent":
			return `${formatQty(Number(value))}%`;
		case "Time":
			return String(value).slice(0, 5);
		case "Check":
			return value ? "✓" : "—";
		default:
			return tv(String(value));
	}
}

export const NUMERIC_TYPES = ["Float", "Int", "Currency", "Percent"];
