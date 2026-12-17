import { expect, test } from "@playwright/test";

for (const width of [360, 1280]) {
	test(`shell at ${width}px`, async ({ page }) => {
		await page.setViewportSize({ width, height: 800 });
		await page.goto("/");
		await expect(page.getByText("Synthetic data only")).toBeVisible();
		await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
		expect(
			await page.evaluate(() => document.documentElement.scrollWidth),
		).toBeLessThanOrEqual(width);
	});
}
