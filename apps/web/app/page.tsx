"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { call } from "../lib/api/client";

type Entry = { id: string; name: string };
type Source = {
	id: string;
	product: string;
	provider: string;
	product_id: string;
};
type Sample = {
	text: string;
	product?: string;
	source?: string;
	rating?: string;
	row?: number;
};
type Preview = {
	preview_token: string;
	accepted: number;
	rejected: number;
	sample: Sample[];
	errors: { row: number; reason: string }[];
};
type Job = {
	analysis?: {
		id: string;
		state: string;
		processed: number;
		unknown_count: number;
		error_code: string | null;
		encoder: string | null;
	} | null;
	id: string;
	state: string;
	seen: number;
	inserted: number;
	updated: number;
	duplicates: number;
	rejected: number;
	error_code: string | null;
};

function Samples({
	rows,
	sources = [],
}: {
	rows: Sample[];
	sources?: Source[];
}) {
	return (
		<div className="samples">
			{rows.map((r) => (
				<article key={r.row ?? r.text + r.product}>
					<small>
						{r.product ?? sources.find((s) => s.id === r.source)?.product} ·{" "}
						{r.rating ? `${r.rating}/5` : "Unrated"}
					</small>
					<p>{r.text}</p>
				</article>
			))}
		</div>
	);
}

export default function Home() {
	const [spaces, setSpaces] = useState<Entry[]>([]);
	const [wid, setWid] = useState("");
	const [demo, setDemo] = useState<Sample[]>([]);
	const [products, setProducts] = useState<Entry[]>([]);
	const [sources, setSources] = useState<Source[]>([]);
	const [preview, setPreview] = useState<Preview>();
	const [job, setJob] = useState<Job>();
	const [busy, setBusy] = useState(false);
	const [error, setError] = useState("");
	const root = `/workspaces/${wid}`;
	async function run(fn: () => Promise<void>) {
		setBusy(true);
		setError("");
		try {
			await fn();
		} catch (e) {
			setError(e instanceof Error ? e.message : "Request failed");
		} finally {
			setBusy(false);
		}
	}
	useEffect(() => {
		call<Entry[]>("/workspaces")
			.then(setSpaces)
			.catch((e) => setError(e.message));
	}, []);
	async function open(id: string) {
		setWid(id);
		setDemo([]);
		setProducts([]);
		setSources([]);
		setPreview(undefined);
		setJob(undefined);
		if (!id) return;
		const base = `/workspaces/${id}`;
		setProducts(await call(`${base}/products`));
		setSources(await call(`${base}/sources`));
		const saved = localStorage.getItem(id);
		if (saved) setJob(await call(`${base}/jobs/${saved}`));
	}
	const jid = job?.id;
	const active =
		job?.state === "queued" ||
		job?.state === "running" ||
		job?.analysis?.state === "queued" ||
		job?.analysis?.state === "running";
	useEffect(() => {
		if (!jid || !active) return;
		let live = true;
		const timer = setInterval(
			() =>
				call<Job>(`${root}/jobs/${jid}`)
					.then((j) => {
						if (live) setJob(j);
					})
					.catch(() => {
						if (live)
							setError("Unable to refresh progress. Check the local API.");
					}),
			1200,
		);
		return () => {
			live = false;
			clearInterval(timer);
		};
	}, [jid, active, root]);
	async function addSource(id: string, provider: string) {
		await call(`${root}/sources`, {
			product_id: id,
			provider,
			channel: "synthetic",
			permission: "internal fictional fixture",
			display: true,
			export: true,
			attested: true,
		});
	}
	async function prepare(names: string[], provider: string) {
		try {
			for (const name of names) {
				const product =
					products.find((p) => p.name === name) ??
					(await call<Entry>(`${root}/products`, { name }));
				if (!sources.some((s) => s.product_id === product.id))
					await addSource(product.id, provider);
			}
		} finally {
			await open(wid);
		}
	}
	async function commit() {
		if (!preview) return;
		const result = await call<{ job_id: string }>(`${root}/imports`, {
			preview_token: preview.preview_token,
			attested: true,
		});
		localStorage.setItem(wid, result.job_id);
		setPreview(undefined);
		setJob(await call(`${root}/jobs/${result.job_id}`));
	}
	async function download() {
		const r = await fetch(`/api/v1${root}/imports/${jid}/errors`, {
			headers: { "x-pulse": "local" },
		});
		if (!r.ok) throw new Error("Report unavailable");
		const link = document.createElement("a");
		link.href = URL.createObjectURL(await r.blob());
		link.download = "errors.csv";
		link.click();
		URL.revokeObjectURL(link.href);
	}
	return (
		<main>
			<header>
				<strong>
					<span aria-hidden="true">∿</span> ProductPulse
				</strong>
				<b>Synthetic data only</b>
			</header>
			<div className="title">
				<small>FEEDBACK / IMPORTS</small>
				<h1>{demo.length ? "Read-only demo" : "Import feedback"}</h1>
				<p>
					Use fictional feedback only. Keep private data out of this local
					workspace.
				</p>
			</div>
			{error && <p role="alert">{error}</p>}
			<fieldset disabled={busy}>
				<div className="gridbox">
					<aside>
						<h2>Workspaces</h2>
						<button
							type="button"
							className="secondary"
							onClick={() =>
								run(async () => {
									await open("");
									setDemo(await call("/demo"));
								})
							}
						>
							Explore read-only demo
						</button>
						{spaces.map((s) => (
							<button
								type="button"
								className={wid === s.id ? "" : "secondary"}
								key={s.id}
								onClick={() => run(() => open(s.id))}
							>
								{s.name}
							</button>
						))}
						<form
							onSubmit={(e) => {
								e.preventDefault();
								const form = e.currentTarget;
								const name = new FormData(form).get("name");
								run(async () => {
									const space = await call<Entry>("/workspaces", { name });
									setSpaces([...spaces, space]);
									form.reset();
									await open(space.id);
								});
							}}
						>
							<label>
								New workspace
								<input
									required
									name="name"
									maxLength={100}
									placeholder="Example project"
								/>
							</label>
							<button type="submit">Create workspace</button>
						</form>
					</aside>
					<div className="stack">
						{!wid && (
							<section>
								<h2>
									{demo.length
										? "Fictional review sample"
										: "Start with the sample CSV"}
								</h2>
								<p>
									Download the fictional grocery reviews, create a workspace and
									register the sample products. Preview the rows before
									confirming the import.
								</p>
								<a href="/api/fixture" download>
									Download synthetic CSV ↓
								</a>
								{demo.length > 0 && <Samples rows={demo} />}
							</section>
						)}
						{wid && (
							<>
								<section>
									<Link href={`/w/${wid}/settings`}>Workspace settings</Link>{" "}
									<Link className="workspace-link" href={`/w/${wid}/overview`}>
										Explore analysis snapshots →
									</Link>
									<h2>1. Products and sources</h2>
									<p>
										{spaces.find((s) => s.id === wid)?.name} · Internal
										fictional fixtures · Scenario geography
									</p>
									{sources.map((s) => (
										<p key={s.id}>
											<strong>{s.product}</strong> · {s.provider}
										</p>
									))}
									<form
										onSubmit={(e) => {
											e.preventDefault();
											const d = new FormData(e.currentTarget);
											run(() =>
												prepare(
													d.get("name")
														? [String(d.get("name")).trim()]
														: ["Demo Grocery A", "Demo Grocery B"],
													String(d.get("provider")),
												),
											);
										}}
									>
										<details>
											<summary>Use a custom fictional product</summary>
											<label>
												Product name
												<input
													name="name"
													placeholder="Leave empty for sample products"
												/>
											</label>
											<label>
												Source provider
												<input
													name="provider"
													required
													defaultValue="ProductPulse fixture generator"
												/>
											</label>
										</details>
										<label className="check">
											<input type="checkbox" required />I have permission to
											analyze, display and export this fictional source
											internally.
										</label>
										<button type="submit">Register products and sources</button>{" "}
										<a href="/api/fixture" download>
											Sample CSV ↓
										</a>
									</form>
								</section>
								{sources.length > 0 && (
									<section>
										<h2>2. Preview CSV</h2>
										<p>
											UTF-8 · Up to 20 MB and 50,000 rows · Dates in ISO format
										</p>
										<form
											key={wid}
											onChange={() => setPreview(undefined)}
											onSubmit={(e) => {
												e.preventDefault();
												const d = new FormData(e.currentTarget);
												const mapping = Object.fromEntries(
													[
														"product",
														"text",
														"published_at",
														"rating",
														"external_id",
														"language",
														"locale",
														"app_version",
														"channel",
														"service_scope",
														"source_url",
													]
														.filter((k) => d.get(k))
														.map((k) => [k, d.get(k)]),
												);
												d.set("mapping", JSON.stringify(mapping));
												run(async () =>
													setPreview(await call(`${root}/imports/preview`, d)),
												);
											}}
										>
											{sources.map((s) => (
												<label key={s.id} className="check">
													<input
														type="checkbox"
														name="source_ids"
														value={s.id}
														defaultChecked
													/>
													{s.product}
												</label>
											))}
											<label>
												Feedback file
												<input type="file" accept=".csv" name="file" required />
											</label>
											<details>
												<summary>Map column names</summary>
												{[
													"product",
													"text",
													"published_at",
													"rating",
													"external_id",
													"language",
													"locale",
													"app_version",
													"channel",
													"service_scope",
													"source_url",
												].map((k) => (
													<label key={k}>
														{k}
														<input name={k} placeholder={k} />
													</label>
												))}
											</details>
											<label className="check">
												<input
													type="checkbox"
													required
													name="attested"
													value="true"
												/>
												This file is synthetic and authorized for analysis.
											</label>
											<button type="submit" disabled={active}>
												Preview rows
											</button>
										</form>
										{preview && (
											<div>
												<h3>
													{preview.accepted} valid · {preview.rejected} rejected
												</h3>
												{preview.errors.slice(0, 20).map((e) => (
													<p key={e.row}>
														Row {e.row} · {e.reason}
													</p>
												))}
												<Samples rows={preview.sample} sources={sources} />
												<button
													type="button"
													disabled={!preview.accepted || active}
													onClick={() => run(commit)}
												>
													Confirm import of valid rows
												</button>
											</div>
										)}
									</section>
								)}
								{job && (
									<section aria-live="polite">
										<h2>3. Import {job.state}</h2>
										<progress
											max={job.seen}
											value={
												job.inserted +
												job.updated +
												job.duplicates +
												job.rejected
											}
										/>
										<p>
											{job.seen} seen · {job.inserted} inserted · {job.updated}{" "}
											updated · {job.duplicates} duplicates · {job.rejected}{" "}
											rejected
										</p>
										{job.analysis && (
											<div>
												<h3>Analysis {job.analysis.state}</h3>
												{job.analysis.state === "ready" && (
													<p>
														<Link
															href={`/w/${wid}/overview?run=${job.analysis.id}`}
														>
															Open overview
														</Link>
														<br />
														{job.analysis.processed} processed ·{" "}
														{job.analysis.unknown_count} without a topic ·{" "}
														{job.analysis.encoder === "minilm"
															? "Multilingual MiniLM"
															: "Lexical fallback"}{" "}
														· Experimental synthetic baseline
													</p>
												)}
												{job.analysis.state === "failed" && (
													<p>
														Import retained. Analysis stopped (
														{job.analysis.error_code}). Check the model cache
														and source permissions.
														<button
															type="button"
															onClick={() =>
																run(async () => {
																	await call(
																		`${root}/jobs/${job.id}/analysis/retry`,
																		{},
																	);
																	setJob(
																		await call<Job>(`${root}/jobs/${job.id}`),
																	);
																})
															}
														>
															Retry analysis
														</button>
													</p>
												)}
											</div>
										)}
										{job.rejected > 0 && (
											<button
												type="button"
												className="secondary"
												onClick={() => run(download)}
											>
												Download errors
											</button>
										)}
										{job.state === "failed" && (
											<>
												<p>{job.error_code}</p>
												<button
													type="button"
													onClick={() =>
														run(async () => {
															await call(`${root}/jobs/${job.id}/retry`, {});
															setJob({ ...job, state: "queued" });
														})
													}
												>
													Retry failed job
												</button>
											</>
										)}
									</section>
								)}
							</>
						)}
					</div>
				</div>
			</fieldset>
		</main>
	);
}
