import { useQuery, useQueryClient } from "@tanstack/react-query";
import { AlertTriangle, CheckCircle2, ExternalLink, FileUp, Loader2, Package, Play, Trash2 } from "lucide-react";
import * as React from "react";
import { Button } from "@/components/ui/button";
import { Checkbox, Label, Select } from "@/components/ui/input";
import { Badge, Card, CardBody, CardHeader, type BadgeTone } from "@/components/ui/layout";
import { t, tv } from "@/i18n";
import { notifyError, useApiMutation } from "@/lib/api/hooks";
import { formatNumber } from "@/lib/format";
import { exchangeApi, exchangeKeys, exchangeUrls, type CatalogItem, type ImportStatus, type PackItem, type PackStatus, type UploadResult } from "./api";

const BUSY = new Set(["Pending", "Started", "In Progress"]);

function stateLabel(state: PackItem["state"]): string {
	switch (state) {
		case "waiting":
			return t("Waiting");
		case "running":
			return t("Running");
		case "done":
			return t("Done");
		case "partial":
			return t("Partly done");
		default:
			return t("Failed");
	}
}

function tone(status: string): BadgeTone {
	if (status === "Success" || status === "done") return "success";
	if (status === "Partial Success" || status === "partial") return "warning";
	if (status === "Error" || status === "failed") return "danger";
	if (status === "running") return "primary";
	return "neutral";
}

function ProgressBar({ done, failed, total }: { done: number; failed: number; total: number }) {
	const pct = (n: number) => (total > 0 ? Math.min(100, (n / total) * 100) : 0);
	return (
		<div className="h-2 w-full overflow-hidden rounded-full bg-muted" role="progressbar" aria-valuemin={0} aria-valuemax={total} aria-valuenow={done + failed}>
			<div className="flex h-full">
				<div className="h-full bg-success" style={{ width: `${pct(done)}%` }} />
				<div className="h-full bg-danger" style={{ width: `${pct(failed)}%` }} />
			</div>
		</div>
	);
}

/** One uploaded file: check it, start the import, follow it, fix what failed. */
function SingleImport({ name, doctype, file }: { name: string; doctype: string; file: string }) {
	const [started, setStarted] = React.useState(false);
	const [showPreview, setShowPreview] = React.useState(true);
	const preview = useQuery({ queryKey: ["exchange", "preview", name], queryFn: () => exchangeApi.preview(name), enabled: showPreview, retry: false });
	const status = useQuery({
		queryKey: exchangeKeys.status(name),
		queryFn: () => exchangeApi.status(name),
		enabled: started,
		refetchInterval: (q) => (!q.state.data || BUSY.has(q.state.data.status) ? 2500 : false),
	});
	const qc = useQueryClient();
	const start = useApiMutation(() => exchangeApi.start(name), {
		onSuccess: (r) => {
			setStarted(true);
			qc.setQueryData(exchangeKeys.status(name), r);
		},
	});
	const s: ImportStatus | undefined = status.data;
	const finished = s !== undefined && !BUSY.has(s.status);
	const p = preview.data;
	const total = s?.total ?? p?.row_count ?? 0;
	return (
		<Card>
			<CardHeader title={`${tv(doctype)} — ${file}`} count={p?.row_count} />
			<CardBody className="space-y-3">
				{p && !started && (
					<div className="space-y-2">
						<p className="text-sm">
							{t("{0} rows read.", formatNumber(p.row_count))} <Badge tone="neutral">{p.mode === "Update Existing Records" ? t("Update existing records") : t("Insert new records")}</Badge>
						</p>
						{p.warnings.length > 0 && (
							<ul className="space-y-1 rounded-lg bg-warning-soft p-3 text-xs text-warning">
								{p.warnings.map((w, i) => (
									<li key={i} className="flex gap-2">
										<AlertTriangle className="mt-0.5 size-3.5 shrink-0" aria-hidden />
										<span dir="auto">{[w.row ? t("Row {0}", w.row) : null, w.field, w.message].filter(Boolean).join(" — ")}</span>
									</li>
								))}
							</ul>
						)}
						{showPreview && p.header.length > 0 && (
							<div className="overflow-x-auto rounded-lg border border-border">
								<table className="w-full text-xs">
									<thead className="bg-surface-2">
										<tr>
											{p.header.map((h, i) => (
												<th key={i} className="whitespace-nowrap px-2 py-1.5 text-start font-bold" dir="auto">
													{h}
												</th>
											))}
										</tr>
									</thead>
									<tbody>
										{p.rows.map((r, i) => (
											<tr key={i} className="border-t border-border/60">
												{p.header.map((_h, j) => (
													<td key={j} className="max-w-[16rem] truncate px-2 py-1" dir="auto">
														{r[j] ?? ""}
													</td>
												))}
											</tr>
										))}
									</tbody>
								</table>
							</div>
						)}
						<div className="flex flex-wrap gap-2">
							<Button onClick={() => start.mutate(undefined)} disabled={start.isPending || p.row_count === 0}>
								{start.isPending ? <Loader2 className="animate-spin" /> : <Play />}
								{t("Start the import")}
							</Button>
							<Button variant="ghost" onClick={() => setShowPreview((v) => !v)}>
								{showPreview ? t("Hide the preview") : t("Show the preview")}
							</Button>
						</div>
					</div>
				)}
				{preview.isError && <p className="text-sm text-danger">{t("The file could not be read. Check that it is a CSV or Excel file made from the template.")}</p>}
				{started && (
					<div className="space-y-2">
						<div className="flex flex-wrap items-center gap-2">
							<Badge tone={tone(s?.status ?? "Pending")} dot>
								{s ? tv(s.status) : t("Starting…")}
							</Badge>
							{!finished && <Loader2 className="size-4 animate-spin text-muted-foreground" aria-hidden />}
							<span className="text-xs text-muted-foreground tabular">
								{t("{0} saved, {1} failed, of {2}", formatNumber(s?.done ?? 0), formatNumber(s?.failed ?? 0), formatNumber(total))}
							</span>
						</div>
						<ProgressBar done={s?.done ?? 0} failed={s?.failed ?? 0} total={total} />
						{finished && (s?.failed ?? 0) === 0 && (
							<p className="flex items-center gap-2 text-sm text-success">
								<CheckCircle2 className="size-4" aria-hidden />
								{t("The import is complete.")}
							</p>
						)}
						{s && s.errors.length > 0 && (
							<div className="space-y-2">
								<h4 className="text-sm font-bold">{t("Rows that failed")}</h4>
								<ul className="max-h-60 space-y-1 overflow-y-auto rounded-lg bg-danger-soft p-3 text-xs text-danger">
									{s.errors.map((e, i) => (
										<li key={i} dir="auto">
											<b>{t("Row {0}", e.rows.join(", "))}</b>: {e.message}
										</li>
									))}
								</ul>
							</div>
						)}
						{finished && (
							<div className="flex flex-wrap gap-2">
								{(s?.failed ?? 0) > 0 && (
									<Button asChild variant="outline" size="sm">
										<a href={exchangeUrls.errors(name)}>{t("Download the failed rows")}</a>
									</Button>
								)}
								<Button asChild variant="outline" size="sm">
									<a href={exchangeUrls.log(name)}>{t("Download the log")}</a>
								</Button>
								{s && (
									<Button asChild variant="ghost" size="sm">
										<a href={s.desk_url}>
											<ExternalLink />
											{t("Open in ERPNext")}
										</a>
									</Button>
								)}
							</div>
						)}
					</div>
				)}
			</CardBody>
		</Card>
	);
}

function PackView({ pack, initial }: { pack: string; initial: PackStatus }) {
	const [started, setStarted] = React.useState(false);
	const query = useQuery({
		queryKey: exchangeKeys.pack(pack),
		queryFn: () => exchangeApi.packStatus(pack),
		initialData: initial,
		refetchInterval: (q) => (started && q.state.data?.state !== "done" && q.state.data?.state !== "expired" ? 3000 : false),
	});
	const qc = useQueryClient();
	const start = useApiMutation(() => exchangeApi.startPack(pack), {
		onSuccess: (r) => {
			setStarted(true);
			qc.setQueryData(exchangeKeys.pack(pack), r);
		},
	});
	const data = query.data;
	const running = data.state === "running";
	return (
		<Card>
			<CardHeader title={t("Migration pack")} count={data.items.length} />
			<CardBody className="space-y-3">
				<p className="flex items-center gap-2 text-sm text-muted-foreground">
					<Package className="size-4" aria-hidden />
					{t("The files are loaded one after the other, in the order of their names, in the background. You can leave this page.")}
				</p>
				<div className="overflow-x-auto rounded-lg border border-border">
					<table className="w-full text-sm">
						<thead className="bg-surface-2 text-xs">
							<tr>
								<th className="px-3 py-2 text-start">{t("File")}</th>
								<th className="px-3 py-2 text-start">{t("Document type")}</th>
								<th className="px-3 py-2 text-start">{t("Rows")}</th>
								<th className="px-3 py-2 text-start">{t("Result")}</th>
							</tr>
						</thead>
						<tbody>
							{data.items.map((i: PackItem) => (
								<tr key={i.import} className="border-t border-border/60">
									<td className="max-w-[14rem] truncate px-3 py-2" dir="auto">
										{i.file}
									</td>
									<td className="px-3 py-2">{tv(i.doctype)}</td>
									<td className="tabular px-3 py-2">
										{i.done !== null && i.done !== undefined ? `${formatNumber(i.done)} / ${formatNumber(i.total ?? 0)}` : formatNumber(i.total ?? 0)}
										{(i.failed ?? 0) > 0 && <span className="text-danger"> · {t("{0} failed", formatNumber(i.failed ?? 0))}</span>}
									</td>
									<td className="px-3 py-2">
										<Badge tone={tone(i.state)} dot>
											{stateLabel(i.state)}
										</Badge>{" "}
										{(i.state === "partial" || i.state === "failed") && (
											<a className="text-xs font-semibold text-primary hover:underline" href={exchangeUrls.errors(i.import)}>
												{t("Failed rows")}
											</a>
										)}
									</td>
								</tr>
							))}
						</tbody>
					</table>
				</div>
				{data.skipped.length > 0 && (
					<ul className="space-y-1 rounded-lg bg-warning-soft p-3 text-xs text-warning">
						{data.skipped.map((s) => (
							<li key={s.file} dir="auto">
								<b>{s.file}</b>: {s.reason}
							</li>
						))}
					</ul>
				)}
				{data.state === "expired" ? (
					<p className="text-sm text-danger">{t("This migration pack has expired. Upload it again.")}</p>
				) : (
					data.state === "waiting" && (
						<Button onClick={() => start.mutate(undefined)} disabled={start.isPending || data.items.length === 0}>
							{start.isPending ? <Loader2 className="animate-spin" /> : <Play />}
							{t("Start loading the pack")}
						</Button>
					)
				)}
				{running && (
					<p className="flex items-center gap-2 text-sm">
						<Loader2 className="size-4 animate-spin" aria-hidden />
						{t("Loading…")}
					</p>
				)}
				{data.state === "done" && (
					<p className="flex items-center gap-2 text-sm text-success">
						<CheckCircle2 className="size-4" aria-hidden />
						{t("The pack has been loaded. Check each file's result above.")}
					</p>
				)}
			</CardBody>
		</Card>
	);
}

export function ImportTab({ catalog }: { catalog: CatalogItem[] }) {
	const [doctype, setDoctype] = React.useState("");
	const [mode, setMode] = React.useState<"insert" | "update">("insert");
	const [submit, setSubmit] = React.useState(false);
	const [files, setFiles] = React.useState<File[]>([]);
	const [results, setResults] = React.useState<UploadResult[]>([]);
	const [busy, setBusy] = React.useState(false);
	const input = React.useRef<HTMLInputElement>(null);
	const importable = catalog.filter((c) => c.can_import);
	const selected = importable.find((c) => c.doctype === doctype);
	const hasSingle = files.some((f) => !f.name.toLowerCase().endsWith(".zip"));

	const run = async () => {
		setBusy(true);
		const made: UploadResult[] = [];
		try {
			for (const file of files) {
				const isZip = file.name.toLowerCase().endsWith(".zip");
				// a file without a chosen type is matched by its name (03_Device Asset.xlsx)
				made.push(await exchangeApi.upload(file, { doctype: isZip ? undefined : doctype || undefined, mode, submit }));
			}
			setResults((r) => [...made, ...r]);
			setFiles([]);
		} catch (e) {
			setResults((r) => [...made, ...r]);
			notifyError(e);
		} finally {
			setBusy(false);
		}
	};

	return (
		<div className="space-y-4">
			<Card>
				<CardHeader title={t("Import data")} />
				<CardBody className="space-y-4">
					<p className="text-sm text-muted-foreground">
						{t("Import one file per document type, or a ZIP with several files (a migration pack) named like 01_Device Category.xlsx. Download the exact layout from Templates first.")}
					</p>
					<div className="grid gap-3 sm:grid-cols-3">
						<div className="space-y-1.5">
							<Label htmlFor="ex-doctype">{t("Document type")}</Label>
							<Select id="ex-doctype" value={doctype} onChange={(e) => setDoctype(e.target.value)}>
								<option value="">{t("From the file name")}</option>
								{importable.map((c) => (
									<option key={c.doctype} value={c.doctype}>
										{tv(c.doctype)}
									</option>
								))}
							</Select>
						</div>
						<div className="space-y-1.5">
							<Label htmlFor="ex-mode">{t("What to do")}</Label>
							<Select id="ex-mode" value={mode} onChange={(e) => setMode(e.target.value as "insert" | "update")}>
								<option value="insert">{t("Insert new records")}</option>
								<option value="update">{t("Update existing records")}</option>
							</Select>
						</div>
						<div className="flex items-end">
							<label className="flex items-center gap-2 pb-2 text-sm">
								<Checkbox checked={submit} disabled={Boolean(selected) && !selected?.submittable} onChange={(e) => setSubmit(e.target.checked)} />
								{t("Submit documents after import (contracts and fee documents)")}
							</label>
						</div>
					</div>
					<div
						className="flex flex-col items-center gap-2 rounded-xl border-2 border-dashed border-border bg-surface-2 p-6 text-center"
						onDragOver={(e) => e.preventDefault()}
						onDrop={(e) => {
							e.preventDefault();
							setFiles((f) => [...f, ...Array.from(e.dataTransfer.files)]);
						}}
					>
						<FileUp className="size-6 text-muted-foreground" aria-hidden />
						<p className="text-sm">{t("Drop CSV, Excel or ZIP files here")}</p>
						<input
							ref={input}
							type="file"
							multiple
							accept=".csv,.xlsx,.xls,.zip"
							className="sr-only"
							onChange={(e) => {
								setFiles((f) => [...f, ...Array.from(e.target.files ?? [])]);
								e.target.value = "";
							}}
						/>
						<Button variant="outline" size="sm" onClick={() => input.current?.click()}>
							{t("Choose files")}
						</Button>
					</div>
					{files.length > 0 && (
						<ul className="divide-y divide-border/70 rounded-lg border border-border text-sm">
							{files.map((f, i) => (
								<li key={`${f.name}-${i}`} className="flex items-center justify-between gap-2 px-3 py-2">
									<span className="truncate" dir="auto">
										{f.name}
									</span>
									<span className="flex items-center gap-2 text-xs text-muted-foreground">
										{(f.size / 1024).toFixed(0)} KB
										<button type="button" aria-label={t("Remove")} onClick={() => setFiles((all) => all.filter((_x, j) => j !== i))}>
											<Trash2 className="size-4" />
										</button>
									</span>
								</li>
							))}
						</ul>
					)}
					{hasSingle && !doctype && <p className="text-xs text-muted-foreground">{t("Each file is matched to a document type by its name.")}</p>}
					<Button onClick={() => void run()} disabled={busy || files.length === 0}>
						{busy ? <Loader2 className="animate-spin" /> : <FileUp />}
						{t("Upload and check")}
					</Button>
				</CardBody>
			</Card>
			{results.flatMap((r, i) =>
				r.kind === "single" ? (
					[<SingleImport key={`s-${r.import}`} name={r.import} doctype={r.doctype} file={r.file} />]
				) : r.pack ? (
					[<PackView key={`p-${r.pack}`} pack={r.pack} initial={{ pack: r.pack, state: "waiting", items: r.items, skipped: r.skipped }} />]
				) : (
					[
						<Card key={`e-${i}`}>
							<CardBody className="text-sm text-danger">
								{t("No file of the ZIP matched a document type.")}
								<ul className="mt-2 text-xs">
									{r.skipped.map((s) => (
										<li key={s.file} dir="auto">
											{s.file}: {s.reason}
										</li>
									))}
								</ul>
							</CardBody>
						</Card>,
					]
				),
			)}
		</div>
	);
}
