import { defineConfig } from "@playwright/test";
export default defineConfig({
	testMatch: "**/*.spec.ts",
	webServer: {
		command: "npm run start -- -p 3100",
		url: "http://127.0.0.1:3100",
	},
	use: { baseURL: "http://127.0.0.1:3100" },
});
