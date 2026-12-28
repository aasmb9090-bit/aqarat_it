import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import * as React from "react";
import { toast } from "sonner";
import { Field } from "@/components/fields";
import { QueryView } from "@/components/states";
import { Button } from "@/components/ui/button";
import { Input, Select, Textarea } from "@/components/ui/input";
import { Card, CardBody, CardHeader } from "@/components/ui/layout";
import { t } from "@/i18n";
import { type AppUser, type GeneralSettings, settingsApi, settingsKeys } from "./api";
import { CheckRow, onError } from "./common";

const TEXT: { key: keyof GeneralSettings; label: string; area?: boolean; ltr?: boolean }[] = [
	{ key: "support_email", label: "Support e-mail", ltr: true },
	{ key: "support_phone", label: "Support phone / extension", ltr: true },
	{ key: "whatsapp", label: "WhatsApp number", ltr: true },
	{ key: "location", label: "Support desk location" },
	{ key: "working_hours", label: "Working hours", area: true },
	{ key: "notice_en", label: "Notice before submitting (English)", area: true },
	{ key: "notice_ar", label: "Notice before submitting (Arabic)", area: true },
];

const CHECKS: { key: keyof GeneralSettings; label: string }[] = [
	{ key: "notify_new_tickets", label: "E-mail the support address when a ticket is opened" },
	{ key: "notify_requester", label: "E-mail the requester when a ticket or request changes status" },
	{ key: "notify_assignee", label: "E-mail the technician when a ticket is assigned to them" },
	{ key: "notify_new_requests", label: "E-mail the administrators when a hardware or access request is submitted" },
	{ key: "digest_overdue_tickets", label: "Daily list of overdue tickets" },
	{ key: "digest_warranty", label: "Weekly list of warranties that are ending" },
	{ key: "digest_contracts", label: "Weekly list of contracts that are ending" },
];

/** One form for two tabs: the contact details and notices (part = general) and the e-mails (part = notifications). */
export function GeneralTab({ part }: { part: "general" | "notifications" }) {
	const qc = useQueryClient();
	const query = useQuery({ queryKey: settingsKeys.general, queryFn: settingsApi.general });
	const [form, setForm] = React.useState<GeneralSettings | null>(null);
	React.useEffect(() => {
		if (query.data) setForm(query.data);
	}, [query.data]);
	const save = useMutation({
		mutationFn: (values: Partial<GeneralSettings>) => settingsApi.saveGeneral(values),
		onSuccess: (data) => {
			qc.setQueryData(settingsKeys.general, data);
			qc.invalidateQueries({ queryKey: ["portal", "contact"] });
			toast.success(t("Settings saved"));
		},
		onError,
	});
	const staff = useQuery({
		queryKey: ["settings", "staff-users"],
		queryFn: () => settingsApi.users("", ""),
		enabled: part === "general",
	});
	const officers: AppUser[] = (staff.data?.users ?? []).filter(
		(u) => u.enabled && u.level !== "user" && u.level !== "none",
	);
	const set = <K extends keyof GeneralSettings>(key: K, value: GeneralSettings[K]) =>
		setForm((f) => (f ? { ...f, [key]: value } : f));
	return (
		<QueryView query={query}>
			{() =>
				form && (
					<Card>
						<CardHeader
							title={part === "general" ? t("Contact details and notices") : t("Notifications")}
						/>
						<CardBody className="space-y-4">
							{part === "general" ? (
								<div className="grid gap-4 md:grid-cols-2">
									{TEXT.map((f) => (
										<Field key={f.key} label={t(f.label)} htmlFor={`g-${f.key}`}>
											{f.area ? (
												<Textarea
													id={`g-${f.key}`}
													rows={3}
													dir="auto"
													value={String(form[f.key] ?? "")}
													onChange={(e) => set(f.key, e.target.value as never)}
												/>
											) : (
												<Input
													id={`g-${f.key}`}
													dir={f.ltr ? "ltr" : "auto"}
													value={String(form[f.key] ?? "")}
													onChange={(e) => set(f.key, e.target.value as never)}
												/>
											)}
										</Field>
									))}
									<div className="md:col-span-2">
										<CheckRow
											label={t("Also copy the ERPNext departments into the list of departments")}
											hint={t(
												"Off by default: the list of departments is the company's own list, kept in Departments.",
											)}
											checked={Boolean(form.sync_erpnext_departments)}
											onChange={(v) => set("sync_erpnext_departments", (v ? 1 : 0) as never)}
										/>
									</div>
									<Field
										label={t("Custody officer")}
										htmlFor="g-custody"
										hint={t(
											"Receives the e-mail of a device handover when 'send to the custody officer' is ticked.",
										)}
									>
										<Select
											id="g-custody"
											value={form.custody_officer ?? ""}
											onChange={(e) => set("custody_officer", e.target.value)}
										>
											<option value="">{t("Nobody")}</option>
											{officers.map((u) => (
												<option key={u.name} value={u.name}>
													{u.full_name}
												</option>
											))}
										</Select>
									</Field>
								</div>
							) : (
								<>
									<div className="grid gap-x-8 md:grid-cols-2">
										{CHECKS.map((c) => (
											<CheckRow
												key={c.key}
												label={t(c.label)}
												checked={Boolean(form[c.key])}
												onChange={(v) => set(c.key, (v ? 1 : 0) as never)}
											/>
										))}
									</div>
									<div className="grid gap-4 md:grid-cols-2">
										<Field label={t("Send the lists to")} htmlFor="g-recipients">
											<Select
												id="g-recipients"
												value={form.digest_recipients}
												onChange={(e) => set("digest_recipients", e.target.value)}
											>
												<option value="Administrators">{t("Administrators")}</option>
												<option value="Administrators and limited administrators">
													{t("Administrators and limited administrators")}
												</option>
											</Select>
										</Field>
										<Field
											label={t("Warn about warranties expiring within (days)")}
											htmlFor="g-days"
										>
											<Input
												id="g-days"
												type="number"
												min={1}
												max={730}
												value={form.warranty_alert_days}
												onChange={(e) => set("warranty_alert_days", Number(e.target.value))}
											/>
										</Field>
									</div>
								</>
							)}
							<div className="flex justify-end">
								<Button disabled={save.isPending} onClick={() => save.mutate(form)}>
									{t("Save")}
								</Button>
							</div>
						</CardBody>
					</Card>
				)
			}
		</QueryView>
	);
}
