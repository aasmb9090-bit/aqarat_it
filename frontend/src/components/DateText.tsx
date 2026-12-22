import { formatDate, formatDateTime } from "@/lib/format";
import { formatHijri } from "@/lib/hijri";
import { cn } from "@/lib/utils";

/** The Gregorian date followed by the matching Hijri date, which is shown in its own colour. */
export function DateText({ value, time = false, className }: { value?: string | null; time?: boolean; className?: string }) {
	if (!value) return <>—</>;
	const hijri = formatHijri(value);
	return (
		<span className={cn("inline-flex flex-wrap items-baseline gap-x-1.5", className)}>
			<bdi>{time ? formatDateTime(value) : formatDate(value)}</bdi>
			{hijri ? (
				<bdi className="hijri-date" title="التاريخ الهجري">
					{hijri}
				</bdi>
			) : null}
		</span>
	);
}
