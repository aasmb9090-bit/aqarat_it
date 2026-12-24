import * as React from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { useBoot } from "@/app/boot";
import { TourOverlay } from "./TourOverlay";
import { TOURS, type Tour, type TourStep } from "./tours";

export interface TourRun {
	tour: Tour;
	steps: TourStep[];
	index: number;
}

interface GuideContext {
	tours: Tour[];
	run: TourRun | null;
	start: (id: string) => void;
}

const Ctx = React.createContext<GuideContext | null>(null);

export function useGuide(): GuideContext {
	const ctx = React.useContext(Ctx);
	if (!ctx) throw new Error("useGuide outside GuideProvider");
	return ctx;
}

const SEEN = "aqarat_it.guide.seen.v1";

/** Owns the running tour. The first visit of a user to the home screen starts the welcome tour once. */
export function GuideProvider({ children }: { children: React.ReactNode }) {
	const { boot } = useBoot();
	const navigate = useNavigate();
	const location = useLocation();
	const tours = React.useMemo(() => TOURS.filter((t) => t.need(boot)), [boot]);
	const [run, setRun] = React.useState<TourRun | null>(null);
	const seenKey = `${SEEN}.${boot.user.name}`;

	const start = React.useCallback(
		(id: string) => {
			const tour = tours.find((t) => t.id === id);
			const steps = tour?.steps.filter((s) => !s.need || s.need(boot)) ?? [];
			if (tour && steps.length) setRun({ tour, steps, index: 0 });
		},
		[tours, boot],
	);

	const finish = React.useCallback(() => {
		try {
			localStorage.setItem(seenKey, "1");
		} catch {
			/* private mode: the tour may show again, which is harmless */
		}
		setRun(null);
	}, [seenKey]);

	React.useEffect(() => {
		let seen = true;
		try {
			seen = localStorage.getItem(seenKey) === "1";
		} catch {
			seen = true;
		}
		if (seen || location.pathname !== "/") return;
		const timer = window.setTimeout(() => start("welcome"), 900);
		return () => window.clearTimeout(timer);
		// eslint-disable-next-line react-hooks/exhaustive-deps -- only the first arrival counts
	}, [seenKey]);

	const value = React.useMemo(() => ({ tours, run, start }), [tours, run, start]);
	return (
		<Ctx.Provider value={value}>
			{children}
			{run && <TourOverlay run={run} onIndex={(index) => setRun({ ...run, index })} onClose={finish} navigate={navigate} />}
		</Ctx.Provider>
	);
}
