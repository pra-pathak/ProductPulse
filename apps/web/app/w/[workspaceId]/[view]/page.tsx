import { notFound } from "next/navigation";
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
		!["overview", "topics", "feedback", "compare", "trends"].includes(view)
	)
		notFound();
	return <Workbench wid={workspaceId} view={view} />;
}
