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
});
