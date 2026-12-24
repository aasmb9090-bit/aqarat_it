import { Globe, LogOut, Menu, MonitorCog, PanelLeftClose, PanelLeftOpen, X } from "lucide-react";
import * as React from "react";
import { Link, NavLink, Outlet, useLocation } from "react-router-dom";
import { Avatar } from "@/components/common";
import { Logo } from "@/components/Logo";
import { Button } from "@/components/ui/button";
import {
	DropdownMenu,
	DropdownMenuContent,
	DropdownMenuItem,
	DropdownMenuSeparator,
	DropdownMenuTrigger,
} from "@/components/ui/menu";
import { GuideProvider } from "@/features/guide/GuideProvider";
import { GlobalSearch } from "@/features/search/GlobalSearch";
import { t } from "@/i18n";
import { logout } from "@/lib/api/client";
import { cn } from "@/lib/utils";
import { useBoot } from "./boot";
import { buildNav } from "./nav";

const COLLAPSE_KEY = "pm.sidebar.collapsed";

/** Desktop sidebar state (icons only vs. full), remembered per browser. Storage may be unavailable. */
function useCollapsed(): [boolean, () => void] {
	const [collapsed, setCollapsed] = React.useState(() => {
		try {
			return localStorage.getItem(COLLAPSE_KEY) === "1";
		} catch {
			return false;
		}
	});
	const toggle = React.useCallback(() => {
		setCollapsed((c) => {
			try {
				localStorage.setItem(COLLAPSE_KEY, c ? "0" : "1");
			} catch {
				/* private mode: the choice just isn't remembered */
			}
			return !c;
		});
	}, []);
	return [collapsed, toggle];
}

export function AppShell() {
	const [open, setOpen] = React.useState(false);
	const [collapsed, toggleCollapsed] = useCollapsed();
	const location = useLocation();
	React.useEffect(() => setOpen(false), [location.pathname]);

	return (
		<GuideProvider>
			<div className="flex min-h-screen" data-tour="shell">
				<a
					href="#main"
					className="sr-only focus:not-sr-only focus:fixed focus:start-2 focus:top-2 focus:z-50 focus:rounded focus:bg-surface focus:p-2"
				>
					{t("Skip to content")}
				</a>
				{open && (
					<div
						className="fixed inset-0 z-30 bg-sidebar/60 backdrop-blur-[2px] lg:hidden"
						onClick={() => setOpen(false)}
						aria-hidden
					/>
				)}
				<Sidebar open={open} onClose={() => setOpen(false)} collapsed={collapsed} onToggle={toggleCollapsed} />
				<div className="flex min-w-0 flex-1 flex-col">
					<Topbar onMenu={() => setOpen(true)} />
					<main id="main" data-tour="main" className="w-full flex-1 px-4 py-5 sm:px-5 lg:px-6 lg:py-6">
						<Outlet />
					</main>
				</div>
			</div>
		</GuideProvider>
	);
}

function Sidebar({
	open,
	onClose,
	collapsed,
	onToggle,
}: {
	open: boolean;
	onClose: () => void;
	collapsed: boolean;
	onToggle: () => void;
}) {
	const { boot } = useBoot();
	return (
		<aside
			className={cn(
				"fixed inset-y-0 start-0 z-40 flex w-[264px] shrink-0 flex-col gap-7 bg-sidebar px-3.5 py-5 text-sidebar-foreground transition-[transform,width] duration-200 lg:sticky lg:top-0 lg:h-screen",
				collapsed && "lg:w-[76px] lg:px-2.5",
				!open && "max-lg:-translate-x-full max-lg:rtl:translate-x-full",
			)}
			aria-label={t("Workspace")}
		>
			<div className={cn("flex items-center justify-between px-1.5", collapsed && "lg:justify-center lg:px-0")}>
				<Logo variant="light" className={cn("h-[52px] max-w-[190px]", collapsed && "lg:hidden")} />
				{collapsed && <Logo variant="mark" className="hidden h-10 lg:block" />}
				<button
					type="button"
					className="rounded-lg p-2 text-sidebar-foreground hover:bg-white/10 lg:hidden"
					onClick={onClose}
					aria-label={t("Close")}
				>
					<X className="size-4" />
				</button>
			</div>
			<nav className="flex flex-1 flex-col gap-1 overflow-y-auto">
				{buildNav(boot).map((section) => (
					<div key={section.key} className="flex flex-col gap-0.5">
						{section.label && (
							<>
								<div
									className={cn(
										"mt-3 px-3 pb-1 text-[11px] font-bold uppercase tracking-wide text-sidebar-foreground/55",
										collapsed && "lg:hidden",
									)}
								>
									{t(section.label)}
								</div>
								{collapsed && (
									<div className="mx-3 mt-2 hidden border-t border-white/10 lg:block" aria-hidden />
								)}
							</>
						)}
						{section.items.map((item) => (
							<NavLink
								key={item.to}
								to={item.to}
								end={item.end}
								data-tour={`nav:${item.to}`}
								title={collapsed ? t(item.label) : undefined}
								aria-label={t(item.label)}
								className={({ isActive }) =>
									cn(
										"relative flex items-center gap-3 rounded-[10px] px-3 py-2 text-[14px] font-semibold text-sidebar-foreground transition-colors hover:bg-white/[.06] hover:text-white",
										collapsed && "lg:justify-center lg:px-0 lg:py-2.5",
										isActive &&
											"bg-sidebar-active text-white shadow-[inset_0_1px_0_rgba(255,255,255,.06)] before:absolute before:inset-y-2 before:start-0 before:w-[3px] before:rounded-full before:bg-accent hover:bg-sidebar-active",
									)
								}
							>
								<item.icon className="size-[18px] shrink-0 opacity-90" aria-hidden />
								<span className={cn("flex-1 truncate", collapsed && "lg:hidden")}>{t(item.label)}</span>
							</NavLink>
						))}
					</div>
				))}
			</nav>
			<button
				type="button"
				onClick={onToggle}
				className={cn(
					"hidden items-center gap-3 rounded-[10px] px-3 py-2 text-[13px] font-semibold text-sidebar-foreground/80 transition-colors hover:bg-white/[.06] hover:text-white lg:flex",
					collapsed && "justify-center px-0",
				)}
				aria-label={collapsed ? t("Expand sidebar") : t("Collapse sidebar")}
				aria-expanded={!collapsed}
				title={collapsed ? t("Expand sidebar") : t("Collapse sidebar")}
			>
				{collapsed ? (
					<PanelLeftOpen className="size-[18px] shrink-0 rtl:-scale-x-100" aria-hidden />
				) : (
					<PanelLeftClose className="size-[18px] shrink-0 rtl:-scale-x-100" aria-hidden />
				)}
				<span className={cn(collapsed && "lg:hidden")}>{t("Collapse sidebar")}</span>
			</button>
			<div
				className={cn(
					"flex items-center gap-3 rounded-xl bg-white/[.05] px-3 py-2.5 ring-1 ring-inset ring-white/[.06]",
					collapsed && "lg:justify-center lg:px-0",
				)}
				title={collapsed ? boot.user.full_name : undefined}
			>
				<Avatar name={boot.user.full_name} image={boot.user.image} />
				<div className={cn("min-w-0 leading-tight", collapsed && "lg:hidden")}>
					<div className="truncate text-sm font-bold text-white">{boot.user.full_name}</div>
					<div className="text-[11px] text-sidebar-foreground/70">
						{boot.user.is_manager ? t("Manager") : t("User")}
					</div>
				</div>
			</div>
		</aside>
	);
}

function Topbar({ onMenu }: { onMenu: () => void }) {
	const { boot, lang, setLang } = useBoot();
	return (
		<header className="sticky top-0 z-20 flex h-16 items-center gap-2 border-b border-border/70 bg-surface/90 px-4 backdrop-blur-md sm:gap-3 sm:px-5 lg:px-6">
			<Button variant="ghost" size="icon" className="lg:hidden" onClick={onMenu} aria-label={t("Menu")}>
				<Menu />
			</Button>
			<Link to="/" className="flex items-center gap-2 lg:hidden" aria-label={t("Home")}>
				<Logo variant="full" className="h-8" />
			</Link>
			<div className="flex min-w-0 flex-1 justify-end sm:justify-start" data-tour="search">
				<GlobalSearch />
			</div>
			<Button
				variant="ghost"
				size="sm"
				onClick={() => setLang(lang === "ar" ? "en" : "ar")}
				aria-label={t("Change language")}
				data-tour="language"
			>
				<Globe />
				<span className="max-sm:hidden">{lang === "ar" ? "English" : "العربية"}</span>
				<span className="sm:hidden">{lang === "ar" ? "EN" : "ع"}</span>
			</Button>
			<DropdownMenu>
				<DropdownMenuTrigger asChild>
					<button
						type="button"
						className="flex items-center rounded-full p-0.5 ring-1 ring-border transition hover:ring-primary/40 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
						aria-label={t("Account")}
					>
						<Avatar name={boot.user.full_name} image={boot.user.image} />
					</button>
				</DropdownMenuTrigger>
				<DropdownMenuContent>
					<div className="px-2 py-1.5 text-xs text-muted-foreground">{boot.user.name}</div>
					<DropdownMenuSeparator />
					<DropdownMenuItem onSelect={() => (window.location.href = "/app")}>
						<MonitorCog />
						{t("Open Desk")}
					</DropdownMenuItem>
					<DropdownMenuItem onSelect={() => void logout()}>
						<LogOut />
						{t("Log out")}
					</DropdownMenuItem>
				</DropdownMenuContent>
			</DropdownMenu>
		</header>
	);
}
