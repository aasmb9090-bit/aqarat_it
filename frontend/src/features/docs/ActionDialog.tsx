// Asks for the parameters of a registry action (date, amount, reason ...) and runs it.
import * as React from "react";
import { Field } from "@/components/fields";
import { Button } from "@/components/ui/button";
import { Dialog, DialogBody, DialogContent, DialogFooter, DialogHeader } from "@/components/ui/dialog";
import { t, tv } from "@/i18n";
import type { ActionParam, DocAction, FormField } from "./api";
import { FieldInput } from "./FormInputs";

function asField(p: ActionParam): FormField {
	return {
		fieldname: p.name,
		label: p.label,
		fieldtype: p.type,
		reqd: p.reqd ? 1 : 0,
		read_only: 0,
		options: p.options,
	};
}

/** One dialog for every action: confirm text, parameters, or both. */
export function ActionDialog({
	action,
	onClose,
	pending,
	onRun,
}: {
	action: DocAction | null;
	onClose: () => void;
	pending: boolean;
	onRun: (action: DocAction, params: Record<string, unknown>) => void;
}) {
	const [values, setValues] = React.useState<Record<string, unknown>>({});
	const [touched, setTouched] = React.useState(false);
	React.useEffect(() => {
		if (!action) return;
		setValues(Object.fromEntries(action.params.map((p) => [p.name, p.default ?? ""])));
		setTouched(false);
	}, [action]);

	if (!action) return null;
	const missing = action.params.filter((p) => p.reqd && (values[p.name] === "" || values[p.name] === null || values[p.name] === undefined));
	return (
		<Dialog open onOpenChange={(open) => !open && onClose()}>
			<DialogContent size="sm">
				<DialogHeader title={tv(action.label)} />
				<DialogBody>
					{action.confirm && <p className="text-sm text-muted-foreground">{tv(action.confirm)}</p>}
					{action.params.map((p) => (
						<Field
							key={p.name}
							label={tv(p.label)}
							htmlFor={`a-${p.name}`}
							required={Boolean(p.reqd)}
							error={touched && missing.includes(p) ? t("Required") : undefined}
						>
							<FieldInput
								id={`a-${p.name}`}
								field={asField(p)}
								value={values[p.name]}
								onChange={(v) => setValues((cur) => ({ ...cur, [p.name]: v }))}
							/>
						</Field>
					))}
				</DialogBody>
				<DialogFooter>
					<Button variant="outline" onClick={onClose}>
						{t("Cancel")}
					</Button>
					<Button
						variant={action.tone === "danger" ? "destructive" : "default"}
						disabled={pending}
						onClick={() => {
							setTouched(true);
							if (missing.length === 0) onRun(action, values);
						}}
					>
						{tv(action.label)}
					</Button>
				</DialogFooter>
			</DialogContent>
		</Dialog>
	);
}
