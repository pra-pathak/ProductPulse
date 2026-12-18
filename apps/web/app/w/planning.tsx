import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { call } from "../../lib/api/client";
import type { Context, Row } from "./types";

type Answer = {
	status: string;
	retrieval: string;
	scope: Record<string, unknown>;
	limitations: string[];
	metrics: {
		id: string;
		label: string;
		numerator: number;
		denominator: number;
		view: string;
		topic: string | null;
		delta_pp: number | null;
	}[];
	claims: { kind: string; text: string; evidence_ids: string[] }[];
	citations: Record<string, string>;
};

export function Copilot({ data, root, href, query }: Context) {
	const router = useRouter();
	const products = query.getAll("product_ids");
	const from = query.get("date_from");
	const before = query.get("date_to_exclusive");
	const s = data.snapshot;
	const [answer, setAnswer] = useState<Answer>();
	const [history, remember] = useState<string[]>([]);
	const [busy, setBusy] = useState(false);
	const [error, fail] = useState("");
	const [source, open] = useState<Row>();
	const [question, edit] = useState("");
	async function ask(q: string) {
		setBusy(true);
		fail("");
		setAnswer(undefined);
		open(undefined);
		edit(q);
		try {
			const response = await call<Answer>(`${root}/copilot/query`, {
				snapshot_id: s.id,
				question: q,
				product_ids: products,
				date_from: from,
				date_to_exclusive: before,
			});
			setAnswer(response);
			remember((prev) => [q, ...prev.filter((v) => v !== q)].slice(0, 6));
		} catch (e) {
			fail((e as Error).message);
		} finally {
			setBusy(false);
		}
	}
	async function inspect(rev: string, fid: string) {
		setBusy(true);
		fail("");
		open(undefined);
		try {
			const { review } = await call<{ review: Row }>(
				`${root}/feedback/${fid}?snapshot_id=${s.id}`,
			);
			if (review.revision_id !== rev) throw Error("Revision unavailable");
			open(review);
		} catch (e) {
			setAnswer(undefined);
			fail((e as Error).message);
		} finally {
			setBusy(false);
		}
	}
	if (
		Array.from(query.keys()).some(
			(k) =>
				![
					"product_ids",
					"date_from",
					"date_to_exclusive",
					"snapshot_id",
				].includes(k),
		) ||
		["date_from", "date_to_exclusive", "snapshot_id"].some(
			(k) => query.getAll(k).length > 1,
		)
	)
		return (
			<p role="alert">
				Unsupported question scope. Save additional filters as a snapshot in
				Overview or{" "}
				<Link
					href={href("copilot", {
						snapshot_id: s.id,
						date_from: "",
						date_to_exclusive: "",
					})}
				>
					reset the question scope
				</Link>
				.
			</p>
		);
	if (s.role !== "owner")
		return <p>Only the workspace owner can submit questions.</p>;
	const example = s.labels.refund ?? Object.values(s.labels)[0];
	return (
		<div className="gridbox decisions">
			<aside>
				<h2>Question scope</h2>
				<p>
					{s.products
						.filter((p) => !products.length || products.includes(p.id))
						.map((p) => p.name)
						.join(", ")}
				</p>
				<p>
					{from ?? s.options.first_day} –{" "}
					{before ? `before ${before}` : s.options.last_day} · {data.count}{" "}
					reviews
				</p>
				<form
					onSubmit={(e) => {
						e.preventDefault();
						const p = new URLSearchParams({ snapshot_id: s.id });
						for (const [k, v] of new FormData(e.currentTarget))
							if (v) p.append(k, String(v));
						router.push(`?${p}`);
					}}
				>
					{s.products.map((p) => (
						<label key={p.id} className="check">
							<input
								name="product_ids"
								type="checkbox"
								value={p.id}
								defaultChecked={products.includes(p.id)}
							/>
							{p.name}
						</label>
					))}
					<label>
						From
						<input type="date" name="date_from" defaultValue={from ?? ""} />
					</label>
					<label>
						Before
						<input
							type="date"
							name="date_to_exclusive"
							defaultValue={before ?? ""}
						/>
					</label>
					<button type="submit">Apply scope</button>
					<p>
						Leave all products unchecked to include every product. Save
						additional filters in Overview first.
					</p>
				</form>
				<h3>Recent questions</h3>
				{!history.length && (
					<p>History stays in this tab until you leave this view.</p>
				)}
				{history.map((q) => (
					<button
						type="button"
						disabled={busy}
						key={q}
						className="secondary"
						onClick={() => ask(q)}
					>
						{q}
					</button>
				))}
			</aside>
			<div>
				<section>
					<h2>Ask about this snapshot</h2>
					<p>
						Local evidence search and calculated metrics. Text generation is
						disabled.
					</p>
					<form
						onSubmit={(e) => {
							e.preventDefault();
							ask(question);
						}}
					>
						<label>
							Question
							<input
								required
								value={question}
								maxLength={240}
								onChange={(e) => edit(e.target.value)}
								placeholder="Search reviews or choose a question below"
							/>
						</label>
						<button type="submit" disabled={busy || !question.trim()}>
							Ask
						</button>
					</form>
					{[
						"How many reviews?",
						`${example} rate and examples`,
						`Compare ${example}`,
						`${example} weekly change`,
					].map((q) => (
						<button
							key={q}
							disabled={busy}
							type="button"
							className="secondary"
							onClick={() => ask(q)}
						>
							{q}
						</button>
					))}
					{busy && <p role="status">Checking evidence…</p>}
					{error && <p role="alert">{error}</p>}
				</section>
				{answer && (
					<section aria-label="Answer">
						<h2>
							{answer.status === "answered"
								? history[0]
								: "Insufficient evidence"}
						</h2>
						{answer.status !== "answered" && (
							<p>Try a topic name or a supported metric question.</p>
						)}
						{answer.limitations.map((text) => (
							<p key={text}>{text}</p>
						))}
						{answer.metrics.map((m) => (
							<article key={m.id}>
								<strong>
									{m.label} · {m.numerator} / {m.denominator}
									{m.topic &&
										` (${((100 * m.numerator) / m.denominator).toFixed(1)}%)`}
									{m.delta_pp !== null && ` · ${m.delta_pp.toFixed(1)} pp`}
								</strong>
								<p>
									<Link
										href={href(
											m.view,
											m.view === "trends" && m.topic ? { topic: m.topic } : {},
										)}
									>
										Check metric · {m.id}
									</Link>
								</p>
							</article>
						))}
						{answer.claims
							.filter((c) => c.kind === "quote")
							.map((c) => {
								const rev = c.evidence_ids[0];
								return (
									<article key={rev}>
										<blockquote>{c.text}</blockquote>
										<button
											type="button"
											className="plain"
											disabled={busy}
											onClick={() => inspect(rev, answer.citations[rev])}
										>
											Open revision · {rev}
										</button>
										{source?.revision_id === rev && (
											<div>
												<p>
													{source.product} · {source.day} · {source.provider} ·
													CSV row {source.row_number} · {source.origin}
												</p>
												<p>{source.body.text}</p>
												<p>
													{source.permission} · {s.config.model}
												</p>
												<Link href={href("opportunities", { revision: rev })}>
													Use in opportunity
												</Link>
											</div>
										)}
									</article>
								);
							})}
						<details>
							<summary>Scope and retrieval</summary>
							<pre>{JSON.stringify(answer.scope, null, 2)}</pre>
							<p>{answer.retrieval}</p>
						</details>
					</section>
				)}
			</div>
		</div>
	);
}

const buckets = ["Now", "Next", "Later", "Not planned"];
type Move = {
	revision: number;
	bucket: string;
	review_date: string;
	hypothesis: string;
	outcome: string;
	success_metric: string;
	editor_id: string;
	created_at: string;
};
type Card = {
	id: string;
	revision: number;
	title: string;
	owner_id: string;
	decision: string;
	notes: string;
	history: Move[];
};

export function Roadmap({ root, data, href }: Context) {
	const s = data.snapshot;
	const path = `${root}/roadmap`;
	const list = `${path}?snapshot_id=${s.id}`;
	const [cards, setCards] = useState<Card[]>();
	const [busy, setBusy] = useState(false);
	const [error, fail] = useState("");
	useEffect(() => {
		let live = true;
		call<Card[]>(list)
			.then((v) => {
				if (live) setCards(v);
			})
			.catch((e) => {
				if (live) fail(e.message);
			});
		return () => {
			live = false;
		};
	}, [list]);
	async function save(card: Card, form: HTMLFormElement) {
		setBusy(true);
		fail("");
		try {
			await call(
				`${path}/${card.id}`,
				{
					...Object.fromEntries(new FormData(form)),
					expected_revision: card.history.length,
					expected_version: card.revision,
				},
				"PATCH",
			);
			setCards(await call<Card[]>(list));
		} catch (e) {
			fail((e as Error).message);
		} finally {
			setBusy(false);
		}
	}
	return (
		<div className="decisions">
			<p>
				Only reviewed or decided briefs appear here. Moving a card leaves its
				decision unchanged.{" "}
				<Link href={href("opportunities")}>Review briefs</Link>
			</p>
			{error && <p role="alert">{error}</p>}
			{!cards && !error && <p role="status">Loading board…</p>}
			<div className="board">
				{["Unplaced", ...buckets].map((bucket) => {
					const group =
						cards?.filter(
							(c) => (c.history[0]?.bucket ?? "Unplaced") === bucket,
						) ?? [];
					return (
						<section key={bucket}>
							<h2>
								{bucket} · {group.length}
							</h2>
							{group.map((c) => {
								const latest = c.history[0];
								return (
									<article key={c.id}>
										<b>{c.decision}</b>
										<h3>{c.title}</h3>
										<p>{c.notes}</p>
										<p>Decision owner · {c.owner_id}</p>
										<form
											onSubmit={(e) => {
												e.preventDefault();
												save(c, e.currentTarget);
											}}
										>
											<fieldset disabled={busy || s.role !== "owner"}>
												<label>
													Move to
													<select
														name="bucket"
														defaultValue={latest?.bucket ?? ""}
														required
													>
														<option value="">Choose a column</option>
														{buckets.map((b) => (
															<option key={b}>{b}</option>
														))}
													</select>
												</label>
												<label>
													Review date
													<input
														type="date"
														required
														name="review_date"
														defaultValue={latest?.review_date}
													/>
												</label>
												<label>
													Hypothesis
													<textarea
														name="hypothesis"
														maxLength={1000}
														defaultValue={latest?.hypothesis}
													/>
												</label>
												<label>
													Expected outcome
													<textarea
														name="outcome"
														maxLength={1000}
														defaultValue={latest?.outcome}
													/>
												</label>
												<label>
													Success metric
													<textarea
														name="success_metric"
														maxLength={1000}
														defaultValue={latest?.success_metric}
													/>
												</label>
												{s.role === "owner" && (
													<button type="submit">Save placement</button>
												)}
											</fieldset>
										</form>
										<details>
											<summary>Move history</summary>
											{c.history.map((h) => (
												<p key={h.revision}>
													{h.created_at} · {h.editor_id} · {h.bucket} · Review{" "}
													{h.review_date} · {h.hypothesis} · {h.outcome} ·{" "}
													{h.success_metric}
												</p>
											))}
										</details>
									</article>
								);
							})}
						</section>
					);
				})}
			</div>
		</div>
	);
}

type Signal = {
	week: string;
	baseline: number;
	numerator: number;
	denominator: number;
	delta_pp: number;
	method: string;
	detector: string;
	reviews: { verdict: string }[];
};
export function Investigation({ root, data, query }: Context) {
	const id = data.snapshot.id;
	const topic = data.topic;
	const path = `${root}/alerts?snapshot_id=${id}&topic=${encodeURIComponent(topic)}`;
	const [signal, setSignal] = useState<Signal | null>();
	const [error, fail] = useState("");
	const [busy, setBusy] = useState(false);
	const filtered = Array.from(query.keys()).some(
		(k) => !["topic", "snapshot_id"].includes(k),
	);
	useEffect(() => {
		if (filtered) return;
		let live = true;
		call<Signal | null>(path)
			.then((v) => {
				if (live) setSignal(v);
			})
			.catch((e) => {
				if (live) fail(e.message);
			});
		return () => {
			live = false;
		};
	}, [path, filtered]);
	async function review(verdict: string) {
		setBusy(true);
		fail("");
		try {
			await call(`${root}/alerts/reviews`, {
				snapshot_id: id,
				topic,
				week: signal?.week,
				verdict,
			});
			setSignal(await call<Signal>(path));
		} catch (e) {
			fail((e as Error).message);
		} finally {
			setBusy(false);
		}
	}
	return (
		<section>
			<h2>Weekly investigation</h2>
			<p>
				Requires five full weeks with consistent daily coverage, at least 50
				current reviews, 100 prior reviews and five current mentions.
				Experimental screening across topics can produce false alerts.
			</p>
			{error && <p role="alert">{error}</p>}
			{filtered ? (
				<p>Save the filtered snapshot from Overview to screen it.</p>
			) : signal ? (
				<>
					<b>
						Investigate · {signal.week} · +{signal.delta_pp.toFixed(1)} pp
					</b>
					<p>
						{signal.numerator} / {signal.denominator} vs prior median{" "}
						{(100 * signal.baseline).toFixed(1)}% · {signal.detector} ·{" "}
						{signal.method}
					</p>
					<p>Review status · {signal.reviews[0]?.verdict ?? "unreviewed"}</p>
					{data.snapshot.role === "owner" && (
						<>
							<button
								disabled={busy}
								type="button"
								onClick={() => review("confirmed")}
							>
								Confirm for investigation
							</button>{" "}
							<button
								disabled={busy}
								type="button"
								className="secondary"
								onClick={() => review("dismissed")}
							>
								Dismiss
							</button>
						</>
					)}
				</>
			) : (
				!error && (
					<p>
						{signal === null
							? "No eligible increase detected."
							: "Checking weekly coverage…"}
					</p>
				)
			)}
		</section>
	);
}
