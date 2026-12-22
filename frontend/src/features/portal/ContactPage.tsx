import { useQuery } from "@tanstack/react-query";
import { Clock, Mail, MapPin, MessageCircle, Phone } from "lucide-react";
import { Link } from "react-router-dom";
import { PageHeader } from "@/components/common";
import { QueryView } from "@/components/states";
import { Button } from "@/components/ui/button";
import { Card, CardBody } from "@/components/ui/layout";
import { t } from "@/i18n";
import { portalApi, portalKeys } from "./api";

export function ContactPage() {
	const query = useQuery({ queryKey: portalKeys.contact, queryFn: portalApi.contact });
	return (
		<>
			<PageHeader title={t("Contact IT")} subtitle={t("We are here to help")} />
			<QueryView query={query}>
				{(c) => {
					const rows = [
						{ icon: Mail, label: t("E-mail"), value: c.email, href: c.email ? `mailto:${c.email}` : undefined },
						{ icon: Phone, label: t("Phone / extension"), value: c.phone, href: c.phone ? `tel:${c.phone}` : undefined },
						{ icon: MessageCircle, label: t("WhatsApp"), value: c.whatsapp, href: c.whatsapp ? `https://wa.me/${c.whatsapp.replace(/\D/g, "")}` : undefined },
						{ icon: Clock, label: t("Working hours"), value: c.working_hours },
						{ icon: MapPin, label: t("Support desk location"), value: c.location },
					].filter((r) => r.value);
					return (
						<div className="grid gap-6 lg:grid-cols-2">
							<Card>
								<CardBody className="space-y-4">
									{rows.length === 0 && <p className="text-muted-foreground">{t("Contact details have not been set yet.")}</p>}
									{rows.map((r) => (
										<div key={r.label} className="flex items-start gap-3">
											<span className="grid size-9 shrink-0 place-items-center rounded-lg bg-primary-soft text-primary">
												<r.icon className="size-4" />
											</span>
											<div className="min-w-0">
												<div className="text-meta font-semibold text-muted-foreground">{r.label}</div>
												{r.href ? (
													<a className="font-bold text-primary hover:underline" href={r.href} dir="ltr">
														{r.value}
													</a>
												) : (
													<div className="whitespace-pre-line font-semibold" dir="auto">
														{r.value}
													</div>
												)}
											</div>
										</div>
									))}
								</CardBody>
							</Card>
							<Card>
								<CardBody className="space-y-3">
									<h2 className="text-title font-bold">{t("Prefer a ticket?")}</h2>
									<p className="text-muted-foreground">{t("A ticket keeps the whole conversation in one place and lets you follow the progress.")}</p>
									<Button asChild>
										<Link to="/tickets/new">{t("Submit a Ticket")}</Link>
									</Button>
								</CardBody>
							</Card>
						</div>
					);
				}}
			</QueryView>
		</>
	);
}
