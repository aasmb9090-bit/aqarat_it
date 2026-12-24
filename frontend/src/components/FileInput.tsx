import { Paperclip, Upload, X } from "lucide-react";
import * as React from "react";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { t } from "@/i18n";
import { upload } from "@/lib/api/client";

export const FILE_TYPES = ["Attach", "Attach Image"];

const fileName = (url: string) => decodeURIComponent(url.split("/").pop() ?? url);

/** A stored file: a thumbnail for images, otherwise the file name as a link. */
export function FileValue({ url, image }: { url: string; image?: boolean }) {
	if (image) {
		return (
			<a href={url} target="_blank" rel="noreferrer" className="inline-block">
				<img src={url} alt="" className="max-h-24 max-w-40 rounded-md border border-border bg-white object-contain" />
			</a>
		);
	}
	return (
		<a href={url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1.5 font-semibold text-primary hover:underline" dir="ltr">
			<Paperclip className="size-3.5 shrink-0" />
			<span className="truncate">{fileName(url)}</span>
		</a>
	);
}

/** Upload field: the chosen file is stored at once (aqarat_it.app_api.files) and its URL is the value of the field. */
export function FileInput({ id, value, onChange, image, disabled }: { id?: string; value: string; onChange: (url: string) => void; image?: boolean; disabled?: boolean }) {
	const [busy, setBusy] = React.useState(false);
	const pick = async (file: File | undefined) => {
		if (!file) return;
		setBusy(true);
		try {
			const form = new FormData();
			form.append("file", file);
			const r = await upload<{ file_url: string }>("files.upload", form);
			onChange(r.file_url);
		} catch (e) {
			toast.error(e instanceof Error ? e.message : t("Something went wrong"));
		} finally {
			setBusy(false);
		}
	};
	if (value) {
		return (
			<div className="flex flex-wrap items-center gap-3">
				<FileValue url={value} image={image} />
				{!disabled && (
					<Button type="button" variant="ghost" size="sm" onClick={() => onChange("")} aria-label={t("Remove")}>
						<X />
						{t("Remove")}
					</Button>
				)}
			</div>
		);
	}
	return (
		<label className="inline-flex cursor-pointer items-center gap-2 rounded-lg border border-dashed border-input bg-surface px-3 py-2 text-sm font-semibold text-muted-foreground hover:border-primary hover:text-primary">
			<Upload className="size-4" />
			{busy ? t("Uploading…") : image ? t("Choose an image") : t("Choose a file")}
			<input id={id} type="file" className="sr-only" accept={image ? "image/*" : undefined} disabled={disabled || busy} onChange={(e) => pick(e.target.files?.[0])} />
		</label>
	);
}
