import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Plus, RotateCcw, Trash2 } from "lucide-react";
import * as React from "react";
import { toast } from "sonner";
import { Field } from "@/components/fields";
import { QueryView } from "@/components/states";
import { Button } from "@/components/ui/button";
import { Input, Select } from "@/components/ui/input";
import { Card, CardBody, CardHeader } from "@/components/ui/layout";
import { t, tv } from "@/i18n";
import { cn } from "@/lib/utils";
import { settingsApi, settingsKeys, type WorkflowDef, type WorkflowRule } from "./api";
import { CheckRow, onError } from "./common";

const NEW_RULE = (def: WorkflowDef): WorkflowRule => ({
	from_status: [def.statuses[0] ?? ""],
	action_label: "",
	to_status: def.statuses[1] ?? def.statuses[0] ?? "",
	min_level: "Technician",
	assign_to_me: 0,
	prompt_field: "",
	prompt_required: 0,
	is_primary: 0,
	tone: "default",
	enabled: 1,
});

function RuleCard({ def, rule, index, onChange, onRemove }: { def: WorkflowDef; rule: WorkflowRule; index: number; onChange: (r: WorkflowRule) => void; onRemove: () => void }) {
	const set = (patch: Partial<WorkflowRule>) => onChange({ ...rule, ...patch });
	return (
		<div className={cn("space-y-3 rounded-xl border border-border bg-surface-2 p-4", !rule.enabled && "opacity-60")}>
			<div className="flex items-start justify-between gap-3">
				<span className="grid size-7 place-items-center rounded-full bg-primary-soft text-meta font-extrabold text-primary">{index + 1}</span>
				<div className="flex items-center gap-3">
					<CheckRow label={t("Enabled")} checked={Boolean(rule.enabled)} onChange={(v) => set({ enabled: v ? 1 : 0 })} />
					<Button variant="ghost" size="sm" onClick={onRemove} aria-label={t("Delete")}>
						<Trash2 />
					</Button>
				</div>
			</div>
			<div className="grid gap-3 md:grid-cols-3">
				<Field label={t("Button")} htmlFor={`r${index}-label`} required>
					<Input id={`r${index}-label`} dir="auto" value={rule.action_label} onChange={(e) => set({ action_label: e.target.value })} />
				</Field>
				<Field label={t("To status")} htmlFor={`r${index}-to`}>
					<Select id={`r${index}-to`} value={rule.to_status} onChange={(e) => set({ to_status: e.target.value })}>
						{def.statuses.map((s) => (
							<option key={s} value={s}>
								{tv(s)}
							</option>
						))}
					</Select>
				</Field>
				<Field label={t("Minimum access level")} htmlFor={`r${index}-level`}>
					<Select id={`r${index}-level`} value={rule.min_level} onChange={(e) => set({ min_level: e.target.value })}>
						{["Technician", "Limited Administrator", "Administrator"].map((l) => (
							<option key={l} value={l}>
								{tv(l)}
							</option>
						))}
					</Select>
				</Field>
			</div>
			<div>
				<div className="mb-1 text-label font-semibold">{t("Available when the status is")}</div>
				<div className="flex flex-wrap gap-x-4">
					{def.statuses.map((s) => (
						<CheckRow
							key={s}
							label={tv(s)}
							checked={rule.from_status.includes(s)}
							onChange={(v) => set({ from_status: v ? [...rule.from_status, s] : rule.from_status.filter((x) => x !== s) })}
						/>
					))}
				</div>
			</div>
			<div className="grid gap-3 md:grid-cols-2">
				<Field label={t("Ask for before the change")} htmlFor={`r${index}-ask`}>
					<Select id={`r${index}-ask`} value={rule.prompt_field} onChange={(e) => set({ prompt_field: e.target.value, prompt_required: e.target.value ? rule.prompt_required : 0 })}>
						<option value="">{t("Nothing")}</option>
						{def.prompt_fields.map((f) => (
							<option key={f.fieldname} value={f.fieldname}>
								{tv(f.label)}
							</option>
						))}
					</Select>
				</Field>
				<Field label={t("Style")} htmlFor={`r${index}-tone`}>
					<Select id={`r${index}-tone`} value={rule.tone} onChange={(e) => set({ tone: e.target.value })}>
						<option value="default">{t("Normal")}</option>
						<option value="danger">{t("Warning (red)")}</option>
					</Select>
				</Field>
			</div>
			<div className="flex flex-wrap gap-x-6">
				<CheckRow label={t("Required")} checked={Boolean(rule.prompt_required)} disabled={!rule.prompt_field} onChange={(v) => set({ prompt_required: v ? 1 : 0 })} />
				{def.doctype === "Support Ticket" && <CheckRow label={t("Assign to the user")} checked={Boolean(rule.assign_to_me)} onChange={(v) => set({ assign_to_me: v ? 1 : 0 })} />}
				<CheckRow label={t("Main button")} checked={Boolean(rule.is_primary)} onChange={(v) => set({ is_primary: v ? 1 : 0 })} />
			</div>
		</div>
	);
}

export function WorkflowTab() {
	const qc = useQueryClient();
	const query = useQuery({ queryKey: settingsKeys.workflow, queryFn: settingsApi.workflow });
	const [doctype, setDoctype] = React.useState("Support Ticket");
	const [rules, setRules] = React.useState<WorkflowRule[]>([]);
	const def = query.data?.workflows.find((w) => w.doctype === doctype);
	React.useEffect(() => {
		if (def) setRules(def.rules);
	}, [def]);
	const apply = (data: WorkflowDef) => {
		qc.setQueryData(settingsKeys.workflow, (old: typeof query.data) => old && { ...old, workflows: old.workflows.map((w) => (w.doctype === data.doctype ? data : w)) });
		setRules(data.rules);
	};
	const save = useMutation({
		mutationFn: () => settingsApi.saveWorkflow(doctype, rules),
		onSuccess: (data) => {
			apply(data);
			toast.success(t("Workflow saved"));
		},
		onError,
	});
	const reset = useMutation({
		mutationFn: () => settingsApi.resetWorkflow(doctype),
		onSuccess: (data) => {
			apply(data);
			toast.success(t("Default workflow restored"));
		},
		onError,
	});
	return (
		<QueryView query={query}>
			{(data) => (
				<Card>
					<CardHeader title={t("Workflow of requests and inquiries")} description={t("Each rule is a button on the record. It also decides who may change the status, in ERPNext as well. Administrators are never blocked.")} />
					<CardBody className="space-y-4">
						<div className="flex flex-wrap gap-2">
							{data.workflows.map((w) => (
								<Button key={w.doctype} size="sm" variant={w.doctype === doctype ? "default" : "outline"} onClick={() => setDoctype(w.doctype)}>
									{tv(w.doctype === "Support Ticket" ? "Tickets" : w.doctype === "Hardware Request" ? "Hardware requests" : "Access requests")}
								</Button>
							))}
						</div>
						{def && (
							<>
								<p className="text-meta text-muted-foreground">
									{t("Statuses")}: {def.statuses.map((s) => tv(s)).join(" · ")}
								</p>
								{rules.length === 0 && <p className="py-4 text-center text-sm text-muted-foreground">{t("No rules: nothing restricts the status of these records and there are no status buttons.")}</p>}
								<div className="space-y-3">
									{rules.map((r, i) => (
										<RuleCard key={i} def={def} rule={r} index={i} onChange={(nr) => setRules(rules.map((x, j) => (j === i ? nr : x)))} onRemove={() => setRules(rules.filter((_, j) => j !== i))} />
									))}
								</div>
								<div className="flex flex-wrap justify-between gap-2">
									<div className="flex gap-2">
										<Button variant="outline" size="sm" onClick={() => setRules([...rules, NEW_RULE(def)])}>
											<Plus />
											{t("Add a rule")}
										</Button>
										<Button variant="ghost" size="sm" disabled={reset.isPending} onClick={() => reset.mutate()}>
											<RotateCcw />
											{t("Restore the default workflow")}
										</Button>
									</div>
									<Button disabled={save.isPending} onClick={() => save.mutate()}>
										{t("Save")}
									</Button>
								</div>
							</>
						)}
					</CardBody>
				</Card>
			)}
		</QueryView>
	);
}
