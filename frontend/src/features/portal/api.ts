// aqarat_it.app_api.helpdesk - FAQ and contact details.
import { call } from "@/lib/api/client";

export interface ContactInfo {
	email?: string | null;
	phone?: string | null;
	whatsapp?: string | null;
	working_hours?: string | null;
	location?: string | null;
	notice: { en?: string | null; ar?: string | null };
}

export interface FaqItem {
	name: string;
	category?: string | null;
	question_en: string;
	question_ar: string;
	answer_en: string;
	answer_ar: string;
}

export const portalKeys = { contact: ["portal", "contact"] as const, faq: (q: string) => ["portal", "faq", q] as const };

export const portalApi = {
	contact: () => call<ContactInfo>("helpdesk.contact_info"),
	faq: (search: string) => call<FaqItem[]>("helpdesk.faq_list", { search }),
};
