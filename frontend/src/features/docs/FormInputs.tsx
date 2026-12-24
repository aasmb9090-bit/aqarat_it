// Inputs of the create / edit form, chosen by the ERPNext fieldtype that documents.get_form describes.
import { DatePair } from "@/components/DatePair";
import { FileInput } from "@/components/FileInput";
import { useQuery } from "@tanstack/react-query";
import { Combobox, LookupSelect } from "@/components/fields";
import { Checkbox, Input, Select, Textarea } from "@/components/ui/input";
import { t, tv } from "@/i18n";
import { metaApi, metaKeys } from "@/lib/api/meta";
import type { UnitOption } from "@/lib/api/types";
import type { FormField, FormWidget } from "./api";

const LONG = new Set(["Small Text", "Text", "Long Text", "Text Editor", "Markdown Editor", "HTML Editor", "Code"]);

/** Pick one unit of a property; picking one can fill other fields (rent, type, area). */
function UnitPicker({
	id,
	asset,
	vacantOnly,
	value,
	disabled,
	invalid,
	onPick,
}: {
	id?: string;
	asset: string;
	vacantOnly: boolean;
	value: string | null;
	disabled?: boolean;
	invalid?: boolean;
	onPick: (unit: string | null, option?: UnitOption) => void;
}) {
	const units = useQuery({
		queryKey: metaKeys.units(asset, vacantOnly),
		queryFn: () => metaApi.unitOptions(asset, vacantOnly),
		enabled: Boolean(asset),
		staleTime: 30_000,
	});
	const useOptions = (text: string) => {
		const q = text.trim().toLowerCase();
		const all = units.data ?? [];
		return { options: q ? all.filter((o) => o.label.toLowerCase().includes(q)) : all, loading: units.isLoading };
	};
	return (
		<Combobox
			id={id}
			value={value}
			disabled={disabled || !asset}
			invalid={invalid}
			placeholder={asset ? t("Select unit") : t("Select the property first")}
			useOptions={useOptions}
			onChange={(v, option) => onPick(v, option as UnitOption | undefined)}
			selectedLabel={value}
		/>
	);
}

export function FieldInput({
	field,
	value,
	onChange,
	widget,
	assetValue,
	onUnitPick,
	invalid,
	disabled,
	id,
	filters,
}: {
	field: FormField;
	value: unknown;
	onChange: (value: unknown) => void;
	/** A registry widget for this field (currently: the unit picker). */
	widget?: FormWidget;
	/** Current value of the property field the unit picker depends on. */
	assetValue?: string;
	onUnitPick?: (option: UnitOption | undefined) => void;
	/** Lookup filters of a Link field that depends on another field (e.g. circuits of the chosen court). */
	filters?: Record<string, string>;
	invalid?: boolean;
	disabled?: boolean;
	id?: string;
}) {
	const off = Boolean(disabled || field.read_only);
	const text = value === null || value === undefined ? "" : String(value);

	if (widget?.type === "unit") {
		return (
			<UnitPicker
				id={id}
				asset={assetValue ?? ""}
				vacantOnly={Boolean(widget.vacant_only)}
				value={text || null}
				disabled={off}
				invalid={invalid}
				onPick={(unit, option) => {
					onChange(unit);
					onUnitPick?.(option);
				}}
			/>
		);
	}
	switch (field.fieldtype) {
		case "Attach":
		case "Attach Image":
			return <FileInput id={id} value={text} image={field.fieldtype === "Attach Image"} disabled={off} onChange={(url) => onChange(url)} />;
		case "Check":
			return (
				<Checkbox
					id={id}
					checked={Boolean(value) && value !== "0"}
					disabled={off}
					onChange={(e) => onChange(e.target.checked ? 1 : 0)}
				/>
			);
		case "Select": {
			const options = Array.isArray(field.options) ? field.options : [];
			return (
				<Select id={id} value={text} disabled={off} aria-invalid={invalid || undefined} onChange={(e) => onChange(e.target.value)}>
					{!options.includes("") && <option value="" />}
					{options.map((o) => (
						<option key={o} value={o}>
							{tv(o)}
						</option>
					))}
				</Select>
			);
		}
		case "Link":
			return (
				<LookupSelect
					id={id}
					doctype={typeof field.options === "string" ? field.options : ""}
					filters={filters}
					value={text || null}
					disabled={off}
					invalid={invalid}
					onChange={(v) => onChange(v)}
				/>
			);
		case "Date":
			return <DatePair id={id} value={text} disabled={off} invalid={invalid} onChange={(v) => onChange(v)} />;
		case "Time":
			return (
				<Input
					id={id}
					type="time"
					value={text.slice(0, 5)}
					disabled={off}
					aria-invalid={invalid || undefined}
					className="tabular"
					onChange={(e) => onChange(e.target.value ? `${e.target.value}:00` : null)}
				/>
			);
		case "Datetime":
			return <Input id={id} type="datetime-local" value={text.replace(" ", "T").slice(0, 16)} disabled={off} onChange={(e) => onChange(e.target.value)} />;
		case "Int":
		case "Float":
		case "Currency":
		case "Percent":
			return (
				<Input
					id={id}
					type="number"
					inputMode="decimal"
					step={field.fieldtype === "Int" ? 1 : "any"}
					value={text}
					disabled={off}
					aria-invalid={invalid || undefined}
					className="tabular"
					onChange={(e) => onChange(e.target.value === "" ? null : e.target.value)}
				/>
			);
		default:
			if (LONG.has(field.fieldtype))
				return <Textarea id={id} value={text} disabled={off} aria-invalid={invalid || undefined} onChange={(e) => onChange(e.target.value)} />;
			return <Input id={id} value={text} dir="auto" disabled={off} aria-invalid={invalid || undefined} onChange={(e) => onChange(e.target.value)} />;
	}
}
