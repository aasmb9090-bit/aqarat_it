// Hijri (Umm al-Qura) dates from the browser's own calendar data; no tables to maintain.
const FMT = new Intl.DateTimeFormat("en-u-ca-islamic-umalqura-nu-latn", { day: "numeric", month: "numeric", year: "numeric" });

export const HIJRI_MONTHS = [
	"محرم",
	"صفر",
	"ربيع الأول",
	"ربيع الآخر",
	"جمادى الأولى",
	"جمادى الآخرة",
	"رجب",
	"شعبان",
	"رمضان",
	"شوال",
	"ذو القعدة",
	"ذو الحجة",
];

export interface HijriParts {
	year: number;
	month: number;
	day: number;
}

function utc(iso: string): number | null {
	const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(iso);
	return m ? Date.UTC(Number(m[1]), Number(m[2]) - 1, Number(m[3]), 12) : null;
}

function partsOf(ms: number): HijriParts {
	const out: Record<string, number> = {};
	for (const p of FMT.formatToParts(new Date(ms))) if (p.type !== "literal") out[p.type] = Number(p.value);
	return { year: out.year ?? 0, month: out.month ?? 0, day: out.day ?? 0 };
}

/** Hijri parts of a YYYY-MM-DD (or datetime) string; null when it is not a date. */
export function toHijri(iso?: string | null): HijriParts | null {
	const ms = iso ? utc(iso) : null;
	return ms === null ? null : partsOf(ms);
}

const cmp = (a: HijriParts, b: HijriParts) => a.year - b.year || a.month - b.month || a.day - b.day;

/** Gregorian YYYY-MM-DD of a Hijri date; null when that day does not exist (day 30 of a 29-day month, etc.). */
export function fromHijri(h: HijriParts): string | null {
	if (h.year < 1300 || h.year > 1600 || h.month < 1 || h.month > 12 || h.day < 1 || h.day > 30) return null;
	// 354.367 days per Hijri year; start from an estimate and walk to the exact day.
	const days = Math.round((h.year - 1) * 354.367 + (h.month - 1) * 29.53 + (h.day - 1));
	let ms = Date.UTC(622, 6, 16, 12) + days * 86_400_000;
	for (let i = 0; i < 60; i++) {
		const c = cmp(partsOf(ms), h);
		if (c === 0) return new Date(ms).toISOString().slice(0, 10);
		ms += (c > 0 ? -1 : 1) * 86_400_000;
	}
	return null;
}

export function formatHijri(iso?: string | null): string {
	const h = toHijri(iso);
	return h && h.year > 0 ? `${h.day} ${HIJRI_MONTHS[h.month - 1]} ${h.year} هـ` : "";
}
