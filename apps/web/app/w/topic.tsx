import Link from "next/link";
import { useEffect, useState } from "react";
import { call } from "../../lib/api/client";
import {
	counts,
	type Href,
	type Product,
	percent,
	type Row,
	type Topic,
	type Week,
} from "./types";

type Detail = {
	stats: Topic;
	examples: Row[];
	counterexamples: Row[];
	products: (Product & { total: number; count: number })[];
	weeks: Week[];
};
const descriptions: Record<string, string> = {
	delivery: "Delivery time and courier experience.",
	support: "Access to support and help from agents.",
	stock: "Availability and restock requests.",
	refund: "Repayment, delays and status questions.",
	freshness: "Condition and freshness of goods.",
	offers: "Discounts, savings and coupons.",
	address: "Address entry and changes.",
	checkout: "Checkout and payment issues.",
	unknown: "Reviews without an assigned topic.",
};

export function WeeklyStrip({
	weeks,
	topic,
	href,
}: {
	weeks: Week[];
	topic: string;
	href: Href;
}) {
	return (
		<div className="weekly-strip">
			{weeks.slice(-8).map((w) => {
				const body = (
					<>
						<small>{w.start}</small>
						<strong>{w.missing ? "Missing" : percent(w.value)}</strong>
						<span className="meter" aria-hidden="true">
							<i style={{ width: percent(w.value ?? 0) }} />
						</span>
						<small>
							{w.missing ? "No sample" : counts(w)}
							{w.partial ? " · Partial" : ""}
						</small>
					</>
				);
				return w.missing ? (
					<div key={w.start}>{body}</div>
				) : (
					<Link
						key={w.start}
						href={href("feedback", {
							topic,
							date_from: w.start,
							date_to_exclusive: w.end,
						})}
					>
						{body}
					</Link>
				);
			})}
		</div>
	);
}
export function TopicPanel({
	topic,
	root,
	query,
	href,
}: {
	topic: string;
	root: string;
	query: URLSearchParams;
	href: Href;
}) {
	const [data, setData] = useState<Detail>();
	const [error, setError] = useState("");
	const path = `${root}/topics/${topic}?${query}`;
	useEffect(() => {
		let live = true;
		call<Detail>(path)
			.then((result) => {
				if (live) setData(result);
			})
			.catch((e) => {
				if (live) setError(e.message);
			});
		return () => {
			live = false;
		};
	}, [path]);
	if (error) return <p role="alert">{error}</p>;
	if (!data) return <p role="status">Loading topic…</p>;
	return (
		<section aria-label="Topic detail">
			<div className="rail">
				<h2>
					{data.stats.label} · {counts(data.stats)}
				</h2>
				<Link href={href("feedback", { topic })}>
					Browse matching reviews →
				</Link>
			</div>
			<p>
				{descriptions[topic] ?? "Defined by a workspace editor."} These are
				mentions, including questions and praise.
			</p>
			<div className="legend">
				{data.products.map((p) => (
					<Link
						key={p.id}
						href={href("feedback", { product_ids: p.id, topic })}
					>
						{p.name} · {p.count} / {p.total}
					</Link>
				))}
			</div>
			<WeeklyStrip weeks={data.weeks} topic={topic} href={href} />
			<h3>Examples across products and sentiment</h3>
			{!data.examples.length && <p>No examples in this selection.</p>}
			{[...data.examples, ...data.counterexamples].map((r) => (
				<article key={r.feedback_id}>
					<small>
						{r.topics.includes(topic)
							? "Assigned"
							: "Same cluster, different topic"}{" "}
						· {r.product} · {r.sentiment} · Row {r.row_number}
					</small>
					<p>{r.body.text}</p>
				</article>
			))}
			<p>
				Cluster neighbors are included for contrast. They do not count toward
				this topic unless assigned.
			</p>
		</section>
	);
}
