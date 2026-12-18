import type { NextRequest } from "next/server";

async function forward(request: NextRequest) {
	const host = request.headers.get("host");
	const token = process.env.PULSE_DEV_TOKEN;
	if (
		!token ||
		!host ||
		!/^127\.0\.0\.1:(3000|3100)$/.test(host) ||
		request.headers.get("x-pulse") !== "local" ||
		(request.method !== "GET" &&
			request.headers.get("origin") !== `http://${host}`)
	) {
		return Response.json(
			{ detail: "Start the local development stack on 127.0.0.1." },
			{ status: 403 },
		);
	}
	const path = request.nextUrl.pathname;
	if (!/^\/api\/v1\/[a-z0-9/-]+$/.test(path))
		return new Response(null, { status: 404 });
	const length = Number(request.headers.get("content-length") ?? -1);
	if (
		request.method !== "GET" &&
		(length < 0 || !Number.isSafeInteger(length) || length > 20100000)
	)
		return Response.json({ detail: "Upload exceeds 20 MB." }, { status: 413 });
	try {
		const params = new URLSearchParams(request.nextUrl.search);
		params.delete("q");
		const term = request.headers.get("x-pulse-search");
		if (term) params.set("q", decodeURIComponent(term));
		params.delete("search");
		const result = await fetch(`http://127.0.0.1:8000${path}?${params}`, {
			method: request.method,
			headers: {
				Authorization: `Bearer ${token}`,
				"Content-Type":
					request.headers.get("content-type") ?? "application/json",
			},
			body: request.method !== "GET" ? await request.arrayBuffer() : undefined,
			cache: "no-store",
			redirect: "error",
		});
		return new Response(result.body, {
			status: result.status,
			headers: {
				"content-type":
					result.headers.get("content-type") ?? "application/json",
				"cache-control": "no-store",
			},
		});
	} catch {
		return Response.json(
			{ detail: "Local API unavailable. Check make dev." },
			{ status: 503 },
		);
	}
}

export { forward as GET, forward as POST, forward as PATCH, forward as DELETE };
