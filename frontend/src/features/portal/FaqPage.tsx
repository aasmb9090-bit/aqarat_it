import { useQuery } from "@tanstack/react-query";
import { ChevronDown } from "lucide-react";
import * as React from "react";
import { PageHeader, RichText, SearchInput } from "@/components/common";
import { EmptyState, QueryView } from "@/components/states";
import { Card } from "@/components/ui/layout";
import { currentLang, t } from "@/i18n";
import { portalApi, portalKeys } from "./api";

/** Published questions in the language of the interface; every answer opens in place. */
export function FaqPage() {
	const [search, setSearch] = React.useState("");
	const query = useQuery({ queryKey: portalKeys.faq(search), queryFn: () => portalApi.faq(search) });
	const ar = currentLang() === "ar";
	return (
		<>
			<PageHeader title={t("FAQ")} subtitle={t("Answers to common IT questions")} />
			<SearchInput value={search} onChange={setSearch} placeholder={t("Search questions and answers")} className="mb-4 max-w-md" />
			<QueryView query={query}>
				{(items) =>
					items.length === 0 ? (
						<EmptyState title={t("Nothing here")} />
					) : (
						<div className="space-y-3">
							{items.map((q) => (
								<Card key={q.name}>
									<details className="group">
										<summary className="flex cursor-pointer list-none items-center justify-between gap-3 px-4 py-3.5 font-bold" dir="auto">
											<span>{(ar ? q.question_ar : q.question_en) || q.question_en}</span>
											<ChevronDown className="size-4 shrink-0 text-muted-foreground transition-transform group-open:rotate-180" />
										</summary>
										<div className="border-t border-border/70 px-4 py-3">
											<RichText html={(ar ? q.answer_ar : q.answer_en) || q.answer_en} />
										</div>
									</details>
								</Card>
							))}
						</div>
					)
				}
			</QueryView>
		</>
	);
}
