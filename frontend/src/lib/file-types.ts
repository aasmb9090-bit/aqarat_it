// File types as shown on file chips (library, preview): one label and one palette tone per kind.

export type FileKind = "pdf" | "doc" | "xls" | "img" | "cad" | "kml" | "file";

export const FILE_KIND: Record<FileKind, { label: string; tone: string }> = {
	pdf: { label: "PDF", tone: "bg-danger-soft text-danger" },
	doc: { label: "DOC", tone: "bg-primary-soft text-primary" },
	xls: { label: "XLS", tone: "bg-success-soft text-success" },
	img: { label: "IMG", tone: "bg-accent-soft text-accent" },
	cad: { label: "CAD", tone: "bg-warning-soft text-warning" },
	kml: { label: "KML", tone: "bg-success-soft text-success" },
	file: { label: "FILE", tone: "bg-muted text-muted-foreground" },
};

/** The kind of a file from its name's extension. */
export function fileKind(name?: string | null): FileKind {
	const ext = (name?.split(".").pop() ?? "").toLowerCase();
	if (ext === "pdf") return "pdf";
	if (["doc", "docx"].includes(ext)) return "doc";
	if (["xls", "xlsx", "csv"].includes(ext)) return "xls";
	if (["png", "jpg", "jpeg", "webp", "heic", "gif", "bmp"].includes(ext)) return "img";
	if (["dwg", "dxf"].includes(ext)) return "cad";
	if (["kml", "kmz"].includes(ext)) return "kml";
	return "file";
}
