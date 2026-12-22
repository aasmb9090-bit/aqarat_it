import * as React from "react";
import { Input, Select } from "@/components/ui/input";
import { t } from "@/i18n";
import { fromHijri, HIJRI_MONTHS, toHijri } from "@/lib/hijri";

interface Props {
	id?: string;
	value: string;
	onChange: (iso: string) => void;
	disabled?: boolean;
	invalid?: boolean;
}

/** A Gregorian date input with its Hijri twin beneath it: filling in either one fills in the other. */
export function DatePair({ id, value, onChange, disabled, invalid }: Props) {
	const iso = value.slice(0, 10);
	const fromIso = React.useMemo(() => toHijri(iso), [iso]);
	const [day, setDay] = React.useState(fromIso ? String(fromIso.day) : "");
	const [month, setMonth] = React.useState(fromIso ? String(fromIso.month) : "");
	const [year, setYear] = React.useState(fromIso ? String(fromIso.year) : "");
	const [bad, setBad] = React.useState(false);

	// The Gregorian value changed (typed there, or set from outside): the Hijri boxes follow it.
	React.useEffect(() => {
		if (!iso) return;
		const h = toHijri(iso);
		if (h) {
			setDay(String(h.day));
			setMonth(String(h.month));
			setYear(String(h.year));
			setBad(false);
		}
	}, [iso]);
	React.useEffect(() => {
		if (!iso && value === "") {
			// cleared
			setDay("");
			setMonth("");
			setYear("");
			setBad(false);
		}
	}, [iso, value]);

	const push = (d: string, m: string, y: string) => {
		setDay(d);
		setMonth(m);
		setYear(y);
		if (!d && !m && !y) {
			setBad(false);
			onChange("");
			return;
		}
		if (!d || !m || y.length < 4) return;
		const g = fromHijri({ day: Number(d), month: Number(m), year: Number(y) });
		setBad(!g);
		if (g) onChange(g);
	};

	return (
		<div className="space-y-1.5">
			<Input id={id} type="date" value={iso} disabled={disabled} aria-invalid={invalid || undefined} onChange={(e) => onChange(e.target.value)} />
			<div className="hijri-input flex items-center gap-1.5" role="group" aria-label={t("Hijri date")}>
				<Input
					type="number"
					inputMode="numeric"
					min={1}
					max={30}
					value={day}
					disabled={disabled}
					placeholder={t("Day")}
					aria-label={t("Hijri day")}
					className="w-16 shrink-0 px-2"
					onChange={(e) => push(e.target.value, month, year)}
				/>
				<Select value={month} disabled={disabled} aria-label={t("Hijri month")} className="min-w-0 flex-1" onChange={(e) => push(day, e.target.value, year)}>
					<option value="">{t("Month")}</option>
					{HIJRI_MONTHS.map((m, i) => (
						<option key={m} value={i + 1}>
							{m}
						</option>
					))}
				</Select>
				<Input
					type="number"
					inputMode="numeric"
					min={1300}
					max={1600}
					value={year}
					disabled={disabled}
					placeholder={t("Year")}
					aria-label={t("Hijri year")}
					className="w-20 shrink-0 px-2"
					onChange={(e) => push(day, month, e.target.value)}
				/>
				<span className="hijri-date shrink-0">{t("AH")}</span>
			</div>
			{bad ? <p className="text-meta text-destructive">{t("This Hijri date does not exist.")}</p> : null}
		</div>
	);
}
