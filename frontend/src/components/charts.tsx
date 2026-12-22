// Two small SVG charts for the home screen. Colours come from the logo palette; every value is also printed
// as text (legend / labels), so colour is never the only carrier of meaning.
import { tv } from "@/i18n";
import { formatAmount, formatNumber } from "@/lib/format";

export const SERIES_COLORS = [
	"hsl(236 47% 41%)", // indigo
	"hsl(27 85% 53%)", // orange
	"hsl(93 47% 52%)", // light green
	"hsl(236 30% 72%)",
	"hsl(357 68% 48%)",
	"hsl(212 14% 55%)",
];

export interface DonutDatum {
	label: string;
	value: number;
}

export function DonutChart({ data, className }: { data: DonutDatum[]; className?: string }) {
	const total = data.reduce((sum, d) => sum + d.value, 0);
	const radius = 38;
	const circumference = 2 * Math.PI * radius;
	let offset = 0;
	return (
		<div className={className}>
			<div className="flex flex-wrap items-center gap-x-8 gap-y-4">
				<svg viewBox="0 0 100 100" className="size-36 shrink-0 -rotate-90" role="img" aria-label={data.map((d) => `${tv(d.label)}: ${d.value}`).join(", ")}>
					<circle cx="50" cy="50" r={radius} fill="none" stroke="hsl(var(--muted))" strokeWidth="14" />
					{total > 0 &&
						data.map((d, i) => {
							const length = (d.value / total) * circumference;
							const circle = (
								<circle
									key={d.label}
									cx="50"
									cy="50"
									r={radius}
									fill="none"
									stroke={SERIES_COLORS[i % SERIES_COLORS.length]}
									strokeWidth="14"
									strokeDasharray={`${length} ${circumference - length}`}
									strokeDashoffset={-offset}
								/>
							);
							offset += length;
							return circle;
						})}
				</svg>
				<ul className="min-w-0 flex-1 space-y-1.5 text-sm">
					{data.map((d, i) => (
						<li key={d.label} className="flex items-center justify-between gap-3">
							<span className="flex min-w-0 items-center gap-2">
								<span className="size-2.5 shrink-0 rounded-full" style={{ background: SERIES_COLORS[i % SERIES_COLORS.length] }} aria-hidden />
								<span className="truncate" dir="auto">
									{tv(d.label)}
								</span>
							</span>
							<span className="tabular font-bold">{formatNumber(d.value)}</span>
						</li>
					))}
				</ul>
			</div>
		</div>
	);
}

export interface BarSeries {
	label: string;
	values: number[];
}

function monthLabel(key: string): string {
	const [y, m] = key.split("-").map(Number) as [number, number];
	return new Intl.DateTimeFormat(document.documentElement.lang === "ar" ? "ar-u-ca-gregory-nu-latn" : "en-GB", { month: "short" }).format(new Date(y, m - 1, 1));
}

export function BarsChart({ categories, series, currency }: { categories: string[]; series: BarSeries[]; currency?: string }) {
	const max = Math.max(1, ...series.flatMap((s) => s.values));
	const height = 120;
	const group = 100 / Math.max(categories.length, 1);
	const barWidth = Math.min(8, (group * 0.7) / Math.max(series.length, 1));
	return (
		<div>
			<svg viewBox={`0 0 100 ${height + 14}`} className="h-48 w-full" preserveAspectRatio="none" role="img" aria-label={series.map((s) => s.label).join(", ")}>
				{[0.25, 0.5, 0.75, 1].map((f) => (
					<line key={f} x1="0" x2="100" y1={height - f * height} y2={height - f * height} stroke="hsl(var(--border))" strokeWidth="0.3" vectorEffect="non-scaling-stroke" />
				))}
				{categories.map((c, ci) =>
					series.map((s, si) => {
						const value = s.values[ci] ?? 0;
						const h = (value / max) * height;
						const x = ci * group + group / 2 - (series.length * barWidth) / 2 + si * barWidth;
						return <rect key={`${c}-${s.label}`} x={x} y={height - h} width={barWidth * 0.86} height={h} rx="0.8" fill={SERIES_COLORS[si % SERIES_COLORS.length]} />;
					}),
				)}
			</svg>
			<div className="mt-1 grid text-center text-[11px] text-muted-foreground" style={{ gridTemplateColumns: `repeat(${categories.length}, minmax(0, 1fr))` }}>
				{categories.map((c) => (
					<span key={c}>{monthLabel(c)}</span>
				))}
			</div>
			<ul className="mt-3 flex flex-wrap gap-x-6 gap-y-1 text-sm">
				{series.map((s, si) => (
					<li key={s.label} className="flex items-center gap-2">
						<span className="size-2.5 rounded-full" style={{ background: SERIES_COLORS[si % SERIES_COLORS.length] }} aria-hidden />
						<span>{tv(s.label)}</span>
						<span className="tabular font-bold">{formatAmount(s.values.reduce((a, b) => a + b, 0), currency)}</span>
					</li>
				))}
			</ul>
		</div>
	);
}
