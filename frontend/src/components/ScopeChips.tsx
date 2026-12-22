import { t } from "@/i18n";
import { formatNumber } from "@/lib/format";
import { cn } from "@/lib/utils";

export interface Scope {
	key: string;
	label: string;
	count?: number;
	/** Highlight the count when something needs attention. */
	alert?: boolean;
}

/** Filter chips with live counts (the list's main filter, kept in the URL by the page). */
export function ScopeChips({
	scopes,
	value,
	onChange,
}: {
	scopes: Scope[];
	value: string;
	onChange: (key: string) => void;
}) {
	return (
		<div className="-mx-4 mb-3 overflow-x-auto px-4" role="tablist" aria-label={t("Show")}>
			<div className="flex w-max gap-1.5">
				{scopes.map((scope) => {
					const active = value === scope.key;
					return (
						<button
							key={scope.key}
							type="button"
							role="tab"
							aria-selected={active}
							onClick={() => onChange(scope.key)}
							className={cn(
								"flex items-center gap-1.5 rounded-full border px-3 py-1.5 text-sm font-medium",
								active
									? "border-primary bg-primary text-primary-foreground"
									: "border-border bg-surface text-muted-foreground hover:text-foreground",
							)}
						>
							{scope.label}
							{scope.count !== undefined && (
								<span
									className={cn(
										"rounded-full px-1.5 text-[11px]",
										active ? "bg-white/20" : scope.alert && scope.count > 0 ? "bg-danger-soft text-danger" : "bg-muted",
									)}
								>
									{formatNumber(scope.count)}
								</span>
							)}
						</button>
					);
				})}
			</div>
		</div>
	);
}
