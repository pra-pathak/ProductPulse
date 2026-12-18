import Link from "next/link";
import { useRef, useState } from "react";
import { call } from "../../lib/api/client";
import type { Context, Row } from "./types";

function TopicChecks({
	labels,
	selected,
	includeUnknown = false,
}: {
	labels: Record<string, string>;
	selected: string[];
	includeUnknown?: boolean;
}) {
	return (
		<div className="checks">
			{Object.entries(labels)
				.filter(([key]) => includeUnknown || key !== "unknown")
				.map(([k, v]) => (
					<label key={k} className="check">
						<input
							type="checkbox"
							name="topics"
							defaultChecked={selected.includes(k)}
							value={k}
						/>
						{v}
					</label>
				))}
		</div>
	);
}

export function Explorer({ data, query, href, root, editable, edit }: Context) {
	const dialog = useRef<HTMLDialogElement>(null);
	const [row, setRow] = useState<Row>();
	const s = data.snapshot;
	const topic = query.get("topic");
	return (
		<>
			<section>
				<div className="rail">
					<h2>
						{topic ? s.labels[topic] : "Feedback"} · {data.total} reviews
					</h2>
					<div className="legend">
						<Link href={href("feedback", { sort: "newest" })}>Newest</Link>
						<Link href={href("feedback", { sort: "oldest" })}>Oldest</Link>
						<Link href={href("feedback", { sort: "rating" })}>Rating</Link>
					</div>
				</div>
				{!data.total && <p>No matching reviews. Try clearing a filter.</p>}
				{data.items.map((item) => (
					<article key={item.feedback_id}>
						<div className="rail">
							<strong>{item.product}</strong>
							<small>
								{item.day ?? "Date unknown"} ·{" "}
								{item.body.rating ? `${item.body.rating}/5` : "Unrated"}
							</small>
						</div>
						<p>{item.body.text}</p>
						<div className="rail">
							<div>
								{item.sentiment} ·{" "}
								{item.topics.map((k) => s.labels[k]).join(", ")} ·{" "}
								{item.body.language ?? "Language unknown"}
							</div>
							<button
								type="button"
								className="plain"
								onClick={() => {
									setRow(item);
									dialog.current?.showModal();
								}}
							>
								View evidence
							</button>
						</div>
					</article>
				))}
				<div className="rail">
					{query.has("cursor") && (
						<Link href={href("feedback")}>First page</Link>
					)}
					{data.next_cursor && (
						<Link href={href("feedback", { cursor: data.next_cursor })}>
							Next page →
						</Link>
					)}
				</div>
			</section>
			<dialog ref={dialog} aria-label="Review evidence">
				{row && (
					<div key={row.revision_id}>
						<div className="rail">
							<small>Synthetic data only</small>
							<button
								type="button"
								className="plain"
								onClick={() => dialog.current?.close()}
							>
								Close
							</button>
						</div>
						<h2>{row.product}</h2>
						<blockquote>{row.body.text}</blockquote>
						{s.role === "owner" && (
							<Link href={href("opportunities", { revision: row.revision_id })}>
								Use in opportunity
							</Link>
						)}
						<p>
							{row.body.published_at ?? "Undated"} ·{" "}
							{row.body.language ?? "Unknown language"} ·{" "}
							{row.body.locale ?? "Unknown locale"} · {row.body.service_scope}
						</p>
						<h3>Classification</h3>
						<p>
							{row.sentiment} · {row.intents.join(", ")} ·{" "}
							{row.topics.map((k) => s.labels[k]).join(", ")}
						</p>
						<p>
							{row.origin} assignment ·{" "}
							{row.cluster_id === -1 ? "Noise" : `Cluster ${row.cluster_id}`} ·{" "}
							{s.config.model} · Uncalibrated
						</p>
						<h3>Source and revision</h3>
						<p>
							{row.provider} · CSV row {row.row_number} · {row.permission}
						</p>
						<p>
							Source {row.source_id}
							<br />
							Review {row.feedback_id}
							<br />
							Revision {row.revision} · {row.revision_id}
							<br />
							Model run {s.run_id}
						</p>
						{editable && (
							<form
								onSubmit={(event) => {
									event.preventDefault();
									const form = new FormData(event.currentTarget);
									const topics = form.getAll("topics");
									dialog.current?.close();
									edit(() =>
										call(`${root}/feedback/${row.feedback_id}/corrections`, {
											snapshot_id: s.id,
											expected_revision_id: row.revision_id,
											new_topic: form.get("new_topic") || null,
											topics,
										}),
									);
								}}
							>
								<h3>Correct topics</h3>
								<p>
									Choose one or more topics, or Unassigned alone. This publishes
									a new version.
								</p>
								<TopicChecks
									selected={row.topics}
									labels={s.labels}
									includeUnknown
								/>
								<label>
									New topic for manual reassignment (optional)
									<input
										name="new_topic"
										maxLength={70}
										placeholder="Clear any labels that no longer apply"
									/>
								</label>
								<button type="submit">Publish correction</button>
							</form>
						)}
					</div>
				)}
			</dialog>
		</>
	);
}

export function Taxonomy({ data, edit, root, editable }: Context) {
	if (!editable) return null;
	return (
		<section>
			<h2>Review taxonomy</h2>
			<p>
				Select one topic to rename it or several to merge them. This applies to
				the full snapshot, including rows outside these filters. The previous
				version stays available.
			</p>
			<form
				onSubmit={(event) => {
					event.preventDefault();
					const form = new FormData(event.currentTarget);
					edit(async () => {
						const base = `${root}/taxonomy/versions`;
						const draft = await call<{ id: string }>(base, {
							snapshot_id: data.snapshot.id,
						});
						await call(`${base}/${draft.id}/merge`, {
							keys: form.getAll("topics"),
							name: form.get("name"),
						});
						return call(`${base}/${draft.id}/publish`, {});
					});
				}}
			>
				<TopicChecks selected={[]} labels={data.snapshot.labels} />
				<label>
					New topic name
					<input name="name" required maxLength={70} />
				</label>
				<button type="submit">Publish new version</button>
			</form>
		</section>
	);
}
