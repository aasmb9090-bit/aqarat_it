import mark from "@/assets/brand/aqarat/mark.png";
import { t } from "@/i18n";
import { cn } from "@/lib/utils";

/** The Aqarat IT Help Desk logo: the headset mark with the app name. full = dark text, light = light text for the sidebar, mark = icon only. */
export function Logo({ variant = "full", className }: { variant?: "full" | "light" | "mark"; className?: string }) {
	const icon = <img src={mark} alt="" className="block size-9 shrink-0 select-none rounded-md bg-white p-0.5" draggable={false} />;
	if (variant === "mark") return <span className={cn("inline-flex", className)}>{icon}</span>;
	return (
		<span className={cn("inline-flex items-center gap-2.5", className)}>
			{icon}
			<span className="flex flex-col leading-tight">
				<span className={cn("text-base font-extrabold tracking-tight", variant === "light" ? "text-white" : "text-foreground")}>{t("Aqarat IT Help Desk")}</span>
				<span className={cn("text-meta font-medium", variant === "light" ? "text-white/60" : "text-muted-foreground")}>{t("Technical support")}</span>
			</span>
		</span>
	);
}
