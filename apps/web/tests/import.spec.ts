import { resolve } from "node:path";
import { expect, test } from "@playwright/test";

test("read-only fixture and confirmed local import", async ({ page }) => {
	test.setTimeout(90000);
	await page.goto("/");
	await page.getByRole("button", { name: "Explore read-only demo" }).click();
	await expect(page.locator("article")).toHaveCount(8);
	await expect(page.getByText("Preview rows")).toHaveCount(0);
	await page.getByLabel("New workspace").fill("Fixture test");
	await page.getByRole("button", { name: "Create workspace" }).click();
	await page.getByLabel("I have permission").check();
	await page
		.getByRole("button", { name: "Register products and sources" })
		.click();
	await page
		.getByLabel("Feedback file")
		.setInputFiles(resolve("../../data/synthetic/quick_commerce_v1.csv"));
	await page.getByLabel("This file is synthetic").check();
	await page.getByRole("button", { name: "Preview rows" }).click();
	await expect(page.locator("article")).toHaveCount(20);
	await expect(page.getByText("1131 valid · 0 rejected")).toBeVisible();
	await page
		.getByRole("button", { name: "Confirm import of valid rows" })
		.click();
	await expect(page.getByText("Import succeeded")).toBeVisible({
		timeout: 60000,
	});
	await expect(page.getByText(/1120 inserted.*11 duplicates/)).toBeVisible();
	await expect(page.getByText("Analysis ready")).toBeVisible({
		timeout: 60000,
	});
	await expect(page.getByText(/1120 processed/)).toBeVisible();

	await page.getByRole("link", { name: "Open overview" }).click();
	await expect(page.getByRole("heading", { name: "Overview" })).toBeVisible({
		timeout: 15000,
	});
	await expect(page.getByText("154 / 1,120", { exact: true })).toBeVisible();
	const original = page.url();
	await page.getByText("More filters and search").click();
	await page.getByLabel("Search text").fill("Refund");
	await page.getByRole("button", { name: "Apply filters" }).click();
	await expect(
		page.getByText("154 / 154", { exact: true }).first(),
	).toBeVisible();
	expect(page.url()).not.toContain("Refund");
	await page.getByRole("button", { name: "Reset" }).click();
	await expect(page.getByText("154 / 1,120", { exact: true })).toBeVisible();
	await page.getByRole("link", { name: "Compare", exact: true }).click();
	await page.getByRole("link", { name: /Demo Grocery A: Refund, 98/ }).click();
	await expect(
		page.getByRole("heading", { name: /Refund .*98 reviews/ }),
	).toBeVisible();
	await expect(page.locator("article")).toHaveCount(25);
	await page.getByRole("button", { name: "View evidence" }).first().click();
	await expect(page.getByRole("dialog")).toContainText("CSV row");
	await page.keyboard.press("Escape");
	await expect(page.getByRole("dialog")).not.toBeVisible();
	await page.getByRole("link", { name: "Next page" }).click();
	await expect(page.getByRole("link", { name: "First page" })).toBeVisible();
	await page.goto(original);
	await page
		.getByRole("link", { name: "Trend for Refund", exact: true })
		.click();
	await expect(
		page.getByRole("heading", { name: /Weekly mentions .* Refund/ }),
	).toBeVisible();
	await expect(page.getByText("Partial window").first()).toBeVisible();
	await page.getByRole("link", { name: "Topics", exact: true }).click();
	await page.getByRole("link", { name: "Refund", exact: true }).click();
	await expect(
		page.getByRole("region", { name: "Topic detail" }),
	).toContainText("Demo Grocery A");
	await page.getByRole("checkbox", { name: "Delivery" }).check();
	await page.getByRole("checkbox", { name: "Support" }).check();
	await page.getByLabel("New topic name").fill("Fulfilment");
	await page.getByRole("button", { name: "Publish new version" }).click();
	await expect(
		page.getByRole("link", { name: "Fulfilment", exact: true }),
	).toBeVisible({ timeout: 10000 });
	await page.goto(original);
	await expect(page.getByText(/Historical version/)).toBeVisible();
	await expect(
		page.getByRole("link", { name: "Delivery", exact: true }),
	).toBeVisible();
	await page.setViewportSize({ width: 360, height: 800 });
	expect(
		await page.evaluate(() => document.documentElement.scrollWidth),
	).toBeLessThanOrEqual(360);
});
