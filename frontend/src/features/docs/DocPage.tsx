import { DateText } from "@/components/DateText";
import { useQuery } from "@tanstack/react-query";
import { Pencil, Printer, Send, Trash2, XCircle } from "lucide-react";
import * as React from "react";
import { toast } from "sonner";
import { Link, useNavigate, useParams } from "react-router-dom";
import { useBoot } from "@/app/boot";
import { FILE_TYPES, FileValue } from "@/components/FileInput";
import { ConfirmDialog } from "@/components/ConfirmDialog";
import { DataTable } from "@/components/DataTable";
import { DeskLink } from "@/components/DeskLink";
import { KeyValue, PageHeader } from "@/components/common";
import { EmptyState, QueryView } from "@/components/states";
import { StatusBadge } from "@/components/status";
import { Button } from "@/components/ui/button";
import { Card, CardBody, CardHeader } from "@/components/ui/layout";
import { t, tv } from "@/i18n";
import { useApiMutation } from "@/lib/api/hooks";
import { DOMAIN } from "@/lib/api/keys";
import { formatAmount } from "@/lib/format";
import { ActionDialog } from "./ActionDialog";
import { DocRowView } from "./DocListPage";
import { docKeys, docsApi, type ActionResult, type DocAction, type DocDetail } from "./api";
import { displayValue, NUMERIC_TYPES } from "./value";

/** Fill the {named} placeholders of a translated registry message. */
function fillNamed(text: string, values: Record<string, unknown> = {}): string {
	return text.replace(/\{(\w+)\}/g, (m, key: string) => (values[key] === undefined ? m : String(values[key])));
}

export function DocPage() {
	const { kind = "", name = "" } = useParams();
	const { boot } = useBoot();
	const known = boot.kinds.some((k) => k.kind === kind);
	const query = useQuery({ queryKey: docKeys.detail(kind, name), queryFn: () => docsApi.get(kind, name), enabled: known });
	if (!known) return <EmptyState className="mt-16" title={t("Page not found")} hint={t("The page you are looking for does not exist or was moved.")} />;
	return <QueryView query={query}>{(doc) => <DocBody doc={doc} />}</QueryView>;
}

function DocBody({ doc }: { doc: DocDetail }) {
	const navigate = useNavigate();
	const { boot } = useBoot();
	const cfg = boot.kinds.find((k) => k.kind === doc.kind);
	const [dialog, setDialog] = React.useState<"submit" | "cancel" | "delete" | null>(null);
	const [action, setAction] = React.useState<DocAction | null>(null);
	const submit = useApiMutation(() => docsApi.submit(doc.kind, doc.name), {
		invalidate: [...DOMAIN],
		success: t("Document submitted"),
		onSuccess: () => setDialog(null),
	});
	const cancel = useApiMutation(() => docsApi.cancel(doc.kind, doc.name), {
		invalidate: [...DOMAIN],
		success: t("Document cancelled"),
		onSuccess: () => setDialog(null),
	});
	const remove = useApiMutation(() => docsApi.remove(doc.kind, doc.name), {
		invalidate: [...DOMAIN],
		success: t("Deleted"),
		onSuccess: () => navigate(`/${doc.kind}`, { replace: true }),
	});
	const run = useApiMutation(({ a, params }: { a: DocAction; params: Record<string, unknown> }) => docsApi.action(doc.kind, doc.name, a.key, params), {
		invalidate: [...DOMAIN],
		onSuccess: (r: ActionResult) => {
			setAction(null);
			toast.success(r.message ? fillNamed(t(r.message), r.values) : t("Done"));
			if (r.result) {
				if (r.result.kind) navigate(`/${r.result.kind}/${encodeURIComponent(r.result.name)}`);
				else window.location.href = r.result.desk_url;
			}
		},
	});
	const perms = doc.permissions;
	const money = (v: number) => formatAmount(v, doc.currency);
	const busy = submit.isPending || cancel.isPending || remove.isPending || run.isPending;
	const start = (a: DocAction) => {
		if (a.params.length > 0 || a.confirm) setAction(a);
		else run.mutate({ a, params: {} });
	};
	return (
		<>
			<PageHeader
				back={{ to: `/${doc.kind}`, label: tv(cfg?.title ?? doc.singular) }}
				title={
					<span className="flex flex-wrap items-center gap-3">
						<span dir="auto">{doc.title}</span>
						<StatusBadge status={doc.status} />
					</span>
				}
				subtitle={
					<span className="tabular">
						{tv(doc.singular)} · {doc.name}
						{doc.date ? <> · <DateText value={doc.date} /></> : null}
					</span>
				}
				actions={
					<>
						{doc.actions.map((a) => (
							<Button
								key={a.key}
								variant={a.tone === "danger" ? "outline" : a.primary ? "default" : "outline"}
								className={a.tone === "danger" ? "border-danger/40 text-danger hover:bg-danger-soft" : undefined}
								disabled={busy}
								onClick={() => start(a)}
							>
								{tv(a.label)}
							</Button>
						))}
						{doc.shortcuts.map((s) => (
							<Button key={s.label} asChild variant="outline">
								<Link to={`/${s.kind}/new?prefill=${encodeURIComponent(JSON.stringify(s.prefill))}`}>{tv(s.label)}</Link>
							</Button>
						))}
						{perms.can_edit && (
							<Button asChild variant="outline">
								<Link to={`/${doc.kind}/${encodeURIComponent(doc.name)}/edit`}>
									<Pencil />
									{t("Edit")}
								</Link>
							</Button>
						)}
						{perms.can_submit && (
							<Button variant="outline" disabled={busy} onClick={() => setDialog("submit")}>
								<Send />
								{t("Submit")}
							</Button>
						)}
						{perms.can_cancel && (
							<Button variant="outline" disabled={busy} onClick={() => setDialog("cancel")}>
								<XCircle />
								{t("Cancel")}
							</Button>
						)}
						{perms.can_delete && (
							<Button variant="ghost" disabled={busy} onClick={() => setDialog("delete")} aria-label={t("Delete")}>
								<Trash2 />
							</Button>
						)}
						{doc.print_url && (
							<Button asChild variant="outline" size="sm">
								<a href={doc.print_url} target="_blank" rel="noreferrer">
									<Printer />
									{t("Print")}
								</a>
							</Button>
						)}
						{boot.user.is_staff && <DeskLink url={doc.desk_url} />}
					</>
				}
			/>
			<div className="grid gap-6 lg:grid-cols-3 [&>*]:min-w-0">
				<div className="space-y-6 lg:col-span-2">
					{doc.tables.map((tbl) => (
						<Card key={tbl.title}>
							<CardHeader title={tv(tbl.title)} count={tbl.rows.length} />
							<DataTable
								rows={tbl.rows}
								rowKey={(_, i) => String(i)}
								empty={<EmptyState title={t("No items")} />}
								columns={tbl.columns.map((c) => ({
									key: c.fieldname,
									header: tv(c.label),
									numeric: NUMERIC_TYPES.includes(c.fieldtype),
									render: (r: Record<string, unknown>) => (
										<span dir="auto">{FILE_TYPES.includes(c.fieldtype) && r[c.fieldname] ? <FileValue url={String(r[c.fieldname])} /> : c.fieldtype === "Date" && r[c.fieldname] ? <DateText value={String(r[c.fieldname])} /> : displayValue(c.fieldtype, r[c.fieldname], doc.currency)}</span>
									),
								}))}
							/>
						</Card>
					))}
					{doc.related.map((rel) => (
						<Card key={rel.title}>
							<CardHeader
								title={tv(rel.title)}
								count={rel.total}
								action={
									rel.total > rel.rows.length ? (
										<Button asChild variant="ghost" size="sm" className="text-primary hover:text-primary">
											<Link to={`/${rel.kind}?scope=all&lf=${encodeURIComponent(rel.link_field)}&lv=${encodeURIComponent(doc.name)}`}>{t("View all")}</Link>
										</Button>
									) : undefined
								}
							/>
							<CardBody className="py-0">
								<div className="divide-y divide-border/70">
									{rel.rows.map((r) => (
										<DocRowView key={r.name} kind={rel.kind} row={r} />
									))}
								</div>
							</CardBody>
						</Card>
					))}
				</div>
				<div className="space-y-6">
					{(doc.totals.length > 0 || doc.computed.length > 0) && (
						<Card>
							<CardHeader title={t("Summary")} />
							<CardBody className="py-2">
								<dl className="divide-y divide-border/70">
									{doc.totals.map((x) => (
										<KeyValue key={x.label} label={tv(x.label)}>
											{money(x.value)}
										</KeyValue>
									))}
									{doc.computed.map((x) => (
										<KeyValue key={x.label} label={tv(x.label)}>
											<span className="font-extrabold">{displayValue(x.type, x.value, boot.defaults.currency)}</span>
										</KeyValue>
									))}
								</dl>
							</CardBody>
						</Card>
					)}
					<Card>
						<CardHeader title={t("Details")} />
						<CardBody className="py-2">
							<dl className="divide-y divide-border/70">
								{doc.fields.map((f) => (
									<KeyValue key={f.label} label={tv(f.label)}>
										{f.to ? (
											<Link to={f.to} className="hover:text-primary" dir="auto">
												{String(f.value)}
											</Link>
										) : (
											<span dir="auto">{FILE_TYPES.includes(f.type) && f.value ? <FileValue url={String(f.value)} image={f.type === "Attach Image"} /> : f.type === "Date" && f.value ? <DateText value={String(f.value)} /> : displayValue(f.type, f.value, doc.currency)}</span>
										)}
									</KeyValue>
								))}
							</dl>
						</CardBody>
					</Card>
				</div>
			</div>
			<ActionDialog action={action} onClose={() => setAction(null)} pending={run.isPending} onRun={(a, params) => run.mutate({ a, params })} />
			<ConfirmDialog
				open={dialog === "submit"}
				onOpenChange={(o) => setDialog(o ? "submit" : null)}
				title={t("Submit this document?")}
				message={t("Submitting posts the document in ERPNext.")}
				confirmLabel={t("Submit")}
				pending={submit.isPending}
				onConfirm={() => submit.mutate(undefined)}
			/>
			<ConfirmDialog
				open={dialog === "cancel"}
				onOpenChange={(o) => setDialog(o ? "cancel" : null)}
				title={t("Cancel this document?")}
				message={t("Linked documents must be cancelled first.")}
				confirmLabel={t("Cancel")}
				destructive
				pending={cancel.isPending}
				onConfirm={() => cancel.mutate(undefined)}
			/>
			<ConfirmDialog
				open={dialog === "delete"}
				onOpenChange={(o) => setDialog(o ? "delete" : null)}
				title={t("Delete this document?")}
				message={t("A deleted draft cannot be restored.")}
				confirmLabel={t("Delete")}
				destructive
				pending={remove.isPending}
				onConfirm={() => remove.mutate(undefined)}
			/>
		</>
	);
}
