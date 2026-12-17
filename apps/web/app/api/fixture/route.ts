import { readFile } from "node:fs/promises";
import { resolve } from "node:path";
export async function GET() {
	const csv = await readFile(
		resolve(process.cwd(), "../../data/synthetic/quick_commerce_v1.csv"),
	);
	return new Response(csv, {
		headers: {
			"Content-Type": "text/csv; charset=utf-8",
			"Content-Disposition": "attachment; filename=quick_commerce_v1.csv",
		},
	});
}
