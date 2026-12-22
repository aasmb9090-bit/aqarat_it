import type * as React from "react";
import { cn } from "@/lib/utils";

export interface Column<T> {
	key: string;
	header: string;
	render: (row: T) => React.ReactNode;
	/** Numbers read better aligned to the inline end. */
	numeric?: boolean;
	className?: string;
}

/** Plain table inside a horizontally scrollable wrapper, so wide tables never widen the page. */
export function DataTable<T>({
	columns,
	rows,
	rowKey,
	empty,
	className,
}: {
	columns: Column<T>[];
	rows: T[];
	rowKey: (row: T, index: number) => string;
	empty?: React.ReactNode;
	className?: string;
}) {
	if (!rows.length) return <>{empty ?? null}</>;
	return (
		<div className={cn("overflow-x-auto", className)}>
			<table className="w-full min-w-max border-collapse text-sm">
				<thead>
					<tr className="border-b border-border text-xs text-muted-foreground">
						{columns.map((c) => (
							<th
								key={c.key}
								scope="col"
								className={cn("whitespace-nowrap px-4 py-2.5 font-semibold", c.numeric ? "text-end" : "text-start")}
							>
								{c.header}
							</th>
						))}
					</tr>
				</thead>
				<tbody className="divide-y divide-border/70">
					{rows.map((row, i) => (
						<tr key={rowKey(row, i)} className="hover:bg-surface-2">
							{columns.map((c) => (
								<td
									key={c.key}
									className={cn("px-4 py-2.5 align-middle", c.numeric && "tabular text-end", c.className)}
								>
									{c.render(row)}
								</td>
							))}
						</tr>
					))}
				</tbody>
			</table>
		</div>
	);
}
