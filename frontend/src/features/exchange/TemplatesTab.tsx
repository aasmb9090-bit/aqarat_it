import { useQuery } from "@tanstack/react-query";
import { Download, FileSpreadsheet, FolderArchive } from "lucide-react";
import * as React from "react";
import { SearchInput } from "@/components/common";
import { Button } from "@/components/ui/button";
import { Checkbox, Label, Select } from "@/components/ui/input";
import { Badge, Card, CardBody, CardHeader } from "@/components/ui/layout";
import { t, tv } from "@/i18n";
import { formatNumber } from "@/lib/format";
import { exchangeApi, exchangeKeys, exchangeUrls, type CatalogItem } from "./api";

/** Field guide of one document type: what each column of the file means and which values it accepts. */
function Guide({ doctype }: { doctype: string }) {
	const query = useQuery({ queryKey: exchangeKeys.guide(doctype), queryFn: () => exchangeApi.guide(doctype), enabled: Boolean(doctype) });
	if (!doctype) return null;
	const fields = query.data?.fields ?? [];
	return (
		<div className="overflow-x-auto rounded-lg border border-border">
			<table className="w-full text-xs">
				<thead className="bg-surface-2">
					<tr>
						<th className="px-2 py-1.5 text-start">{t("Table")}</th>
						<th className="px-2 py-1.5 text-start">{t("Field")}</th>
						<th className="px-2 py-1.5 text-start">{t("Type")}</th>
						<th className="px-2 py-1.5 text-start">{t("Required")}</th>
						<th className="px-2 py-1.5 text-start">{t("Allowed values / links to")}</th>
					</tr>
				</thead>
				<tbody>
					{fields.map((f) => (
						<tr key={`${f.table}-${f.fieldname}`} className="border-t border-border/60 align-top">
							<td className="px-2 py-1.5 text-muted-foreground" dir="auto">
								{f.table}
							</td>
							<td className="px-2 py-1.5" dir="auto">
								<b>{f.label}</b>
								<span className="block text-[11px] text-muted-foreground" dir="ltr">
									{f.fieldname}
								</span>
							</td>
							<td className="px-2 py-1.5" dir="ltr">
								{f.fieldtype}
							</td>
							<td className="px-2 py-1.5">{f.required ? <Badge tone="danger">{t("Required")}</Badge> : f.read_only ? <Badge>{t("Automatic")}</Badge> : ""}</td>
							<td className="max-w-[28rem] px-2 py-1.5" dir="auto">
								{f.options}
							</td>
						</tr>
					))}
				</tbody>
			</table>
		</div>
	);
}

export function TemplatesTab({ catalog }: { catalog: CatalogItem[] }) {
	const [doctype, setDoctype] = React.useState("");
	const [fileType, setFileType] = React.useState<"Excel" | "CSV">("Excel");
	const [mandatory, setMandatory] = React.useState(false);
	const [mode, setMode] = React.useState<"insert" | "update">("insert");
	const [showGuide, setShowGuide] = React.useState(false);
	const selected = catalog.find((c) => c.doctype === doctype);
	return (
		<div className="space-y-4">
			<Card>
				<CardHeader title={t("Import template")} />
				<CardBody className="space-y-4">
					<p className="text-sm text-muted-foreground">
						{t("The template has exactly the columns the importer reads. Fill in the rows, keep the first row, and upload it in Import. Child tables (for example the parties of a case) continue on the next rows with the main columns left empty.")}
					</p>
					<div className="grid gap-3 sm:grid-cols-3">
						<div className="space-y-1.5 sm:col-span-2">
							<Label htmlFor="tp-doctype">{t("Document type")}</Label>
							<Select id="tp-doctype" value={doctype} onChange={(e) => setDoctype(e.target.value)}>
								<option value="">{t("Choose a document type")}</option>
								{catalog.map((c) => (
									<option key={c.doctype} value={c.doctype}>
										{`${String(c.order).padStart(2, "0")} · ${tv(c.doctype)}`}
									</option>
								))}
							</Select>
						</div>
						<div className="space-y-1.5">
							<Label htmlFor="tp-type">{t("File type")}</Label>
							<Select id="tp-type" value={fileType} onChange={(e) => setFileType(e.target.value as "Excel" | "CSV")}>
								<option value="Excel">Excel (.xlsx)</option>
								<option value="CSV">CSV</option>
							</Select>
						</div>
					</div>
					<div className="flex flex-wrap items-center gap-4">
						<label className="flex items-center gap-2 text-sm">
							<Checkbox checked={mandatory} onChange={(e) => setMandatory(e.target.checked)} />
							{t("Required columns only")}
						</label>
						<label className="flex items-center gap-2 text-sm">
							<Checkbox checked={mode === "update"} onChange={(e) => setMode(e.target.checked ? "update" : "insert")} />
							{t("Include the ID column (to update existing records)")}
						</label>
					</div>
					<div className="flex flex-wrap gap-2">
						<Button asChild disabled={!doctype}>
							<a href={doctype ? exchangeUrls.template(doctype, { fileType, mandatoryOnly: mandatory, mode }) : undefined} aria-disabled={!doctype}>
								<Download />
								{t("Blank template")}
							</a>
						</Button>
						<Button asChild variant="outline" disabled={!doctype || !selected?.can_export}>
							<a href={doctype ? exchangeUrls.template(doctype, { scope: "five", fileType, mandatoryOnly: mandatory, mode }) : undefined} aria-disabled={!doctype}>
								<FileSpreadsheet />
								{t("Template with up to 5 existing records as examples")}
							</a>
						</Button>
						<Button variant="ghost" disabled={!doctype} onClick={() => setShowGuide((v) => !v)}>
							{showGuide ? t("Hide the field guide") : t("Show the field guide")}
						</Button>
						{doctype && (
							<Button asChild variant="ghost">
								<a href={exchangeUrls.guide(doctype)}>{t("Field guide (Excel)")}</a>
							</Button>
						)}
					</div>
					{showGuide && <Guide doctype={doctype} />}
				</CardBody>
			</Card>
			<Card>
				<CardHeader title={t("All templates")} />
				<CardBody className="space-y-3">
					<p className="text-sm text-muted-foreground">
						{t("One blank template per document type, numbered in loading order (what other types link to comes first), with a short README: the shape of a migration pack.")}
					</p>
					<div className="flex flex-wrap gap-2">
						<Button asChild>
							<a href={exchangeUrls.templatesZip(fileType)}>
								<FolderArchive />
								{t("Download all templates (ZIP)")}
							</a>
						</Button>
						<Button asChild variant="outline">
							<a href={exchangeUrls.guide()}>
								<FileSpreadsheet />
								{t("Field guide of all document types (Excel)")}
							</a>
						</Button>
					</div>
				</CardBody>
			</Card>
		</div>
	);
}

export function ExportTab({ catalog }: { catalog: CatalogItem[] }) {
	const [text, setText] = React.useState("");
	const q = text.trim().toLowerCase();
	const rows = catalog.filter((c) => c.can_export && (!q || c.doctype.toLowerCase().includes(q) || tv(c.doctype).toLowerCase().includes(q)));
	return (
		<Card>
			<CardHeader title={t("Export data")} count={rows.length} />
			<CardBody className="space-y-3">
				<p className="text-sm text-muted-foreground">
					{t("Exports every record in the import layout, with the ID column. Edit the file and import it back with “Update existing records”, or use it to move data to another site.")}
				</p>
				<SearchInput value={text} onChange={setText} placeholder={t("Search document types")} />
				<ul className="divide-y divide-border/70">
					{rows.map((c) => (
						<li key={c.doctype} className="flex flex-wrap items-center justify-between gap-2 py-2.5 text-sm">
							<span className="min-w-0">
								<span className="block truncate font-semibold" dir="auto">
									{tv(c.doctype)}
								</span>
								<span className="block text-xs text-muted-foreground tabular">{t("{0} records", formatNumber(c.records))}</span>
							</span>
							<span className="flex gap-2">
								<Button asChild variant="outline" size="sm" disabled={c.records === 0}>
									<a href={exchangeUrls.data(c.doctype, "Excel")}>Excel</a>
								</Button>
								<Button asChild variant="outline" size="sm" disabled={c.records === 0}>
									<a href={exchangeUrls.data(c.doctype, "CSV")}>CSV</a>
								</Button>
							</span>
						</li>
					))}
				</ul>
			</CardBody>
		</Card>
	);
}
