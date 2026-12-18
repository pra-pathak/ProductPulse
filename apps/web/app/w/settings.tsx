"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { call } from "../../lib/api/client";

type Info = {
	name: string;
	role: string;
	products: { name: string }[];
	sources: { provider: string; permission_manifest: Record<string, unknown> }[];
	datasets: { id: string; created_at: string; checksum: string }[];
};

export default function Settings({ wid }: { wid: string }) {
	const root = `/workspaces/${wid}`;
	const [info, setInfo] = useState<Info>();
	const [target, setTarget] = useState("");
	const [confirm, setConfirm] = useState("");
	const [message, setMessage] = useState("");
	const [busy, setBusy] = useState(false);
	useEffect(() => {
		let live = true;
		call<Info>(`${root}/settings`)
			.then((data) => {
				if (live) setInfo(data);
			})
			.catch((e) => {
				if (live) setMessage(e.message);
			});
		return () => {
			live = false;
		};
	}, [root]);
	async function remove() {
		setBusy(true);
		try {
			const job = await call<{ id: string }>(
				root + (target === wid ? "/workspace" : `/datasets/${target}`),
				{ confirm },
				"DELETE",
			);
			setMessage(`Deletion queued. Waiting for worker · ${job.id}`);
			for (let i = 0; i < 120; i++) {
				await new Promise((resolve) => setTimeout(resolve, 1000));
				const { state } = await call<{ state: string }>(`/purges/${job.id}`);
				if (state === "queued") continue;
				if (state === "failed")
					throw Error(
						"Deletion rolled back. Check the worker before retrying.",
					);
				setMessage(
					(target === wid ? "Workspace" : "Dataset") +
						" removed. Evidence invalidated. Receipt " +
						job.id,
				);
				setInfo(
					target === wid ? undefined : await call<Info>(`${root}/settings`),
				);
				localStorage.removeItem(wid);
				setConfirm("");
				setTarget("");
				return;
			}
			setMessage(`Still queued. Check GET /api/v1/purges/${job.id}`);
		} catch (e) {
			setMessage(e instanceof Error ? e.message : "Check deletion status");
		} finally {
			setBusy(false);
		}
	}
	return (
		<main className="bench decisions">
			<header>
				<strong>ProductPulse</strong>
				<b>Synthetic data only</b>
				<Link href="/">Imports</Link>
			</header>
			<h1>Workspace settings</h1>
			<p role="status">{message}</p>
			{info && (
				<>
					<section>
						<h2>{info.name}</h2>
						<p>{info.products.map((p) => p.name).join(", ")}</p>
						{info.sources.map((source) => (
							<details
								key={
									String(source.permission_manifest.product_id) +
									source.provider
								}
							>
								<summary>{source.provider} permissions</summary>
								<pre>{JSON.stringify(source.permission_manifest, null, 2)}</pre>
							</details>
						))}
						<p>
							90-day retention target. Manual deletion required. Existing
							downloads and external backups cannot be recalled.
						</p>
					</section>
					{info.role === "owner" && (
						<section>
							<h2>Delete data</h2>
							<p>
								Deletion permanently removes the selected data, dependent
								analyses, briefs and history. Other datasets keep their shared
								reviews. Audit IDs and receipts remain.
							</p>
							<form
								onSubmit={(e) => {
									e.preventDefault();
									remove();
								}}
							>
								<fieldset disabled={busy}>
									<label>
										Deletion scope
										<select
											required
											value={target}
											onChange={(e) => {
												setTarget(e.target.value);
												setConfirm("");
											}}
										>
											<option value="">Select a target</option>
											{info.datasets.map((d) => (
												<option value={d.id} key={d.id}>
													Dataset · {d.created_at} · {d.id}
												</option>
											))}
											<option value={wid}>
												Entire workspace · {info.name}
											</option>
										</select>
									</label>
									{target && (
										<>
											<p>Type this ID to confirm</p>
											<code>{target}</code>
											<label>
												Confirm target ID
												<input
													required
													value={confirm}
													onChange={(e) => setConfirm(e.target.value)}
												/>
											</label>
											<button disabled={target !== confirm} type="submit">
												Permanently delete{" "}
												{target === wid ? "workspace" : "dataset"}
											</button>
										</>
									)}
								</fieldset>
							</form>
						</section>
					)}
				</>
			)}
		</main>
	);
}
