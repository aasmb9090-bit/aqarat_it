import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ExternalLink, UserPlus, UsersRound } from "lucide-react";
import * as React from "react";
import { toast } from "sonner";
import { Field } from "@/components/fields";
import { Avatar, SearchInput } from "@/components/common";
import { QueryView } from "@/components/states";
import { Button } from "@/components/ui/button";
import { Dialog, DialogBody, DialogContent, DialogFooter, DialogHeader } from "@/components/ui/dialog";
import { Input, Select } from "@/components/ui/input";
import { Badge, Card, CardBody, CardHeader } from "@/components/ui/layout";
import { t, tv } from "@/i18n";
import { useDebounced } from "@/lib/hooks";
import { type AppUser, type CapabilityKey, type Level, type SettingsOverview, settingsApi } from "./api";
import { capLabel, CheckRow, LEVEL_HINT, LEVEL_LABEL, LEVEL_TONE, onError } from "./common";

const USERS_KEY = ["settings", "users"];

/** Level picker with the capability ticks of a limited administrator. Shared by the edit and the create dialogs. */
function AccessFields({
	overview,
	level,
	caps,
	onLevel,
	onCaps,
}: {
	overview: SettingsOverview;
	level: Level;
	caps: CapabilityKey[];
	onLevel: (l: Level) => void;
	onCaps: (c: CapabilityKey[]) => void;
}) {
	const levels: Level[] = [...overview.levels].reverse();
	return (
		<div className="space-y-3">
			<Field label={t("Access level")} htmlFor="u-level" hint={t(LEVEL_HINT[level])}>
				<Select id="u-level" value={level} onChange={(e) => onLevel(e.target.value as Level)}>
					{levels.map((l) => (
						<option key={l} value={l}>
							{t(LEVEL_LABEL[l])}
						</option>
					))}
					<option value="none">{t(LEVEL_LABEL.none)}</option>
				</Select>
			</Field>
			{level === "limited" && (
				<div className="rounded-lg border border-border bg-surface-2 px-3 py-2">
					<div className="mb-1 text-meta font-bold uppercase tracking-wide text-muted-foreground">{t("What this administrator may manage")}</div>
					{overview.capabilities.map((c) => (
						<CheckRow
							key={c.key}
							label={t(capLabel(c.key))}
							checked={caps.includes(c.key)}
							onChange={(v) => onCaps(v ? [...caps, c.key] : caps.filter((x) => x !== c.key))}
						/>
					))}
				</div>
			)}
		</div>
	);
}

function EditDialog({ user, overview, onClose }: { user: AppUser; overview: SettingsOverview; onClose: () => void }) {
	const qc = useQueryClient();
	const [level, setLevel] = React.useState<Level>(user.level);
	const [caps, setCaps] = React.useState<CapabilityKey[]>(user.capabilities);
	const done = () => {
		qc.invalidateQueries({ queryKey: USERS_KEY });
		onClose();
	};
	const save = useMutation({
		mutationFn: () => settingsApi.setAccess(user.name, level, caps),
		onSuccess: () => {
			toast.success(t("Access updated"));
			done();
		},
		onError,
	});
	const toggle = useMutation({
		mutationFn: () => settingsApi.setEnabled(user.name, !user.enabled),
		onSuccess: () => {
			toast.success(user.enabled ? t("Account disabled") : t("Account enabled"));
			done();
		},
		onError,
	});
	const locked = user.system_manager;
	return (
		<Dialog open onOpenChange={(open) => !open && onClose()}>
			<DialogContent size="sm">
				<DialogHeader title={user.full_name} description={user.name} />
				<DialogBody>
					{locked ? (
						<p className="text-sm text-muted-foreground">{t("This is a System Manager account; it always has administrator access. Change it in ERPNext.")}</p>
					) : (
						<AccessFields overview={overview} level={level} caps={caps} onLevel={setLevel} onCaps={setCaps} />
					)}
					{overview.admin && (
						<a className="inline-flex items-center gap-1.5 text-sm font-semibold text-primary hover:underline" href={`/app/user/${encodeURIComponent(user.name)}`} target="_blank" rel="noreferrer">
							<ExternalLink className="size-3.5" />
							{t("Open the ERPNext user")}
						</a>
					)}
				</DialogBody>
				<DialogFooter>
					<Button variant="outline" disabled={toggle.isPending} onClick={() => toggle.mutate()}>
						{user.enabled ? t("Disable account") : t("Enable account")}
					</Button>
					{!locked && (
						<Button disabled={save.isPending} onClick={() => save.mutate()}>
							{t("Save")}
						</Button>
					)}
				</DialogFooter>
			</DialogContent>
		</Dialog>
	);
}

function CreateDialog({ overview, onClose }: { overview: SettingsOverview; onClose: () => void }) {
	const qc = useQueryClient();
	const [v, setV] = React.useState({ email: "", first_name: "", last_name: "", send_welcome_email: 0 });
	const [level, setLevel] = React.useState<Level>("user");
	const [caps, setCaps] = React.useState<CapabilityKey[]>([]);
	const create = useMutation({
		mutationFn: () => settingsApi.createUser({ ...v, level, capabilities: caps }),
		onSuccess: () => {
			toast.success(t("User created"));
			qc.invalidateQueries({ queryKey: USERS_KEY });
			onClose();
		},
		onError,
	});
	return (
		<Dialog open onOpenChange={(open) => !open && onClose()}>
			<DialogContent size="sm">
				<DialogHeader title={t("Add a user")} description={t("Creates the account in ERPNext and gives it help desk access.")} />
				<DialogBody>
					<Field label={t("E-mail")} htmlFor="c-email" required>
						<Input id="c-email" type="email" dir="ltr" value={v.email} onChange={(e) => setV({ ...v, email: e.target.value })} />
					</Field>
					<div className="grid gap-3 sm:grid-cols-2">
						<Field label={t("First name")} htmlFor="c-first" required>
							<Input id="c-first" value={v.first_name} onChange={(e) => setV({ ...v, first_name: e.target.value })} />
						</Field>
						<Field label={t("Last name")} htmlFor="c-last">
							<Input id="c-last" value={v.last_name} onChange={(e) => setV({ ...v, last_name: e.target.value })} />
						</Field>
					</div>
					<AccessFields overview={overview} level={level} caps={caps} onLevel={setLevel} onCaps={setCaps} />
					<CheckRow label={t("Send the welcome e-mail with the password link")} checked={Boolean(v.send_welcome_email)} onChange={(c) => setV({ ...v, send_welcome_email: c ? 1 : 0 })} />
				</DialogBody>
				<DialogFooter>
					<Button variant="outline" onClick={onClose}>
						{t("Cancel")}
					</Button>
					<Button disabled={create.isPending || !v.email || !v.first_name} onClick={() => create.mutate()}>
						{t("Create")}
					</Button>
				</DialogFooter>
			</DialogContent>
		</Dialog>
	);
}

function GrantDialog({ count, sample, onClose }: { count: number; sample: string[]; onClose: () => void }) {
	const qc = useQueryClient();
	const grant = useMutation({
		mutationFn: () => settingsApi.grantEmployees(false),
		onSuccess: (r) => {
			toast.success(t("{0} users were given access", r.count));
			qc.invalidateQueries({ queryKey: USERS_KEY });
			onClose();
		},
		onError,
	});
	return (
		<Dialog open onOpenChange={(open) => !open && onClose()}>
			<DialogContent size="sm">
				<DialogHeader title={t("Give access to all employees")} />
				<DialogBody>
					<p className="text-sm">{t("{0} ERPNext users have no help desk access yet. They will become Users: they can submit tickets and requests and see their own records.", count)}</p>
					{sample.length > 0 && (
						<p className="text-meta text-muted-foreground" dir="ltr">
							{sample.join(", ")}
							{count > sample.length ? " …" : ""}
						</p>
					)}
				</DialogBody>
				<DialogFooter>
					<Button variant="outline" onClick={onClose}>
						{t("Cancel")}
					</Button>
					<Button disabled={grant.isPending || count === 0} onClick={() => grant.mutate()}>
						{t("Give access")}
					</Button>
				</DialogFooter>
			</DialogContent>
		</Dialog>
	);
}

export function UsersTab({ overview }: { overview: SettingsOverview }) {
	const [text, setText] = React.useState("");
	const [level, setLevel] = React.useState("");
	const search = useDebounced(text.trim(), 250);
	const [editing, setEditing] = React.useState<AppUser | null>(null);
	const [creating, setCreating] = React.useState(false);
	const [grantPreview, setGrantPreview] = React.useState<{ count: number; sample: string[] } | null>(null);
	const query = useQuery({ queryKey: [...USERS_KEY, search, level], queryFn: () => settingsApi.users(search, level) });
	const preview = useMutation({ mutationFn: () => settingsApi.grantEmployees(true), onSuccess: setGrantPreview, onError });
	return (
		<>
			<Card>
				<CardHeader
					title={t("ERPNext users")}
					icon={<UsersRound />}
					description={t("Access follows the user's ERPNext account. The roles set here also apply in ERPNext.")}
					action={
						<div className="flex flex-wrap gap-2">
							<Button variant="outline" size="sm" disabled={preview.isPending} onClick={() => preview.mutate()}>
								{t("Give access to all employees")}
							</Button>
							<Button size="sm" onClick={() => setCreating(true)}>
								<UserPlus />
								{t("Add a user")}
							</Button>
						</div>
					}
				/>
				<CardBody className="space-y-3">
					<div className="flex flex-wrap items-center gap-2">
						<SearchInput value={text} onChange={setText} placeholder={t("Search users")} className="min-w-52 flex-1" />
						<Select value={level} onChange={(e) => setLevel(e.target.value)} className="w-auto" aria-label={t("Access level")}>
							<option value="">{t("All levels")}</option>
							{(["administrator", "limited", "technician", "user", "none"] as Level[]).map((l) => (
								<option key={l} value={l}>
									{t(LEVEL_LABEL[l])}
									{query.data ? ` (${query.data.counts[l]})` : ""}
								</option>
							))}
						</Select>
					</div>
					<QueryView query={query}>
						{(data) =>
							data.users.length === 0 ? (
								<p className="py-6 text-center text-sm text-muted-foreground">{t("No users found")}</p>
							) : (
								<ul className="divide-y divide-border/70">
									{data.users.map((u) => (
										<li key={u.name}>
											<button type="button" onClick={() => setEditing(u)} className="flex w-full items-center justify-between gap-3 py-3 text-start hover:text-primary">
												<Avatar name={u.employee.employee_name || u.full_name} image={u.image} size="lg" />
												<span className="min-w-0 flex-1">
													<span className="block truncate font-bold" dir="auto">
														{u.employee.employee_name || u.full_name}
													</span>
													<span className="block truncate text-meta text-muted-foreground" dir="auto">
														{[u.name, u.employee.department, u.employee.designation].filter(Boolean).join(" · ")}
													</span>
													{u.level === "limited" && u.capabilities.length > 0 && (
														<span className="block truncate text-meta text-muted-foreground">{u.capabilities.map((c) => t(capLabel(c))).join(" · ")}</span>
													)}
												</span>
												<span className="flex shrink-0 items-center gap-2">
													{!u.enabled && <Badge tone="danger">{t("Disabled")}</Badge>}
													<Badge tone={LEVEL_TONE[u.level]}>{tv(LEVEL_LABEL[u.level])}</Badge>
												</span>
											</button>
										</li>
									))}
								</ul>
							)
						}
					</QueryView>
				</CardBody>
			</Card>
			{editing && <EditDialog user={editing} overview={overview} onClose={() => setEditing(null)} />}
			{creating && <CreateDialog overview={overview} onClose={() => setCreating(false)} />}
			{grantPreview && <GrantDialog count={grantPreview.count} sample={grantPreview.sample} onClose={() => setGrantPreview(null)} />}
		</>
	);
}
