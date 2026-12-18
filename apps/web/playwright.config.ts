import { defineConfig } from "@playwright/test";

const release = process.env.PULSE_COMPOSE_SMOKE === "1";
export default defineConfig({
	testMatch:
		process.env.PULSE_RECORD === "1" ? "**/release.capture.ts" : "**/*.spec.ts",
	webServer: release
		? undefined
		: {
				command: "npm run start -- -p 3100",
				url: "http://127.0.0.1:3100",
			},
	use: { baseURL: release ? "http://127.0.0.1:3000" : "http://127.0.0.1:3100" },
});
