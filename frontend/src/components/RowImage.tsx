/** The logo / photo of a record (vendor logo, technician photo) beside its title in lists. */
export function RowImage({ src }: { src?: string | null }) {
	if (!src) return null;
	return <img src={src} alt="" loading="lazy" className="size-9 shrink-0 rounded-md border border-border bg-white object-contain" />;
}
