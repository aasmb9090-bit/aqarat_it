// Create / edit a document: sections of fields plus editable child tables, all described by the registry.
import { useQuery } from "@tanstack/react-query";
import { Plus, Trash2 } from "lucide-react";
import * as React from "react";
import { useNavigate, useParams, useSearchParams } from "react-router-dom";
import { useBoot } from "@/app/boot";
import { Field } from "@/components/fields";
import { PageHeader } from "@/components/common";
import { EmptyState, QueryView } from "@/components/states";
import { Button } from "@/components/ui/button";
import { Card, CardBody, CardHeader } from "@/components/ui/layout";
import { t, tv } from "@/i18n";
import { useApiMutation } from "@/lib/api/hooks";
import { DOMAIN } from "@/lib/api/keys";
import { metaApi } from "@/lib/api/meta";
import type { UnitOption } from "@/lib/api/types";
import { docKeys, docsApi, type FormDef, type FormField } from "./api";
import { FieldInput } from "./FormInputs";

type Values = Record<string, unknown>;
type Row = Record<string, unknown>;

const num = (v: unknown) => {
	const n = Number(v);
	return Number.isFinite(n) ? n : 0;
};
const round2 = (n: number) => Math.round(n * 100) / 100;

function parsePrefill(raw: string | null): Values {
	if (!raw) return {};
	try {
		const v = JSON.parse(raw) as unknown;
		return v && typeof v === "object" && !Array.isArray(v) ? (v as Values) : {};
	} catch {
		return {};
	}
}

/** Item rows -> amount per row, total, VAT and grand total (registry form.totals_from_items). */
function recalc(form: FormDef, input: Values): Values {
	let values = input;
	for (const [end, cfg] of Object.entries(form.time_ends ?? {})) {
		const start = /^(\d{1,2}):(\d{2})/.exec(String(values[cfg.start] ?? ""));
		const mins = num(values[cfg.minutes]);
		let next: string | null = null;
		if (start && mins > 0) {
			const total = (Number(start[1]) * 60 + Number(start[2]) + mins) % 1440;
			next = `${String(Math.floor(total / 60)).padStart(2, "0")}:${String(total % 60).padStart(2, "0")}:00`;
		}
		if (values[end] !== next) values = { ...values, [end]: next };
	}
	const cfg = form.totals_from_items;
	if (!cfg) return values;
	const rows = ((values[cfg.table] as Row[] | undefined) ?? []).map((r) => ({
		...r,
		[cfg.amount]: round2(num(r[cfg.qty]) * num(r[cfg.rate])),
	}));
	const total = round2(rows.reduce((sum, r) => sum + num(r[cfg.amount]), 0));
	const vat = round2((total * cfg.vat_rate) / 100);
	return { ...values, [cfg.table]: rows, [cfg.total]: total, [cfg.vat]: vat, [cfg.grand]: round2(total + vat) };
}

export function DocFormPage() {
	const { kind = "", name } = useParams();
	const [params] = useSearchParams();
	const { boot } = useBoot();
	const known = boot.kinds.some((k) => k.kind === kind);
	const raw = params.get("prefill");
	const prefill = React.useMemo(() => parsePrefill(raw), [raw]);
	const query = useQuery({
		queryKey: docKeys.form(kind, name ?? null, raw ?? ""),
		queryFn: () => docsApi.form(kind, name ?? null, prefill),
		enabled: known,
		gcTime: 0,
		staleTime: 0,
	});
	if (!known)
		return (
			<EmptyState
				className="mt-16"
				title={t("Page not found")}
				hint={t("The page you are looking for does not exist or was moved.")}
			/>
		);
	return <QueryView query={query}>{(form) => <FormBody key={`${kind}/${name ?? "new"}`} form={form} />}</QueryView>;
}

function FormBody({ form }: { form: FormDef }) {
	const navigate = useNavigate();
	const [values, setValues] = React.useState<Values>(() => recalc(form, form.values));
	const [errors, setErrors] = React.useState<Record<string, string>>({});
	const editing = Boolean(form.name);

	const fields = React.useMemo(() => form.sections.flatMap((s) => s.fields), [form]);
	const set = (fieldname: string, value: unknown) => {
		setValues((v) => {
			const next = { ...v, [fieldname]: value };
			// a field whose choices depend on this one (circuit -> court) is cleared when the source changes
			for (const [dependent, filter] of Object.entries(form.link_filters ?? {})) {
				if (Object.values(filter).includes(fieldname) && v[fieldname] !== value) next[dependent] = null;
			}
			return recalc(form, next);
		});
		setErrors((e) => (e[fieldname] ? { ...e, [fieldname]: "" } : e));
	};

	/** Lookup filters of a dependent link field, taken from the current values (none until every source field is filled). */
	const linkFilters = (fieldname: string): Record<string, string> | undefined => {
		const spec = form.link_filters?.[fieldname];
		if (!spec) return undefined;
		const out: Record<string, string> = {};
		for (const [key, source] of Object.entries(spec)) {
			const v = values[source];
			if (v !== null && v !== undefined && v !== "") out[key] = String(v);
		}
		return Object.keys(out).length ? out : undefined;
	};

	/** Picking a linked record copies values from it (registry form.fill_from), e.g. lease -> property, tenant, rent. */
	const onLink = async (field: FormField, value: unknown) => {
		set(field.fieldname, value);
		if (!value || !form.fill_from[field.fieldname]) return;
		try {
			const filled = await metaApi.linkValues(form.kind, field.fieldname, String(value));
			setValues((v) => recalc(form, { ...v, ...filled }));
		} catch {
			/* the form still works without the copied values */
		}
	};

	const onUnit = (fill: Record<string, string> | undefined, option?: UnitOption) => {
		if (!option || !fill) return;
		const patch: Values = {};
		for (const [to, from] of Object.entries(fill)) {
			const v = (option as unknown as Values)[from];
			if (v !== undefined && v !== null && v !== 0) patch[to] = v;
		}
		setValues((v) => recalc(form, { ...v, ...patch }));
	};

	const save = useApiMutation(
		() => {
			const missing: Record<string, string> = {};
			for (const f of fields) {
				const v = values[f.fieldname];
				if (f.reqd && !f.read_only && (v === null || v === undefined || v === ""))
					missing[f.fieldname] = t("{0} is required", tv(f.label));
			}
			if (Object.keys(missing).length) {
				setErrors(missing);
				return Promise.reject(new Error(t("Fill in the required fields.")));
			}
			return docsApi.save(form.kind, values, form.name ?? null);
		},
		{
			invalidate: [...DOMAIN],
			success: t("Saved"),
			onSuccess: (r) => navigate(`/${form.kind}/${encodeURIComponent(r.name)}`, { replace: true }),
		},
	);

	const back = form.name ? `/${form.kind}/${encodeURIComponent(form.name)}` : `/${form.kind}`;
	return (
		<form
			onSubmit={(e) => {
				e.preventDefault();
				save.mutate(undefined);
			}}
		>
			<PageHeader
				back={{ to: back, label: t("Cancel") }}
				title={editing ? t("Edit {0}", tv(form.singular)) : t("New {0}", tv(form.singular))}
				subtitle={form.name ? <span className="tabular">{form.name}</span> : undefined}
				actions={
					<Button type="submit" disabled={save.isPending}>
						{t("Save")}
					</Button>
				}
			/>
			<div className="space-y-6" data-tour="form-body">
				{form.sections.map((section) => {
					const placed = section.table ? form.tables.find((x) => x.fieldname === section.table) : undefined;
					if (section.table) {
						return placed ? (
							<ChildTable
								key={placed.fieldname}
								form={form}
								table={placed}
								rows={(values[placed.fieldname] as Row[] | undefined) ?? []}
								onRows={(rows) => set(placed.fieldname, rows)}
							/>
						) : null;
					}
					return (
						<Card key={section.title}>
							<CardHeader title={tv(section.title)} />
							<CardBody>
								<div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3 [&>*]:min-w-0">
									{section.fields.map((f) => {
										const widget = form.widgets[f.fieldname];
										const assetField = widget?.asset;
										const wide = ["Small Text", "Text", "Long Text", "Text Editor"].includes(
											f.fieldtype,
										);
										return (
											<Field
												key={f.fieldname}
												label={tv(f.label)}
												htmlFor={`f-${f.fieldname}`}
												required={Boolean(f.reqd) && !f.read_only}
												error={errors[f.fieldname]}
												hint={f.description ? tv(f.description) : undefined}
												className={wide ? "sm:col-span-2 lg:col-span-3" : undefined}
											>
												<FieldInput
													id={`f-${f.fieldname}`}
													field={f}
													value={values[f.fieldname]}
													widget={widget}
													assetValue={
														assetField && !assetField.includes(".")
															? String(values[assetField] ?? "")
															: undefined
													}
													filters={linkFilters(f.fieldname)}
													invalid={Boolean(errors[f.fieldname])}
													onChange={(v) =>
														f.fieldtype === "Link" ? void onLink(f, v) : set(f.fieldname, v)
													}
													onUnitPick={(o) => onUnit(widget?.fill, o)}
												/>
											</Field>
										);
									})}
								</div>
							</CardBody>
						</Card>
					);
				})}
				{form.tables
					.filter((table) => !form.sections.some((s) => s.table === table.fieldname))
					.map((table) => (
						<ChildTable
							key={table.fieldname}
							form={form}
							table={table}
							rows={(values[table.fieldname] as Row[] | undefined) ?? []}
							onRows={(rows) => set(table.fieldname, rows)}
						/>
					))}
			</div>
			<div className="mt-6 flex justify-end gap-2" data-tour="form-save">
				<Button type="button" variant="outline" onClick={() => navigate(back)}>
					{t("Cancel")}
				</Button>
				<Button type="submit" disabled={save.isPending}>
					{t("Save")}
				</Button>
			</div>
		</form>
	);
}

function ChildTable({
	form,
	table,
	rows,
	onRows,
}: {
	form: FormDef;
	table: FormDef["tables"][number];
	rows: Row[];
	onRows: (rows: Row[]) => void;
}) {
	const patch = (index: number, change: Row) => onRows(rows.map((r, i) => (i === index ? { ...r, ...change } : r)));
	return (
		<Card>
			<CardHeader
				title={tv(table.title)}
				count={rows.length}
				action={
					<Button type="button" variant="outline" size="sm" onClick={() => onRows([...rows, {}])}>
						<Plus />
						{t("Add row")}
					</Button>
				}
			/>
			<CardBody className="space-y-3">
				{rows.length === 0 && <p className="py-2 text-center text-sm text-muted-foreground">{t("No items")}</p>}
				{rows.map((row, index) => (
					<div key={index} className="rounded-lg border border-border bg-surface-2 p-3">
						<div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4 [&>*]:min-w-0">
							{table.columns.map((c) => {
								const widget = form.widgets[`${table.fieldname}.${c.fieldname}`];
								const assetColumn = widget?.asset.startsWith(`${table.fieldname}.`)
									? widget.asset.split(".")[1]
									: undefined;
								return (
									<Field key={c.fieldname} label={tv(c.label)} htmlFor={`r${index}-${c.fieldname}`}>
										<FieldInput
											id={`r${index}-${c.fieldname}`}
											field={c}
											value={row[c.fieldname]}
											widget={widget}
											assetValue={assetColumn ? String(row[assetColumn] ?? "") : undefined}
											onChange={(v) => patch(index, { [c.fieldname]: v })}
											onUnitPick={(o) => {
												if (!o || !widget?.fill) return;
												const change: Row = {};
												for (const [to, from] of Object.entries(widget.fill)) {
													const val = (o as unknown as Row)[from];
													if (val !== undefined && val !== null && val !== 0)
														change[to] = val;
												}
												patch(index, change);
											}}
										/>
									</Field>
								);
							})}
						</div>
						<div className="mt-2 flex justify-end">
							<Button
								type="button"
								variant="ghost"
								size="sm"
								onClick={() => onRows(rows.filter((_, i) => i !== index))}
							>
								<Trash2 />
								{t("Remove")}
							</Button>
						</div>
					</div>
				))}
			</CardBody>
		</Card>
	);
}
