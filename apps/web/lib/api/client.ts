// Keep synthetic text queries out of browser history and Next request paths.
const searches = new Map<string, string>();
export function keepSearch(root: string, text: string) {
	const id = crypto.randomUUID();
	searches.set(`${root}:${id}`, text);
	if (searches.size > 32) searches.delete(Array.from(searches.keys())[0]);
	return id;
}
export function readSearch(root: string, id: string | null) {
	return id ? searches.get(`${root}:${id}`) : undefined;
}
export async function call<T>(
	path: string,
	data?: object,
	method = data ? "POST" : "GET",
): Promise<T> {
	const multipart = data instanceof FormData;
	const [resource, params] = path.split("?");
	const id = new URLSearchParams(params).get("search");
	const term = readSearch(resource.split("/").slice(0, 3).join("/"), id);
	if (id && !term)
		throw new Error(
			"This temporary text search expired. Open the latest overview to reset it.",
		);
	const searchHeaders: Record<string, string> = term
		? { "x-pulse-search": encodeURIComponent(term) }
		: {};
	const response = await fetch(`/api/v1${path}`, {
		method,
		headers: multipart
			? { "x-pulse": "local" }
			: {
					"x-pulse": "local",
					"content-type": "application/json",
					...searchHeaders,
				},
		body: multipart ? data : JSON.stringify(data),
	});
	if (!response.ok)
		throw new Error((await response.json()).detail ?? "Request failed");
	return response.status === 204 ? (undefined as T) : response.json();
}
