import { readFile } from "node:fs/promises";
import { resolve } from "node:path";
import { expect, test } from "@playwright/test";

test("read-only fixture and confirmed local import", async ({ page }) => {
	test.setTimeout(90000);
	page.setDefaultTimeout(10000);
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
	await page.setViewportSize({ width: 1200, height: 850 });
	await page.getByRole("link", { name: "Feedback", exact: true }).click();
	await page.getByRole("button", { name: "View evidence" }).first().click();
	await page.getByRole("link", { name: "Use in opportunity" }).click();
	for (const [name, value] of Object.entries({
		Title: "Refund visibility",
		Problem: "Unclear timing",
		"Affected journey": "Returns",
		"Proposed action": "Test timeline",
		"Open questions": "How often?",
		"Reach period": "Q1",
		"Reach (users)": "200",
		"Confidence (%)": "50",
		"Effort (person-months)": "2",
	})) {
		await page.getByLabel(name, { exact: true }).fill(value);
	}
	await page
		.getByRole("combobox", { name: "Impact", exact: true })
		.selectOption("2");
	await page.getByRole("button", { name: "Save brief" }).click();
	await expect(page.getByText("RICE · 100", { exact: true })).toBeVisible();
	await page.getByRole("button", { name: "Pin evidence", exact: true }).click();
	await expect(page.getByRole("button", { name: "Unpin" })).toHaveCount(1);
	await page.getByLabel("Snapshot evidence").selectOption({ index: 1 });
	await page.getByRole("button", { name: "Pin evidence", exact: true }).click();
	await expect(page.getByRole("button", { name: "Unpin" })).toHaveCount(2);
	await page
		.getByRole("combobox", { name: "Decision", exact: true })
		.selectOption("accepted");
	await page.getByRole("button", { name: "Save brief" }).click();
	await expect(page.getByRole("button", { name: /accepted/ })).toBeVisible();
	for (const name of ["Export Markdown", "Export CSV"]) {
		const downloading = page.waitForEvent("download");
		await page.getByRole("button", { name }).click();
		const content = await readFile(await (await downloading).path(), "utf8");
		for (const token of [
			"Refund visibility",
			"accepted",
			"snippet",
			"denominator",
			"Synthetic",
		])
			expect(content).toContain(token);
	}
	await page.getByRole("link", { name: "Roadmap", exact: true }).click();
	await page.getByRole("combobox", { name: "Move to" }).selectOption("Next");
	await page.getByLabel("Review date").fill("2027-03-02");
	await page.getByLabel("Hypothesis").fill("May reduce repeat questions");
	await page.getByRole("button", { name: "Save placement" }).click();
	await expect(page.getByRole("heading", { name: "Next · 1" })).toBeVisible();
	await page.getByRole("link", { name: "Copilot", exact: true }).click();
	await page.getByRole("button", { name: "Refund rate and examples" }).click();
	const answer = page.getByRole("region", { name: "Answer" });
	await expect(answer).toContainText("154 / 1120");
	await answer
		.getByRole("button", { name: /Open revision/ })
		.first()
		.click();
	await expect(answer).toContainText("CSV row");
	await page.getByLabel("Question", { exact: true }).fill("How many orders?");
	await page.getByRole("button", { name: "Ask", exact: true }).click();
	await expect(answer).toContainText("Insufficient evidence");
	await page.getByRole("link", { name: "Trends", exact: true }).click();
	await expect(page.getByText(/No eligible increase/)).toBeVisible();
	await page.getByRole("link", { name: "Copilot", exact: true }).click();
	await page.getByLabel("Demo Grocery A", { exact: true }).check();
	await page.getByRole("button", { name: "Apply scope" }).click();
	await expect(page).toHaveURL(/product_ids=/);
	await page.getByRole("button", { name: "Refund rate and examples" }).click();
	await expect(answer).toContainText("98 /");
	await page.goto(`${page.url()}&rating=1`);
	await expect(page.getByText(/Unsupported question scope/)).toBeVisible();
	await expect(
		page.getByRole("button", { name: "Ask", exact: true }),
	).toHaveCount(0);
	await page.getByRole("link", { name: "Settings", exact: true }).click();
	await page.getByLabel("Deletion scope").selectOption({ index: 1 });
	await page
		.getByLabel("Confirm target ID")
		.fill(await page.locator("code").innerText());
	await page
		.getByRole("button", { name: "Permanently delete dataset" })
		.click();
	await expect(page.getByRole("status")).toContainText("Dataset removed", {
		timeout: 15000,
	});
	await page.goto(original);
	await expect(page.getByRole("main").getByRole("alert")).toContainText(
		"Snapshot unavailable",
	);
});
