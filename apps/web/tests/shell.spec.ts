import { expect, test } from "@playwright/test";

for (const width of [360, 1280]) {
	test(`shell at ${width}px`, async ({ page }) => {
		await page.setViewportSize({ width, height: 800 });
		const response = await page.goto("/");
		expect(response?.headers()["x-frame-options"]).toBe("DENY");
		expect(response?.headers()["referrer-policy"]).toBe("no-referrer");
		expect((await page.request.get("/api/v1/workspaces")).status()).toBe(403);
		expect(
			(
				await page.request.post("/api/v1/workspaces", {
					headers: { "x-pulse": "local", origin: "https://example.invalid" },
					data: { name: "Blocked" },
				})
			).status(),
		).toBe(403);
		await expect(page.getByText("Synthetic data only")).toBeVisible();
		await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
		expect(
			await page.evaluate(() => document.documentElement.scrollWidth),
		).toBeLessThanOrEqual(width);
	});
}
