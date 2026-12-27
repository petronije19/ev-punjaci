import { test, openRealPage, markers, openPopup } from "./helpers.js";

test("save page and popup review images", async ({ page }, info) => {
  await openRealPage(page);
  const full = info.outputPath("page.png");
  await page.screenshot({ path: full, fullPage: true });
  const id = await markers(page).evaluateAll((nodes) => nodes.map((node, index) => ({
    id: node.dataset.chargerId, z: Number(getComputedStyle(node).zIndex), index,
  })).sort((a, b) => b.z - a.z || b.index - a.index)[0].id);
  await openPopup(page, id);
  const popup = info.outputPath("popup.png");
  await page.screenshot({ path: popup, fullPage: true });
  console.log("review images", info.project.name, full, popup);
});
