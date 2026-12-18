import { notFound } from "next/navigation";
import Settings from "../../settings";
import Workbench from "../../workbench";
import "../../workspace.css";

export default async function Page({
	params,
}: {
	params: Promise<{ workspaceId: string; view: string }>;
}) {
	const { workspaceId, view } = await params;
	if (
		!/^[0-9a-f-]{36}$/.test(workspaceId) ||
		![
			"overview",
			"topics",
			"feedback",
			"compare",
			"trends",
			"opportunities",
			"copilot",
			"roadmap",
			"settings",
		].includes(view)
	)
		notFound();
	if (view === "settings") return <Settings wid={workspaceId} />;
	return <Workbench wid={workspaceId} view={view} />;
}
