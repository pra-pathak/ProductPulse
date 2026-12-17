import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { expect, test } from "vitest";
import Home from "../app/page";

test("discloses fixture scope", () => {
	expect(renderToStaticMarkup(createElement(Home))).toContain(
		"Synthetic data only",
	);
});
