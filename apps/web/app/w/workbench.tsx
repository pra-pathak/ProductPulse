"use client";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useEffect, useState } from "react";
import { call, keepSearch, readSearch } from "../../lib/api/client";
import Opportunities from "./opportunities";
import { Copilot, Investigation, Roadmap } from "./planning";
import { Explorer, Taxonomy } from "./reviews";
import type { History, Href, PageData, Snapshot } from "./types";
import { Comparison, Summary, Trends } from "./views";

const pages = {
	overview: "Overview",
	feedback: "Feedback",
	topics: "Topics",
	compare: "Compare",
	trends: "Trends",
	opportunities: "Opportunities",
	copilot: "Copilot",
	roadmap: "Roadmap",
	settings: "Settings",
};
const endpoints: Record<string, string> = {
	compare: "comparisons",
	opportunities: "overview",
	copilot: "overview",
	roadmap: "overview",
};
const keys = [
	"product_ids",
	"date_from",
	"date_to_exclusive",
	"language",
	"locale",
	"channel",
	"scope",
	"rating",
	"intent",
	"sentiment",
	"cluster",
	"topic",
	"cursor",
	"sort",
	"q",
];
function FilterBar({
	root,
	s,
	query,
	apply,
	view,
}: {
	s: Snapshot;
	root: string;
	query: URLSearchParams;
	apply: (p: URLSearchParams) => void;
	view: string;
}) {
	const choices: Record<string, string[]> = {
		scope: s.options.scopes,
		language: s.options.languages,
		locale: s.options.locales,
		channel: ["synthetic"],
		rating: ["1", "2", "3", "4", "5", "0"],
		intent: [
			"problem",
			"feature_request",
			"praise",
			"question",
			"other",
			"unknown",
		],
		sentiment: ["negative", "positive", "neutral", "mixed", "unknown"],
	};
	const selected = query.getAll("product_ids");
	return (
		<form
			className="filters"
			onSubmit={(event) => {
				event.preventDefault();
				const p = new URLSearchParams();
				for (const [key, v] of new FormData(event.currentTarget))
					if (v) p.append(key, String(v));
				apply(p);
			}}
		>
			<div className="filters-row">
				<details className="products">
					<summary>
						{selected.length ? `${selected.length} selected` : "All products"}
					</summary>
					<div>
						{s.products.map((p) => (
							<label className="check" key={p.id}>
								<input
									name="product_ids"
									type="checkbox"
									value={p.id}
									defaultChecked={selected.includes(p.id)}
								/>
								{p.name}
							</label>
						))}
					</div>
				</details>
				<label>
					From
					<input
						type="date"
						name="date_from"
						defaultValue={query.get("date_from") ?? ""}
					/>
				</label>
				<label>
					Before
					<input
						type="date"
						name="date_to_exclusive"
						defaultValue={query.get("date_to_exclusive") ?? ""}
					/>
				</label>
				{(view === "feedback" || view === "trends") && (
					<label>
						Topic
						<select name="topic" defaultValue={query.get("topic") ?? ""}>
							{view !== "trends" && <option value="">All topics</option>}
							{Object.entries(s.labels).map(([k, v]) => (
								<option key={k} value={k}>
									{v}
								</option>
							))}
						</select>
					</label>
				)}
				<button type="submit">Apply filters</button>
				<button
					type="button"
					className="plain"
					onClick={() => apply(new URLSearchParams())}
				>
					Reset
				</button>
			</div>
			<details
				className="advanced"
				open={
					Object.keys(choices).some((k) => query.has(k)) ||
					query.has("cluster") ||
					query.has("search")
				}
			>
				<summary>More filters and search</summary>
				<div className="filters-row">
					{Object.entries(choices).map(([name, list]) => (
						<label key={name}>
							{name}
							<select name={name} defaultValue={query.get(name) ?? ""}>
								<option value="">All</option>
								{list.map((v) => (
									<option key={v} value={v}>
										{v === "0" ? "Unrated" : v}
									</option>
								))}
							</select>
						</label>
					))}
					<label>
						Search text
						<input
							type="search"
							name="q"
							maxLength={160}
							defaultValue={readSearch(root, query.get("search")) ?? ""}
						/>
					</label>
					{query.has("cluster") && (
						<label>
							Cluster
							<input
								type="number"
								name="cluster"
								defaultValue={query.get("cluster") ?? ""}
							/>
						</label>
					)}
				</div>
			</details>
			{view === "feedback" && (
				<input
					type="hidden"
					name="sort"
					value={query.get("sort") ?? "newest"}
				/>
			)}
		</form>
	);
}

export default function Workbench({
	wid,
	view,
}: {
	wid: string;
	view: string;
}) {
	const router = useRouter();
	const search = useSearchParams().toString();
	const query = new URLSearchParams(search);
	const root = `/workspaces/${wid}`;
	const base = `/w/${wid}`;
	const [result, setResult] = useState<{
		url: string;
		data: PageData;
		history: History[];
	}>();
	const [failure, setFailure] = useState("");
	const [saving, setSaving] = useState(false);

	const url = `${base}/${view}?${search}`;
	const data = result?.url === url ? result.data : undefined;
	useEffect(() => {
		let live = true;
		setFailure("");
		async function load() {
			const history = await call<History[]>(`${root}/snapshots`);
			const params = new URLSearchParams(search);
			const run = params.get("run");
			if (!params.has("snapshot_id")) {
				const latest = history.find(
					(h) => h.action !== "selection" && (!run || run === h.run_id),
				);
				if (!latest)
					throw new Error(
						"No ready snapshot yet. Finish analysis on the Imports page first.",
					);
				params.delete("run");
				params.set("snapshot_id", latest.id);
				if (live) router.replace(`${base}/${view}?${params}`);
				return;
			}
			if (["roadmap", "opportunities"].includes(view)) {
				for (const key of Array.from(params.keys()))
					if (key !== "snapshot_id") params.delete(key);
			}
			params.delete("revision");
			params.delete("origin");
			const response = await call<PageData>(
				`${root}/${endpoints[view] ?? view}?${params}`,
			);
			if (live) setResult({ url, data: response, history });
		}
		load().catch((e) => {
			if (live) {
				setResult(undefined);
				setFailure(e.message);
			}
		});
		return () => {
			live = false;
		};
	}, [base, root, view, search, url, router]);
	const snap = data?.snapshot;
	const href: Href = (page, values = {}) => {
		const p = new URLSearchParams(search);
		p.delete("cursor");
		p.delete("focus");
		p.delete("origin");
		p.delete("revision");
		if (page === "copilot") {
			for (const k of Array.from(p.keys()))
				if (
					![
						"snapshot_id",
						"product_ids",
						"date_from",
						"date_to_exclusive",
					].includes(k)
				)
					p.delete(k);
		}
		if (["opportunities", "settings", "roadmap"].includes(page)) {
			for (const key of Array.from(p.keys()))
				if (key !== "snapshot_id") p.delete(key);
		}
		if (page !== "feedback") p.delete("sort");
		if (
			!["feedback", "trends"].includes(page) ||
			(view === "trends" && page !== "trends")
		)
			p.delete("topic");
		for (const [k, v] of Object.entries(values)) {
			if (v) p.set(k, v);
			else p.delete(k);
		}
		return `${base}/${page}?${p}`;
	};
	const go = (id: string) => router.push(`${base}/${view}?snapshot_id=${id}`);
	async function edit(work: () => Promise<{ id: string }>) {
		setSaving(true);
		setFailure("");
		try {
			go((await work()).id);
		} catch (e) {
			setFailure(e instanceof Error ? e.message : "Could not save");
		} finally {
			setSaving(false);
		}
	}
	const editable =
		snap?.role === "owner" && snap.latest_id === snap.id && !saving;
	const context = data ? { data, href, query, root, edit, editable } : null;
	return (
		<main className="bench">
			<header>
				<strong>
					<span aria-hidden="true">∿</span> ProductPulse
				</strong>
				<b>Synthetic data only</b>
				<Link href="/">Imports</Link>
			</header>
			<nav aria-label="Analysis">
				{Object.entries(pages).map(([page, title]) => (
					<Link
						key={page}
						aria-current={view === page ? "page" : undefined}
						href={href(page)}
					>
						{title}
					</Link>
				))}
			</nav>
			{failure && (
				<div role="alert">
					{failure}{" "}
					<button
						type="button"
						className="plain"
						onClick={() => window.location.reload()}
					>
						Retry
					</button>{" "}
					<Link href={`${base}/overview`}>Latest overview</Link>
				</div>
			)}
			{!failure && !data && <p role="status">Loading snapshot…</p>}
			{snap && data && context && (
				<>
					<div className="heading">
						<div>
							<small>{snap.workspace} / ANALYSIS</small>
							<h1>{pages[view as keyof typeof pages]}</h1>
						</div>
						<label>
							Snapshot
							<select value={snap.id} onChange={(e) => go(e.target.value)}>
								{result?.history.map((h) => (
									<option key={h.id} value={h.id}>
										v{h.version} · {h.action} · {h.id.slice(0, 8)}
									</option>
								))}
							</select>
						</label>
					</div>
					{snap.id !== snap.latest_id && (
						<p className="notice">
							{snap.action.type === "selection"
								? "Frozen selection"
								: "Historical version"}{" "}
							· Analysis read only.{" "}
							<Link href={`${base}/${view}?snapshot_id=${snap.latest_id}`}>
								Open current version
							</Link>
						</p>
					)}
					{view === "copilot" ? (
						<Copilot key={url} {...context} />
					) : view === "roadmap" ? (
						<Roadmap key={url} {...context} />
					) : view === "opportunities" ? (
						<Opportunities key={url} root={root} s={snap} query={query} />
					) : (
						<FilterBar
							root={root}
							key={url}
							s={snap}
							view={view}
							query={query}
							apply={(p) => {
								const text = p.get("q");
								if (text) p.set("search", keepSearch(root, text));
								p.delete("q");
								p.set("snapshot_id", snap.id);
								router.push(`${base}/${view}?${p}`);
							}}
						/>
					)}
					{view === "overview" && <Summary {...context} />}
					{view === "topics" && (
						<>
							<Summary {...context} topicsOnly />
							<Taxonomy {...context} />
						</>
					)}
					{view === "compare" && <Comparison {...context} />}
					{view === "trends" && (
						<>
							<Trends {...context} />
							<Investigation key={url} {...context} />
						</>
					)}
					{view === "feedback" && <Explorer {...context} />}
					<footer>
						{snap.role === "owner" &&
							!query.has("search") &&
							view === "overview" && (
								<button
									type="button"
									disabled={!data.count || saving}
									className="secondary"
									onClick={() =>
										edit(() => {
											const body: Record<string, unknown> = {
												snapshot_id: snap.id,
											};
											for (const k of keys)
												if (query.has(k) && k !== "cursor")
													body[k] =
														k === "product_ids"
															? query.getAll(k)
															: query.get(k);
											return call(`${root}/snapshots`, body);
										})
									}
								>
									Save filtered snapshot
								</button>
							)}
						<details>
							<summary>Method and lineage</summary>
							<p>
								One row per feedback ID. Dates use {snap.timezone}, with the end
								date excluded. Unknown sentiment is excluded from negative
								share. Intervals are descriptive Wilson 95% bounds. Fictional
								review mentions cannot estimate orders, customer reach or market
								share.
							</p>
							<p>
								Snapshot {snap.id} · Created {snap.created_at} · Dataset{" "}
								{snap.dataset_id} · SHA-256 {snap.checksum}
							</p>
							<p>
								Run {snap.run_id} · {snap.config.model} · {snap.config.encoder}{" "}
								· {snap.config.taxonomy} v{snap.version} · {snap.action.type}{" "}
								{snap.action.name}
							</p>
							{snap.parent_id && (
								<p>
									Parent {snap.parent_id} · Frozen filters{" "}
									{JSON.stringify(snap.filters)}
								</p>
							)}
						</details>
					</footer>
				</>
			)}
		</main>
	);
}
