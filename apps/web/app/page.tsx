export default function Home() {
	return (
		<main className="mx-auto max-w-3xl px-6 py-16">
			<header className="flex items-center gap-3 border-b border-slate-300 pb-6 font-bold text-xl">
				<svg aria-hidden="true" width="36" height="36" viewBox="0 0 36 36">
					<rect width="36" height="36" rx="9" fill="#891846" />
					<path
						d="M5 19h7l4-10 5 18 3-8h7"
						stroke="white"
						strokeWidth="2.5"
						fill="none"
					/>
				</svg>
				ProductPulse
			</header>
			<section className="my-16">
				<p className="text-[#891846] font-semibold">Synthetic data only</p>
				<h1 className="mt-4 text-4xl font-semibold tracking-tight">
					Development workspace
				</h1>
				<p className="mt-5 max-w-lg text-slate-600 leading-7">
					This local build includes service health checks and a fictional
					quick-commerce fixture. Imports and analysis are unavailable.
				</p>
			</section>
			<aside className="rounded-xl border border-slate-200 bg-white p-6">
				<h2 className="font-semibold">Generate the sample files</h2>
				<p className="mt-2 text-slate-600">
					Run from the repository root after setup.
				</p>
				<code className="mt-4 block text-[#891846]">make seed-demo</code>
			</aside>
		</main>
	);
}
