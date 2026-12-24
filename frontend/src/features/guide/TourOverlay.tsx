import { ArrowLeft, ArrowRight, X } from "lucide-react";
import * as React from "react";
import { createPortal } from "react-dom";
import type { NavigateFunction } from "react-router-dom";
import { useLocation } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { isRtl, t } from "@/i18n";
import type { TourRun } from "./GuideProvider";

const PAD = 8;
const GAP = 14;

interface Box {
	top: number;
	left: number;
	width: number;
	height: number;
}

function findTarget(name: string): HTMLElement | null {
	for (const el of Array.from(document.querySelectorAll<HTMLElement>(`[data-tour="${name}"]`))) {
		const r = el.getBoundingClientRect();
		const onScreen = r.width > 0 && r.height > 0 && r.right > 0 && r.left < window.innerWidth && r.bottom > 0 && r.top < window.innerHeight * 3;
		if (onScreen) return el;
	}
	return null;
}

/** Where the card goes: below the target, else above, else beside it, else in the middle. */
function place(box: Box | null, w: number, h: number): { top: number; left: number } {
	const vw = window.innerWidth;
	const vh = window.innerHeight;
	const clampX = (x: number) => Math.max(12, Math.min(x, vw - w - 12));
	const clampY = (y: number) => Math.max(12, Math.min(y, vh - h - 12));
	if (!box) return { top: clampY((vh - h) / 2), left: clampX((vw - w) / 2) };
	const below = box.top + box.height + PAD + GAP;
	if (below + h <= vh - 12) return { top: below, left: clampX(box.left + box.width / 2 - w / 2) };
	const above = box.top - PAD - GAP - h;
	if (above >= 12) return { top: above, left: clampX(box.left + box.width / 2 - w / 2) };
	if (box.left + box.width + PAD + GAP + w <= vw - 12) return { top: clampY(box.top), left: box.left + box.width + PAD + GAP };
	if (box.left - PAD - GAP - w >= 12) return { top: clampY(box.top), left: box.left - PAD - GAP - w };
	return { top: clampY(vh - h - 12), left: clampX((vw - w) / 2) };
}

export function TourOverlay({ run, onIndex, onClose, navigate }: { run: TourRun; onIndex: (i: number) => void; onClose: () => void; navigate: NavigateFunction }) {
	const { steps, index } = run;
	const step = steps[index]!;
	const last = index === steps.length - 1;
	const location = useLocation();
	const [box, setBox] = React.useState<Box | null>(null);
	const [size, setSize] = React.useState({ w: 360, h: 220 });
	const cardRef = React.useRef<HTMLDivElement>(null);
	const nextRef = React.useRef<HTMLButtonElement>(null);
	const targetRef = React.useRef<HTMLElement | null>(null);

	const measure = React.useCallback(() => {
		const el = targetRef.current;
		if (!el || !document.contains(el)) return setBox(null);
		const r = el.getBoundingClientRect();
		setBox({ top: r.top - PAD, left: r.left - PAD, width: r.width + PAD * 2, height: r.height + PAD * 2 });
	}, []);

	// Show the screen of the step, then wait for its target (a screen may take a moment to load its data).
	React.useEffect(() => {
		if (step.route && location.pathname !== step.route) navigate(step.route);
	}, [step.route, location.pathname, navigate]);

	React.useEffect(() => {
		targetRef.current = null;
		setBox(null);
		if (!step.target) return;
		if (step.route && location.pathname !== step.route) return;
		let tries = 0;
		const timer = window.setInterval(() => {
			const el = findTarget(step.target!);
			tries += 1;
			if (el) {
				window.clearInterval(timer);
				targetRef.current = el;
				el.scrollIntoView({ block: "center", behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
				window.setTimeout(measure, 120);
				measure();
			} else if (tries > 20) {
				window.clearInterval(timer);
			}
		}, 100);
		return () => window.clearInterval(timer);
	}, [step.target, step.route, location.pathname, measure]);

	React.useEffect(() => {
		const on = () => measure();
		window.addEventListener("resize", on);
		window.addEventListener("scroll", on, true);
		return () => {
			window.removeEventListener("resize", on);
			window.removeEventListener("scroll", on, true);
		};
	}, [measure]);

	React.useLayoutEffect(() => {
		if (cardRef.current) setSize({ w: cardRef.current.offsetWidth, h: cardRef.current.offsetHeight });
	}, [index, box]);

	const go = React.useCallback(
		(delta: number) => {
			const next = index + delta;
			if (next < 0) return;
			if (next >= steps.length) return onClose();
			onIndex(next);
		},
		[index, steps.length, onIndex, onClose],
	);

	React.useEffect(() => {
		nextRef.current?.focus({ preventScroll: true });
		const onKey = (e: KeyboardEvent) => {
			if (e.key === "Escape") onClose();
			const forward = isRtl() ? "ArrowLeft" : "ArrowRight";
			const backward = isRtl() ? "ArrowRight" : "ArrowLeft";
			if (e.key === forward) go(1);
			if (e.key === backward) go(-1);
		};
		window.addEventListener("keydown", onKey);
		return () => window.removeEventListener("keydown", onKey);
	}, [go, onClose, index]);

	const pos = place(box, size.w, size.h);
	const Next = isRtl() ? ArrowLeft : ArrowRight;
	return createPortal(
		<div className="fixed inset-0 z-[100]" role="presentation">
			{/* Blocks clicks on the page behind the tour. */}
			<div className="absolute inset-0" onClick={(e) => e.stopPropagation()} aria-hidden />
			{box ? (
				<div className="tour-spot pointer-events-none fixed rounded-xl" style={{ top: box.top, left: box.left, width: box.width, height: box.height }} aria-hidden />
			) : (
				<div className="tour-dim pointer-events-none fixed inset-0" aria-hidden />
			)}
			<div
				ref={cardRef}
				key={index}
				role="dialog"
				aria-modal="true"
				aria-label={t(step.title)}
				className="tour-card fixed w-[min(360px,calc(100vw-24px))] rounded-2xl border border-border bg-surface p-5 shadow-2xl"
				style={{ top: pos.top, left: pos.left }}
			>
				<div className="mb-3 flex items-center justify-between gap-2">
					<span className="rounded-full bg-primary-soft px-2.5 py-0.5 text-meta font-extrabold text-primary">{t("Step {0} of {1}", index + 1, steps.length)}</span>
					<Button variant="ghost" size="icon" className="size-7" onClick={onClose} aria-label={t("Close the guide")}>
						<X />
					</Button>
				</div>
				<h2 className="text-lg font-extrabold leading-snug" dir="auto">
					{t(step.title)}
				</h2>
				<p className="mt-1.5 text-sm leading-relaxed text-muted-foreground" dir="auto">
					{t(step.body)}
				</p>
				<div className="mt-4 flex gap-1" aria-hidden>
					{steps.map((_, i) => (
						<span key={i} className={`h-1.5 flex-1 rounded-full transition-colors duration-300 ${i <= index ? "bg-primary" : "bg-border"}`} />
					))}
				</div>
				<div className="mt-4 flex items-center justify-between gap-2">
					<Button variant="ghost" size="sm" onClick={onClose}>
						{t("Skip")}
					</Button>
					<div className="flex gap-2">
						{index > 0 && (
							<Button variant="outline" size="sm" onClick={() => go(-1)}>
								{t("Back")}
							</Button>
						)}
						<Button ref={nextRef} size="sm" onClick={() => go(1)}>
							{last ? t("Finish") : t("Next")}
							{!last && <Next />}
						</Button>
					</div>
				</div>
			</div>
		</div>,
		document.body,
	);
}
