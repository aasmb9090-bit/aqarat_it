// aqarat_it.app_api.settings - Settings: users and access, workflow, report access, notifications.
import { call } from "@/lib/api/client";

export type Level = "administrator" | "limited" | "technician" | "user" | "none";
export type CapabilityKey = "tickets" | "assets" | "contracts" | "reports" | "users";

export interface SettingsOverview {
	admin: boolean;
	users: boolean;
	levels: Exclude<Level, "none">[];
	capabilities: { key: CapabilityKey; role: string }[];
	has_employee: boolean;
}

export interface AppUser {
	name: string;
	full_name: string;
	enabled: boolean;
	image?: string | null;
	level: Level;
	capabilities: CapabilityKey[];
	system_manager: boolean;
	employee: { employee_name?: string; department?: string; designation?: string; company?: string };
}

export interface GeneralSettings {
	support_email: string;
	support_phone: string;
	whatsapp: string;
	working_hours: string;
	location: string;
	notice_en: string;
	notice_ar: string;
	custody_officer: string;
	sync_erpnext_departments: number;
	notify_new_tickets: number;
	notify_requester: number;
	notify_assignee: number;
	notify_new_requests: number;
	notify_handover: number;
	digest_overdue_tickets: number;
	digest_warranty: number;
	digest_contracts: number;
	digest_recipients: string;
	warranty_alert_days: number;
}

export interface WorkflowRule {
	from_status: string[];
	action_label: string;
	to_status: string;
	min_level: string;
	assign_to_me: number;
	prompt_field: string;
	prompt_required: number;
	is_primary: number;
	tone: string;
	enabled: number;
}

export interface WorkflowDef {
	doctype: string;
	statuses: string[];
	prompt_fields: { fieldname: string; label: string }[];
	rules: WorkflowRule[];
}

export interface ReportAccess {
	name: string;
	ref_doctype?: string | null;
	disabled: boolean;
	limited: boolean;
	technician: boolean;
	user: boolean;
}

export const settingsKeys = {
	overview: ["settings", "overview"] as const,
	general: ["settings", "general"] as const,
	users: (q: string, level: string) => ["settings", "users", q, level] as const,
	workflow: ["settings", "workflow"] as const,
	reports: ["settings", "reports"] as const,
};

const json = (v: unknown) => JSON.stringify(v);

export const settingsApi = {
	overview: () => call<SettingsOverview>("settings.overview"),
	general: () => call<GeneralSettings>("settings.get_settings"),
	saveGeneral: (values: Partial<GeneralSettings>) => call<GeneralSettings>("settings.save_settings", { values: json(values) }),
	users: (search: string, level: string) =>
		call<{ users: AppUser[]; counts: Record<Level, number> }>("settings.list_users", { search, level }),
	setAccess: (user: string, level: Level, capabilities: CapabilityKey[]) =>
		call<AppUser>("settings.set_access", { user, level, capabilities: json(capabilities) }),
	createUser: (v: { email: string; first_name: string; last_name: string; level: Level; capabilities: CapabilityKey[]; send_welcome_email: number }) =>
		call<AppUser>("settings.create_user", { ...v, capabilities: json(v.capabilities) }),
	setEnabled: (user: string, enabled: boolean) => call<{ name: string }>("settings.set_enabled", { user, enabled: enabled ? 1 : 0 }),
	grantEmployees: (dryRun: boolean) => call<{ count: number; sample: string[] }>("settings.grant_employees", { dry_run: dryRun ? 1 : 0 }),
	workflow: () => call<{ workflows: WorkflowDef[]; levels: string[] }>("settings.get_workflow"),
	saveWorkflow: (doctype: string, rules: WorkflowRule[]) => call<WorkflowDef>("settings.save_workflow", { doctype, rules: json(rules) }),
	resetWorkflow: (doctype: string) => call<WorkflowDef>("settings.reset_workflow", { doctype }),
	reports: () => call<{ reports: ReportAccess[] }>("settings.get_report_access"),
	saveReport: (r: ReportAccess) =>
		call<{ reports: ReportAccess[] }>("settings.save_report_access", {
			report: r.name,
			limited: r.limited ? 1 : 0,
			technician: r.technician ? 1 : 0,
			user: r.user ? 1 : 0,
			disabled: r.disabled ? 1 : 0,
		}),
};
