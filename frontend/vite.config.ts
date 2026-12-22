/// <reference types="vitest" />
import path from "node:path";
import react from "@vitejs/plugin-react";
import { defineConfig, loadEnv } from "vite";

// Production build is served by Frappe from the app's public folder:
//   aqarat_it/public/frontend  ->  /assets/aqarat_it/frontend/
export default defineConfig(({ mode }) => {
	const env = loadEnv(mode, process.cwd(), "");
	const bench = env.AQARAT_BENCH_URL || "http://aqarat.localhost:8000";

	return {
		plugins: [react()],
		base: mode === "production" ? "/assets/aqarat_it/frontend/" : "/it-helpdesk/",
		resolve: { alias: { "@": path.resolve(__dirname, "src") } },
		server: {
			port: 8080,
			// ar.csv lives in the Frappe app, one level up.
			fs: { allow: [path.resolve(__dirname, "..")] },
			proxy: Object.fromEntries(
				["/api", "/assets", "/files", "/private", "/login", "/app"].map((p) => [
					p,
					{ target: bench, changeOrigin: false },
				]),
			),
		},
		build: {
			outDir: path.resolve(__dirname, "../aqarat_it/public/frontend"),
			emptyOutDir: true,
			sourcemap: false,
			// Hashed file names + manifest: aqarat_it/www/it-helpdesk.py reads .vite/manifest.json to find the entry.
			// Never add a ?v= query to the entry script: lazy chunks import it without one and the browser
			// would load React twice (React error #321).
			manifest: true,
		},
		test: {
			globals: true,
			environment: "jsdom",
			setupFiles: ["./src/test/setup.ts"],
			css: false,
		},
	};
});
