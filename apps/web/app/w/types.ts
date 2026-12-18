export type Rate = {
	numerator: number;
	denominator: number;
	value: number | null;
	interval: [number, number] | null;
	sparse: boolean;
};
export type Topic = Rate & {
	key: string;
	label: string;
	negative: Rate;
	gap_pp: number | null;
};
export type Week = Rate & {
	start: string;
	end: string;
	missing: boolean;
	partial: boolean;
	delta_pp: number | null;
};
export type Product = { id: string; name: string };
export type Snapshot = {
	metrics: {
		id: string;
		topic: string | null;
		metric_key: string;
		numerator: number;
		denominator: number;
	}[];
	id: string;
	version: number;
	run_id: string;
	workspace: string;
	latest_id: string;
	created_at: string;
	timezone: string;
	labels: Record<string, string>;
	products: Product[];
	role: string;
	action: { type: string; name?: string };
	config: { model: string; encoder: string; taxonomy: string };
	options: {
		locales: string[];
		languages: string[];
		scopes: string[];
		first_day: string | null;
		last_day: string | null;
		members: number;
	};
	checksum: string;
	dataset_id: string;
	filters: Record<string, unknown>;
	parent_id: string | null;
};
export type Row = {
	feedback_id: string;
	revision_id: string;
	revision: number;
	product: string;
	row_number: number;
	day: string | null;
	provider: string;
	origin: string;
	source_id: string;
	permission: string;
	topics: string[];
	sentiment: string;
	intents: string[];
	cluster_id: number;
	body: {
		text: string;
		channel: string;
		locale: string | null;
		rating: number | null;
		language: string | null;
		service_scope: string;
		published_at: string | null;
		app_version: string | null;
	};
};
export type History = {
	id: string;
	version: number;
	run_id: string;
	action: string;
	created_at: string;
};
export type Stats = {
	series?: { topic: string; weeks: Week[] };
	snapshot: Snapshot;
	count: number;
	coverage: Rate;
	negative: Rate;
	undated: number;
	unrated: number;
	topics: Topic[];
	sentiments: Record<string, number>;
	clusters: { id: number; count: number }[];
};
export type PageData = Stats & {
	items: Row[];
	next_cursor: string | null;
	total: number;
	weeks: Week[];
	topic: string;
	products: (Product & {
		eligible: number;
		excluded: number;
		topics: Topic[];
		sources: Record<string, number>;
	})[];
	allowed: boolean;
	reason: string;
	warnings: string[];
	scope: string;
	date_from: string;
	date_to_exclusive: string;
	channel: string;
	locale: string;
};
export type Href = (page: string, values?: Record<string, string>) => string;
export type Context = {
	data: PageData;
	href: Href;
	query: URLSearchParams;
	root: string;
	edit: (work: () => Promise<{ id: string }>) => void;
	editable: boolean;
};
export const percent = (n: number | null) =>
	n === null ? "—" : `${(n * 100).toFixed(1)}%`;
export const counts = (r: Rate) =>
	`${r.numerator.toLocaleString("en-US")} / ${r.denominator.toLocaleString("en-US")}`;
export const pp = (gap: number | null) =>
	gap == null ? "—" : `${gap > 0 ? "+" : ""}${gap.toFixed(1)} pp`;
export const interval = (r: Rate) =>
	r.interval ? `${percent(r.interval[0])} – ${percent(r.interval[1])}` : "—";
