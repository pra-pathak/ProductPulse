import Link from "next/link";
import { TopicPanel, WeeklyStrip } from "./topic";
import {
	type Context,
	counts,
	interval,
	percent,
	pp,
	type Topic,
} from "./types";

function Meter({ value }: { value: number | null }) {
	return (
		<span className="meter" aria-hidden="true">
			<i style={{ width: percent(value ?? 0) }} />
		</span>
	);
}
function Empty() {
	return (
		<p className="notice">
			No eligible feedback. Reset filters or select a different snapshot.
		</p>
	);
}

export function Summary({
	root,
	query,
	data,
	href,
	topicsOnly = false,
}: Context & { topicsOnly?: boolean }) {
	if (!data.count) return <Empty />;
	const focus = query.get("focus");
	return (
		<>
			{!topicsOnly && (
				<>
					<div className="kpis">
						<Link href={href("feedback")}>
							Eligible reviews
							<strong>{data.count.toLocaleString("en-US")}</strong>
							<small>
								{data.undated} undated · {data.unrated} unrated
							</small>
						</Link>
						<div>
							Analysis coverage<strong>{percent(data.coverage.value)}</strong>
							<small>{counts(data.coverage)} eligible</small>
						</div>
						<Link href={href("feedback", { sentiment: "negative" })}>
							Negative share<strong>{percent(data.negative.value)}</strong>
							<small>{counts(data.negative)} known sentiment</small>
						</Link>
						<Link href={href("feedback", { topic: "unknown" })}>
							Unassigned
							<strong>
								{data.topics.find((t) => t.key === "unknown")?.numerator ?? 0}
							</strong>
							<small>Included in coverage</small>
						</Link>
					</div>
					<section>
						<h2>Sentiment</h2>
						<div className="spectrum" aria-hidden="true">
							{Object.entries(data.sentiments).map(([key, n]) => (
								<span className={key} key={key} style={{ flex: n }} />
							))}
						</div>
						<div className="legend">
							{Object.entries(data.sentiments).map(([key, n]) => (
								<Link key={key} href={href("feedback", { sentiment: key })}>
									<i className={key} />
									{key} · {n}
								</Link>
							))}
						</div>
					</section>
					{data.series && data.series.weeks.length > 0 && (
						<section>
							<div className="rail">
								<h2>
									Weekly trend / {data.snapshot.labels[data.series.topic]}
								</h2>
								<Link href={href("trends", { topic: data.series.topic })}>
									All weeks
								</Link>
							</div>
							<p>
								Up to eight recent weeks for the leading topic. Undated feedback
								is excluded.
							</p>
							<WeeklyStrip
								weeks={data.series.weeks}
								topic={data.series.topic}
								href={href}
							/>
						</section>
					)}
				</>
			)}
			{topicsOnly && focus && data.snapshot.labels[focus] && (
				<>
					<Link href={href("opportunities", { origin: focus })}>
						Start opportunity from {data.snapshot.labels[focus]}
					</Link>
					<TopicPanel
						key={focus}
						topic={focus}
						root={root}
						query={query}
						href={href}
					/>
				</>
			)}
			<section>
				<div className="rail">
					<h2>Topic mentions</h2>
					{!topicsOnly && <Link href={href("topics")}>Review taxonomy →</Link>}
				</div>
				<p>
					One review can mention several topics. Select a count to inspect the
					evidence.
				</p>
				<div className="scroll">
					<table>
						<thead>
							<tr>
								<th>Topic</th>
								<th>Mentions</th>
								<th>Prevalence</th>
								<th>Negative / known</th>
								<th>Weekly</th>
							</tr>
						</thead>
						<tbody>
							{data.topics.map((t) => (
								<tr key={t.key}>
									<th>
										<Link href={href("topics", { focus: t.key })}>
											{t.label}
										</Link>
									</th>
									<td>
										<Link href={href("feedback", { topic: t.key })}>
											{counts(t)}
										</Link>
									</td>
									<td>
										<div className="measure">
											<Meter value={t.value} />
											{percent(t.value)}
										</div>
									</td>
									<td>
										{counts(t.negative)} · {percent(t.negative.value)}
									</td>
									<td>
										<Link
											href={href("trends", { topic: t.key })}
											aria-label={`Trend for ${t.label}`}
										>
											Trend ↗
										</Link>
									</td>
								</tr>
							))}
						</tbody>
					</table>
				</div>
			</section>
			{topicsOnly && (
				<section>
					<h2>Discovery clusters</h2>
					<p>
						Experimental groups for this run. Cluster membership stays separate
						from reviewed topics.
					</p>
					<div className="legend">
						{data.clusters.map((c) => (
							<Link
								key={c.id}
								href={href("feedback", { cluster: String(c.id) })}
							>
								{c.id === -1 ? "Noise" : `Cluster ${c.id}`} · {c.count}
							</Link>
						))}
					</div>
				</section>
			)}
		</>
	);
}

export function Comparison({ data, href }: Context) {
	if (!data.allowed)
		return (
			<section>
				<h2>Comparison unavailable</h2>
				<p>{data.reason}</p>
				{data.products.map((p) => (
					<p key={p.id}>
						{p.name} · {p.eligible} eligible · {p.excluded} excluded
					</p>
				))}
			</section>
		);
	const aligned = {
		date_from: data.date_from,
		date_to_exclusive: data.date_to_exclusive,
		scope: data.scope,
		locale: data.locale,
		channel: data.channel,
	};
	const lookup = data.products.map(
		(p) => new Map(p.topics.map((t) => [t.key, t])),
	);
	return (
		<section>
			<h2>Aligned product samples</h2>
			<p>
				{data.date_from} to before {data.date_to_exclusive} · {data.locale} ·{" "}
				{data.channel} · {data.scope}
			</p>
			<p>
				Only dated reviews in the common period and confirmed scope are
				included. Gaps use percentage points versus {data.products[0].name}. No
				population ranking is implied.
			</p>
			{data.warnings.map((w) => (
				<p className="notice" key={w}>
					{w}
				</p>
			))}
			<div className="scroll">
				<table>
					<thead>
						<tr>
							<th>Topic</th>
							{data.products.map((p) => (
								<th key={p.id}>
									{p.name}
									<small>
										{p.eligible} analyzed · {p.excluded} excluded
									</small>
									<small>
										{Object.entries(p.sources)
											.map(([name, n]) => `${name} (${n})`)
											.join(", ")}
									</small>
								</th>
							))}
						</tr>
					</thead>
					<tbody>
						{data.products[0].topics.map((t) => (
							<tr key={t.key}>
								<th>{t.label}</th>
								{data.products.map((p, i) => {
									const cell = lookup[i].get(t.key) as Topic;
									return (
										<td key={p.id}>
											<Link
												aria-label={`${p.name}: ${t.label}, ${counts(cell)}`}
												href={href("feedback", {
													...aligned,
													topic: t.key,
													product_ids: p.id,
												})}
											>
												{counts(cell)} · {percent(cell.value)}
											</Link>
											<small>95% {interval(cell)}</small>
											{cell.sparse ? (
												<small>Small sample</small>
											) : (
												i > 0 && <small>Gap {pp(cell.gap_pp)}</small>
											)}
										</td>
									);
								})}
							</tr>
						))}
					</tbody>
				</table>
			</div>
			<p>
				Wilson intervals describe the sample. A gap is hidden when either side
				has fewer than 30 reviews or five mentions.
			</p>
		</section>
	);
}

export function Trends({ data, href }: Context) {
	return (
		<section>
			<h2>Weekly mentions · {data.snapshot.labels[data.topic]}</h2>
			<p>
				Monday weeks in {data.snapshot.timezone}. {data.undated} undated reviews
				excluded. Missing weeks have no observed reviews. Changes compare
				adjacent full weeks with adequate counts.
			</p>
			{!data.weeks.length ? (
				<Empty />
			) : (
				<div className="scroll">
					<table>
						<thead>
							<tr>
								<th>Week starting</th>
								<th>Mentions</th>
								<th>Prevalence</th>
								<th>Change</th>
							</tr>
						</thead>
						<tbody>
							{data.weeks.map((w) => (
								<tr key={w.start}>
									<th>
										{w.start}
										{w.partial && <small>Partial window</small>}
									</th>
									<td>
										{w.missing ? (
											"Missing"
										) : (
											<Link
												href={href("feedback", {
													topic: data.topic,
													date_from: w.start,
													date_to_exclusive: w.end,
												})}
											>
												{counts(w)}
											</Link>
										)}
									</td>
									<td>
										{!w.missing ? (
											<div className="measure">
												<Meter value={w.value} />
												{percent(w.value)}
											</div>
										) : (
											"—"
										)}
									</td>
									<td>
										{pp(w.delta_pp)}
										{!w.missing && w.sparse && <small>Small sample</small>}
									</td>
								</tr>
							))}
						</tbody>
					</table>
				</div>
			)}
		</section>
	);
}
