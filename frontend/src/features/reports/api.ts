// Column description shared by the report tables.
export interface ReportColumn {
	fieldname: string;
	label: string;
	fieldtype: string;
	options?: string | null;
	width?: number | null;
}
