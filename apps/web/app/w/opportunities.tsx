import { useEffect, useState } from "react";
import { call } from "../../lib/api/client";
import type { Snapshot } from "./types";

type State = Record<string, string | number | null> & {
	title: string;
	decision: string;
	period: string;
	score: number | null;
};
type Version = {
	revision: number;
	editor_id: string;
	created_at: string;
	state_json: State;
};
type Item = Version & {
	id: string;
	updated_at: string;
	history: Version[];
	pins: {
		id: string;
		note: string;
		snippet: string;
		feedback_revision_id: string;
		metric_result_id: string;
		source_id: string;
	}[];
};
const fields = {
	title: "Title",
	problem: "Problem",
	journey: "Affected journey",
	proposal: "Proposed action",
	open_questions: "Open questions",
	assumptions: "Assumptions",
	decision_notes: "Decision notes",
	rationale: "RICE rationale",
};
const units = {
	reach: "Reach (users)",
	confidence: "Confidence (%)",
	effort: "Effort (person-months)",
};

function values(form: HTMLFormElement) {
	const data = new FormData(form);
	const body: Record<string, string | number | null> = {};
	for (const [key, value] of data) body[key] = String(value).trim();
	for (const key of [...Object.keys(units), "impact"])
		body[key] = body[key] ? Number(body[key]) : null;
	return body;
}
function estimate(form: HTMLFormElement) {
	const { reach, impact, confidence, effort, period } = values(form);
	if (
		!period ||
		reach === null ||
		!impact ||
		confidence === null ||
		!effort ||
		!form.matches(":valid")
	)
		return null;
	const score =
		(Number(reach) * Number(impact) * (Number(confidence) / 100)) /
		Number(effort);
	return Number.isFinite(score) ? score : null;
}
const display = (n: number | null) =>
	n === null
		? "Unscored"
		: n.toLocaleString("en", { maximumSignificantDigits: 6 });

export default function Opportunities({
	root,
	s,
	query,
}: {
	root: string;
	s: Snapshot;
	query: URLSearchParams;
}) {
	const path = `${root}/opportunities`;
	const list = `${path}?snapshot_id=${s.id}`;
	const [items, setItems] = useState<Item[]>([]);
	const [rank, setRank] = useState(false);
	const [selected, select] = useState("");
	const [error, fail] = useState("");
	const [busy, setBusy] = useState(true);
	const [dirty, setDirty] = useState(false);
	const [score, setScore] = useState<number | null>(null);
	const item = items.find((i) => i.id === selected);
	const state = item?.state_json;
	const owner = s.role === "owner";
	const revision = query.get("revision");
	const topic = query.get("origin") ?? "";
	const mixed =
		new Set(
			items
				.filter((i) => i.state_json.score !== null)
				.map((i) => i.state_json.period),
		).size > 1;
	const ordered =
		rank && !mixed
			? [...items].sort(
					(a, b) => (b.state_json.score ?? -1) - (a.state_json.score ?? -1),
				)
			: items;
	const metrics = s.metrics.map((m) => ({
		id: m.id,
		label: [
			s.labels[m.topic ?? ""],
			m.metric_key.replaceAll("_", " "),
			`${m.numerator} / ${m.denominator}`,
		]
			.filter(Boolean)
			.join(" · "),
	}));
	useEffect(() => {
		let live = true;
		call<Item[]>(list)
			.then((rows) => {
				if (live) {
					setItems(rows);
					setBusy(false);
				}
			})
			.catch((e) => {
				if (live) fail(e.message);
			});
		return () => {
			live = false;
		};
	}, [list]);
	async function run(work: () => Promise<void>) {
		setBusy(true);
		fail("");
		try {
			await work();
		} catch (e) {
			fail(e instanceof Error ? e.message : "Could not save");
		} finally {
			setBusy(false);
		}
	}
	async function refresh(id: string) {
		setItems(await call<Item[]>(list));
		select(id);
		setDirty(false);
	}
	async function download(format: string) {
		const res = await fetch(
			`/api/v1${path}/${selected}/export?format=${format}`,
			{ headers: { "x-pulse": "local" }, cache: "no-store" },
		);
		if (!res.ok) throw Error((await res.json()).detail);
		const a = document.createElement("a");
		a.href = URL.createObjectURL(await res.blob());
		a.download = `brief-${selected}.${format}`;
		a.click();
		setTimeout(() => URL.revokeObjectURL(a.href), 1000);
	}
	return (
		<div className="decisions">
			{error && <p role="alert">{error}</p>}
			<p>
				Evidence uses this saved snapshot. Save filters from Overview before
				comparing a narrower cohort.
			</p>
			<div className="gridbox">
				<aside>
					<h2>Saved briefs</h2>
					{mixed && (
						<p role="alert">
							Reach periods differ. Ranking disabled until periods match.
						</p>
					)}
					{!busy && !items.length && <p>No opportunities yet.</p>}
					{items.length > 1 && (
						<label className="check">
							<input
								type="checkbox"
								disabled={mixed}
								checked={rank && !mixed}
								onChange={(e) => setRank(e.target.checked)}
							/>
							Rank by RICE
						</label>
					)}
					{ordered.map((i) => (
						<button
							key={i.id}
							type="button"
							disabled={busy || dirty}
							className={selected === i.id ? "" : "secondary"}
							onClick={() => select(i.id)}
						>
							{i.state_json.title}
							<br />
							{i.state_json.decision} · {display(i.state_json.score)}
						</button>
					))}
					{owner && (
						<button
							type="button"
							disabled={busy || dirty}
							onClick={() => select("")}
						>
							New opportunity
						</button>
					)}
				</aside>
				<div>
					{(item || owner) && (
						<section key={`${selected}:${item?.revision}`}>
							<div className="rail">
								<h2>{item ? "Decision brief" : "New opportunity"}</h2>
								<b>RICE · {display(dirty ? score : (state?.score ?? null))}</b>
							</div>
							{item && (
								<p>
									v{item.revision} · Edited by {item.editor_id} ·{" "}
									{new Date(item.updated_at).toLocaleString()}
								</p>
							)}
							<form
								onChange={(e) => {
									setDirty(true);
									setScore(estimate(e.currentTarget));
								}}
								onSubmit={(e) => {
									e.preventDefault();
									const body = values(e.currentTarget);
									run(async () => {
										const saved = await call<Item>(
											item ? `${path}/${selected}` : path,
											item
												? { ...body, expected_version: item.revision }
												: { ...body, snapshot_id: s.id },
											item ? "PATCH" : "POST",
										);
										await refresh(saved.id);
									});
								}}
							>
								<fieldset disabled={busy || !owner}>
									<div className="brief-fields">
										{Object.entries(fields).map(([key, label], idx) => (
											<label key={key}>
												{label}
												{idx >= 5 ? " (optional)" : ""}
												<textarea
													name={key}
													required={idx < 5}
													maxLength={2000}
													defaultValue={
														state?.[key] ??
														(key === "title" ? (s.labels[topic] ?? "") : "")
													}
												/>
											</label>
										))}
									</div>
									<label>
										Decision
										<select
											name="decision"
											defaultValue={state?.decision ?? "draft"}
										>
											{[
												"draft",
												"reviewed",
												"accepted",
												"deferred",
												"rejected",
											].map((d) => (
												<option key={d}>{d}</option>
											))}
										</select>
									</label>
									<h3>Human estimates</h3>
									<p>
										Leave unknown values blank. Estimate users independently of
										review counts. Use the same period across briefs.
									</p>
									<div className="brief-fields">
										<label>
											Reach period
											<input
												name="period"
												placeholder="e.g. 2027 Q1"
												defaultValue={state?.period}
											/>
										</label>
										{Object.entries(units).map(([key, label]) => (
											<label key={key}>
												{label}
												<input
													type="number"
													min="0"
													max={key === "confidence" ? 100 : undefined}
													step="any"
													onInput={(e) =>
														e.currentTarget.setCustomValidity(
															key === "effort" &&
																e.currentTarget.valueAsNumber === 0
																? "Use positive effort"
																: "",
														)
													}
													name={key}
													defaultValue={state?.[key] ?? ""}
												/>
											</label>
										))}
										<label>
											Impact
											<select name="impact" defaultValue={state?.impact ?? ""}>
												<option value="">Unknown</option>
												{[0.25, 0.5, 1, 2, 3].map((v) => (
													<option key={v}>{v}</option>
												))}
											</select>
										</label>
									</div>
									{owner && (
										<>
											<button type="submit">Save brief</button>{" "}
											{dirty && (
												<button
													type="reset"
													className="secondary"
													onClick={() => setDirty(false)}
												>
													Discard changes
												</button>
											)}
										</>
									)}
								</fieldset>
							</form>
						</section>
					)}
					{!item && revision && (
						<p className="notice">
							Select or save a brief to pin the review you opened.
						</p>
					)}
					{item && (
						<section>
							<h2>Evidence</h2>
							{!item.pins.length && <p>No supporting evidence pinned.</p>}
							{item.pins.map((p) => (
								<article key={p.id}>
									<p>
										{p.snippet ??
											metrics.find((m) => m.id === p.metric_result_id)?.label}
									</p>
									<small>{p.feedback_revision_id ?? p.metric_result_id}</small>
									<p>{p.note}</p>
									{owner && (
										<button
											type="button"
											className="secondary"
											disabled={busy || dirty}
											onClick={() =>
												run(async () => {
													await call(
														`${path}/${selected}/evidence/${p.id}`,
														{},
														"DELETE",
													);
													await refresh(selected);
												})
											}
										>
											Unpin
										</button>
									)}
								</article>
							))}
							{owner && (
								<form
									onSubmit={(e) => {
										e.preventDefault();
										const form = e.currentTarget;
										const input = new FormData(form);
										const id = input.get("target");
										run(async () => {
											await call(`${path}/${selected}/evidence`, {
												[id === revision
													? "feedback_revision_id"
													: "metric_result_id"]: id,
												note: input.get("note"),
											});
											form.reset();
											await refresh(selected);
										});
									}}
								>
									<label>
										Snapshot evidence
										<select
											name="target"
											defaultValue={
												revision ??
												s.metrics.find(
													(m) =>
														m.topic === topic && m.metric_key === "prevalence",
												)?.id
											}
										>
											{revision && (
												<option value={revision}>Review · {revision}</option>
											)}
											{metrics.map((m) => (
												<option key={m.id} value={m.id}>
													{m.label}
												</option>
											))}
										</select>
									</label>
									<label>
										Evidence note
										<input name="note" maxLength={500} />
									</label>
									<button type="submit" disabled={dirty || busy}>
										Pin evidence
									</button>
									<p>Open a review in Feedback to bring it here.</p>
								</form>
							)}
							<div className="rail">
								{owner &&
									["md", "csv"].map((fmt) => (
										<button
											key={fmt}
											disabled={busy || dirty}
											type="button"
											onClick={() => run(() => download(fmt))}
										>
											Export {fmt === "md" ? "Markdown" : "CSV"}
										</button>
									))}
							</div>
							<details>
								<summary>Decision history</summary>
								{item.history.map((h) => (
									<article key={h.revision}>
										<strong>
											v{h.revision} · {h.state_json.decision}
										</strong>
										<p>
											{h.created_at} · {h.editor_id}
										</p>
										<p>{h.state_json.decision_notes}</p>
										<details>
											<summary>Saved values</summary>
											<pre>{JSON.stringify(h.state_json, null, 2)}</pre>
										</details>
									</article>
								))}
							</details>
						</section>
					)}
				</div>
			</div>
		</div>
	);
}
