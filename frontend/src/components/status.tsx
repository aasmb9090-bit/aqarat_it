// Consistent pills for the statuses of help desk documents and for derived states.
import { Badge, type BadgeTone } from "@/components/ui/layout";
import { tv } from "@/i18n";

const TONE: Record<string, BadgeTone> = {
	// Tickets
	Open: "danger",
	"In Progress": "primary",
	"Waiting for User": "warning",
	Resolved: "success",
	Closed: "neutral",
	// Requests
	Pending: "warning",
	Approved: "primary",
	Rejected: "danger",
	Fulfilled: "success",
	Completed: "success",
	Cancelled: "neutral",
	// Assets
	"In Stock": "success",
	Assigned: "primary",
	"In Repair": "warning",
	Retired: "neutral",
	Lost: "danger",
	// Health and technical report results
	Good: "success",
	Healthy: "success",
	"Needs Attention": "warning",
	Faulty: "danger",
	Active: "success",
	"Expiring Soon": "warning",
	Expired: "danger",
	// Handover documents
	Draft: "neutral",
	Submitted: "success",
	// FAQ
	Published: "success",
	Hidden: "neutral",
	// Priority
	Low: "neutral",
	Medium: "warning",
	High: "danger",
	Critical: "danger",
	Overdue: "danger",
	Inactive: "neutral",
	Disabled: "neutral",
};

/** Any status value coming from ERPNext (translated through the same dictionary as other data values). */
export function StatusBadge({ status, overdue }: { status?: string | null; overdue?: boolean }) {
	if (!status) return null;
	return (
		<span className="inline-flex items-center gap-1.5">
			<Badge tone={TONE[status] ?? "neutral"} dot>
				{tv(status)}
			</Badge>
			{overdue && <Badge tone="danger">{tv("Overdue")}</Badge>}
		</span>
	);
}

/** Percentage bar used for produced / planned quantity. */
export function ProgressBar({ value, className }: { value: number; className?: string }) {
	const pct = Math.max(0, Math.min(100, Math.round(value)));
	return (
		<div
			className={"h-1.5 w-full overflow-hidden rounded-full bg-muted " + (className ?? "")}
			role="progressbar"
			aria-valuenow={pct}
			aria-valuemin={0}
			aria-valuemax={100}
		>
			<div className={"h-full rounded-full " + (pct >= 100 ? "bg-success" : "bg-brand2")} style={{ width: `${pct}%` }} />
		</div>
	);
}
