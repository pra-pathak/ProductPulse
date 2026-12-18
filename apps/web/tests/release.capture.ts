import { mkdir } from "node:fs/promises";
import { resolve } from "node:path";
import { expect, test } from "@playwright/test";

test("record synthetic walkthrough", async ({ browser, baseURL }) => {
	test.setTimeout(420000);
	const dir = resolve("../../.release-capture");
	const output = resolve("../../docs/media");
	await mkdir(output, { recursive: true });
	const size = { width: 1440, height: 900 };
	const context = await browser.newContext({
		baseURL,
		viewport: size,
		recordVideo: { dir, size },
	});
	const page = await context.newPage();
	const video = page.video();
	page.setDefaultTimeout(12000);
	const button = (name: string) =>
		page.getByRole("button", { name, exact: true });
	const link = (name: string) => page.getByRole("link", { name, exact: true });
	let index = 0;
	async function scene(
		title: string,
		caption: string,
		focus: string,
		shot?: string,
	) {
		const target = page
			.getByText(focus, { exact: false })
			.filter({ visible: true })
			.first();
		await target.waitFor();
		await target.evaluate((el) =>
			el.scrollIntoView({ block: "center", behavior: "smooth" }),
		);
		await page.waitForTimeout(750);
		if (shot) await page.screenshot({ path: resolve(output, `${shot}.png`) });
		await page.evaluate(
			({ index, title, caption }) => {
				const bar = document.createElement("div");
				bar.id = "film-caption";
				bar.style.cssText =
					"position:fixed;bottom:0;left:0;right:0;z-index:100000;background:#16243a;color:white;padding:22px 56px;border-top:4px solid #d64e80;box-shadow:0 -5px 18px #10243a15;font:22px/1.45 system-ui;pointer-events:none";
				const line = document.createElement("div");
				line.style.cssText =
					"color:#ffb4ce;letter-spacing:2px;font-size:16px;font-weight:700;margin-bottom:6px";
				line.textContent =
					"PRODUCTPULSE    /    SYNTHETIC DEMO     ·     " +
					String(index).padStart(2, "0") +
					"     " +
					title.toUpperCase();
				bar.append(line, document.createTextNode(caption));
				(document.querySelector("dialog[open]") ?? document.body).append(bar);
			},
			{ index: ++index, title, caption },
		);
		console.log("Scene", index);
		await page.waitForTimeout(process.env.PULSE_REHEARSE === "1" ? 200 : 9200);
		await page.evaluate(() =>
			document.getElementById("film-caption")?.remove(),
		);
	}
	try {
		await page.goto("/");
		await scene(
			"A product decision",
			"Should a grocery team test a refund tracker? Follow one decision from a fictional CSV to its source reviews, assumptions and review date.",
			"Import feedback",
		);
		await button("Explore read-only demo").click();
		await scene(
			"Inspect the sample",
			"The sample mixes languages and opinions. A quick preview helps identify the source and format before creating a private local workspace.",
			"Fictional review sample",
		);
		await page.getByLabel("New workspace").fill("Grocery product review");
		await button("Create workspace").click();
		await page.getByLabel("I have permission").check();
		await scene(
			"Check permissions",
			"Register both products only with permission to analyze, display and export. The demo uses fictional data and keeps feedback on this machine.",
			"1. Products and sources",
		);
		await button("Register products and sources").click();
		await page
			.getByLabel("Feedback file")
			.setInputFiles(resolve("../../data/synthetic/quick_commerce_v1.csv"));
		await page.getByLabel("This file is synthetic").check();
		await button("Preview rows").click();
		await scene(
			"Validate before import",
			"All 1,131 rows pass the format checks. Inspect the preview before confirming. A valid row may still be a duplicate.",
			"1131 valid",
		);
		await button("Confirm import of valid rows").click();
		await page.getByText("Analysis ready").waitFor({ timeout: 90000 });
		await scene(
			"Reconcile the counts",
			"The worker found 11 repeats, leaving 1,120 distinct reviews. Import completion and analysis readiness are tracked separately.",
			"Analysis ready",
		);
		await link("Open overview").click();
		await scene(
			"Check coverage",
			"The dashboard counts reviews in one versioned snapshot. Coverage describes what was processed. It cannot tell us how many customers had a problem.",
			"Eligible reviews",
			"overview",
		);
		await scene(
			"Read the denominator",
			"154 of 1,120 reviews mention refunds. A review can mention several topics, so the topic percentages can add up to more than 100%.",
			"154 / 1,120",
		);
		await link("Topics").click();
		await scene(
			"Explore clusters",
			"The local pipeline groups related texts. With just seven distinct review templates, clusters are illustrative. A person decides whether to change the taxonomy.",
			"Discovery clusters",
		);
		await link("Refund").click();
		await page.getByRole("region", { name: "Topic detail" }).waitFor();
		await scene(
			"Check the model",
			"On ten authored test examples, sentiment macro F1 was 0.553. The small sample makes manual inspection essential. No independent accuracy claim follows.",
			"Examples across products and sentiment",
		);
		await link("Compare").click();
		await scene(
			"Compare fairly",
			"The comparison aligns the observed dates and service scope. Compare the rates alongside their denominators before opening the 98 matches for Grocery A.",
			"Aligned product samples",
			"comparison",
		);
		await page
			.getByRole("link", { name: /Demo Grocery A: Refund, 98/ })
			.click();
		await scene(
			"Follow the evidence",
			"The selected product and topic carry through to the review list. Inspect the wording before treating a mention as a request for a new feature.",
			"98 reviews",
		);
		await button("View evidence").first().click();
		await scene(
			"Trace one review",
			"The drawer identifies the CSV row, source and revision. This supports a claim about a review. It does not establish the cause of a refund delay.",
			"CSV row",
			"evidence",
		);
		await link("Use in opportunity").click();
		for (const [name, value] of Object.entries({
			Title: "Refund visibility",
			Problem: "Refund timing is unclear in the selected feedback.",
			"Affected journey": "After a return",
			"Proposed action":
				"Test a status timeline with an estimated update date.",
			"Open questions": "Would clearer timing reduce repeat questions?",
		})) {
			await page.getByLabel(name, { exact: true }).fill(value);
		}
		await scene(
			"Frame a hypothesis",
			"A timeline is a proposed experiment. The brief separates the observed problem from the proposed action and the question that still needs research.",
			"Proposed action",
		);
		for (const [name, value] of Object.entries({
			"Reach period": "2027 Q1",
			"Reach (users)": "200",
			"Confidence (%)": "50",
			"Effort (person-months)": "2",
		}))
			await page.getByLabel(name, { exact: true }).fill(value);
		await page.getByRole("combobox", { name: "Impact" }).selectOption("2");
		await page
			.getByRole("combobox", { name: "Decision", exact: true })
			.selectOption("reviewed");
		await scene(
			"Enter planning assumptions",
			"Use hypothetical estimates of 200 users, impact 2, confidence 50% and two person-months of effort. The RICE score is 100. Review counts never supply reach.",
			"Human estimates",
			"rice",
		);
		await button("Save brief").click();
		await button("Pin evidence").click();
		await expect(button("Unpin")).toHaveCount(1);
		await page.getByLabel("Snapshot evidence").selectOption({
			label:
				(
					await page
						.getByLabel("Snapshot evidence")
						.locator("option")
						.allTextContents()
				).find((t) => t.includes("154 / 1120")) ?? "missing",
		});
		await button("Pin evidence").click();
		await expect(button("Unpin")).toHaveCount(2);
		const file = page.waitForEvent("download");
		await button("Export Markdown").click();
		await (await file).saveAs(resolve(output, "sample-brief.md"));
		await scene(
			"Preserve provenance",
			"The decision links a specific review with a saved metric. The downloaded brief includes IDs, assumptions, caveats and the snapshot used for the calculation.",
			"Export Markdown",
			"brief",
		);
		await link("Roadmap").click();
		await page.getByRole("combobox", { name: "Move to" }).selectOption("Next");
		await page.getByLabel("Review date").fill("2027-03-02");
		await page
			.getByLabel("Hypothesis")
			.fill("Clear timing may reduce repeat questions.");
		await page.getByLabel("Success metric").fill("Repeat contacts per return");
		await button("Save placement").click();
		await scene(
			"Keep the decision human",
			"The reviewer chooses Next and records a future success metric. The placement remains editable and makes no claim about achieved impact.",
			"Next · 1",
			"roadmap",
		);
		await link("Copilot").click();
		await button("Refund rate and examples").click();
		await scene(
			"Ask a scoped question",
			"The answer combines a calculated rate with redacted excerpts. Follow each citation back to a stored revision. No external text generator is running.",
			"Check metric",
			"copilot",
		);
		await page.getByLabel("Question", { exact: true }).fill("How many orders?");
		await button("Ask").click();
		await scene(
			"Know when to abstain",
			"These reviews do not contain an order denominator. The copilot leaves the question unanswered instead of estimating an order count.",
			"Insufficient evidence",
		);
		await link("Trends").click();
		await scene(
			"Investigate carefully",
			"There are too few full weeks here. In a separate simulation, the detector caught 186 of 200 spikes and flagged 12 of 200 unchanged windows.",
			"No eligible increase",
		);
		await link("Settings").click();
		await scene(
			"Limits and next steps",
			"This local, synthetic walkthrough demonstrates a workflow. Five consented usability sessions and independent model review are still needed before making impact claims.",
			"Delete data",
		);
	} finally {
		await context.close();
	}
	await video?.saveAs(resolve(dir, "tour.webm"));
});
